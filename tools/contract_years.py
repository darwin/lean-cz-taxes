"""Porovnani celych rad let. Volby nabizi Lean, prenosy a kontroly jsou stejne jako u years."""

from copy import deepcopy

from contracts import checks, people, skipped_message
from progress import silent
import review
from scenario_names import load_catalog
import years


def branch_input(data, owner, policy, linked):
    """Pracovni kopie pro jeden vypocet, s vyslovnou volbou v kazdem roce."""
    trial = deepcopy(data)
    for entry in trial["roky"]:
        base = entry.get("varianta", entry.get("zmeny"))
        who = base["udaje"][owner] if linked else base
        who["volbaVykladu"] = {"kontrakty": policy}
    return trial


def compare(data, both, purpose, strict, notes, subjects):
    import interpretations as views
    import linked_years
    import snapshots

    linked = data.get("druh") == "propojeny"
    if (subjects and not linked) or purpose in review.LINKED_PURPOSES:
        raise ValueError("Vyberte investora a osobní účel porovnání.")
    entries = years.read_years({k: v for k, v in data.items() if k != "druh"}, notes, comparing=True)
    inputs = list(checks(data, notes, ()))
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
    if purpose == "auto":
        purpose = "dan"
    modes = [data.get("korekce", "formulare")]
    if both:
        modes.append("zadne" if modes[0] == "formulare" else "formulare")
    receipts, branches, totals = [], [], []
    control = dict(ucel=purpose, polozky=[], upozorneni=[], uplne=True, srovnatelne=True)
    for mode in modes:
        for policy in options:
            trial = branch_input(data, owner, policy, linked)
            trial["korekce"] = mode
            if linked:
                result = linked_years.calculate(trial, purpose, [owner], strict, notes, detailed=True)
                docs = [r["vysledek"] for r in result["roky"]]
            else:
                result = snapshots.calculate(trial, purpose, strict, notes, silent)
                docs = result["doklady"]
            checks_done = result["kontrola"]
            control["uplne"] &= checks_done["uplne"]
            control["srovnatelne"] &= checks_done["srovnatelne"]
            start = len(control["polozky"])
            control["upozorneni"].extend(dict(n, index=start + n["index"], vyklad=policy, korekce=mode)
                                         for n in checks_done["upozorneni"])
            part = []
            if not len(docs) == len(entries) == len(checks_done["polozky"]):
                raise ValueError("Chybí doklad nebo kontrola některého roku.")
            for i, (doc, year, item) in enumerate(zip(docs, result["roky"], checks_done["polozky"])):
                row = views.personal(doc, 0, owner)
                if linked:
                    record = doc["doklady"][doc["varianty"][0]["osoby"][owner]["doklad"]]
                else:
                    record = row
                view, = record["pouziteVyklady"]
                view["ulozenaVolba"] = saved[i]
                meta = {k: view[k] for k in ("id", "revize", "nazev", "otazka")}
                meta.update(subjekt=owner, korekce=mode)
                doc.update({k: v for k, v in meta.items() if k != "subjekt"})
                control["polozky"].append(dict(item, vyklad=policy, korekce=mode))
                complete = item["srovnatelne"]
                branch = dict(meta, rok=year["rok"], varianta=str(year["rok"]), doklad=len(receipts), sloupec=0,
                              ulozeno=saved[i] == policy, stav="spocteno" if complete else "neuplne",
                              hodnota=item["hodnota"] if complete else None, danPoBonusu=row["castky"]["danPoBonusu"],
                              ztraty=views.loss_balances(row["radky"]), tokKontraktu=view["tokKontraktu"],
                              prenosy=year["prenosy"], historie=year.get("historie", []))
                receipts.append(doc)
                branches.append(branch)
                part.append(branch)
            complete = all(v["stav"] == "spocteno" for v in part)
            totals.append(dict(meta, varianta="Celé období", stav="spocteno" if complete else "neuplne",
                               hodnota=sum(v["hodnota"] for v in part) if complete else None, ztraty=part[-1]["ztraty"],
                               danPoBonusu=sum(v["danPoBonusu"] for v in part),
                               tokKontraktu=sum(v["tokKontraktu"] for v in part)))
    return dict(druh="vyklady", rok=f"{entries[0]['rok']}–{entries[-1]['rok']}", obeKorekce=both,
                subjekt=owner, vetve=branches, doklady=receipts, kontrola=control,
                rozdily=list(views.differences(branches)), celkem=totals, rozdilyCelkem=list(views.differences(totals)))
