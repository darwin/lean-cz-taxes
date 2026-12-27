"""Cteni katalogu poli bez sestaveni modelu a bez uzivatelskeho scenare."""

import json
import re

from cli_help import ChoiceError, closest
from cli_names import add_cli_command
from scenario_csv import BROKER_TABLES
from scenario_names import DIRECTORY, VERSION, field_names, labels, leading_name, load_catalog
from scenario_values import KEY, SELECTION


SEGMENT = rf"{KEY}(?:\[[0-9]*\])*"
CHANGES = {"cislo": "číslo", "podil": "podíl v %", "doba": "dny, měsíce a roky"}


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


def matches(pattern, parts, *, subtree=False):
    route = pattern.split(".")
    if len(parts) != len(route) and not (subtree and len(parts) < len(route)):
        return False
    return all(name == "*" or name == part for name, part in zip(route, parts))


def vocabulary(catalog, context, parts, current, nested, groups, types):
    """Ve vyrezu nechame jen jmena pro danou cestu, zobrazene vazby a volby pod ni."""
    spec = catalog["nazvoslovi"]
    keys = set(parts[:1]) if parts else set(nested)
    if len(parts) == 1:
        for relation in ("vyzaduje", "vylucuje", "povinneKdyz"):
            keys.update(current.get(relation, []))
    return {
        "pole": {k: v for k, v in spec["pole"].items() if k in keys and context in v["kontexty"]},
        "hodnoty": {k: v for k, v in spec["hodnoty"].items()
                    if context in v["kontexty"] and matches(k, parts, subtree=True)},
        "skupiny": {k: v for k, v in spec["skupiny"].items() if k in groups},
        "typy": {k: v for k, v in spec["typy"].items() if k in types},
    }


def any_row(path):
    """Vyber radku ze scenare, treba [mesic = 7..12], tu znamena totez jako []. Vsechny radky maji stejna pole."""
    return re.sub(SELECTION, lambda chosen: "[]" if "=" in chosen[0] else chosen[0], path)


def lookup(catalog, context, path):
    if context not in catalog["kontexty"]:
        raise ValueError("Vyberte kontext z nabídky " + ", ".join(catalog["kontexty"]) + ".")
    result = dict(schema=catalog["schema"], verzeScenare=catalog["verzeScenare"], kontext=context, cesta=path)
    path = any_row(path)
    if path and not re.fullmatch(rf"{SEGMENT}(?:\.{SEGMENT})*", path):
        raise ValueError("Zadejte cestu jako osvc.zivnost, dpp[0].odmeny nebo prace.vztahy[mesic = 7].castka.")
    preferred = field_names(catalog, context)
    path = leading_name(path, labels(preferred, False))
    result["doporucenaCesta"] = leading_name(path, preferred)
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
            options = list(children(catalog, kind, named))
            aliases = preferred if index == 0 else {}
            if kind == "broker":
                options.extend(BROKER_TABLES)
            hint = closest(part, [*options, *aliases.values()], preferred=aliases)
            raise ChoiceError(f"V kontextu {context} nelze pokračovat částí {part}.", hint,
                              " Zkontrolujte cestu a indexy.")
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
    result["nazvoslovi"] = vocabulary(catalog, context, parts, current, nested, sources.keys() | names, result["typy"])
    return result


def type_name(kind, names):
    if isinstance(kind, list):
        return " nebo ".join(type_name(k, names) for k in kind)
    if isinstance(kind, dict):
        if "mapa" in kind:
            return f"mapa podle ID ({kind['klic']}) → {type_name(kind['mapa'], names)}"
        return f"seznam ({type_name(kind['seznam'], names)})"
    return names["skupiny"].get(kind, names["typy"].get(kind, kind))


def spelling(old, new):
    return new if new == old else f"{new} (také {old})"


def literal(value):
    if isinstance(value, bool):
        return "ano" if value else "ne"
    return json.dumps(value, ensure_ascii=False)


def describe(entry, path, names):
    parts = path.split(".")
    keys = {k: v["nazev"] for k, v in names["pole"].items()} if len(parts) == 1 else {}
    choices = next((v["nazvy"] for k, v in names["hodnoty"].items() if matches(k, parts)), {})

    def option(value):
        return spelling(literal(value), literal(choices.get(value, value))) if isinstance(value, str) else literal(value)

    details = [type_name(entry["typ"], names)]
    if entry.get("povinne"):
        details.append("povinné")
    for key, label in [("hodnoty", "volby"), ("hodnotyPolozek", "hodnoty položek")]:
        if values := entry.get(key):
            details.append(label + " " + ", ".join(map(option, values)))
    if entry.get("jedinecne"):
        details.append("bez opakování")
    if "delka" in entry:
        details.append(f"počet položek {entry['delka']}")
    if "vychozi" in entry:
        details.append("výchozí " + option(entry["vychozi"]))
    if condition := entry.get("povinneKdyz"):
        details.append("povinné při " + ", ".join(f"{keys.get(k, k)} = {literal(v)}"
                                                   for k, v in condition.items()))
    for key, label in [("vyzaduje", "vyžaduje"), ("vylucuje", "vylučuje")]:
        if entry.get(key):
            details.append(label + " " + ", ".join(keys.get(k, k) for k in entry[key]))
    if "priVynechani" in entry:
        details.append("Při vynechání – " + entry["priVynechani"])
    if entry.get("popis"):
        details.append(entry["popis"])
    return " · ".join(details)


def changes(catalog, result):
    """Jak lze zdedenou hodnotu pole zmenit. Pole s pevnou nabidkou se jen nahrazuje, radky maji pole."""
    entry = result["definice"]
    options = variants(entry["typ"])
    spec = next((result["typy"][kind] for kind in options if isinstance(kind, str) and kind in result["typy"]), {})
    if "hodnoty" not in entry and (kinds := [CHANGES[kind] for kind in spec.get("zmena", [])]):
        yield f"Zděděnou hodnotu lze změnit pomocí += a -= o {' nebo '.join(kinds)}."
    for kind in options:
        if not isinstance(kind, dict) or "seznam" not in kind:
            continue
        if kind.get("podle") == "mesic":
            yield "Měsíce zděděné hodnoty vyberete v hranatých závorkách, například [mesic = 7..12]."
        elif children(catalog, kind["seznam"]):
            yield "Řádek zděděného seznamu vyberete podmínkou [pole = hodnota], všechny pomocí []. Nový přidáte pomocí +:."
        else:
            yield "Položky zděděného seznamu přidáte pomocí +: a uberete pomocí -:."


def output(args):
    catalog = load_catalog()
    result = lookup(catalog, args.context, args.path) if args.context else catalog
    if args.json:
        return json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    if not args.context:
        return "\n".join([f"Katalog polí · verze {VERSION}",
                          *(f"  {k}  {v}" for k, v in catalog["kontexty"].items()),
                          "Příklad použití  ./alenka katalog varianta osvc.vydaje"])
    names = result["nazvoslovi"]
    keys = field_names(catalog, args.context)
    path = leading_name(any_row(args.path), labels(keys, False))
    title = f"{args.context} {spelling(path, result['doporucenaCesta'])}".strip()
    lines = [f"{title}  {describe(result['definice'], path, names)}", *result.get("pravidla", {}).values()]
    if result.get("znakProcenta"):
        lines.append("Celé procento lze zapsat i se znakem %.")
    lines.extend(changes(catalog, result))
    if table := result.get("csv"):
        lines.append("CSV · povinná ID " + ", ".join(table["povinne"]))
        if "praveJeden" in table:
            lines.append("CSV · právě jedno ID z " + ", ".join(table["praveJeden"]))
        lines.append("CSV · sloupce " + ", ".join(table["sloupce"]))
    for name, entry in result.get("pole", {}).items():
        label = name if path else spelling(name, keys.get(name, name))
        child = f"{path}.{name}" if path else name
        lines.append(f"  {label}  {describe(entry, child, names)}")
    return "\n".join(lines)


def add_command(commands):
    parser = add_cli_command(commands, "katalog", help="Najít pole scénáře, jeho typ, volby a výchozí hodnotu",
                             epilog="Příklad použití  ./alenka katalog firma mzda.jan --json")
    parser.add_argument("context", nargs="?", metavar="KONTEXT", help="např. varianta, osoba, firma nebo evidence")
    parser.add_argument("path", nargs="?", default="", metavar="POLE", help="cesta od zvoleného kontextu")
    parser.add_argument("--json", action="store_true", help="jedno pole, skupina nebo celý katalog v JSON")
