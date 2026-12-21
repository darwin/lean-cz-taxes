"""Cteni katalogu poli bez sestaveni modelu a bez uzivatelskeho scenare."""

import json
import re

from cli_help import suggestion
from cli_names import add_cli_command
from model_cli import ROOT
from scenario_csv import BROKER_TABLES
from scenario_reader import SUPPORTED_VERSIONS
from scenario_values import KEY, unique_object


VERSION = SUPPORTED_VERSIONS[-1]
DIRECTORY = ROOT / "doc" / "gramatika"
SEGMENT = rf"{KEY}(?:\[[0-9]*\])*"


def load_catalog():
    path = DIRECTORY / f"katalog-v{VERSION}.json"
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def lineage(catalog, group):
    """Osoba i samostatny poplatnik sdileji zaklad rocniho vstupu."""
    seen = set()
    while group:
        if group in seen:
            raise ValueError(f"Cyklus ve skupině {group}.")
        seen.add(group)
        definition = catalog["skupiny"][group]
        yield group, definition
        group = definition.get("rozsiruje")


def fields(catalog, group):
    result = {}
    for _, definition in lineage(catalog, group):
        result = {**definition["pole"], **result}
    return result


def variants(kind):
    return kind if isinstance(kind, list) else [kind]


def references(kind):
    for option in variants(kind):
        if isinstance(option, dict):
            yield from references(option.get("mapa", option.get("seznam")))
        else:
            yield option


def children(catalog, kind, named=False):
    for option in variants(kind):
        if isinstance(option, str) and option in catalog["skupiny"]:
            result = fields(catalog, option)
            if named:
                result.pop("id", None)
            return result
    return {}


def step(catalog, current, part, named):
    """Index ze show spotrebuje seznam, skutecne ID v ceste spotrebuje mapu."""
    kind = current["typ"]
    for option in variants(kind):
        if not isinstance(option, dict):
            continue
        container = "seznam" if part.startswith("[") else "mapa"
        if container not in option:
            continue
        entry = {"typ": option[container]}
        if container == "mapa":
            entry["klic"] = option["klic"]
            if "popis" in current:
                entry["popis"] = current["popis"]
        if "hodnotyPolozek" in current:
            entry["hodnoty"] = current["hodnotyPolozek"]
        return entry, option.get("idZKlice", False)
    return children(catalog, kind, named).get(part), False


def lookup(catalog, context, path):
    if context not in catalog["kontexty"]:
        raise ValueError("Vyberte kontext z nabídky " + ", ".join(catalog["kontexty"]) + ".")
    if path and not re.fullmatch(rf"{SEGMENT}(?:\.{SEGMENT})*", path):
        raise ValueError("Zadejte cestu jako osvc.zivnost nebo dpp[0].odmeny.")
    result = dict(schema=catalog["schema"], verzeScenare=catalog["verzeScenare"], kontext=context, cesta=path)
    current = {"typ": context, "popis": catalog["kontexty"][context]}
    named = False
    rules, sources = {}, {}
    parts = re.findall(rf"{KEY}|\[[0-9]*\]", path)
    for index, part in enumerate([*parts, None]):
        kind = current["typ"]
        for option in variants(kind):
            if isinstance(option, str) and option in catalog["skupiny"]:
                for name, group in lineage(catalog, option):
                    sources[name] = group["zdroj"]
                    if rule := group.get("pravidlo"):
                        rules[name] = rule
        if part is None:
            break
        entry, next_named = step(catalog, current, part, named)
        csv = kind == "broker" if part in BROKER_TABLES else kind in ("dph", "dphPlanu")
        if csv and part in catalog["csv"] and index == len(parts) - 1:
            result["csv"] = catalog["csv"][part]
            if entry is None:
                # Tabulky podrazenych radku se v CSV pripojuji pomoci ID rodice.
                entry = dict(typ="text", zapis="csv", popis="Pouze import CSV. Ručně zadejte pod příslušný řádek.")
        if entry is None:
            hint = suggestion(part, children(catalog, kind, named))
            raise ValueError(f"V kontextu {context} nelze pokračovat částí {part}." +
                             (hint or " Zkontrolujte cestu a indexy."))
        current, named = entry, next_named
    result["definice"] = current
    result["zdroje"] = sources
    if parts and parts[-1] in catalog["znakProcenta"]:
        result["znakProcenta"] = True
    if nested := children(catalog, kind, named):
        result["pole"] = nested
    if rules:
        result["pravidla"] = rules
    names = {name for field in [current, *nested.values()] for name in references(field["typ"])}
    result["typy"] = {name: spec for name, spec in catalog["typy"].items() if name in names}
    return result


def type_name(kind):
    if isinstance(kind, list):
        return " nebo ".join(map(type_name, kind))
    if isinstance(kind, dict):
        if "mapa" in kind:
            return f"mapa podle ID ({kind['klic']}) → {type_name(kind['mapa'])}"
        return f"seznam ({type_name(kind['seznam'])})"
    return kind


def describe(entry):
    details = [type_name(entry["typ"])]
    if entry.get("povinne"):
        details.append("povinné")
    for key, label in [("hodnoty", "volby"), ("hodnotyPolozek", "hodnoty položek")]:
        if values := entry.get(key):
            details.append(label + " " + ", ".join(json.dumps(x, ensure_ascii=False) for x in values))
    if entry.get("jedinecne"):
        details.append("bez opakování")
    if "delka" in entry:
        details.append(f"počet položek {entry['delka']}")
    if "vychozi" in entry:
        details.append("výchozí " + json.dumps(entry["vychozi"], ensure_ascii=False))
    if condition := entry.get("povinneKdyz"):
        details.append("povinné při " + ", ".join(f"{k} = {json.dumps(v, ensure_ascii=False)}"
                                                   for k, v in condition.items()))
    for key, label in [("vyzaduje", "vyžaduje"), ("vylucuje", "vylučuje")]:
        if entry.get(key):
            details.append(label + " " + ", ".join(entry[key]))
    if "priVynechani" in entry:
        details.append("Při vynechání – " + entry["priVynechani"])
    if entry.get("popis"):
        details.append(entry["popis"])
    return " · ".join(details)


def output(args):
    catalog = load_catalog()
    result = lookup(catalog, args.context, args.path) if args.context else catalog
    if args.json:
        return json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    if not args.context:
        return "\n".join([f"Katalog polí · verze {VERSION}",
                          *(f"  {k}  {v}" for k, v in catalog["kontexty"].items()),
                          "Příklad použití  ./berne katalog varianta osvc.vydaje"])
    title = f"{args.context} {args.path}".strip()
    lines = [f"{title}  {describe(result['definice'])}", *result.get("pravidla", {}).values()]
    if result.get("znakProcenta"):
        lines.append("Celé procento lze zapsat i se znakem %.")
    if table := result.get("csv"):
        lines.append("CSV · povinná ID " + ", ".join(table["povinne"]))
        lines.append("CSV · sloupce " + ", ".join(table["sloupce"]))
    lines.extend(f"  {name}  {describe(entry)}" for name, entry in result.get("pole", {}).items())
    return "\n".join(lines)


def add_command(commands):
    parser = add_cli_command(commands, "katalog", help="Najít pole scénáře, jeho typ, volby a výchozí hodnotu",
                             epilog="Příklad použití  ./berne katalog firma mzda.jan --json")
    parser.add_argument("context", nargs="?", metavar="KONTEXT", help="např. varianta, osoba, firma nebo evidence")
    parser.add_argument("path", nargs="?", default="", metavar="POLE", help="cesta od zvoleného kontextu")
    parser.add_argument("--json", action="store_true", help="jedno pole, skupina nebo celý katalog v JSON")
