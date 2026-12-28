"""Rozsah propojeneho vypoctu, vyber podle ID a srovnani skutecne spocitanych voleb."""

from decimal import Decimal

from linked_receipt import attach_receipts
from linked_review import GROUPS, PURPOSES, active_survey, check, checked, comparable_delta, selected, subject
from linked_sources import attach_view_sources, derived_sources
from model_cli import money_json, run_model
import review
from scenario_fields import input_changes
from scenario_vat import period_table, status_lines


def add_known(total, amount):
    """Jeden neznamy prevod znamena neznamy soucet v danem smeru."""
    return None if total is None or amount is None else total + amount


def consolidated(row, keys):
    """Pres hranici vyberu tecou jen platby s jednim koncem mimo skupinu a srazky."""
    incoming, outgoing, internal, tax = 0, 0, 0, 0
    for t in row["prevody"]:
        src, dst = t["platce"] in keys, t["prijemce"] in keys
        if src:
            tax = add_known(tax, t["srazka"])
        if src and dst:
            internal += t["hrube"]
        elif dst:
            incoming = add_known(incoming, t["ciste"])
        elif src:
            outgoing = add_known(outgoing, t["ciste"])
    others = sum(row["firmy"][k]["ostatnimHrube"] for k in keys)
    return dict(vnitrniHrube=internal, prijatoCiste=incoming, vyplacenoCiste=outgoing,
                srazkyZnamychPrijemcu=tax, ostatnimHrube=others)


def survey_candidate(result, trial, key):
    """Do poradi vstupuji jen pripustne volby s posouzenymi zahranicnimi prijmy ciloveho subjektu."""
    if "chyba" in trial:
        return None
    row = subject(result, trial, key)
    recipients = row.get("clenove", [key])
    if any(t["kPosouzeni"] and t["prijemce"] in recipients and "statZdroje" in t for t in trial["prevody"]):
        return None
    return row


def survey_groups(result):
    plan = active_survey(result)
    minimize = plan["cil"] == "nejnizsiDan"
    field = PURPOSES["dan" if minimize else "tok"][0]
    groups = {}
    for trial in result["varianty"]:
        selector = {k: trial["volby"][k] for k in plan.get("seskupitPodle", ())}
        group = groups.setdefault(money_json(selector), dict(podle=selector, platne=0, nepripustne=0, nejlepsi=[]))
        row = survey_candidate(result, trial, plan["subjekt"])
        if row is None:
            group["nepripustne"] += 1
            continue
        group["platne"] += 1
        value = row.get(field)
        members = row.get("clenstvi")
        if value is None or group.setdefault("clenstvi", members) != members:
            group["duvod"] = "Chybí srovnatelné výsledky pro všechny přípustné volby."
            continue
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


def attach_estimate(result):
    for variant in result["varianty"]:
        for group in ("osoby", "firmy", "fondy", "domacnosti"):
            for record in variant.get(group, {}).values():
                record["odhad"] = result["odhad"]


def with_survey_base(result):
    """Zaklad pruzkumu neni mezi kombinacemi, ale ma vlastni vstupy a muze byt zakladem rozdilu."""
    yield from result["varianty"]
    if base := result.get("zakladPruzkumu"):
        yield base


def attach_comparisons(result):
    if "zakladPruzkumu" in result:
        result["skupiny"] = survey_groups(result)
    companies = [k for k in result["vyber"] if result["subjekty"][k]["druh"] == "firma"]
    if len(companies) > 1:
        for trial in result["varianty"]:
            if "chyba" not in trial:
                trial["skupinaFirem"] = consolidated(trial, companies)
    by_name = {v["nazev"]: v for v in with_survey_base(result) if v}
    for variant in result["varianty"]:
        if "zaklad" in variant:
            base = by_name[variant["zaklad"]]
            variant["zmeny"] = input_changes(base["udaje"], variant["udaje"])


def finish(result, purpose, subjects, strict, notes=None, skipped=()):
    """Stejne kontroly pro pevnou volbu a kazdou vetev porovnani."""
    if "odhad" in result:
        attach_estimate(result)
    if notes:
        attach_view_sources(result, notes)
    result["vyber"] = selected(result, subjects)
    result["kontrola"] = check(result, purpose, result["vyber"], notes, skipped)
    if strict:
        review.require(result["kontrola"])
    attach_comparisons(result)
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
        for row in with_survey_base(result):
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
