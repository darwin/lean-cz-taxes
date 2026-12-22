"""Pojmenovane radky evidence DPH a prevod na seznamy."""

from decimal import Decimal
import re

from model_cli import run_model
from scenario_csv import BROKER_TABLES, CHILDREN, COLUMNS, PARENTS
from scenario_values import KEY


TABLES = tuple(name for name in COLUMNS if name not in PARENTS and name not in BROKER_TABLES)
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


def status_lines(vat):
    """Identifikovana osoba a nakupy, u kterych model dodavatele jen predpoklada."""
    lines = []
    if who := vat.get("identifikovanaOsoba"):
        lines.append(f"Identifikovaná osoba od {who['od']}" + (f" do {who['do']}" if who["do"] else "") +
                     (f", přihláška do {who['prihlaskaDo']}" if who["prihlaskaDo"] else ""))
    return lines + [f"Nákup {p['id']} · {p['predpoklad']}" for p in vat["nakupy"] if "predpoklad" in p]


def supplier_notices(vat, prefix=""):
    """Predpoklady o dodavateli pro kontrolu uplnosti."""
    return [dict(id="dph.dodavatel", druh="predpoklad", pole=f"{prefix}dph.nakupy.{p['id']}.dodavatel", zprava=p["predpoklad"])
            for p in vat["nakupy"] if "predpoklad" in p]


def checked(data, purpose, notes, skipped=()):
    import review
    if purpose not in ("auto", "dph"):
        raise ValueError("Samostatná evidence DPH se ověřuje bez výběru účelu.")
    result = calculate(data)
    items = [dict(rok=data["rok"], nazev=v["nazev"], oddil=i, uplne=True, srovnatelne=True,
                  hodnota=v["penize"]["tok"]) for i, v in enumerate(result["varianty"])]
    notices = [dict(n, rok=data["rok"], nazev=v["nazev"], index=i)
               for i, v in enumerate(result["varianty"]) for n in supplier_notices(v)]
    control = dict(ucel="dph", uplne=True, srovnatelne=True, polozky=items, upozorneni=notices)
    review.annotate(control, notes, skipped)
    return dict(result, druh="dph", kontrola=control)
