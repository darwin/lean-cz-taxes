"""Podklady a zmeny vstupu v soukrome rocni zprave."""

import re

from presentation import change_text, display
from report_components import details, table
from scenario_changes import nearest
from scenario_fields import input_changes, leaves, row_changes
from scenario_names import field_path, field_value


def inherited_notes(notes, path):
    """Podklady tehoz pole v zakladu. Radek seznamu tam muze mit jine poradi, proto na nem nezalezi."""
    place = re.sub(r"\[\d+\]", "[]", path)
    return [{k: v for k, v in note.items() if k != "spolecnaCesta"} for key, note in notes.items()
            if re.match(re.escape(re.sub(r"\[\d+\]", "[]", key)) + r"(?![^.\[])", place)]


def evidence_note(notes, path, base=None):
    """Zneni zmeny, zdroj, potvrzeni a odhad. Seznam zapsany jedinou hodnotou je ma pro vsechny casti spolecne. Slozena
    varianta dojde od zakladu k hodnote i vic kroky. S jeho podklady `base` uvedeme vsechny, jinak jen posledni."""
    site = nearest(notes, path) or {}
    steps = [site]
    known = [] if base is None else inherited_notes(base, path)
    while base is not None and "zmena" in steps[0] and steps[0]["zmena"]["puvod"] not in known:
        steps.insert(0, steps[0]["zmena"]["puvod"])
    written = [" · ".join(filter(None, [change_text(step["zmena"]) if "zmena" in step else "", step.get("zdroj")])) for step in steps]
    return " · ".join(filter(None, [", ".join(filter(None, written)), site.get("potvrzeno"),
                                    "odhad" if site.get("stav") == "odhad" else ""]))


def evidence_fields(value, notes, path="", base=None):
    """Pole s hodnotou a podkladem. Radek seznamu je jedna polozka, na pole ho rozepiseme, jen kdyz se podklady lisi."""
    if isinstance(value, dict) and value:
        fields = [item for key, child in value.items()
                  for item in evidence_fields(child, notes, f"{path}.{key}" if path else key, base)]
        found = {note for _, _, note in fields}
        yield from [(path, value, *found)] if path.endswith("]") and len(found) == 1 else fields
    elif isinstance(value, list) and value and all(isinstance(row, dict) for row in value):
        for i, row in enumerate(value):
            yield from evidence_fields(row, notes, f"{path}[{i}]", base)
    else:
        yield path, value, evidence_note(notes, path, base)


def evidence_value(path, value):
    """Radek seznamu vypiseme stejne jako ve scenari, treba mesic = 4, castka = 45 000."""
    if isinstance(value, dict) and path.endswith("]"):
        return ", ".join(f"{key} = {display(child)}" for key, child in leaves(value))
    return display(field_value(path, value, czech=True))


def evidence_rows(variant, base, notes, inherited):
    """Nejdriv zmeny proti zakladu, pod nimi ostatni pole. Zmeneny radek seznamu ukazeme znovu cely."""
    changed, shown = [], set()
    for change in [] if base is None else input_changes(base, variant):
        for row in row_changes(change):
            path = row["pole"]
            before = evidence_value(path, row["pred"])
            if row["po"] is None:
                # Poradi odebraneho radku plati v zakladu, v nove podobe seznamu uz ho muze mit jiny.
                changed.append((field_path(path, czech=True) + (" v základu" if path.endswith("]") else ""), f"{before} → —", ""))
                continue
            for key, value, note in evidence_fields(row["po"], notes, path, inherited):
                shown.add(key)
                changed.append((field_path(key, czech=True), f"{before if key == path else '—'} → {evidence_value(key, value)}", note))
    return changed, [(field_path(key, czech=True), evidence_value(key, value), note)
                     for key, value, note in evidence_fields(variant, notes) if key not in shown]


def evidence(receipt, order):
    inputs = receipt["vstup"]["varianty"]
    notes = receipt.get("podklady") or [{}] * len(inputs)
    seen = {}
    sources = []
    for i, variant in enumerate(inputs):
        record = next(v for v, item in zip(receipt["varianty"], receipt["kontrola"]["polozky"]) if item["oddil"] == i)
        name = variant.get("nazev", record["nazev"])
        base, inherited = seen.get(record.get("zaklad"), (None, None))
        values = {key: value for key, value in variant.items() if key != "nazev"}
        seen[name] = values, notes[i]
        changed, rest = evidence_rows(values, base, notes[i], inherited)
        rows = changed + rest
        subtitle = f'Změny proti variantě {record["zaklad"]}' if base is not None else ""
        headers = ["Pole", "Hodnota", "Podklad a potvrzení"]
        if not any(row[-1] for row in rows):
            headers.pop()
            rows = [row[:2] for row in rows]
        content = table(headers, rows, {row[0] for row in changed}) if rows else "Bez zadaných polí."
        sources.append(details(name, content, subtitle, f"source-{i}"))
    for index in dict.fromkeys(receipt["kontrola"]["polozky"][i]["oddil"] for i in order):
        yield sources[index]
