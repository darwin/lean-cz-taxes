"""Navaznost rocnich propojenych planu. Stav a zavazky vzdy patri konkretnimu ID."""

from copy import deepcopy

import linked
import review
import years
from linked_sources import derived_sources
from model_cli import money_json
from year_transfers import amount


def objects(data, key):
    value = data.get(key, {})
    if not isinstance(value, dict):
        raise ValueError(f"{key} musí být objekt.")
    return value


def query(entry):
    source = entry["vlastni"]
    if set(source) != {"nazev", "subjekty", "udaje"}:
        raise ValueError("Vyberte jednu úplnou roční variantu se subjekty.")
    registry = objects(source, "subjekty")
    values = deepcopy(objects(source, "udaje"))
    for key in registry:
        who = objects(registry, key)
        fields = objects(values, key)
        if who.get("druh") == "osoba" and "skupinyDerivatu" in objects(fields, "ostatni"):
            raise ValueError(f"{key}.ostatni.skupinyDerivatu patří do samostatného ročního plánu bez přenosů.")
    data = dict(druh="propojeny", rok=entry["rok"], korekce=entry["korekce"], subjekty=registry,
                varianty=[dict(nazev=source["nazev"], udaje=values)])
    if entry["odhad"] is not None:
        data["odhad"] = entry["odhad"]
    return data


def decisions(prior, target, year, record):
    """Preneseme jen dosud nesplatne platby vcetne puvodnich podilu k rozhodnemu dni."""
    for name, old in prior.get("rozhodnuti", {}).items():
        pending = {k: v for k, v in old["platby"].items() if int(v["den"][:4]) >= year}
        if not pending:
            continue
        if target.get("vyplataZisku", 0) != 0:
            raise ValueError("Vedle přenesené platby použijte pro novou výplatu také pojmenované rozhodnutí.")
        target.pop("vyplataZisku", None)
        frozen = dict(old, platby=pending, ucast=old.get("ucast", prior.get("ucast", {})))
        key = f"rozhodnuti.{name}"
        current = objects(target, "rozhodnuti")
        provided = name in current
        if provided:
            value = objects(current, name)
            if dict(value, ucast=value.get("ucast", target.get("ucast", {}))) != frozen:
                raise ValueError(f"{key} mění dosud nevyplacené rozhodnutí. Opravte původní rok.")
        else:
            target.setdefault("rozhodnuti", {})[name] = deepcopy(frozen)
        for event, payment in pending.items():
            record(f"{key}.platby.{event}", payment, "rozhodnutí o výplatě",
                   "zadano" if provided else "automaticky", int(old["rozhodnutoDne"][:4]))


def controls(old, target, year, record):
    """Otevrene kontroly uz vyplacenych podilu nepridavaji novy prijem."""
    pending = [(t["id"] if "." not in t["id"] else f"podil{year - 1}", who, t["vstupKontroly"])
               for who, group in old["prijemci"].items() for t in group.get("platby", [group])
               if t["rezim"] in ("podminene", "poruseniDrzby")]
    for control in old["kontrolyDrzby"]:
        terms = control["puvodni"]
        if control["rezim"] == "poruseniDrzby":
            terms = dict(terms, drzbaSplnena=False)
        elif control["rezim"] != "podminene":
            continue
        pending.append((control["id"], control["prijemce"], terms))
    for event, recipient, terms in pending:
        path = f"kontrolyDrzby.{event}.{recipient}"
        checks = objects(objects(target, "kontrolyDrzby"), event)
        current = objects(checks, recipient)
        if any(current.get(k, v) != v for k, v in terms.items()):
            raise ValueError(f"{path} mění podmínky původní platby.")
        result = {**terms, **current}
        target.setdefault("kontrolyDrzby", {}).setdefault(event, {})[recipient] = result
        closed = result.get("drzbaSplnena") is True or "dodatecneSrazeno" in result
        record(path, result, "ověření držby", "potvrzeno" if closed else "kPotvrzeni")


def company_tax(old, target, prior, year, record):
    """Priznane ztraty a zaklad pro zalohy. Splatnost neni doklad o uhrade."""
    if "evidenceZtrat" not in old:
        return
    evidence = old["evidenceZtrat"]
    due = old["vyuctovani"]
    policy = objects(target, "dppo")
    compute = "vysledekPredMzdou" in target or "vynosy" in target

    def assign(key, value, source):
        if key in policy:
            record("dppo." + key, policy[key], source, "zadano", predchozi=value)
        elif compute:
            target.setdefault("dppo", {})[key] = value
            record("dppo." + key, value, source)
        elif value:
            record("dppo." + key, value, source, "kPotvrzeni")

    assign("predchoziDan", due["posledniZnamaDan"], "poslední známá daň")
    if not isinstance(policy.get("zalohy", []), list):
        raise ValueError("dppo.zalohy musí být seznam.")
    for item in due["zalohy"]:
        if int(item["den"][:4]) == year:
            paid = [z for z in policy.get("zalohy", []) if isinstance(z, dict) and z.get("splatnost") == item["den"]]
            record("dppo.zalohy", item["castka"], "splatnost " + item["den"],
                   "zadano" if paid else "kPotvrzeni", uhrady=paid)
    losses = []
    for index, past in enumerate(evidence["drivejsi"]):
        if not past["dalsi"]:
            continue
        original = prior["dppo"]["ztraty"][index]
        remainder = amount(past["dalsi"])
        pending = int(remainder)
        if pending != remainder:
            record("dppo.ztraty", past["dalsi"], "zůstatek ztráty pod celou Kč", "kPotvrzeni")
        if pending:
            losses.append(dict(original, poradi=original["poradi"] + 1,
                               pouzito=past["stanovena"] - pending, pozadovano=pending))
    if evidence["dostupna"]:
        available = evidence["dostupna"]
        losses.append(dict(od=f"{year-1}-01-01", do=f"{year-1}-12-31", poradi=1, stanovena=evidence["stanovena"],
                           pouzito=evidence["stanovena"] - available, pozadovano=available))
    elif evidence["vznikla"] and evidence["stanovena"] is None and not evidence["vzdani"]:
        record("dppo.stanovenaZtrata", evidence["vznikla"], "vzniklá ztráta čeká na stanovení", "kPotvrzeni")
    if losses:
        assign("ztraty", losses, "zbývající stanovené ztráty")


def balances(kind, old, target, prior, annotations, key, record):
    """Rocni stav ucetnictvi ma vzdy prednost. Neni-li zadan, preneseny stav je jen odhad."""
    def balance(data, field, path, value):
        provided = field in data
        if value is not None:
            data.setdefault(field, value)
        site = annotations.get(f"{key}.{path}", {})
        confirmed = provided and site.get("potvrzeno") and site.get("stav") != "odhad"
        status = "potvrzeno" if confirmed else "kPotvrzeni"
        record(path, data.get(field), "účetní stav", status, predchozi=value, prevzato=not provided)

    if kind == "firma":
        balance(target, "starsiZisk", "starsiZisk", old["nerozdeleno"])
        return
    balance(target, "ziskKPlneni", "ziskKPlneni", old["zbyvaZisk"])
    for item, initial in prior.get("majetek", {}).items():
        source = objects(objects(target, "majetek"), item)
        for field in ("vyclenil", "zpusob", "nabytoDne"):
            if field in source and field in initial and source[field] != initial[field]:
                raise ValueError(f"{key}.majetek.{item} mění původ majetku. Použijte nové ID vkladu.")
        amount = (old["zustatky"] or {}).get(item)
        if not source and amount == 0:
            continue
        updated = {**{k: v for k, v in initial.items() if k != "zustatek"}, **source}
        target.setdefault("majetek", {})[item] = updated
        balance(updated, "zustatek", f"majetek.{item}.zustatek", amount)


def accident_base(old, target, record):
    """Pojisteni odpovednosti za I. ctvrtleti vychazi ze zakladu za posledni ctvrtleti predchoziho roku."""
    policy = objects(target, "urazovePojisteni")
    if not policy or "urazovePojisteni" not in old:
        return
    base = old["urazovePojisteni"]["zaklady"][3]
    field, value = ("novyZamestnavatel", True) if base is None else ("zakladMinulehoCtvrtleti", base)
    given = next((key for key in ("zakladMinulehoCtvrtleti", "novyZamestnavatel") if key in policy), None)
    if given:
        record("urazovePojisteni." + given, policy[given], "základ za IV. čtvrtletí", "zadano", predchozi=base)
    else:
        policy[field] = value
        record("urazovePojisteni." + field, value, "základ za IV. čtvrtletí")


def transfer_targets(source, data, notes):
    """Jen pokracujici subjekty stejneho ID s vypoctem v obou letech."""
    variant = source["varianty"][0]
    values = data["varianty"][0]["udaje"]
    registry = data["subjekty"]
    year = data["rok"]
    for key, meta in source["subjekty"].items():
        kind = meta["druh"]
        old = linked.subject(source, variant, key)
        if not old or kind not in ("osoba", "firma", "sverenskyFond"):
            continue
        if key not in registry:
            notes.append(f"{key} v roce {year} chybí. Jeho stav a případné závazky nebyly převzaty.")
            continue
        if objects(values, key).get("pouzeEvidence"):
            notes.append(f"{key} je pouze v evidenci. Jeho stav nebyl převzat.")
            continue
        target = values.setdefault(key, {})
        prior = variant["udaje"].get(key, {})
        yield key, kind, old, target, prior


def person_transfers(previous, old, target, entry, pending, employer):
    """Puvodni ciselnik platcu plati pro prosincove vyplaty. V novem roce vyhledavame podle ID."""
    source = previous["vysledek"]
    doc = source["doklady"][old["doklad"]]
    prev = dict(rok=source["rok"], vstup=doc["vstup"], vysledek=dict(doc, odhad=source.get("odhad")),
                lhutaPriznani=previous["lhutaPriznani"])
    payers = {number: firm for firm, number in old.get("platci", {}).items()}
    return years.carry(prev, target, entry["rok"], entry["mesicPrehledu"], pending, entry["lhutaPriznani"],
                       employer=employer, payers=payers)


def carry(previous, data, entry, pending, annotations):
    values = data["varianty"][0]["udaje"]
    year = data["rok"]
    transfers, notes, later = [], [], {}
    employed = {who for key, meta in data["subjekty"].items() if meta.get("druh") == "firma"
                for who in objects(objects(values, key), "mzda")}
    for key, kind, old, target, prior in transfer_targets(previous["vysledek"], data, notes):
        def record(field, value, reason, status="automaticky", origin=year-1, **detail):
            transfers.append(dict(subjekt=key, pole=f"{key}.{field}", puvod=origin, hodnota=value,
                                  zdroj=reason, stav=status, **detail))

        if kind == "osoba":
            if old["doklad"] is None:
                continue
            carried, warnings, later[key] = person_transfers(previous, old, target, entry, pending.get(key, []),
                                                            key in employed)
            notes.extend(f"{key} – {w}" for w in warnings)
            for item in carried:
                record(item["pole"], item["hodnota"], item["zdroj"], origin=item["puvod"])
            continue
        if kind == "firma":
            decisions(prior, target, year, record)
            controls(old, target, year, record)
            accident_base(old, target, record)
        balances(kind, old, target, prior, annotations, key, record)
        company_tax(old, target, prior, year, record)
    return transfers, notes, later


def calculate(data, purpose, subjects, strict, notes=None, *, detailed=False):
    entries = years.read_years({k: v for k, v in data.items() if k != "druh"}, notes)
    if any("zmeny" in r for r in data["roky"]):
        raise ValueError("Propojená řada vyžaduje samostatnou variantu každého roku.")
    records, items, notices = [], [], []
    kinds, pending, payments = {}, {}, set()
    for i, entry in enumerate(entries):
        year = entry["rok"]
        transfers, warnings = [], []
        annotations = entry.get("zdroje", {})
        try:
            annual = query(entry)
            for key, meta in annual["subjekty"].items():
                if kinds.setdefault(key, meta.get("druh")) != meta.get("druh"):
                    raise ValueError(f"{key} mění druh subjektu. Použijte jiné ID.")
            if records:
                transfers, warnings, pending = carry(records[-1], annual, entry, pending, annotations)
            result = linked.calculate(annual, purpose, subjects, False, [annotations], detailed=detailed)
            for key, firm in result["varianty"][0]["firmy"].items():
                for p in firm["platby"]:
                    if p["zaplaceno"]:
                        identity = key, p["id"]
                        if identity in payments:
                            raise ValueError(f"{key} opakuje již zaplacenou platbu {p['id']}.")
                        payments.add(identity)
        except ValueError as error:
            raise ValueError(f"rok {year}: {str(error).removeprefix('chyba: ')}") from None
        row = dict(rok=year, lhutaPriznani=entry["lhutaPriznani"], vstup=annual, prenosy=transfers,
                   poznamky=warnings, vysledek=result)
        if "odhad" in result:
            row["odhad"] = result["odhad"]
        if entry.get("historie"):
            row["historie"] = entry["historie"]
        records.append(row)
        check = result["kontrola"]
        for index, item in enumerate(check["polozky"]):
            for t in transfers:
                if t["stav"] != "kPotvrzeni" or t["subjekt"] != item["subjekt"]:
                    continue
                check["upozorneni"].append(dict(id="prenos.potvrzeni", druh="predpoklad", index=index, rok=year,
                                                 nazev=item["nazev"], pole=t["pole"], zprava="K potvrzení – " + t["zdroj"] + "."))
        notices.extend(dict(w, index=w["index"] + len(items)) for w in check["upozorneni"])
        items.extend(dict(r, oddil=i) for r in check["polozky"])
    control = dict(ucel=purpose, polozky=items, upozorneni=notices, uplne=all(r["uplne"] for r in items),
                   srovnatelne=all(r["srovnatelne"] for r in items))
    if strict:
        review.require(control)
    return dict(druh="propojeneRoky", roky=records, kontrola=control)


def execute(args, document, notify, term=None):
    from linked_report import compact_years, text, safe
    if args.command not in ("compile", "check", "years", "show"):
        raise document.site.error("Pro tuto řadu let použijte příkaz roky.", command="years")
    notify("Počítám propojené roky")
    try:
        result = calculate(document.data, args.ucel, args.subjekt, args.strict, document.notes())
    except review.Incomplete:
        raise
    except ValueError as error:
        raise document.model_error(error) from None
    if args.command == "compile":
        return document.export(args.czech_names)
    if term and args.command == "years" and not args.detail and not args.json:
        return compact_years(term, result)
    result["verzeScenare"] = document.version
    lines = []
    labels = {"automaticky": "automaticky", "kPotvrzeni": "k potvrzení", "potvrzeno": "potvrzeno", "zadano": "zadáno"}
    for record, section in zip(result["roky"], document.sections):
        record["prevzato"] = section.imported
        outcome = record["vysledek"]
        if args.command == "show":
            trial = outcome["varianty"][0]
            trial["odvozeno"] = derived_sources(trial, outcome["doklady"])
            outcome["puvod"] = {trial["nazev"]: {k: v.position() for k, v in document.sites(section).items()}}
            if section.table_names:
                outcome["jmenaRadku"] = {trial["nazev"]: section.table_names}
        if not args.json:
            if term and lines:
                lines.append("")
            lines.append(text(dict(outcome, oddeleno={}), args.command, getattr(args, "detail", False)))
            for t in record["prenosy"]:
                if t["subjekt"] in outcome["vyber"] and args.command != "check":
                    lines.append(safe(f"  {t['puvod']} → {t['pole']} · {labels[t['stav']]} · {t['zdroj']} "
                                      + money_json(t["hodnota"])))
            lines.extend(safe(s) for s in record["poznamky"])
    if args.json and args.command == "check":
        from scenario_summary import check_summary
        return check_summary(document, result["kontrola"], roky=[r["rok"] for r in result["roky"]])
    if args.json:
        return money_json(result)
    output = "\n".join(lines)
    return term.block(output) if term else output
