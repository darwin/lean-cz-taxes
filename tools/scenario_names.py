"""Nazvy vstupu prevadime jen na mistech popsanych v katalogu, vzdy pred dedenim."""

from functools import lru_cache
import json
import re

from model_cli import ROOT
from scenario_reader import SUPPORTED_VERSIONS
from scenario_values import unique_object


VERSION = SUPPORTED_VERSIONS[-1]
DIRECTORY = ROOT / "doc" / "gramatika"


class InputFields(dict):
    """Cesty k prejmenovanym polim puvodniho JSON. Nejsou soucasti dat, otisku ani vystupu."""

    def __init__(self, values, paths):
        super().__init__(values)
        self.paths = paths


def original_path(fields, path):
    """Prevzata udalost muze mit jinou cestu nez vypis, ve kterem ji model prave posuzuje."""
    written = None
    for key in path.split("."):
        if isinstance(fields, InputFields) and key in fields.paths:
            written = fields.paths[key]
        elif written:
            written += "." + key
        fields = fields.get(key) if isinstance(fields, dict) else None
    return written


def diagnostic(data, message):
    """V davce muze jedine variante odpovidat napr. zmena ve druhem roce nebo druha osoba."""
    if not isinstance(data, dict):
        return message
    source = data.get("vstup", data)
    if not isinstance(source, dict) or not isinstance(source.get("varianty"), list):
        return message
    rows = source["varianty"]

    def explain(line):
        match = re.match(r"(?:chyba: )?\$\.varianty\[(\d+)\]\.(?:udaje\.(\w+)\.)?"
                         r"(\w+)((?:\.\w+|\[\d+\])*)(?=[: ]|$)", line)
        if not match or int(match[1]) >= len(rows):
            return line
        index, owner, key, suffix = match.groups()
        fields = rows[int(index)]
        if owner:
            if not isinstance(fields, dict) or not isinstance(fields.get("udaje"), dict):
                return line
            fields = fields["udaje"].get(owner)
        if written := original_path(fields, key + suffix):
            return f"{line} (cesta {written})"
        return line

    return "\n".join(explain(line) for line in message.split("\n"))


@lru_cache(maxsize=1)
def load_catalog():
    path = DIRECTORY / f"katalog-v{VERSION}.json"
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def labels(pairs, czech):
    return pairs if czech else {new: old for old, new in pairs.items()}


def field_names(catalog, context):
    return {k: item["nazev"] for k, item in catalog["nazvoslovi"]["pole"].items() if context in item["kontexty"]}


@lru_cache(maxsize=None)
def dictionary(context, czech):
    """Cesty k hodnotam jsou v obou smerech ve vnitrnim tvaru. Hvezdicka spotrebuje jedno ID."""
    names = load_catalog()["nazvoslovi"]
    keys = field_names(load_catalog(), context)
    choices = {}
    for path, item in names["hodnoty"].items():
        if context in item["kontexty"]:
            node = choices
            for part in path.split("."):
                node = node.setdefault(part, {})
            node[None] = labels(item["nazvy"], czech)
    return labels(keys, czech), choices


def translate(value, node):
    """Uvnitr mapy se meni jen hodnoty. Do jinych podstromu nevstupujeme."""
    if not node:
        return value
    if isinstance(value, str):
        return node.get(None, {}).get(value, value)
    if isinstance(value, dict) and None not in node:
        return {key: translate(v, node.get(key, node.get("*"))) for key, v in value.items()}
    return value


def person(subjects, owner):
    meta = subjects.get(owner) if isinstance(subjects, dict) else None
    return isinstance(meta, dict) and meta.get("druh") == "osoba"


def scope(path, subjects):
    if subjects is None:
        return "", "varianta", path
    owner, dot, field = path.partition(".")
    return owner + dot, "osoba" if person(subjects, owner) else "", field


def leading_name(path, keys):
    first, dot, rest = path.partition(".")
    return keys.get(first, first) + dot + rest


def field_path(path, subjects=None, *, czech=False):
    """ID subjektu ma prednost i pri shode s nazvem pole."""
    if not isinstance(path, str):
        return path
    prefix, context, field = scope(path, subjects)
    keys, _ = dictionary(context, czech)
    return prefix + leading_name(field, keys)


def field_value(path, value, subjects=None, *, czech=False):
    """Jedna hodnota v Markdownu nebo CSV, vcetne celeho vnoreneho objektu JSON."""
    _, context, field = scope(path, subjects)
    if not field:
        return convert_fields(value, context, path, czech=czech)
    _, node = dictionary(context, czech)
    for part in field.split("."):
        node = node.get(part, node.get("*"))
        if not node:
            return value
    return translate(value, node)


def convert_fields(data, context, where, *, czech=False, history=None, replay=False):
    """Historie aktivnich poli rozlisuje ceske odebrani a drive ignorovany neznamy klic."""
    if not isinstance(data, dict):
        return data
    keys, choices = dictionary(context, czech)
    if replay:
        data = {k: v for k, v in data.items() if k not in keys or v is not None}
    for key, name in keys.items():
        if key in data and name in data:
            raise ValueError(f"{where}.{key}: pole {key} a {name} označují totéž. Použijte jen jeden název.")
        if history is None or (key not in data and name not in data):
            continue
        if data.get(key, data.get(name)) is None:
            if history.pop(name, None) is False and key in data:
                raise ValueError(f"{where}.{key}: základ používá {name}. Pro odebrání zadejte "
                                 f'"{name}": null, pro zachování údaj vynechte.')
        else:
            history[name] = key in data or history.get(name, False)
    result = {}
    paths = dict(data.paths) if isinstance(data, InputFields) and not czech else {}
    for key, value in data.items():
        name = keys.get(key, key)
        result[name] = translate(value, choices.get(key if czech else name))
        if name != key and not czech and where.startswith("$"):
            paths[name] = f"{where}.{key}"
    return InputFields(result, paths) if paths else result


def variant(data, where, subjects=None, *, czech=False, history=None, replay=False):
    if not isinstance(data, dict):
        return data
    if subjects is None:
        return convert_fields(data, "varianta", where, czech=czech, history=history, replay=replay)
    if not isinstance(data.get("udaje"), dict):
        if history is not None and "udaje" in data:
            history.clear()
        return data
    people = dict(data["udaje"])
    # Lean cte objekty podle klice. Pri vice chybach vybereme stejnou prvni osobu, poradi dat nechame.
    for owner in sorted(people):
        if person(subjects, owner):
            fields = people[owner]
            prior = None
            if history is not None:
                prior = dict(history.get(owner, {}))
                history[owner] = prior if isinstance(fields, dict) else {}
            people[owner] = convert_fields(fields, "osoba", f"{where}.udaje.{owner}", czech=czech,
                                            history=prior, replay=replay)
    return dict(data, udaje=people)


def survey(data, subjects, czech):
    if not isinstance(data, dict):
        return data
    plan = dict(data)
    if isinstance(plan.get("volby"), list):
        plan["volby"] = [dict(v, pole=field_path(v["pole"], subjects, czech=czech))
                         if isinstance(v, dict) and "pole" in v else v for v in plan["volby"]]
    if isinstance(plan.get("seskupitPodle"), list):
        plan["seskupitPodle"] = [field_path(p, subjects, czech=czech) for p in plan["seskupitPodle"]]
    return plan


def year_names(entry, index, *, czech=False, replay=False):
    if not isinstance(entry, dict):
        return entry
    result = dict(entry)
    for key in ("varianta", "zmeny"):
        data = entry.get(key)
        if isinstance(data, dict):
            result[key] = variant(data, f"$.roky[{index}].{key}", data.get("subjekty"),
                                  czech=czech, replay=replay and key == "zmeny")
    return result


def input_names(data, *, czech=False, replay=False):
    """Prevod vstupniho JSON bez zmeny zdroje, poradi klicu a presnosti castek."""
    if not isinstance(data, dict):
        return data
    if isinstance(data.get("roky"), list):
        return dict(data, roky=[year_names(row, i, czech=czech, replay=replay)
                                for i, row in enumerate(data["roky"])])
    if not isinstance(data.get("varianty"), list):
        return data
    subjects = data.get("subjekty", {}) if data.get("druh") == "propojeny" else None
    earlier = {}
    rows = []
    for i, row in enumerate(data["varianty"]):
        state = None
        if not czech and not replay and isinstance(row, dict):
            base = row.get("zaklad")
            state = dict(earlier.get(base, {})) if isinstance(base, str) else {}
            name = row.get("nazev", f"varianta {i + 1}")
            if isinstance(name, str):
                earlier[name] = state
        patch = isinstance(row, dict) and "zaklad" in row
        rows.append(variant(row, f"$.varianty[{i}]", subjects, czech=czech, history=state, replay=replay and patch))
    result = dict(data, varianty=rows)
    if subjects is not None and isinstance(data.get("pruzkumy"), list):
        result["pruzkumy"] = [survey(plan, subjects, czech) for plan in data["pruzkumy"]]
    return result
