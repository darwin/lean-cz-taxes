"""Podklady pro JSON, prosty text i terminal nad stejnymi vysledky scenare."""

import matrix_report
import review
import scenario_views as views
import years
from matrix_json import survey_data
from matrix_results import Outcome
from model_cli import model_output, money_json
from scenario_fields import input_changes
from scenario_sections import detailed


def pending(document, as_json, term, handover=False):
    entries = list(document.pending(handover))
    if as_json:
        return money_json({"verzeScenare": document.version, "oddily": entries})
    return views.pending(term, entries, document)


def positions(sources):
    return {key: site.position() for key, site in detailed(sources).items()}


def show(document, computed, as_json, term):
    """Hodnoty bere primo z rozbaleneho vstupu. Prenosy mezi roky maji vlastni doklad."""
    groups = []
    root = document.options.sources({})
    if document.series:
        for section, result in zip(document.sections, computed["roky"]):
            sources = {"rok": section.site, **section.options.sources({}), **section.sources}
            groups.append({"rok": result["rok"], **section.options.as_object(), "vstup": result["vstup"],
                           "prenosy": result["prenosy"], "poznamky": result["poznamky"], "puvod": positions(sources),
                           **({"prevzato": section.imported} if section.imported else {})})
        data = {"roky": groups, "korekce": document.data.get("korekce", "formulare")}
    else:
        root["rok"] = document.site
        audits = {v["nazev"]: v["broker"] for v in computed.get("varianty", []) if "broker" in v}
        for section, variant in zip(document.sections, computed["vstup"]["varianty"]):
            groups.append({"nazev": section.name, "vstup": variant,
                           "puvod": positions({"nazev": section.site, **section.sources})})
            if section.name in audits:
                groups[-1]["broker"] = audits[section.name]
            if section.table_names:
                groups[-1]["jmenaRadku"] = section.table_names
        data = dict(computed["vstup"], varianty=groups)
    data["verzeScenare"] = document.version
    data["puvod"] = positions(root)
    if document.skipped:
        data["vynechane"] = document.skipped
    return money_json(data) if as_json else views.show(term, data, document)


def difference(computed, control, before, after):
    """Pro odvody a tok vraci rozdil primo Lean. U jineho ucelu vezmeme hodnoty z kontroly."""
    purpose = control["ucel"]
    person = computed["varianty"][after]
    if purpose in ("tok", "odvody"):
        return {"nazev": person["nazev"], **person["rozdilProtiZakladu"]}
    items = control["polozky"]
    field = review.PURPOSES[purpose][0]
    delta = {"nazev": person["nazev"], field: items[after]["hodnota"] - items[before]["hodnota"]}
    if purpose == "duchodove":
        row = "duchodove: ucast na pojisteni § 10"
        old, new = (v["radky"].get(row) for v in (computed["varianty"][before], person))
        if old != new:
            delta["ucast"] = {"pred": old, "po": new}
    return delta


def concerns(section, note):
    """Podminka rozdilu plati jen pro svou dvojici. Neuplne castky srovnatelnou dvojici neomezuji."""
    if note["id"] == "mzda.rozdil":
        return note["index"] == section.primary
    return note["index"] in section.pair and (note["druh"] == "predpoklad" or not section.comparable)


def comparisons(document, computed, control):
    """Pro rozpis v terminalu uchovame u rozdilu i oba oddily. Do JSON patri jen rozdil."""
    inputs = computed["vstup"]["varianty"]
    for section in review.annual_sections(computed, control):
        if not section.base:
            continue
        base, current = inputs[section.base.index], inputs[section.index]
        deltas = [difference(computed, control, section.base.primary, section.primary)] if section.comparable else []
        yield section, {"nazev": current["nazev"], "zaklad": base["nazev"],
                        "zmeny": input_changes(base, current, skip_name=True), "rozdily": deltas,
                        "ucel": control["ucel"], "srovnatelne": section.comparable,
                        **({"vynechane": document.skipped} if document.skipped else {}),
                        "upozorneni": [n for n in control["upozorneni"] if concerns(section, n)]}


def annual_text(document, result, control, outcome, term, detail):
    if outcome:
        output = matrix_report.annual(term, outcome, result, control, detail)
        if detail:
            full = "\n\n".join(views.breakdown(term, result, control, True)) if term else model_output(document.data).rstrip("\n")
            output += "\n\n" + full
        return output
    surveys = document.survey_names()
    if term:
        return views.run(term, result, control, detail, surveys)
    output = review.present(model_output(document.data).rstrip("\n"), control)
    if surveys:
        output += "\nDostupné průzkumy (--pruzkum) · " + ", ".join(surveys)
    return output


def annual(args, document, calculation, term, outcome, matrix):
    result, control = calculation.result, calculation.control
    if args.souhrn:
        from scenario_summary import annual as summary
        return money_json(dict(summary(result, control, document), **matrix))
    if args.json:
        return money_json(dict(calculation.receipt(), kontrola=control, **matrix))
    output = annual_text(document, result, control, outcome, term, args.detail)
    if args.vety:
        import proofs
        output += proofs.appendix(calculation.receipt(), term=term)
    return output


def check(document, control, as_json, term, outcome, matrix):
    data = document.data
    info = {"roky": [r["rok"] for r in data["roky"]]} if document.series else {
        "rok": data["rok"], "varianty": [s.name for s in document.sections]}
    if surveys := document.survey_names():
        info["pruzkumy"] = surveys
    if as_json:
        from scenario_summary import check_summary
        return check_summary(document, control, **info, **matrix)
    if outcome:
        return matrix_report.check(term, outcome, data["rok"], control)
    return views.check(term, info, control)


def render(args, document, calculation, term, notify):
    """I preloz a ukaz dostanou vysledek az po kontrole v modelu."""
    result, control = calculation.result, calculation.control
    outcome = Outcome(document, control) if document.matrix else None
    matrix = {"matice": survey_data(outcome)} if outcome else {}
    if args.command == "compile":
        return document.export(args.czech_names)
    if args.command == "show":
        return show(document, result, args.json, term)
    if args.command == "diff":
        pairs = list(comparisons(document, result, control))
        if args.json:
            return money_json([change for _, change in pairs])
        return views.diff(term, result, pairs, control, args.detail)
    if args.command == "run":
        return annual(args, document, calculation, term, outcome, matrix)
    if args.command == "report":
        import report
        receipt, _, parts = report.build_data(result, calculation.quotes, control, notify, calculation.notes, outcome)
        return report.render(receipt, parts, args.html).rstrip("\n")
    if args.command == "years":
        if term:
            return views.series(term, result, args.detail)
        return money_json(result) if args.json else review.present(years.text(result), control)
    return check(document, control, args.json, term, outcome, matrix)
