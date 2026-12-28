"""Porovnani celych rad let. Volby nabizi Lean, prenosy a kontroly jsou stejne jako u years."""

from copy import deepcopy

from contract_history import people
from contracts import check_entries, skipped_message
import linked_years
from progress import silent
import review
from scenario_names import load_catalog
from scenario_receipts import calculate as personal_receipts
from view_branches import differences, extend_control, loss_balances, metadata, personal_record
import years


def branch_input(data, owner, policy, mode, linked):
    """Pracovni kopie pro jeden vypocet, s vyslovnou volbou v kazdem roce."""
    trial = deepcopy(data)
    trial["korekce"] = mode
    for entry in trial["roky"]:
        base = entry.get("varianta", entry.get("zmeny"))
        who = base["udaje"][owner] if linked else base
        who["volbaVykladu"] = {"kontrakty": policy}
    return trial


def choices(data, purpose, notes, subjects, linked):
    if (subjects and not linked) or purpose in review.LINKED_PURPOSES:
        raise ValueError("Vyberte investora a osobní účel porovnání.")
    entries = years.read_years({k: v for k, v in data.items() if k != "druh"}, notes, comparing=True)
    inputs = list(check_entries(entries, linked=linked, series=True))
    owners = {r["subjekt"] for r in inputs}
    if len(owners) != 1 or len(inputs) != len(entries):
        raise ValueError("Výklady v řadě vyžadují kontrakty jednoho investora v každém dotčeném roce.")
    owner, = owners
    if subjects and list(subjects) != [owner]:
        raise ValueError(f"Pro porovnání vyberte --subjekt {owner}.")
    known = load_catalog()["skupiny"]["volbaVykladu"]["pole"]["kontrakty"]["hodnoty"]
    saved = []
    for i, (entry, facts) in enumerate(zip(entries, inputs)):
        if facts.get("prubezny"):
            raise ValueError(f"{entry['rok']} · průběžný výpis do {facts['vypisDo']}. Viz příkaz kontrakty.")
        who = people(entry)[owner]
        old = who.get("volbaVykladu", {})
        if not isinstance(old, dict) or set(old) - {"kontrakty"} or (
                "kontrakty" in old and old["kontrakty"] not in known):
            raise ValueError(f"{entry['rok']} · neznámý výklad v poli volbaVykladu.")
        saved.append(old.get("kontrakty"))
        for problem in facts["vynechane"]:
            raise ValueError(skipped_message(problem, entries, i, owner, True) + " Viz příkaz kontrakty.")
    # Vyklad se muze projevit jen v nekterem roce. Soucet cele rady ale potrebuje vsechny roky.
    options = [k for k in known if any(k in r["vyklady"] for r in inputs)]
    return entries, owner, saved, options


def correction_modes(data, both):
    first = data.get("korekce", "formulare")
    yield first
    if both:
        yield "zadne" if first == "formulare" else "formulare"


def calculate_period(trial, owner, linked, purpose, strict, notes):
    if linked:
        result = linked_years.calculate(trial, purpose, [owner], strict, notes, detailed=True)
        return result, [r["vysledek"] for r in result["roky"]]
    result = personal_receipts(trial, purpose, strict, notes, silent)
    return result, result["doklady"]


def annual_branches(result, docs, saved, owner, policy, mode, start):
    items = result["kontrola"]["polozky"]
    if not len(docs) == len(saved) == len(items):
        raise ValueError("Chybí doklad nebo kontrola některého roku.")
    for i, (doc, year, item) in enumerate(zip(docs, result["roky"], items)):
        record = personal_record(doc, 0, owner)
        view, = record["pouziteVyklady"]
        view["ulozenaVolba"] = saved[i]
        meta = metadata(view, owner, mode=mode)
        doc.update({k: v for k, v in meta.items() if k != "subjekt"})
        complete = item["srovnatelne"]
        yield dict(meta, rok=year["rok"], varianta=str(year["rok"]), doklad=start + i, sloupec=0,
                   ulozeno=saved[i] == policy, stav="spocteno" if complete else "neuplne",
                   hodnota=item["hodnota"] if complete else None, danPoBonusu=record["castky"]["danPoBonusu"],
                   ztraty=loss_balances(record["radky"]), tokKontraktu=view["tokKontraktu"],
                   prenosy=year["prenosy"], historie=year.get("historie", []))


def period_total(branches):
    """Castky se scitaji, zustatky ztrat prebirame z posledniho roku rady."""
    last = branches[-1]
    meta = metadata(last, last["subjekt"], mode=last["korekce"])
    complete = all(v["stav"] == "spocteno" for v in branches)
    return dict(meta, varianta="Celé období", stav="spocteno" if complete else "neuplne",
                hodnota=sum(v["hodnota"] for v in branches) if complete else None, ztraty=last["ztraty"],
                danPoBonusu=sum(v["danPoBonusu"] for v in branches),
                tokKontraktu=sum(v["tokKontraktu"] for v in branches))


def compare(data, both, purpose, strict, notes, subjects):
    linked = data.get("druh") == "propojeny"
    entries, owner, saved, options = choices(data, purpose, notes, subjects, linked)
    if purpose == "auto":
        purpose = "dan"
    receipts, branches, totals = [], [], []
    control = dict(ucel=purpose, polozky=[], upozorneni=[], uplne=True, srovnatelne=True)
    for mode in correction_modes(data, both):
        for policy in options:
            trial = branch_input(data, owner, policy, mode, linked)
            result, docs = calculate_period(trial, owner, linked, purpose, strict, notes)
            part = list(annual_branches(result, docs, saved, owner, policy, mode, len(receipts)))
            extend_control(control, result["kontrola"], {i: (policy, mode) for i in range(len(docs))})
            receipts.extend(docs)
            branches.extend(part)
            totals.append(period_total(part))
    return dict(druh="vyklady", rok=f"{entries[0]['rok']}–{entries[-1]['rok']}", obeKorekce=both,
                subjekt=owner, vetve=branches, doklady=receipts, kontrola=control,
                rozdily=list(differences(branches)), celkem=totals, rozdilyCelkem=list(differences(totals)))
