"""Zmeny zdedenych hodnot a seznamu ve scenari. Pocita je Lean, do vstupu modelu jdou pevne hodnoty."""

from dataclasses import replace
from decimal import Decimal

from model_cli import run_model
from scenario_reader import ScenarioError
from scenario_values import Change, written


class ListChange(dict):
    """Vsechny zapisy pro jeden zdedeny seznam. V zaplate stoji misto nej, dokud ho Lean nespocita."""

    def __init__(self):
        super().__init__({"$seznam": []})
        self.sites = []

    def add(self, steps, value, site):
        self["$seznam"].append({"cesta": steps, "hodnota": value})
        self.sites.append(site)

    def places(self):
        """Zneni zapisu, kterym je oznacuje i chyba z Leanu. Ze dvou stejnych patri chyba tomu pozdejsimu."""
        return {written(entry["cesta"]): site for entry, site in zip(self["$seznam"], self.sites)}


def nearest(sites, path):
    """Cast seznamu bez vlastniho mista patri k nejblizsimu radku nebo seznamu, ktery ho ma."""
    while path and path not in sites:
        path = path[:max(path.rfind("."), path.rfind("["), 0)]
    return sites.get(path)


def list_site(key, parts, entries, base):
    """Misto noveho seznamu a jeho casti. Co se nezmenilo, vede dal na zapis v zakladu."""
    found = []
    for part in parts:
        site = nearest(base, key + part["z"]) if "z" in part else None
        for step in part["zapisy"]:
            own = entries[step["zapis"]]
            plain = replace(own, shift=None, children=())
            if "misto" in step:
                site = nearest(dict(own.children), step["misto"]) or plain
            elif site and own.shift:
                shift = replace(own.shift, before=step["pred"], exact=step.get("presne"), where=step["vyber"])
                site = replace(plain, shift=shift).onto(site)
            else:
                site = plain
        found.append((part["pole"], site))
    if len(found) == 1 and not found[0][0]:
        return found[0][1]
    return replace(entries[0], status="znamy", origin="", confirmed="", crowns=False, shift=None,
                   children=tuple((path, site) for path, site in found if site))


def changing(value):
    """V pruzkumu je na miste hodnoty seznam zmen."""
    return isinstance(value, (Change, ListChange)) or (
        isinstance(value, list) and any(isinstance(item, Change) for item in value))


def change_error(document, error):
    """Zapis s vyberem radku nema v ceste poradi radku. Jeho misto najdeme podle presneho zneni."""
    message = str(error).removeprefix("chyba: ")
    for i, part in enumerate(document.sections):
        start = f"rok {part.name}: " if document.series else ""
        prefix = "$." if document.series else f"$.varianty[{i}]." + ("udaje." if document.linked else "")
        for key, (value, _) in part.inputs.entries.items():
            for text, site in value.places().items() if isinstance(value, ListChange) else ():
                if message.startswith(start + prefix + key + text + ": "):
                    detail = start + message.removeprefix(start + prefix + key + text + ": ")
                    return ScenarioError(site.issue(detail, prefix + key + text, "model"))
    return document.model_error(error)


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
        raise change_error(document, error) from None
    for part, changes in zip(parts, [*result["oddily"], *result["pruzkumy"]]):
        for entry in changes:
            key = entry["pole"].removeprefix("udaje.") if document.linked else entry["pole"]
            value, site = part.inputs.entries[key]
            if isinstance(value, ListChange):
                part.inputs.lists[key] = entry["casti"], value.sites
            else:
                site = replace(site, shift=replace(site.shift, before=entry["pred"], exact=entry.get("presne")))
            part.inputs.entries[key] = entry["po"], site
