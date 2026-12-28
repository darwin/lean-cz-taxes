"""Rozdily dvou hotovych snimku. Neprovadime vypocet ani necteme soubory podkladu."""

from snapshot_format import LINKED_SCHEMA, LINKED_YEARS_SCHEMA, VIEWS_SCHEMA, canonical_json, digest
from snapshot_rows import documents, fields, rows


def changes(a, b):
    """Dvojice hodnot se stabilnim klicem. Vynechane pole neni nula ani null."""
    result = []
    for key in sorted(set(a) | set(b)):
        if key in a and key in b and canonical_json(a[key]) == canonical_json(b[key]):
            continue
        record = {"pole": key}
        if key in a:
            record["pred"] = a[key]
        if key in b:
            record["po"] = b[key]
        result.append(record)
    return result


def values(variant, section):
    part = variant.get(section, {})
    if section == "pouziteVyklady":
        return dict(fields({v["otazka"]: v for v in part})) if part else {}
    if section in ("deklarace", "vyklady"):
        return {name: True for name in part}
    if section == "korekce":
        return {str(i): change for i, change in enumerate(part)}
    return part


def amendments(a, b):
    """Oddelime zmenu vypoctu, citace a vykladu. Posun radku komentare nemeni jeho vyznam."""
    before, after = rows(a), rows(b)
    result = []
    for key in sorted(set(before) | set(after)):
        item = {}
        if key not in before or key not in after:
            item["stav"] = "pridano" if key in after else "odebrano"
        for section in ("castky", "platby", "radky", "korekce", "deklarace", "vyklady", "pouziteVyklady", "vetev"):
            changed = changes(values(before.get(key, {}), section), values(after.get(key, {}), section))
            if changed:
                item[section] = changed
        if not item:
            continue
        year, name, *branch = key
        if branch:
            subject, question, identifier, mode = branch
            item.update(subjekt=subject, otazka=question, id=identifier, rezim=mode)
        result.append(dict(rok=year, nazev=name, **item))
    return result


def references(result, section):
    return {f"{doc['rok']} / {name}": detail if section == "pravidla" else detail["text"]
            for doc in documents(result)
            for name, detail in doc[section].items()}


def proof_references(result):
    """Rozlisime i dve vetve, z nichz jen jedna skutecne provedla korekci. Stare snimky vety nemaji."""
    branches = {b["doklad"]: f" / {b['id']} / {b['korekce']}" for b in result.get("vetve", []) if "doklad" in b}
    return {f"{doc['rok']}{branches.get(i, '')} / {name}": detail
            for i, doc in enumerate(documents(result)) for name, detail in doc.get("vety", {}).items()}


def summary_fields(result):
    """Rozlisime zmenu prehledu let od zmeny jednotlivych dokladu."""
    data = {f"soucet.{key}": value for key, value in result.get("soucet", {}).items()}
    if result.get("neuplneKontrakty"):
        data["neuplneKontrakty"] = result["neuplneKontrakty"]
    for outcome in (result.get("celkem") or []) if result.get("druh") == "vyklady" else []:
        data[f"celkem.{outcome['id']}.{outcome['korekce']}"] = outcome
    for branch in result.get("vetve", []):
        if "historie" in branch:
            data[f"prenosy.{branch['rok']}.{branch['id']}.{branch['korekce']}"] = [
                branch["historie"], branch["prenosy"]]
    for mode in result.get("zavery", []):
        data["zaver." + mode["korekce"]] = mode
    for doc in documents(result):
        if "rozhodnuti" in doc:
            data[f"rozhodnuti.{doc.get('id', '')}.{doc['korekce']}"] = doc["rozhodnuti"]
        if "skupiny" in doc and "id" in doc:
            data[f"skupiny.{doc['id']}.{doc['korekce']}"] = doc["skupiny"]
    for year in result.get("roky", []):
        for key in ("lhutaPriznani", "odhad", "poznamky", "ztraty"):
            if key in year:
                data[f"{year['rok']}.{key}"] = year[key]
    return data


def annotations(snapshot):
    return {f"[{i}].{key}": note for i, group in enumerate(snapshot.get("udaje", []))
            for key, note in group.items()}


def scope(control):
    """Castky ukazuji vysledky. Rozsah odpovedi meni jen ucel, uplnost a upozorneni."""
    return dict(control, polozky=[{k: v for k, v in item.items() if k != "hodnota"} for item in control["polozky"]])


def labels(result):
    return {(str(doc["rok"]) + "." if "roky" in result else "") + key: subject["nazev"]
            for doc in documents(result) for key, subject in doc["subjekty"].items()}


def transfers(result):
    return {str(year["rok"]): year["prenosy"] for year in result.get("roky", [])}


def differences(old, new, *, replay):
    a, b = old["vysledek"], new["vysledek"]
    diff = {"prepocet": replay, "shodaVstupu": old["otiskVstupu"] == new["otiskVstupu"],
            "shodaVysledku": digest(a) == digest(b),
            "model": changes(old["model"], new["model"]),
            "podklady": None if replay else changes(old["podklady"], new["podklady"]),
            "vstupy": changes(dict(fields(old["vstup"])), dict(fields(new["vstup"]))),
            "udaje": changes(annotations(old), annotations(new)),
            "predpisy": changes(old["predpisy"], new["predpisy"]),
            "pravidla": changes(references(a, "pravidla"), references(b, "pravidla")),
            "vety": changes(proof_references(a), proof_references(b)),
            "vyklady": changes(references(a, "vyklady"), references(b, "vyklady")),
            "vysledky": amendments(a, b),
            "prehled": changes(summary_fields(a), summary_fields(b)),
            "prenosy": changes(transfers(a), transfers(b)),
            "kontrola": changes(scope(a["kontrola"]), scope(b["kontrola"]))}
    if replay and old["schema"] == VIEWS_SCHEMA:
        unavailable = {v["id"] for v in a["vetve"]} - {v["id"] for v in b["vetve"]}
        if unavailable:
            diff["nedostupne"] = sorted(unavailable)
    if old["schema"] in (LINKED_SCHEMA, LINKED_YEARS_SCHEMA):
        diff["popisky"] = changes(labels(a), labels(b))
        links = {"ucast", "mzda", "clenove", "rodice", "obmysleni", "uplatnuje", "prijemce", "prohlaseniU"}
        diff["vazby"] = [c for c in diff["vstupy"] if links.intersection(c["pole"].split("."))]
    # I nova pole nebo pouhy posun radku vykladu musi jit ve vysledku najit.
    reported = ("pravidla", "vety", "vyklady", "vysledky", "prehled", "prenosy", "kontrola")
    if not diff["shodaVysledku"] and not any(diff[k] for k in reported):
        diff["podrobnosti"] = changes(dict(fields(a)), dict(fields(b)))
    return diff
