"""Strucny JSON pro rozhodovani bez sestaveni celeho dokladu. Poradi odpovida kontrole."""

from cli_names import COMMANDS
from model_cli import money_json
from presentation import HEADLINES, conditions, paid_cash, row_cell
import review
from scenario_fields import input_changes


def check_summary(document, control, **details):
    """Po uspesne kontrole staci agentovi nazev prikazu bez cesty a soukromych argumentu."""
    return money_json(dict(ok=True, verzeScenare=document.version, dalsiPrikaz=COMMANDS[document.calculation][0],
                           kontrola=control, **details))


def metadata(record):
    details = {}
    if record.get("korekce"):
        details["korekce"] = [{k: c[k] for k in ("id", "overeno")} for c in record["korekce"]]
    if record.get("omezeniKorekci"):
        details["omezeniKorekci"] = record["omezeniKorekci"]
    if record.get("pouziteVyklady"):
        details["pouziteVyklady"] = [{k: v[k] for k in ("id", "revize")} for v in record["pouziteVyklady"]]
    if notes := conditions(record):
        details["podminky"] = notes
    return details


def overview(result, control, document):
    return {"schema": "cz-tax.summary/1", "verzeScenare": document.version, "rok": result["rok"],
            "korekce": result["korekce"], "kontrola": control, "vysledky": [],
            **({"odhad": result["odhad"]} if "odhad" in result else {}),
            **({"oddeleno": document.detached} if document.detached else {})}


def annual(result, control, document):
    data = overview(result, control, document)
    coverage = review.annual(result, "odvody")["polozky"]
    sources = result["vstup"]["varianty"]
    sections = review.annual_sections(result, control)
    items = control["polozky"]
    for i, (row, item, scope) in enumerate(zip(result["varianty"], items, coverage)):
        amounts = dict(row["castky"])
        if not scope["uplne"]:
            amounts.update(odvody=None, tokPoOdvodech=None)
        entry = dict(nazev=row["nazev"], castky=amounts, zakladDane=row_cell(row, "zaklad dane § 5"),
                     doplatky={k: v for k, v in row["platby"].items() if k.startswith("doplatek")},
                     **metadata(row))
        if scope["uplne"] and (cash := paid_cash(row)):
            entry["priRadneUhrade"] = cash
        if base := row.get("zaklad"):
            entry.update(zaklad=base, rozdil=None)
            section = sections[item["oddil"]]
            if section.comparable:
                entry["rozdil"] = item["hodnota"] - items[section.base.primary]["hodnota"]
            if i == section.primary:
                changes = input_changes(sources[section.base.index], sources[section.index], skip_name=True)
                entry["zmenenaPole"] = [c["pole"] for c in changes]
        data["vysledky"].append(entry)
    return data


def linked(result, document):
    from linked_review import active_survey, checked, comparable_delta, subject

    control = result["kontrola"]
    data = overview(result, control, document)
    rows = {r["nazev"]: r for r in result["varianty"]}
    items = checked(result)
    for item in control["polozky"]:
        key, name = item["subjekt"], item["nazev"]
        row = rows[name]
        who = subject(result, row, key)
        kind = result["subjekty"][key]["druh"]
        entry = dict(nazev=name, subjekt=key, castky={k: who.get(k) for k in HEADLINES[kind]})
        if base := row.get("zaklad"):
            entry.update(zaklad=base, rozdil=comparable_delta(result, row, key, items))
        if "volby" in row:
            entry["volby"] = row["volby"]
        elif "zmeny" in row:
            entry["zmenenaPole"] = [c["pole"] for c in row["zmeny"]]
        for member in who.get("clenove", [key]):
            index = row["osoby"].get(member, {}).get("doklad")
            if index is not None and (info := metadata(result["doklady"][index])):
                entry.setdefault("osoby", {})[member] = info
        data["vysledky"].append(entry)
    if "matice" in result:
        data["matice"] = result["matice"]
    # Kombinace celych variant popisuje cele uz matice.
    if "rozhodnuti" in result or "skupiny" in result:
        survey = active_survey(result)
        data["pruzkum"] = {k: survey[k] for k in ("nazev", "subjekt", "cil")}
        # Nejnizsi vyplatu vybira model z kandidatu, kombinace ani jejich skupiny pri tom nevznikaji.
        if "rozhodnuti" in result:
            data["rozhodnuti"] = result["rozhodnuti"]
        else:
            data.update(skupiny=result["skupiny"],
                        chybyVoleb=[dict(nazev=r["nazev"], chyba=r["chyba"]) for r in rows.values() if "chyba" in r])
    return data
