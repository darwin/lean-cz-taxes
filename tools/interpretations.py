"""Porovnani uplnych rocnich dokladu. Alternativy, jejich podminky a castky dodava Lean."""

from decimal import Decimal
from itertools import combinations
import re

import proofs
import review
from model_cli import build_receipt, cell_value, money_json, run_model
from presentation import correction_value
from scenario_names import field_path, field_value
from years import amount, prior_losses


def personal(doc, index, subject):
    row = doc["varianty"][index]
    if doc.get("druh") == "propojeny":
        person = row["osoby"][subject]
        record = doc["doklady"][person["doklad"]]
        return dict(record, pouziteVyklady=[dict(v, puvod=person.get("puvodVykladu", {}))
                                            for v in record["pouziteVyklady"]])
    return row


def calculate(data, both, purpose, strict, notes=None, skipped=(), subjects=()):
    try:
        return complete(data, both, purpose, strict, notes, skipped, subjects)
    except ValueError as error:
        if not strict and ("Dílčí přehled" in str(error) or "Viz příkaz kontrakty" in str(error)):
            from contracts import partial
            if result := partial(data, both, purpose, notes, subjects, skipped):
                return result
        raise


def automatic_purpose(data, branches, investor):
    variants = (v for branch in branches for v in branch.get("data", {}).get("varianty", []))
    if investor:
        survey = next((s for s in data.get("pruzkumy", []) if s["nazev"] == data.get("pruzkum")), {})
        if purpose := review.GOALS.get(survey.get("cil")):
            return purpose
        has_flow = any(v["osoby"][investor]["tokPoOdvodech"] is not None for v in variants if "chyba" not in v)
        return "tok" if has_flow else "dan"
    fallback = "dan" if any(b["otazka"] == "foreignCredit.rounding" for b in branches) else "odvody"
    return "tok" if any(v["castky"]["tokPoOdvodech"] is not None for v in variants) else fallback


def annual_request(data, both, purpose, strict, skipped, subjects):
    if (not isinstance(data, dict) or data.get("druh") not in (None, "propojeny")
            or purpose in review.LINKED_PURPOSES):
        raise ValueError("Výklady vyžadují jeden rok a osobní účel porovnání.")
    if subjects and "druh" not in data:
        raise ValueError("--subjekt patří jen k propojenému plánu.")
    if skipped and strict:
        raise ValueError("Přísné porovnání vyžaduje všechny požadované varianty včetně těch s otazníky.")
    bundle = run_model(dict(vstup=data, obeKorekce=both), "--views", parse_float=Decimal)
    investor = bundle.get("subjekt")
    if subjects and list(subjects) != [investor]:
        raise ValueError(f"Pro výklady vyberte investora, --subjekt {investor}.")
    if purpose == "auto":
        purpose = automatic_purpose(data, bundle["vetve"], investor)
    return bundle, investor, purpose


def complete(data, both, purpose, strict, notes, skipped, subjects):
    if isinstance(data, dict) and "roky" in data:
        from contract_years import compare
        if skipped:
            raise ValueError("Porovnání vyžaduje všechny dotčené roky.")
        return compare(data, both, purpose, strict, notes, subjects)
    bundle, investor, purpose = annual_request(data, both, purpose, strict, skipped, subjects)
    year = bundle["rok"]
    branches, receipts, baselines = [], [], {}
    control = dict(ucel=purpose, uplne=not skipped, srovnatelne=not skipped, polozky=[], upozorneni=[])
    if skipped:
        control["vynechane"] = list(skipped)
    for batch in bundle["vetve"]:
        meta = {k: batch[k] for k in ("id", "revize", "nazev", "korekce", "otazka")}
        meta["subjekt"] = investor or "poplatnik"
        if reason := batch.get("mimoRozsah"):
            if strict:
                raise ValueError(reason)
            control["uplne"] = control["srovnatelne"] = False
            for name in batch["varianty"]:
                branches.append(dict(meta, rok=year, varianta=name, stav="mimoRozsah", duvod=reason))
            continue
        computed = batch["data"]
        if investor:
            import linked
            linked.attach_receipts(computed, bundle)
            receipt = linked.finish(computed, purpose, [investor], strict, notes, skipped)
            receipt.update(id=meta["id"], revize=meta["revize"], otazka=meta["otazka"], nazev=meta["nazev"])
            checked = receipt["kontrola"]
            for row in receipt["varianty"]:
                if "chyba" in row:
                    branches.append(dict(meta, rok=year, varianta=row["nazev"], stav="nepripustne", duvod=row["chyba"]))
                else:
                    row["odvozeno"] = linked.derived_sources(row, receipt["doklady"])
        else:
            checked = review.annual(computed, purpose)
            review.annotate(checked, notes)
            if strict:
                review.require(checked)
            receipt = dict(build_receipt(computed, bundle, notes), vstup=computed["vstup"], kontrola=checked)
        index = len(receipts)
        receipts.append(receipt)
        control["uplne"] &= checked["uplne"]
        control["srovnatelne"] &= checked["srovnatelne"]
        indices = {}
        columns = [i for i, v in enumerate(receipt["varianty"]) if "chyba" not in v]
        for original, (i, item) in enumerate(zip(columns, checked["polozky"])):
            row = personal(receipt, i, investor)
            info = meta
            if not investor and meta["otazka"] == "derivatives.contracts" and not row.get("pouziteVyklady"):
                # Stejny rocni zaklad je ve vsech dokladech. V porovnani staci jednou pro kazdy rezim.
                base = baselines.setdefault(meta["korekce"], {})
                if item["nazev"] in base:
                    continue
                base[item["nazev"]] = len(branches)
                info = dict(meta, id="bez-kontraktu", nazev="Bez kontraktů", revize=None, bezKontraktu=True)
                view = {}
            else:
                view, = row["pouziteVyklady"]
            credit = {}
            if "zapocet" in view:
                credit = dict(zapocet=view["zapocet"], shodneVyklady=[
                    {k: other[k] for k in ("id", "revize", "nazev")} for other in view["shodneVyklady"]])
            indices[original] = len(control["polozky"])
            control["polozky"].append(dict(item, vyklad=info["id"], korekce=info["korekce"]))
            losses = loss_balances(row["radky"])
            branches.append(dict(info, rok=year, varianta=item["nazev"],
                                 stav="spocteno" if item["srovnatelne"] else "neuplne",
                                 hodnota=item["hodnota"] if item["srovnatelne"] else None,
                                 danPoBonusu=row["castky"]["danPoBonusu"], ztraty=losses,
                                 ulozeno=view.get("ulozenaVolba") == info["id"], doklad=index, sloupec=i, **credit))
        for notice in checked["upozorneni"]:
            if notice["index"] in indices:
                pos = indices[notice["index"]]
                control["upozorneni"].append(dict(notice, index=pos, vyklad=control["polozky"][pos]["vyklad"],
                                                  korekce=meta["korekce"]))
    for branch in branches:
        base = baselines.get(branch["korekce"], {})
        if len(base) == 1 and not branch.get("bezKontraktu") and branch["stav"] == "spocteno":
            ref_index, = base.values()
            ref = branches[ref_index]
            if ref["stav"] == "spocteno":
                branch["protiZakladu"] = dict(varianta=ref["varianta"], rozdil=branch["hodnota"] - ref["hodnota"])
    extra = {k: bundle[k] for k in ("subjekt", "kombinace", "zavery") if k in bundle}
    return dict(druh="vyklady", rok=year, obeKorekce=both, vetve=branches, doklady=receipts, **extra,
                rozdily=list(differences(branches)), kontrola=control)


def loss_balances(rows):
    balances = {key: value for _, key, value, _ in prior_losses(rows) if value is not None}
    current = "nevyuzita letosni ztrata"
    if rows.get(current) is not None:
        balances[current] = rows[current]
    return balances


def differences(branches):
    """Rozdil je vzdy mezi dvema vetvemi jedne varianty na jedine ose."""
    by_name = {}
    for i, row in enumerate(branches):
        if row["stav"] == "spocteno":
            by_name.setdefault(row["varianta"], []).append(i)
    for indices in by_name.values():
        for i, j in combinations(indices, 2):
            a, b = branches[i], branches[j]
            if a["korekce"] == b["korekce"]:
                axis = "vyklad"
            elif a["id"] == b["id"]:
                axis = "korekce"
                if a["korekce"] == "formulare":
                    a, b, i, j = b, a, j, i
            else:
                continue
            diff = dict(osa=axis, pred=i, po=j, rozdil=b["hodnota"] - a["hodnota"],
                        zmenaZtrat=a["ztraty"] != b["ztraty"])
            if "zapocet" in a and "zapocet" in b:
                diff["rozdilZapoctu"] = cell_value(str(amount(b["zapocet"]) - amount(a["zapocet"])))
            yield diff


def money(value):
    return "neurčeno" if value is None else correction_value(value) + " Kč"


def description(view, detail=True, subjects=None):
    """Totez prirazeni ve zprave pro jednu volbu i pro cele porovnani."""
    heading = f"{view['nazev']} · {view['id']} · revize {view['revize']}"
    experiment = view["opora"] == "modelovyPokus"
    if detail:
        yield heading + " · pracovní hypotéza"
        field = view.get("pole", "volbaVykladu.seskupeni")
        name = field_value(field, view["id"], czech=True)
        if name != view["id"]:
            yield f"{field} = {name}"
        if experiment:
            yield "Modelový pokus bez dostatečné přímé opory."
        yield view["predpoklad"]
    else:
        support = "modelový pokus bez dostatečné přímé opory" if experiment else "pracovní hypotéza"
        yield f"{heading} · {support}. {view['predpoklad']}"
    if "tokKontraktu" in view:
        yield f"Pohyby kontraktů v tomto roce před daní · {money(view['tokKontraktu'])}"
    for earlier in view.get("drivejsiPosouzeni", []):
        status = " · ověřte potřebu změny dřívějšího přiznání" if earlier["overitPriznani"] else ""
        prior = earlier["puvodniZdaneni"] or "nedoloženo"
        yield f"{earlier['kontrakt']} · původní posouzení {earlier['rok']} · {prior}{status}"
    yield from view["omezeni"]
    if detail:
        for source in view["zdroje"]:
            yield f"{source['rozsah']} {source['cesta']} ({source['overeno']})"
    elif "tokKontraktu" in view:
        return
    for lot in view.get("akcie", []):
        treatment = "s prémií u akcií" if lot["premieUAkcii"] else "s oddělenou prémií"
        yield (f"{lot['akcie']} · {lot['pocetAkcii']} akcií od {lot['nabyti']} · "
               f"pořizovací cena {money(lot['porizovaciCena'])} · {treatment}")
        if sale := lot["prodej"]:
            held = "splněn" if lot["casovyTest"] else "nesplněn"
            yield (f"Prodej {lot['prodejId']} · převod {sale['prevod']} · tržba {money(sale['trzba'])} · "
                   f"další výdaje {money(sale['vydaje'])} · časový test {held}")
    for other in view.get("shodneVyklady", []):
        yield (f"Stejné částky pro výpočet · {other['nazev']} · {other['id']} · revize {other['revize']}. "
               f"{other['predpoklad']}")
    for source in view.get("staty", []):
        revenue = money(source["prijemPresne"])
        if source["vydajePresne"]:
            revenue += " − " + money(source["vydajePresne"])
        fixed_income = " (pevně)" if source["pevnyPrijem"] is not None else ""
        fixed_tax = " (pevně)" if source["pevnaDan"] is not None else ""
        yield (f"{source['stat']} · {source['zaklad']} · příjem {revenue} → {money(source['prijem'])}{fixed_income}, "
               f"daň {money(source['danPresne'])} → {money(source['dan'])}{fixed_tax}")
    for item in view.get("zapocty", []):
        yield (f"{item['stat']} · {item['zaklad']} · koeficient {correction_value(item['koeficientPct'])} %, "
               f"český strop {money(item['ceskyStrop'])}, daň podle smlouvy {money(item['uznatelnaDan'])}, "
               f"zápočet před souhrnným omezením {money(item['zapocetPredOmezenim'])}")
    for group in view.get("vstupy", []):
        yield (f"{group['id']} · {group['vymezeni']} · příjmy {money(group['prijmy'])}, "
               f"výdaje {money(group['vydaje'])}")
    for allocation in view.get("skupiny", []):
        if "druh" in allocation:
            yield f"{allocation['druh']} · osvobozeno {money(allocation['osvobozeno'])}"
        yield (f"{' + '.join(allocation['vstupy'])} → příspěvek k § 10 {money(allocation['zaklad'])}, "
               f"neuplatněné výdaje {money(allocation['neuplatneneVydaje'])}")
    for field, site in view.get("puvod", {}).items():
        if not detail and not (field.partition(".")[2] if subjects else field).startswith("volbaVykladu."):
            continue
        place = f"{site['soubor']}:{site['radek']}:{site['sloupec']}" if "soubor" in site else ""
        certainty = "odhad" if site.get("stav") == "odhad" else ""
        path = field_path(field, subjects, czech=True)
        yield " · ".join(filter(None, (path, place, site.get("zdroj"), site.get("potvrzeno"), certainty)))


def mode(row):
    return "s korekcemi" if row["korekce"] == "formulare" else "bez korekcí"


def label(row):
    names = [row["nazev"]] + [item["nazev"] for item in row.get("shodneVyklady", [])]
    return f"{' = '.join(names)} {mode(row)}" + (" (uložená volba)" if row.get("ulozeno") else "")


def decision_lines(goal):
    yield (f"{goal['subjekt']} · základ {goal['zaklad']} · zbude {money(goal['tokZakladu'])} · "
           f"cíl alespoň o {money(goal['minimalniPrirustek'])} víc")
    yield "Nejnižší hrubá výplata staršího zisku všem společníkům firem " + ", ".join(goal["firmy"])
    if not goal["uplne"]:
        yield "Není známo, kolik zbude. Nejlepší možnost nelze vybrat."
    elif not goal["vitezove"]:
        yield "Cíl nesplní žádná možnost."
    else:
        yield "Nejlepší možnosti · " + ", ".join(goal["vitezove"])
    for row in goal["kandidati"]:
        line = f"{row['nazev']} · přírůstek {money(row['prirustek'])} · vyplaceno {money(row['vyplaceno'])}"
        yield line + " · " + (row["duvod"] or "splňuje cíl s nejnižší výplatou")


def survey_sections(result):
    from linked_report import best
    from contracts import cash_lines, readable
    for audit in result.get("neuplneKontrakty", []):
        lines = [f"Dílčí pohyby kontraktů {money(audit['dilciTok'])} · celková daň neurčena"]
        if audit.get("prubezny"):
            lines.insert(0, f"Průběžný výpis do {audit['vypisDo']}")
        if "hotovost" in audit:
            lines.extend(cash_lines(audit["hotovost"]))
        lines.extend(f"Vynecháno {row['kontrakt']} ({', '.join(row['udalosti'])}) · {readable(row['duvod'])}"
                     for row in audit["vynechane"])
        yield f"{audit['rok']} · {audit['nazev']} · {audit['subjekt']}", lines
    for summary in result.get("zavery", []):
        docs = [d for d in result["doklady"] if d["korekce"] == summary["korekce"]]
        outcomes = {"jediny": f"Jediný společný vítěz · {summary['jedinySpolecny']}",
                    "rozdil": "Výklady mají různé vítěze bez společné možnosti.",
                    "remiza": "Remíza. Společné možnosti · " + ", ".join(summary["spolecni"]),
                    "nesplnitelne": "Alespoň v jedné větvi nikdo nesplní cíl.",
                    "neuplne": "Neúplné porovnání. Společného vítěze nelze určit."}
        lines = [outcomes[summary["stav"]]]
        if summary["uplne"]:
            lines.append(" · ".join(f"{title} {'ano' if summary[key] else 'ne'}" for title, key in (
                ("shoda částek", "shodaCastek"), ("shoda pořadí", "shodaPoradi"),
                ("shoda vítězů", "shodaVitezu"))))
        for d in docs:
            goal = d["rozhodnuti"]
            outcome = ", ".join(goal["vitezove"]) or ("nikdo nesplní cíl" if goal["uplne"] else "není známo, kolik zbude")
            lines.append(f"{d['nazev']} ({d['id']}, revize {d['revize']}) · {outcome}")
        yield "Rozhodnutí " + mode(summary), lines
    for doc in result["doklady"]:
        if doc.get("pruzkum"):
            yield f"{doc['pruzkum']} · {label(doc)}", list(best(doc))


def warnings_for(control):
    warnings = list(dict.fromkeys(review.warnings(control)))
    if not control["srovnatelne"]:
        warnings.insert(0, "Porovnání je neúplné. Nelze rozhodnout o shodě všech požadovaných větví.")
    elif any(review.notice_label(n) in ("Odhad", "Neověřená korekce") for n in control["upozorneni"]):
        warnings.insert(0, "Výsledky jsou podmíněné odhadem nebo neověřenou korekcí.")
    return warnings


def summaries(result, detail=True):
    purpose, branches = result["kontrola"]["ucel"], result["vetve"]
    groups = {}
    for row in branches:
        rows, notes = groups.setdefault(row["varianta"], ([], []))
        if "duvod" in row:
            notes.append(f"{label(row)} · {row['duvod']}")
            continue
        values = [label(row), money(row["hodnota"])]
        if ref := row.get("protiZakladu"):
            values[1] += f" · proti „{ref['varianta']}“ {money(ref['rozdil'])}"
        if purpose != "dan":
            values.append(money(row["danPoBonusu"]))
        if "zapocet" in row:
            values.append(money(row["zapocet"]))
        rows.append(values)
    unchanged = set()
    for diff in result["rozdily"]:
        a, b = branches[diff["pred"]], branches[diff["po"]]
        if not detail and not (diff["rozdil"] or diff.get("rozdilZapoctu") or diff["zmenaZtrat"]):
            unchanged.add(a["varianta"])
            continue
        if diff["osa"] == "vyklad":
            title = f"{a['nazev']} → {b['nazev']} {mode(b)}"
        else:
            title = f"{a['nazev']} · vliv korekcí"
        line = f"{title} · rozdíl {money(diff['rozdil'])}"
        if "rozdilZapoctu" in diff:
            line += f" · změna zápočtu {money(diff['rozdilZapoctu'])}"
        if diff["zmenaZtrat"]:
            line += " · liší se zůstatky ztrát"
        groups[a["varianta"]][1].append(line)
    for name in unchanged:
        if not groups[name][1]:
            groups[name][1].append("Rozdíl ve všech srovnatelných dvojicích je 0 Kč.")
    if result.get("celkem"):
        groups.update(summaries(dict(kontrola=result["kontrola"], vetve=result["celkem"],
                                     rozdily=result["rozdilyCelkem"]), detail))
    return groups


def descriptions(result, detail=True):
    compact = {}
    for b in result["vetve"]:
        if "doklad" not in b:
            continue
        doc = result["doklady"][b["doklad"]]
        row = personal(doc, b["sloupec"], b["subjekt"])
        lines = [text for view in row.get("pouziteVyklady", []) for text in description(view, detail, doc.get("subjekty"))]
        if not detail:
            if lines:
                compact.setdefault(b["varianta"], {}).update(dict.fromkeys(lines))
            continue
        for key, value in b["ztraty"].items():
            if value is not None and (value or key.startswith("ztrata ")):
                title = (f"Ztráta {key.split(':')[0].split()[-1]} pro další rok" if key.startswith("ztrata ")
                         else "Nevyužitá letošní ztráta")
                lines.append(f"{title} · {money(value)}")
        for change in row["korekce"]:
            lines.append(f"{change['id']} · {correction_value(change['presne'])} → "
                         f"{correction_value(change['podleFormulare'])} · {change['duvod']}")
        if lines:
            yield f"{b['varianta']} · {label(b)}", lines
    for name, items in compact.items():
        yield f"{name} · předpoklady", items


def render(result, style="text", detail=True):
    title = f"Porovnání výkladů · {result['rok']}"
    control = result["kontrola"]
    purpose = review.PURPOSES[control["ucel"]][1]
    grouped = all(b["otazka"] == "derivatives.grouping" for b in result["vetve"])
    headers = ["Seskupení" if grouped else "Výklad", review.beside_amount(purpose)]
    if control["ucel"] != "dan":
        headers.append("daň po bonusu")
    if any("zapocet" in b for b in result["vetve"]):
        headers.append("zápočet § 38f")
    groups = summaries(result, detail)
    if not detail:
        # Predpoklady jsou jiz v popisu vykladu. Ostatni upozorneni ponechame.
        ids = {b["id"] for b in result["vetve"] if "doklad" in b}
        control = dict(control, upozorneni=[n for n in control["upozorneni"] if n["id"] not in ids])
    warnings = warnings_for(control)
    surveys = list(survey_sections(result))
    if style == "html":
        from report_components import PRIVATE, TOOLBAR, asset, brand, details, escape, model_identity, styles, table

        def listing(items):
            return "<ul>" + "".join(f"<li>{escape(item)}</li>" for item in items) + "</ul>"

        css = styles()
        lines = ['<!doctype html><html lang="cs"><meta charset="utf-8">',
                 '<meta name="viewport" content="width=device-width, initial-scale=1">',
                 f'<title>{title} · Alenka</title><style>{css}</style><body><header><div class="bar">',
                 f'{brand()}<h1><span>{title}</span></h1>{TOOLBAR}</div></header><main>', PRIVATE]
        for heading, items in surveys:
            lines.append(f"<section><h2>{escape(heading)}</h2>{listing(items)}</section>")
        for name, (rows, notes) in groups.items():
            lines.append(f"<section><h2>{escape(name)}</h2>")
            if rows:
                lines.append(f'<div class="panel">{table(headers, rows)}</div>')
            lines.append(listing(notes) + "</section>")
        if warnings:
            lines.append(f'<aside class="notice"><b>Rozsah a předpoklady</b>{listing(warnings)}</aside>')
        parts = [details(heading, listing(items)) for heading, items in descriptions(result)]
        if result["doklady"]:
            parts.append(details(proofs.TITLE, listing(proofs.lines(*result["doklady"])), anchor="proofs"))
        if parts:
            lines.extend(['<section class="groups"><h2>Doklady jednotlivých větví</h2>', *parts, '</section>'])
        return "\n".join(lines + [f"</main><footer>{model_identity()}</footer><script>", asset("report_theme.js"),
                                  "</script></body></html>"])
    md = style == "markdown"
    def safe(text):
        return re.sub(r"([\\`*_[\]<>|])", r"\\\1", text) if md else text
    lines = [("# " if md else "") + title]

    def section(heading, items):
        lines.extend(["", ("## " if md else "") + safe(heading), ""])
        lines.extend("- " + safe(item) for item in items)

    for heading, items in surveys:
        section(heading, items)
    for name, (rows, notes) in groups.items():
        values = [f"{row[0]} · {row[1]}" + "".join(f" · {k} {v}" for k, v in zip(headers[2:], row[2:])) for row in rows]
        section(f"{name} · {purpose}", values + notes)
    if warnings:
        section("Rozsah a předpoklady", warnings)
    for heading, items in descriptions(result, detail):
        section(heading, items)
    if not detail and result["doklady"]:
        lines.extend(["", "Rozpis, zdroje a původ polí zobrazíte volbou --detail."])
    if md and result["doklady"]:
        section(proofs.TITLE, proofs.lines(*result["doklady"]))
    return "\n".join(lines)


def execute(args, document):
    result = calculate(document.data, args.obe_korekce, document.purpose(args.ucel), args.strict, document.notes(), document.skipped,
                       args.subjekt)
    if args.command == "report":
        return render(result, "html" if args.html else "markdown")
    if args.json:
        return money_json(result)
    return render(result, detail=args.detail) + (proofs.appendix(*result["doklady"]) if getattr(args, "vety", False) else "")
