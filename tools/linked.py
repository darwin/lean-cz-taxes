"""Rozsah propojeneho vypoctu, vyber podle ID a srovnani skutecne spocitanych voleb."""

from decimal import Decimal
from itertools import chain

from linked_review import GROUPS, PURPOSES, active_survey, check, checked, comparable_delta, selected, subject
from model_cli import money_json, run_model, view_fields
import review
from scenario_fields import ancestors, input_changes, leaves
from scenario_vat import period_table, status_lines


def consolidated(row, keys):
    """Pres hranici vyberu tecou jen platby s jednim koncem mimo skupinu a srazky."""
    incoming, outgoing, internal, tax = 0, 0, 0, 0
    for t in row["prevody"]:
        src, dst = t["platce"] in keys, t["prijemce"] in keys
        if src:
            tax = None if tax is None or t["srazka"] is None else tax + t["srazka"]
        if src and dst:
            internal += t["hrube"]
        elif dst:
            incoming = None if incoming is None or t["ciste"] is None else incoming + t["ciste"]
        elif src:
            outgoing = None if outgoing is None or t["ciste"] is None else outgoing + t["ciste"]
    others = sum(row["firmy"][k]["ostatnimHrube"] for k in keys)
    return dict(vnitrniHrube=internal, prijatoCiste=incoming, vyplacenoCiste=outgoing,
                srazkyZnamychPrijemcu=tax, ostatnimHrube=others)


def survey_groups(result):
    plan = active_survey(result)
    minimize = plan["cil"] == "nejnizsiDan"
    field = "danPoBonusu" if minimize else "tokPoOdvodech"
    groups = {}
    for trial in result["varianty"]:
        selector = {k: trial["volby"][k] for k in plan["seskupitPodle"]} if "seskupitPodle" in plan else {}
        group = groups.setdefault(money_json(selector), dict(podle=selector, platne=0, nepripustne=0, nejlepsi=[]))
        if "chyba" in trial:
            group["nepripustne"] += 1
            continue
        row = subject(result, trial, plan["subjekt"])
        recipients = row.get("clenove", [plan["subjekt"]])
        if any(t["kPosouzeni"] and t["prijemce"] in recipients and "statZdroje" in t for t in trial["prevody"]):
            group["nepripustne"] += 1
            continue
        group["platne"] += 1
        if row.get(field) is None or group.setdefault("clenstvi", row.get("clenstvi")) != row.get("clenstvi"):
            group["duvod"] = "Chybí srovnatelné výsledky pro všechny přípustné volby."
            continue
        value = row[field]
        if "hodnota" not in group or (value < group["hodnota"] if minimize else value > group["hodnota"]):
            group.update(hodnota=value, nejlepsi=[])
        if value == group["hodnota"]:
            group["nejlepsi"].append(trial["nazev"])
    for group in groups.values():
        if not group["platne"]:
            group["duvod"] = "Žádná přípustná volba."
        if "duvod" in group:
            group.update(nejlepsi=[], hodnota=None)
    return list(groups.values())


def derived_sources(row, docs):
    """Propojime odvozene polozky dokladu s cestami skutecnych podkladu v teto variante."""
    data = row["udaje"]
    fields = dict(leaves(data))
    # Jeden pruchod i pro dlouhy vypis, kazdy prodej ma vlastni odkaz na radek.
    by_path = {}
    for key in fields:
        for path in (key, *ancestors(key)):
            by_path.setdefault(path, []).append(key)
    sources = {}

    def link(target, *paths):
        sources[target] = sorted(set(sources.get(target, [])) | {k for path in paths for k in by_path.get(path, ())})

    for who, person in row["osoby"].items():
        if person["doklad"] is None:
            continue
        prefix = f"doklady[{person['doklad']}].vstup."
        if views := docs[person["doklad"]].get("pouziteVyklady"):
            link(f"doklady[{person['doklad']}].pouziteVyklady", *view_fields(views, who + "."))
        if audit := docs[person["doklad"]].get("broker"):
            base = f"{who}.broker."
            method = base + "metodaKurzu"
            for index, key in enumerate(audit["prodeje"]):
                link(prefix + f"ostatni.akcie[{index}]", method, base + "vsechnyProdeje", base + "udalosti." + key)
            for index, total in enumerate(audit["soucty"]):
                paths = [method, base + "zaklad", base + "potvrzeni." + total["stat"]]
                paths.extend(base + "udalosti." + key for key in total["udalosti"])
                link(prefix + f"zapocetZahranicniDane[{index}]", *paths)
                target = "kapital.ostatni" if "kapital" in audit["vstup"] else "samostatnyZaklad.zahranicniDividendy"
                link(prefix + target, *paths)
            if person["tokBrokera"] is not None:
                paths = [f"{who}.tokBrokera"]
                if data[who]["tokBrokera"] == "podleVypisu":
                    paths.extend([method, base + "udalosti"])
                link(f"osoby.{who}.tokBrokera", *paths)
        if employers := person.get("platci"):
            wages = [f"{firm}.mzda.{who}" for firm in employers]
            link(prefix + "prace", f"{who}.prohlaseniU", *wages)
            for firm in employers:
                link(f"firmy.{firm}.naklad", *wages, f"{who}.prispevekNaSporeni")
                if "mzdoveOdvody" in row["firmy"][firm]:
                    link(f"firmy.{firm}.mzdoveOdvody", f"{firm}.mzda.{who}", f"{firm}.uhrazeneOdvody",
                         *(f"{who}.{field}" for field in ("prohlaseniU", "pojistovna", "detiUPlatce", "slevyPojistneho", "prispevekNaSporeni")))
                if "urazovePojisteni" in row["firmy"][firm]:
                    link(f"firmy.{firm}.urazovePojisteni", f"{firm}.mzda.{who}")
        if data.get(who, {}).get("zahranicniDividenda", {}).get("zahrnout"):
            link(prefix + "samostatnyZaklad", f"{who}.zahranicniDividenda")
            link(prefix + "zapocetZahranicniDane", f"{who}.zahranicniDividenda")
        for home in row["domacnosti"]:
            children = [f"{home}.deti.{child}" for child, claim in data[home].get("deti", {}).items()
                        if claim["uplatnuje"] == who or isinstance(claim["uplatnuje"], dict) and who in claim["uplatnuje"]]
            if children:
                link(prefix + "osobni.deti", f"{home}.clenove", *children)
        for loan, split in row["hypoteky"].items():
            if who in split["podily"]:
                link(prefix + "odpocty.urokyPodilPoLimitu", loan)
    for firm, info in row["firmy"].items():
        if "urazovePojisteni" in info:
            for target in ("naklad", "urazovePojisteni"):
                link(f"firmy.{firm}.{target}", f"{firm}.urazovePojisteni")
    payments = {}
    for i, t in enumerate(row["prevody"]):
        payer, recipient = t["platce"], t["prijemce"]
        if "statZdroje" in t:
            link(f"prevody[{i}]", f"{t['zahranicniSubjekt']}.platby.{t['id']}",
                 f"{t['zahranicniSubjekt']}.klasifikace")
        elif payer in row["fondy"]:
            previous = payments.setdefault(payer, [])
            previous.append(f"{payer}.plneni.{t['id']}")
            asset = f"{payer}.majetek" + ("." + t["zdroj"] if t.get("zdroj") else "")
            owner = fields.get(asset + ".vyclenil")
            link(f"prevody[{i}]", *previous, asset, f"{payer}.ziskKPlneni", f"{payer}.obmysleni",
                 f"{recipient}.rodice", *([f"{owner}.rodice"] if owner else []))
        else:
            common = [f"{payer}.{k}" for k in ("vyplataZisku", "starsiZisk", "rozhodnyDen", "rozhodnutoDne",
                                               "vyplacenoDne", "zaverkaDne")]
            link(f"prevody[{i}]", f"{payer}.ucast.{recipient}", f"{payer}.rozhodnuti.{t.get('rozhodnuti')}", *common)
    return sources


REMITTED = ("CzLaw.SocialniPojistne.Zamestnanec.remittance", "CzLaw.SocialniPojistne.Zamestnanec.Remittance.shares",
            "CzLaw.ZdravotniPojistne.Zamestnanec.remittances", "CzLaw.Zdp.Mzdy.monthlyAdvances",
            "CzLaw.Zdp.Mzdy.monthlyWithholding", "CzLaw.Zdp.Mzdy.advancePayments")
REMITTANCE_NOTES = ("remittance.payroll-office", "remittance.shares", "remittance.insurer", "remittance.bonus",
                    "remittance.settlement", "remittance.health-shift")
ACCIDENT = tuple("CzLaw.UrazovePojisteni.Zamestnavatel." + rule for rule in ("premium", "minimumPremium", "dueDay", "payment"))
ACCIDENT_NOTES = ("accident.cap", "accident.rounding", "accident.due")


def special_work(wages):
    """Mzda jednoho cloveka je castka, objekt nebo seznam obdobi."""
    periods = chain.from_iterable(w if isinstance(w, list) else [w] for w in wages.values())
    return any(isinstance(period, dict) and "narocnaPrace" in period for period in periods)


def attach_receipts(result, evidence):
    import proofs
    from receipt import annual_rules, citations, model_notes
    quotes = evidence["quotes"]
    options = {k: result[k] for k in ("rok", "odhad") if k in result}
    docs = annual_rules(dict(options, varianty=[dict(row) for row in result["doklady"]]), quotes)
    result["doklady"] = docs["varianty"]
    result["pravidla"], result["vyklady"] = docs["pravidla"], docs["vyklady"]
    rules, notes, requested = set(), set(), set()
    for trial in result["varianty"]:
        if trial.get("hypoteky"):
            requested.add("CzLaw.Zdp.Dpfo.legacyHousing")
        for key, firm in chain(trial.get("firmy", {}).items(), trial.get("fondy", {}).items()):
            if firm["dan"] is not None:
                rules.update(("linkedAssessment", "assess", "corporateRate", "corporateBase", "corporateRounding", "corporateTax"))
                rules.update(("filing", "knownTax", "installments", "credited"))
                if firm["evidenceZtrat"]["drivejsi"]:
                    rules.update(("forward", "continuity", "ownershipLimit", "activityLimit"))
            if firm.get("mzdoveMesice"):
                requested.add("CzLaw.SocialniPojistne.Zamestnanec.employerMonth")
                notes.add("salary.employer")
                if result["rok"] >= 2023 and special_work(trial["udaje"][key]["mzda"]):
                    requested.add("CzLaw.SocialniPojistne.Zamestnanec.employerPremium")
                    notes.add("activity.rounding")
            if report := firm.get("mzdoveOdvody"):
                requested.update(REMITTED)
                requested.update(p["splatnost"]["deklarace"] for p in report["platby"])
                notes.update(REMITTANCE_NOTES)
                if result["rok"] == 2020:
                    notes.add("remittance.waiver")
            if insurance := firm.get("urazovePojisteni"):
                requested.update(ACCIDENT)
                requested.add(insurance["deklaraceSazby"])
                notes.update(ACCIDENT_NOTES)
                if "okec" in trial["udaje"][key]["urazovePojisteni"]:
                    requested.add("CzLaw.UrazovePojisteni.Zamestnavatel.rateOf")
                    notes.update(("accident.code", "accident.hazardous"))
            if firm.get("osvobozeno"):
                rules.update(("holdingCosts", "indirectRate", "adjustment"))
        if trial.get("fondy"):
            rules.add("validManagers")
        outstanding = (t for firm in trial.get("firmy", {}).values() for p in firm["platby"]
                       if not p["zaplaceno"] for t in p["prijemci"])
        checks = (t for firm in trial.get("firmy", {}).values() for t in firm["kontrolyDrzby"])
        for t in chain(trial.get("prevody", []), outstanding, checks):
            if "statZdroje" in t:
                if t["rezim"] == "zahranicniPodil":
                    notes.add("holding.foreign")
                continue
            if t["rezim"] == "plneniFondu":
                rules.update(("trustProfit", "trustFree", "trustWithholding"))
                notes.add("trust.origin")
            elif result["subjekty"][t["prijemce"]]["druh"] != "osoba":
                rules.update(("parentRelief", "minimumParticipation", "holdingAnniversary"))
                notes.add("holding.domestic")
            if t.get("srazkaDne"):
                rules.update(("withholdingDay", "remittanceDue"))
            if t.get("zaklad38s"):
                rules.add("restoredBase")
                notes.add("holding.gross")
            if t["srazka"] is not None and t["rezim"] in ("srazka", "dodatecnaSrazka", "plneniFondu"):
                rules.update(("dividendWithholding", "dividendRate"))
    requested.update("CzLaw.Zdp.Dppo." + rule for rule in rules)
    if requested:
        year = result.get("odhad", {}).get("pravidlaRoku", result["rok"])
        for names, cite in citations(quotes, year, requested):
            for name in requested.intersection(names):
                group = result["pravidla"].setdefault(name, [])
                if cite not in group:
                    group.append(dict(cite))
        if requested - result["pravidla"].keys():
            raise ValueError(f"Chybí časově příslušné citace pro {sorted(requested - result['pravidla'].keys())}.")
        result["pravidla"] = dict(sorted(result["pravidla"].items()))
        result["vyklady"].update({key: dict(model_notes()[key]) for key in sorted(notes)})
    proofs.attach(result, evidence["vety"])


def calculate(data, purpose, subjects, strict, notes=None, skipped=(), *, detailed=False, matrices=(), matrix=None):
    if detailed:
        bundle = run_model(data, "--linked-bundle", parse_float=Decimal)
        result = bundle["data"]
        attach_receipts(result, bundle)
    else:
        result = run_model(data, "propojene", parse_float=Decimal)
    # Kombinace celych variant uz jsou ve vstupu rozepsane, model o jejich pruzkumu nevi.
    result["pruzkumy"].extend(item.definition() for item in matrices if not item.modelled)
    if matrix:
        result["pruzkum"] = matrix.name
    return finish(result, purpose, subjects, strict, notes, skipped)


def finish(result, purpose, subjects, strict, notes=None, skipped=()):
    """Stejne kontroly pro pevnou volbu a kazdou vetev porovnani."""
    if "odhad" in result:
        for variant in result["varianty"]:
            for group in ("osoby", "firmy", "fondy", "domacnosti"):
                for record in variant.get(group, {}).values():
                    record["odhad"] = result["odhad"]
    if notes:
        for i, row in enumerate(result["varianty"]):
            origin = notes[0 if "volby" in row else i]
            for member, person in row.get("osoby", {}).items():
                doc = person["doklad"]
                if doc is not None and result["doklady"][doc].get("pouziteVyklady"):
                    fields = view_fields(result["doklady"][doc]["pouziteVyklady"], member + ".")
                    person["puvodVykladu"] = {k: v for k, v in origin.items() if k.startswith(fields)}
    keys = selected(result, subjects)
    result["vyber"] = keys
    result["kontrola"] = check(result, purpose, keys, notes, skipped)
    if strict:
        review.require(result["kontrola"])
    if "zakladPruzkumu" in result:
        result["skupiny"] = survey_groups(result)
    companies = [k for k in keys if result["subjekty"][k]["druh"] == "firma"]
    if len(companies) > 1:
        for trial in result["varianty"]:
            if "chyba" not in trial:
                trial["skupinaFirem"] = consolidated(trial, companies)
    by_name = {v["nazev"]: v for v in chain(result["varianty"], [result.get("zakladPruzkumu", {})]) if v}
    for v in result["varianty"]:
        if "zaklad" in v:
            v["zmeny"] = input_changes(by_name[v["zaklad"]]["udaje"], v["udaje"])
    return result


def vat_command(data, args, term):
    from presentation import display, numeric
    if args.formy:
        raise ValueError("Pro --formy vyberte samostatnou evidenci DPH.")
    result = run_model(data, "propojene", parse_float=Decimal)
    keys = args.subjekt or [k for k, s in result["subjekty"].items() if s["druh"] in ("firma", "osoba") and
                            any(subject(result, v, k).get("dph") is not None for v in result["varianty"])]
    if not keys:
        raise ValueError("Plán nemá evidenci DPH. Zadejte dph u plátce nebo vyberte --subjekt ID.")
    if len(set(keys)) != len(keys) or any(result["subjekty"].get(k, {}).get("druh") not in ("firma", "osoba")
                                          for k in keys):
        raise ValueError("Vyberte různá ID firem nebo podnikatelů pro DPH.")
    if args.json:
        rows = [dict(nazev=row["nazev"], platci={k: subject(result, row, k).get("dph") for k in keys})
                for row in result["varianty"]]
        return money_json(dict(rok=data["rok"], varianty=rows))
    lines = []
    fmt = numeric if term else display
    for row in result["varianty"]:
        lines.append(term.line(f"DPH {data['rok']} · {row['nazev']}", "bold") if term else row["nazev"])
        for k in keys:
            who = subject(result, row, k)
            vat = who.get("dph")
            if vat is None:
                missing = f"  {k} · povinnost DPH neznámá"
                lines.append(term.line(missing, "warn") if term else missing)
                continue
            status, cash = vat["konecRoku"], vat["penize"]
            included = "již zahrnuto" if who["dphZahrnuto"] else "přeneseno z evidence"
            summary = (f"  {k} · obrat {fmt(status['obrat'])} Kč · plátce od {status['platceOd'] or '—'} · "
                       f"tok {fmt(cash['tok'])} Kč · {included}")
            lines.append(term.line(summary, "accent") if term else summary)
            lines.extend(term.block("    " + line) if term else "    " + line for line in status_lines(vat))
            if term:
                if vat["priznani"]:
                    lines.append(period_table(term, vat["priznani"]))
                continue
            for period in vat["priznani"]:
                lines.append(f"    {period['do']} · výstup {display(period['vystup'])} Kč · odpočet {display(period['odpocet'])} Kč · "
                             f"odvod {display(period['vlastniDan'])} Kč · nadměrný odpočet {display(period['nadmernyOdpocet'])} Kč" +
                             (" · identifikovaná osoba" if "podava" in period else ""))
    return "\n".join(lines)


def execute(args, document, notify, term=None, *, detailed):
    if document.series:
        import linked_years
        return linked_years.execute(args, document, notify, term)
    if args.command == "years":
        raise document.site.error("Pro roční plán použijte spocitej.", command="run")
    notify("Počítám propojené subjekty")
    try:
        if args.command == "dph":
            return vat_command(document.data, args, term)
        result = calculate(document.data, args.ucel, args.subjekt, args.strict, document.notes(), document.skipped,
                           detailed=detailed, matrices=document.matrices.values(), matrix=document.matrix)
    except review.Incomplete:
        raise
    except ValueError as error:
        raise document.model_error(error) from None
    if args.command == "compile":
        return document.export(args.czech_names)
    outcome = None
    if matrix := document.matrix:
        from matrix_json import survey_data
        from matrix_results import Outcome
        if matrix.modelled:
            matrix.receive(document, result["varianty"])
        key = result["vyber"][0]
        outcome = Outcome(document, result["kontrola"], key, checked(result).get((None, key)))
        result["matice"] = survey_data(outcome)
    if getattr(args, "souhrn", False):
        from scenario_summary import linked
        return money_json(linked(result, document))
    result["verzeScenare"] = document.version
    result["puvod"] = {s.name: {k: v.position() for k, v in document.sites(s).items()} for s in document.sections}
    if args.command in ("show", "report", "diff") and any(s.table_names for s in document.sections):
        result["jmenaRadku"] = {s.name: s.table_names for s in document.sections if s.table_names}
    if survey := document.surveys.get(result["pruzkum"]):
        result["puvodVoleb"] = {k: v.position() for k, v in survey.inputs.positions().items()}
    if args.command in ("show", "report") or (args.command == "run" and args.json):
        for row in chain(result["varianty"], [result.get("zakladPruzkumu")]):
            if row and "chyba" not in row:
                row["odvozeno"] = derived_sources(row, result["doklady"])
    result["oddeleno"] = document.detached
    if args.command == "report":
        from linked_report import render
        return render(result, args.html, outcome)
    if args.json:
        if args.command == "check":
            from scenario_summary import check_summary
            return check_summary(document, result["kontrola"], rok=result["rok"],
                                 varianty=[v["nazev"] for v in result["varianty"]],
                                 **({"pruzkumy": document.survey_names()} if document.survey_names() else {}),
                                 **({"matice": result["matice"]} if outcome else {}))
        if args.command == "diff":
            control = result["kontrola"]
            alerts = {}
            for note in control["upozorneni"]:
                alerts.setdefault(note["nazev"], []).append(dict(note, subjekt=control["polozky"][note["index"]]["subjekt"]))
            pairs = []
            for row in result["varianty"]:
                name = row["nazev"]
                if "zaklad" in row or name in document.detached:
                    notes = alerts.get(row.get("zaklad"), []) + alerts.get(name, [])
                    pairs.append(dict(row, upozorneni=notes) if notes else row)
            return money_json(pairs)
        return money_json(result)
    from linked_report import compact, text
    if outcome and args.command in ("run", "check"):
        import matrix_report
        output = (matrix_report.linked(term, outcome, result, args.detail) if args.command == "run" else
                  matrix_report.check(term, outcome, result["rok"], result["kontrola"]))
        if args.command == "run" and args.detail:
            output += "\n\n" + (term.block if term else str)(text(result, args.command, True))
    elif term and args.command in ("diff", "run") and not args.detail and (outcome or not result["pruzkum"]):
        output = compact(term, result, args.command, outcome)
    else:
        output = text(result, args.command, getattr(args, "detail", False))
        if term:
            output = term.block(output)
    if getattr(args, "vety", False):
        import proofs
        output += proofs.appendix(result, term=term)
    return output
