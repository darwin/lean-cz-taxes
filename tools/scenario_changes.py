"""Zmeny zdedenych hodnot a seznamu ve scenari. Pocita je Lean, do vstupu modelu jdou pevne hodnoty."""

from dataclasses import replace
from decimal import Decimal
from itertools import takewhile
import re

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


def related(path, other):
    """Jedna z cest je soucasti druhe."""
    return path == other or path.startswith(other + ".") or other.startswith(path + ".")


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
                written_here = nearest(dict(own.children), step["misto"]) or plain
                site = written_here.agreed(site) if site else written_here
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


def reject_combinations(document, combined, clashes, errors, count):
    """Odporujici si varianty jsou chyba zadani. Kombinace mimo meze pole je jen nepripustna a ostatnim nevadi."""
    disputes = {}
    for clash in clashes:
        matrix, cell = combined[clash["oddil"] - count]
        if clash.get("meze"):
            cell.issues.append(matrix.survey.site.issue(clash["duvod"], inner_path(document, clash["pole"]), "model"))
        else:
            disputes.setdefault(matrix.name, []).append((cell, clash))
    if disputes:
        raise ScenarioError(*(issue for name, found in disputes.items()
                              for issue in document.matrices[name].conflicts(document, found)))
    for error in errors:
        matrix, cell = combined[error["oddil"] - count]
        path, _, message = error["zprava"].removeprefix(f"$.varianty[{error['oddil']}].").partition(": ")
        cell.issues.append(matrix.survey.site.issue(message, inner_path(document, path), "model"))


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


def contested(value):
    """Lean nechal misto bez hodnoty, protoze ho skladane varianty urcuji kazda jinak."""
    return isinstance(value, dict) and "$stret" in value


def common_path(paths):
    """Cesta spolecna vsem mistum. Ruzna poradi radku nahradi prazdny vyber."""
    steps = [re.findall(r"\[\d+\]|[^.\[\]]+", path) for path in paths]
    # Zapisy se muzou lisit az v poli radku, spolecny je pak jen radek.
    shared = takewhile(lambda step: len(set(step)) == 1 or all(name.startswith("[") for name in step), zip(*steps))
    names = [step[0] if len(set(step)) == 1 else "[]" for step in shared]
    return "".join(name if name.startswith("[") else "." + name for name in names).removeprefix(".")


def clash_issues(document, clashes):
    """Dvojice zapisu se muze stretnout v kazdem mesici nebo radku. Ohlasime ji jednou i s mistem, ktere je vsem spolecne."""
    groups = {}
    for clash in clashes:
        same = clash["oddil"], clash["duvod"], tuple(tuple(place.values()) for place in clash["mista"])
        groups.setdefault(same, []).append(clash)
    return [clash_issue(document, dict(found[0], pole=common_path([clash["pole"] for clash in found])))
            for found in groups.values()]


def inner_path(document, path):
    """Obal `udaje` propojeneho planu ve scenari neni."""
    return path.removeprefix("udaje.") if document.linked else path


def clash_places(document, clash):
    """Vsechny zapisy, ktere se na miste stretu potkaly. Druhy udaj rika, jestli nektera varianta odebira celou skupinu."""
    names, group = [], False
    for place in clash["mista"]:
        key = inner_path(document, place["pole"])
        entries = next(part for part in document.sections if part.name == place["varianta"]).inputs.entries
        group |= key not in entries
        value, site = entries.get(key) or next(entry for path, entry in entries.items() if related(path, key))
        if isinstance(value, ListChange):
            site = value.places().get(place["zapis"], site)
        names.append(f"{place['varianta']!r} ({site.file}:{site.line})")
    return f"{', '.join(names[:-1])} a {names[-1]}", group


def clash_issue(document, clash):
    """Stret skladanych variant patri k hlavicce slozene varianty."""
    names, group = clash_places(document, clash)
    advice = ("Skupinu odeberte i tady, nebo jednu z variant vynechte." if group else
              "Výsledek určete vlastním řádkem pod touto hlavičkou.")
    return document.sections[clash["oddil"]].site.issue(
        f"Varianty {names} nelze spojit, {clash['duvod'].rstrip('.')}. {advice}", inner_path(document, clash["pole"]))


def lower_changes(document, surveys):
    """Kazda zmena se vztahuje k rozbalenemu zakladu. U mista zapisu zustane hodnota pred ni i presny vysledek podilu.
    Kombinace pruzkumu skladame vzdy, aby se stret variant ukazal uz pri overeni scenare."""
    combined = [(matrix, cell) for matrix in document.matrices.values() if not matrix.modelled
                for cell in matrix.cells if cell.section]
    sections = [*document.sections, *(cell.section for _, cell in combined)]
    parts = [*sections, *document.surveys.values()]
    if not any(part.added or any(changing(value) for value, _ in part.inputs.entries.values()) for part in parts):
        return
    if document.series:
        query = {"roky": [{k: row[k] for k in ("rok", "varianta", "zmeny") if k in row} for row in document.layers()]}
    else:
        query = {"varianty": [dict(layer, **({"slozky": part.added} if part.added else {}),
                                   **({"kombinace": True} if i >= len(document.sections) else {}))
                              for i, (layer, part) in enumerate(zip(document.layers(sections), sections))], "pruzkumy": surveys}
        if document.linked:
            query["subjekty"] = document.data["subjekty"]
    try:
        result = run_model(query, "zmeny", parse_float=Decimal)
    except ValueError as error:
        raise change_error(document, error) from None
    count = len(document.sections)
    if own := [clash for clash in result["strety"] if clash["oddil"] < count]:
        raise ScenarioError(*clash_issues(document, own))
    reject_combinations(document, combined, result["strety"], result["chyby"], count)
    for part, changes in zip(parts, [*result["oddily"], *result["pruzkumy"]]):
        for entry in changes:
            key = entry["pole"].removeprefix("udaje.") if document.linked else entry["pole"]
            if "slozky" in entry:
                part.joined[entry["slozky"][-1], key] = entry
                continue
            value, site = part.inputs.entries[key]
            if isinstance(value, ListChange):
                part.inputs.lists[key] = entry["casti"], value.sites
            else:
                site = replace(site, shift=replace(site.shift, before=entry["pred"], exact=entry.get("presne")))
            part.inputs.entries[key] = entry["po"], site
