"""Prevod ruznych druhu dokladu na radky se stalym klicem pro porovnani snimku."""

from snapshot_format import LEDGER_SCHEMAS, canonical_json


def fields(obj, prefix=""):
    """Vnorenou zmenu ukazeme az na uroven polozky seznamu."""
    if isinstance(obj, dict) and obj:
        for key, value in obj.items():
            yield from fields(value, f"{prefix}.{key}" if prefix else key)
    elif isinstance(obj, list) and obj:
        for i, value in enumerate(obj):
            yield from fields(value, f"{prefix}[{i}]")
    else:
        yield prefix, obj


def documents(result):
    if result.get("druh") in LEDGER_SCHEMAS:
        return []
    if result.get("druh") == "propojeneRoky":
        return [r["vysledek"] for r in result["roky"]]
    return [result] if result.get("druh") == "propojeny" else result["doklady"]


def vat_rows(ledger, prefix=""):
    """Rozdil v Kc uvadime jen u castky. V podrobnostech dokladu jsou i sazby, data a priznaky."""
    amounts, details = {}, {}
    totals = {"vystup", "odpocet", "vlastniDan", "nadmernyOdpocet", "predOpravouChyb",
              "zmenaDodatecnym", "odvedeno", "vraceno"}
    for path, value in fields(ledger):
        monetary = (path.startswith("penize.") or path in ("registrace.obrat", "konecRoku.obrat")
                    or (path.startswith("priznani[") and path.partition(".")[2] in totals))
        target = amounts if monetary else details
        target[prefix + path] = value
    return {"castky": amounts, "radky": details}


def property_rows(tax):
    amounts, details = {}, {}
    for path, value in fields(tax):
        monetary = path.rpartition(".")[2] in ("celkem", "pozemky", "stavby", "dan")
        (amounts if monetary else details)[path] = value
    return {"castky": amounts, "radky": details}


def subject_fields(row):
    """Odkaz na doklad ani puvod vykladu nejsou castky subjektu."""
    return {k: v for k, v in row.items() if k not in ("doklad", "puvodVykladu")}


def linked_record(row, result):
    index = row.get("doklad")
    record = result["doklady"][index] if index is not None else {}
    if "puvodVykladu" in row:
        views = [dict(v, puvod=row["puvodVykladu"]) for v in record["pouziteVyklady"]]
        record = dict(record, pouziteVyklady=views)
    values = subject_fields(row)
    if not isinstance(values.get("dph"), dict):
        return dict(record, castky=dict(fields(values)))
    vat = vat_rows(values.pop("dph"), "dph.")
    return dict(record, radky={**record.get("radky", {}), **vat["radky"]},
                castky={**dict(fields(values)), **vat["castky"]})


def linked_rows(result):
    from linked import GROUPS
    indexed = {}
    for variant in result["varianty"]:
        name = variant["nazev"]
        if "volby" in variant:
            name = result["pruzkum"] + " " + canonical_json(variant["volby"])
        for group in GROUPS.values():
            for key, row in variant.get(group, {}).items():
                indexed[result["rok"], f"{name} / {group}.{key}"] = linked_record(row, result)
        for transfer in variant.get("prevody", []):
            path = f"{name} / {transfer['platce']}.{transfer['id']}.{transfer['prijemce']}"
            indexed[result["rok"], path] = {"platby": transfer}
    return indexed


def branch_record(branch, batches):
    if "doklad" not in branch:
        return {}
    doc = batches[branch["doklad"]]
    row = doc["varianty"][branch["sloupec"]]
    if doc.get("druh") != "propojeny":
        return row
    from interpretations import personal
    person = row["osoby"][branch["subjekt"]]
    record = personal(doc, branch["sloupec"], branch["subjekt"])
    extra = fields(subject_fields(person), "osoba")
    return dict(record, castky={**record["castky"], **dict(extra)})


def view_rows(result):
    """Zvolenou osobu vede primo vetev vykladu. Ostatni subjekty prevezmeme z propojeneho dokladu."""
    indexed = {}
    for batch in result["doklady"]:
        if batch.get("druh") != "propojeny":
            continue
        for (year, path), record in linked_rows(batch).items():
            name, _, subject = path.rpartition(" / ")
            if subject != "osoby." + result["subjekt"]:
                key = (year, name, subject, batch["otazka"], batch["id"], batch["korekce"])
                indexed[key] = record
    for branch in result["vetve"]:
        key = tuple(branch[k] for k in ("rok", "varianta", "subjekt", "otazka", "id", "korekce"))
        if key in indexed:
            raise ValueError("Snímek obsahuje více výsledků téže větve.")
        row = branch_record(branch, result["doklady"])
        indexed[key] = dict(row, vetev={k: branch[k] for k in ("revize", "stav", "duvod") if k in branch})
    return indexed


def rows(result):
    kind = result.get("druh")
    if kind == "vyklady":
        return view_rows(result)
    if kind == "propojeny":
        return linked_rows(result)
    if kind == "propojeneRoky":
        return {key: row for doc in documents(result) for key, row in rows(doc).items()}
    if kind in LEDGER_SCHEMAS:
        convert = vat_rows if kind == "dph" else property_rows
        return {(result["rok"], row["nazev"]): convert(row) for row in result["varianty"]}
    indexed = {}
    for doc in result["doklady"]:
        for variant in doc["varianty"]:
            key = (doc["rok"], variant["nazev"])
            if key in indexed:
                raise ValueError("Porovnání vyžaduje jednoznačné názvy osob a variant v každém roce.")
            indexed[key] = variant
    return indexed
