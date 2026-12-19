"""Pojmenovane radky evidence DPH v Markdownu a mistnich tabulkach CSV."""

import csv
from dataclasses import replace
from decimal import Decimal
import io
import re

from model_cli import run_model
from scenario_reader import Source, read_local, reference
from scenario_values import AMOUNT, FLAGS, KEY, PATH, amount_text, calendar_date, finite_number, text_value


CSV = re.compile(rf"csv\s+({PATH})")
COLUMNS = {
    "prodeje": "druh datum vystaveno smluvniDen rezim mimoradnyProdejMajetku "
               "sazba zarazeni puvod cena sDani vedlejsi sleva",
    "nakupy": "datum vystaveno doruceno zaklad dan sazba ucel zaplaceno majetek puvodneCtvrtletne",
    "opravy": "puvodni duvod datum zaklad vystaveno usili zjisteno doruceno spravnaSazba "
              "zaplaceno protistranaCtvrtletne",
    "vyporadani": "obdobi datum odvod vratka",
    "platby": "datum castka urcite sazba",
    "uplatneni": "obdobi castka podano ctvrtletne",
}
PARENTS = {"platby": ("prodeje", "prodej"), "uplatneni": ("nakupy", "nakup")}
CHILDREN = {table: child for child, (table, _) in PARENTS.items()}
AMOUNTS = {"cena", "vedlejsi", "sleva", "zaklad", "dan", "castka", "odvod", "vratka"}
FLAG_COLUMNS = {"sDani", "urcite", "majetek", "puvodneCtvrtletne", "ctvrtletne",
                "mimoradnyProdejMajetku", "protistranaCtvrtletne"}
DATES = {"datum", "vystaveno", "smluvniDen", "doruceno", "zaplaceno", "usili", "zjisteno", "obdobi", "podano"}


def cell(column, text, site, key):
    """Textove sloupce zustanou textem i u hodnot, ktere pripominaji cislo."""
    if text == "?":
        return text, replace(site, status="chybi")
    status = "odhad" if text.startswith("~") else "znamy"
    if status == "odhad":
        text = text[1:].lstrip()
        if not text or text == "?":
            raise site.error("Za ~ zadejte odhadnutou hodnotu.", key)
    if column in AMOUNTS:
        amount = AMOUNT.fullmatch(text)
        if not amount:
            raise site.error("Očekávám částku s desetinnou čárkou nebo tečkou.", key)
        try:
            value = finite_number(amount_text(amount))
        except ValueError as error:
            raise site.error(str(error), key) from None
    elif column in ("sazba", "spravnaSazba"):
        rate = re.fullmatch(r"([0-9]+)\s*%?", text)
        if not rate:
            raise site.error("Očekávám celé číslo v procentech.", key)
        value = int(rate[1])
    elif column in FLAG_COLUMNS:
        if text not in FLAGS:
            raise site.error("Očekávám ano, ne, true nebo false.", key)
        value = FLAGS[text]
    elif column in DATES:
        value = calendar_date(text, site, key)
    else:
        value = text
    return value, replace(site, status=status)


def table_rows(raw, name, table):
    """Cislo radku je fyzicky zacatek zaznamu. Sloupec je poradi bunky od jednicky."""
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeError:
        raise Source(name).error("Tabulka musí být v UTF-8.") from None
    first = text.lstrip("\r\n").partition("\n")[0]
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=";" if ";" in first else ",", strict=True)
    required = ["id"]
    if table in PARENTS:
        required.append(PARENTS[table][1])
    allowed = set(COLUMNS[table].split() + required)
    header = []
    count = 0
    try:
        while True:
            start = Source(name, reader.line_num + 1)
            row = next(reader, None)
            if row is None:
                break
            if not row:
                continue
            if not header:
                for i, label in enumerate(row, 1):
                    column = label.strip()
                    site = replace(start, column=i)
                    if column not in allowed:
                        raise site.error(f"Neznámý nebo prázdný sloupec v tabulce {table}.")
                    if column in header:
                        raise site.error("Opakovaný sloupec v hlavičce CSV.", column)
                    header.append(column)
                for key in required:
                    if key not in header:
                        raise start.error("Chybí povinný sloupec v hlavičce CSV.", key)
                continue
            if len(row) != len(header):
                raise replace(start, column=min(len(row), len(header)) + 1).error(
                    f"Řádek CSV má {len(row)} polí, hlavička má {len(header)}.")
            cells = {key: (token.strip(), replace(start, column=i))
                     for i, (key, token) in enumerate(zip(header, row), 1)}
            for key in required:
                value, site = cells[key]
                if not re.fullmatch(KEY, value):
                    raise site.error("ID začíná písmenem a obsahuje jen písmena bez diakritiky, číslice a _.", key)
            count += 1
            yield cells
    except csv.Error:
        raise start.error("Neplatný zápis CSV. Zkontrolujte uvozovky a délku polí.") from None
    if not count:
        raise Source(name).error("CSV musí mít hlavičku a alespoň jeden datový řádek.")


def import_csv(fields, key, site, token, root, fingerprints, linked):
    ledger, _, table = key.rpartition(".")
    if table not in COLUMNS or not re.fullmatch(rf"{KEY}\.dph" if linked else "dph", ledger):
        raise site.error("CSV patří do evidence DPH. Podporované tabulky jsou " + ", ".join(COLUMNS) + ".", key)
    path = reference(root, site, text_value(token, site, key), "csv")
    raw = read_local(path, root, site, fingerprints)
    for cells in table_rows(raw, path.relative_to(root).as_posix(), table):
        prefix = ledger
        name, position = cells.pop("id")
        if table in PARENTS:
            parent, column = PARENTS[table]
            target, link = cells.pop(column)
            prefix += f".{parent}.{target}"
            fields.csv_links.setdefault(prefix, link)
        record = f"{prefix}.{table}.{name}"
        if record in fields.csv_sites:
            previous = fields.csv_sites[record]
            raise position.error(f"Stejné ID je už v {previous.file}:{previous.line}.", record)
        fields.csv_sites[record] = position
        if not any(text for text, _ in cells.values()):
            raise position.error("Kromě ID zadejte alespoň jeden údaj.", record)
        for column, (text, location) in cells.items():
            field = f"{record}.{column}"
            if text:
                value, source = cell(column, text, location, field)
                fields.put(field, value, source)
            else:
                # Prazdna bunka nic neprepise. Kdyz model pole vyzaduje, ukazeme na ni.
                fields.csv_sites[field] = location


TABLES = tuple(name for name in COLUMNS if name not in PARENTS)
ROW = re.compile(rf"((?:{KEY}\.)?dph\.({'|'.join(TABLES)}))\.({KEY})(?:\.({KEY})(?:\.({KEY}))?)?")


def row_names(sources, base):
    """JSON objekty v Leanu jsou serazene podle klice. Poradi dokladu urcuje prvni zapis v podkladech."""
    order = {}
    for key, site in sources.items():
        match = ROW.match(key)
        if not match:
            continue
        path, table, name, column, child = match.groups()
        if column and CHILDREN.get(table) == column:
            if not child:
                continue
            path, name = f"{path}.{name}.{column}", child
        if base and path in base.sources and base.sources[path].status != "chybi":
            raise site.error("Jednotlivý řádek nelze změnit v seznamu JSON. Pojmenujte řádky už v základu.", key)
        order.setdefault(path, {})[name] = None
    # Odebrani prvniho pole nesmi presunout zbytek dokladu za jiny doklad.
    result = {}
    for path, names in order.items():
        old = base.vat_names.get(path, ()) if base else ()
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
    order = part.vat_names.get(path, ())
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
        child = CHILDREN.get(table)
        if child and isinstance(row.get(child), dict):
            if len(row) == 1:
                site = part.inputs.csv_links.get(key, part.site)
                raise site.error("K těmto položkám chybí doklad se stejným ID.", key)
            row[child] = as_list(part, f"{key}.{child}", child, row[child])
        if table in ("prodeje", "nakupy", "opravy"):
            row = {"id": name, **row}
        result.append(row)
    return result


def named_tables(variant, linked):
    owners = variant["udaje"].items() if linked else [("", variant)]
    for owner, values in owners:
        if not isinstance(values, dict) or not isinstance(values.get("dph"), dict):
            continue
        ledger = values["dph"]
        for table in TABLES:
            if isinstance(ledger.get(table), dict):
                yield owner, ledger, table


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
    for i, owner, ledger, table in updates:
        values = expanded[i]["udaje"][owner] if owner else expanded[i]
        path = (owner + "." if owner else "") + "dph." + table
        ledger[table] = as_list(document.sections[i], path, table, values["dph"][table])


def standalone(data):
    return (isinstance(data, dict) and "druh" not in data and isinstance(data.get("varianty"), list)
            and any(isinstance(v, dict) and "dph" in v for v in data["varianty"]))


def calculate(data, forms=False):
    """Jedno rozbaleni a kontrola evidence pro vypis, snimek i overeni zadani."""
    if "odhad" in data or "rok" not in data:
        raise ValueError("DPH vyžaduje vyhlášený rok bez odhadu.")
    if set(data) - {"rok", "varianty", "korekce"}:
        raise ValueError("U evidence DPH zadejte rok a varianty.")
    inputs = run_model({"varianty": data["varianty"]}, "rozbal", parse_float=Decimal)
    result = []
    for i, record in enumerate(inputs):
        item = dict(record)
        name = item.pop("nazev")
        if not isinstance(item.get("dph"), dict) or set(item["dph"]) & {"rok", "plneni", "doklad"}:
            raise ValueError(f"{name} vyžaduje evidenci v poli dph bez vlastního roku.")
        if not forms and set(item) != {"dph"}:
            raise ValueError(f"{name} obsahuje pole mimo dph. Pro porovnání právních forem použijte --formy.")
        try:
            vat = run_model({"rok": data["rok"], **item["dph"]}, "dph", parse_float=Decimal)
        except ValueError as error:
            message = str(error).removeprefix("chyba: ")
            suffix = message[1:] if message.startswith("$") else ": " + message
            raise ValueError(f"$.varianty[{i}].dph{suffix}") from None
        variant = {"nazev": name, **vat}
        if forms:
            from legal_form import compare, read_business
            variant["srovnani"] = compare(read_business({"rok": data["rok"], **item}, vat))
        result.append(variant)
    return {"rok": data["rok"], "varianty": result, "vstup": {"rok": data["rok"], "varianty": inputs}}


def checked(data, purpose, notes, skipped=()):
    import review
    if purpose not in ("auto", "dph"):
        raise ValueError("Samostatná evidence DPH se ověřuje bez výběru účelu.")
    result = calculate(data)
    items = [dict(rok=data["rok"], nazev=v["nazev"], oddil=i, uplne=True, srovnatelne=True,
                  hodnota=v["penize"]["tok"]) for i, v in enumerate(result["varianty"])]
    control = dict(ucel="dph", uplne=True, srovnatelne=True, polozky=items, upozorneni=[])
    review.annotate(control, notes, skipped)
    return dict(result, druh="dph", kontrola=control)
