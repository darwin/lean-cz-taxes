"""Samostatne evidence ve scenari, pojmenovane radky jejich tabulek a prevod na seznamy."""

from decimal import Decimal
import re

from model_cli import run_model
from scenario_csv import BROKER_TABLES, COLUMNS, PARENTS
from scenario_values import KEY


# Pole varianty s evidenci a jeji tabulky. Evidence ma vlastni prikaz stejneho jmena.
TABLES = {"dph": tuple(name for name in COLUMNS if name not in PARENTS and name not in BROKER_TABLES),
          "nemovitosti": ("uzemi", "pozemky", "stavby", "jednotky", "prodane")}
LABELS = {"dph": "evidence DPH", "nemovitosti": "evidence nemovitostí"}
# Tabulky, jejichz radky maji pole id.
IDENTIFIED = {"prodeje", "nakupy", "opravy", *TABLES["nemovitosti"]}
# Seznamy uvnitr dokladu, ktere lze zapsat pojmenovanymi radky. Vlastni tabulku CSV maji jen platby, uplatneni a vyuziti.
NESTED = {"prodeje": ("platby", "rocniCasti", "nedobytnost", "nahrady", "rizeni"), "nakupy": ("platby", "uplatneni", "vyuziti", "splatky", "nedobytnost", "rocniCasti")}
ROW = re.compile(rf"((?:(?:{KEY}\.)?dph|nemovitosti)\.({'|'.join(t for tables in TABLES.values() for t in tables)}))"
                 rf"\.({KEY})(?:\.({KEY})(?:\.({KEY}))?)?")


def row_names(sources, base):
    """JSON objekty v Leanu jsou serazene podle klice. Poradi dokladu urcuje prvni zapis v podkladech."""
    order = {}
    for key, site in sources.items():
        match = ROW.match(key)
        if not match:
            continue
        path, table, name, column, child = match.groups()
        if column in NESTED.get(table, ()):
            if not child:
                continue
            path, name = f"{path}.{name}.{column}", child
        if base and path in base.sources and base.sources[path].status != "chybi":
            raise site.error("Jednotlivý řádek nelze změnit v seznamu JSON. Pojmenujte řádky už v základu.", key)
        order.setdefault(path, {})[name] = None
    # Odebrani prvniho pole nesmi presunout zbytek dokladu za jiny doklad.
    result = {}
    for path, names in order.items():
        old = base.table_names.get(path, ()) if base else ()
        keep = {name: None for name in old if name in names}
        result[path] = list({**keep, **names})
    return result


def named_path(key, names):
    """Prevede indexy z chyby modelu zpet na jmena dokladu i vnorenych plateb."""
    while match := re.search(r"\[(\d+)\]", key):
        rows = names.get(key[:match.start()], ())
        index = int(match[1])
        if index >= len(rows):
            break
        key = key[:match.start()] + "." + rows[index] + key[match.end():]
    return key


def as_list(part, path, table, records):
    result = []
    order = part.table_names.get(path, ())
    for name in dict.fromkeys((*order, *records)):
        key = f"{path}.{name}"
        row = records[name]
        if not isinstance(row, dict):
            source = part.sources.get(key, part.site)
            if source.status == "chybi":
                result.append(row)
                continue
            raise source.error("Pojmenovaný řádek vyžaduje jednotlivá pole.", key)
        row = dict(row)
        if "id" in row:
            source = next((site for k, site in part.sources.items()
                           if k == key + ".id" or k.startswith(key + ".id.")), part.site)
            raise source.error("ID je už v názvu řádku. Pole id vynechte.", key)
        nested = [child for child in NESTED.get(table, ()) if isinstance(row.get(child), dict)]
        if nested and len(row) == len(nested):
            site = part.inputs.csv_links.get(key, part.site)
            raise site.error("K těmto položkám chybí doklad se stejným ID.", key)
        for child in nested:
            row[child] = as_list(part, f"{key}.{child}", child, row[child])
        if table in IDENTIFIED:
            row = {"id": name, **row}
        result.append(row)
    return result


def named_tables(variant, linked):
    owners = variant["udaje"].items() if linked else [("", variant)]
    for owner, values in owners:
        for name, tables in TABLES.items():
            ledger = values.get(name) if isinstance(values, dict) else None
            for table in tables if isinstance(ledger, dict) else ():
                if isinstance(ledger.get(table), dict):
                    yield owner, name, table


def lower_tables(document):
    """Pro zmeneny seznam pouzijeme rozbalenou hodnotu z Leanu. Zbytek zustava zaplatou proti zakladu."""
    variants = document.data["varianty"]
    updates = [(i, *entry) for i, variant in enumerate(variants) for entry in named_tables(variant, document.linked)]
    expanded = variants
    if any(document.sections[i].base for i, *_ in updates):
        try:
            expanded = run_model({"varianty": variants}, "rozbal", parse_float=Decimal)
        except ValueError as error:
            raise document.model_error(error) from None
    for i, owner, name, table in updates:
        source, target = ((v["udaje"][owner] if owner else v) for v in (expanded[i], variants[i]))
        path = (owner + "." if owner else "") + f"{name}.{table}"
        target[name][table] = as_list(document.sections[i], path, table, source[name][table])


def standalone(data):
    """Nazev samostatne evidence v rocnich variantach, jinak None. Dve evidence jeden scenar nema."""
    if not isinstance(data, dict) or "druh" in data or not isinstance(data.get("varianty"), list):
        return None
    found = [name for name in TABLES if any(isinstance(v, dict) and name in v for v in data["varianty"])]
    if len(found) > 1:
        raise ValueError(" a ".join(LABELS[name] for name in found) + " patří každá do vlastního scénáře.")
    return found[0] if found else None


def module(ledger):
    import scenario_property
    import scenario_vat
    return {"dph": scenario_vat, "nemovitosti": scenario_property}[ledger]


def inputs(data, ledger):
    """Rozbalene varianty jedne evidence a volani modelu, ktere chybu spoji s mistem ve scenari."""
    label = LABELS[ledger]
    if "odhad" in data or "rok" not in data:
        raise ValueError(f"{label[0].upper() + label[1:]} vyžaduje vyhlášený rok bez odhadu.")
    if set(data) - {"rok", "varianty", "korekce"}:
        raise ValueError(f"Vedle roku a variant {label} další údaje v hlavičce nemá.")
    for i, record in enumerate(run_model({"varianty": data["varianty"]}, "rozbal", parse_float=Decimal)):
        item = dict(record)
        name = item.pop("nazev")
        if not isinstance(item.get(ledger), dict) or "rok" in item[ledger]:
            raise ValueError(f"{name} vyžaduje evidenci v poli {ledger} bez vlastního roku.")

        def solve(i=i, item=item):
            try:
                return run_model({"rok": data["rok"], **item[ledger]}, ledger, parse_float=Decimal)
            except ValueError as error:
                message = str(error).removeprefix("chyba: ")
                suffix = message[1:] if message.startswith("$") else ": " + message
                raise ValueError(f"$.varianty[{i}].{ledger}{suffix}") from None

        yield record, item, name, solve


def checked(data, ledger, purpose, notes, skipped, calculate, total, notices):
    """Vysledek evidence s kontrolou uplnosti ve stejnem tvaru, jaky ma rocni vypocet."""
    import review
    if purpose not in ("auto", ledger):
        raise ValueError(f"Samostatná {LABELS[ledger]} se ověřuje bez výběru účelu.")
    result = calculate(data)
    items = [dict(rok=data["rok"], nazev=v["nazev"], oddil=i, uplne=True, srovnatelne=True, hodnota=total(v))
             for i, v in enumerate(result["varianty"])]
    found = [dict(n, rok=data["rok"], nazev=v["nazev"], index=i)
             for i, v in enumerate(result["varianty"]) for n in notices(v)]
    control = dict(ucel=ledger, uplne=True, srovnatelne=True, polozky=items, upozorneni=found)
    review.annotate(control, notes, skipped)
    return dict(result, druh=ledger, kontrola=control)
