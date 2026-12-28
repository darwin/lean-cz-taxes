"""Vystupy prikazu nad rocnim propojenym planem a evidencemi DPH jeho subjektu."""

from linked_review import checked, subject, with_survey_base
from linked_sources import derived_sources
from model_cli import money_json
from presentation import display, numeric
from scenario_vat import period_table, status_lines


def vat_keys(result, requested):
    kinds = ("firma", "osoba")
    keys = requested or [k for k, s in result["subjekty"].items() if s["druh"] in kinds
                         and any(subject(result, v, k).get("dph") is not None for v in result["varianty"])]
    if not keys:
        raise ValueError("Plán nemá evidenci DPH. Zadejte dph u plátce nebo vyberte --subjekt ID.")
    if len(set(keys)) != len(keys) or any(result["subjekty"].get(k, {}).get("druh") not in kinds for k in keys):
        raise ValueError("Vyberte různá ID firem nebo podnikatelů pro DPH.")
    return keys


def vat_lines(key, who, term):
    vat = who.get("dph")
    if vat is None:
        missing = f"  {key} · povinnost DPH neznámá"
        yield term.line(missing, "warn") if term else missing
        return
    fmt = numeric if term else display
    status, cash = vat["konecRoku"], vat["penize"]
    included = "již zahrnuto" if who["dphZahrnuto"] else "přeneseno z evidence"
    summary = (f"  {key} · obrat {fmt(status['obrat'])} Kč · plátce od {status['platceOd'] or '—'} · "
               f"tok {fmt(cash['tok'])} Kč · {included}")
    yield term.line(summary, "accent") if term else summary
    for line in status_lines(vat):
        yield term.block("    " + line) if term else "    " + line
    if term:
        if vat["priznani"]:
            yield period_table(term, vat["priznani"])
        return
    for period in vat["priznani"]:
        yield (f"    {period['do']} · výstup {display(period['vystup'])} Kč · odpočet {display(period['odpocet'])} Kč · "
               f"odvod {display(period['vlastniDan'])} Kč · nadměrný odpočet {display(period['nadmernyOdpocet'])} Kč" +
               (" · identifikovaná osoba" if "podava" in period else ""))


def vat(result, year, args, term):
    keys = vat_keys(result, args.subjekt)
    if args.json:
        rows = [dict(nazev=row["nazev"], platci={k: subject(result, row, k).get("dph") for k in keys})
                for row in result["varianty"]]
        return money_json(dict(rok=year, varianty=rows))
    lines = []
    for row in result["varianty"]:
        lines.append(term.line(f"DPH {year} · {row['nazev']}", "bold") if term else row["nazev"])
        for key in keys:
            lines.extend(vat_lines(key, subject(result, row, key), term))
    return "\n".join(lines)


def attach_survey(document, result):
    from matrix_json import survey_data
    from matrix_results import Outcome
    matrix = document.matrix
    if matrix.modelled:
        matrix.receive(document, result["varianty"])
    key = result["vyber"][0]
    outcome = Outcome(document, result["kontrola"], key, checked(result).get((None, key)))
    result["matice"] = survey_data(outcome)
    return outcome


def attach_origins(args, document, result):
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


def comparisons(result, detached):
    """K rozdilu pripojime upozorneni pro oba konce porovnani s ID dotceneho subjektu."""
    control = result["kontrola"]
    alerts = {}
    for note in control["upozorneni"]:
        key = control["polozky"][note["index"]]["subjekt"]
        alerts.setdefault(note["nazev"], []).append(dict(note, subjekt=key))
    for row in result["varianty"]:
        name = row["nazev"]
        if "zaklad" in row or name in detached:
            notes = alerts.get(row.get("zaklad"), []) + alerts.get(name, [])
            yield dict(row, upozorneni=notes) if notes else row


def json_output(command, document, result):
    if command == "check":
        from scenario_summary import check_summary
        info = dict(rok=result["rok"], varianty=[v["nazev"] for v in result["varianty"]])
        if surveys := document.survey_names():
            info["pruzkumy"] = surveys
        if "matice" in result:
            info["matice"] = result["matice"]
        return check_summary(document, result["kontrola"], **info)
    if command == "diff":
        return money_json(list(comparisons(result, document.detached)))
    return money_json(result)


def text_output(args, result, outcome, term):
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


def render(args, document, result, term):
    if args.command == "compile":
        return document.export(args.czech_names)
    outcome = attach_survey(document, result) if document.matrix else None
    if getattr(args, "souhrn", False):
        from scenario_summary import linked
        return money_json(linked(result, document))
    attach_origins(args, document, result)
    if args.command == "report":
        from linked_report import render as report
        return report(result, args.html, outcome)
    if args.json:
        return json_output(args.command, document, result)
    return text_output(args, result, outcome, term)
