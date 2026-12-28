"""Spolecne udaje vetvi vykladu pro jeden rok i cele obdobi."""

from itertools import combinations

from model_cli import cell_value
from year_transfers import amount, prior_losses


def metadata(view, subject, *, mode=None):
    """U rocni vetve doda rezim Lean. U rady let ho volame pro kazdy rezim zvlast."""
    info = {k: view[k] for k in ("id", "revize", "nazev")}
    # Poradi poli v JSON zachovame pro oba druhy dokladu.
    if mode is None:
        return dict(info, korekce=view["korekce"], otazka=view["otazka"], subjekt=subject)
    return dict(info, otazka=view["otazka"], subjekt=subject, korekce=mode)


def personal_record(doc, index, subject):
    """Puvodni doklad investora pro zapis volby nebo cteni vypoctu."""
    row = doc["varianty"][index]
    if doc.get("druh") == "propojeny":
        return doc["doklady"][row["osoby"][subject]["doklad"]]
    return row


def personal(doc, index, subject):
    """Pro vystup pripojime puvod poli zadanych u konkretni osoby v planu."""
    record = personal_record(doc, index, subject)
    if doc.get("druh") != "propojeny":
        return record
    person = doc["varianty"][index]["osoby"][subject]
    return dict(record, pouziteVyklady=[dict(v, puvod=person.get("puvodVykladu", {}))
                                        for v in record["pouziteVyklady"]])


def extend_control(control, checked, choices):
    """Index upozorneni patri polozce kontroly. Nektere sloupce se do porovnani nedostanou."""
    control["uplne"] &= checked["uplne"]
    control["srovnatelne"] &= checked["srovnatelne"]
    indices = {}
    for i, (policy, mode) in choices.items():
        indices[i] = len(control["polozky"])
        control["polozky"].append(dict(checked["polozky"][i], vyklad=policy, korekce=mode))
    for notice in checked["upozorneni"]:
        i = notice["index"]
        if i in indices:
            policy, mode = choices[i]
            control["upozorneni"].append(dict(notice, index=indices[i], vyklad=policy, korekce=mode))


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
