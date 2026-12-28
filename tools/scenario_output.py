"""Podklady pro JSON, prosty text i terminal nad stejnymi vysledky scenare."""

import review
import scenario_views as views
from model_cli import money_json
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


def comparisons(document, computed, control):
    """Jeden oddil muze mit vic osob. Jejich poradi uz zna kontrola rocniho vypoctu."""
    inputs = {v["nazev"]: v for v in computed["vstup"]["varianty"]}
    people = {section.name: [] for section in document.sections}
    for index, item in enumerate(control["polozky"]):
        section = document.sections[item["oddil"]]
        people[section.name].append(index)
    for section in document.sections:
        if not section.base:
            continue
        base, current = people[section.base], people[section.name]
        indices = base + current
        comparable = all(control["polozky"][i]["srovnatelne"] for i in indices)
        changes = input_changes(inputs[section.base], inputs[section.name], skip_name=True)
        yield {"nazev": section.name, "zaklad": section.base, "zmeny": changes,
               "rozdily": [difference(computed, control, base[0], current[0])] if comparable else [],
               "ucel": control["ucel"], "srovnatelne": comparable,
               **({"vynechane": document.skipped} if document.skipped else {}),
               "upozorneni": [n for n in control["upozorneni"] if n["index"] in indices]}


def diff(document, computed, control, args, term):
    pairs = list(comparisons(document, computed, control))
    return money_json(pairs) if args.json else views.diff(term, computed, pairs, control, args.detail)
