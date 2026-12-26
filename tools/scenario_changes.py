"""Zmeny zdedenych hodnot zapsane ve scenari pomoci += a -=. Pocita je Lean, do vstupu modelu jdou pevne hodnoty."""

from dataclasses import replace
from decimal import Decimal

from model_cli import run_model
from scenario_values import Change


def changing(value):
    """V pruzkumu je na miste hodnoty seznam zmen."""
    return isinstance(value, Change) or isinstance(value, list) and any(isinstance(item, Change) for item in value)


def lower_changes(document, surveys):
    """Kazda zmena se vztahuje k rozbalenemu zakladu. U mista zapisu zustane hodnota pred ni i presny vysledek podilu."""
    parts = [*document.sections, *document.surveys.values()]
    if not any(changing(value) for part in parts for value, _ in part.inputs.entries.values()):
        return
    if document.series:
        query = {"roky": [{k: row[k] for k in ("rok", "varianta", "zmeny") if k in row} for row in document.layers()]}
    else:
        query = {"varianty": list(document.layers()), "pruzkumy": surveys}
        if document.linked:
            query["subjekty"] = document.data["subjekty"]
    try:
        result = run_model(query, "zmeny", parse_float=Decimal)
    except ValueError as error:
        raise document.model_error(error) from None
    for part, changes in zip(parts, [*result["oddily"], *result["pruzkumy"]]):
        for entry in changes:
            key = entry["pole"].removeprefix("udaje.") if document.linked else entry["pole"]
            _, site = part.inputs.entries[key]
            shift = replace(site.shift, before=entry["pred"], exact=entry.get("presne"))
            part.inputs.entries[key] = entry["po"], replace(site, shift=shift)
