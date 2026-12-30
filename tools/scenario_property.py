"""Vypocet a vypis samostatne evidence nemovitosti."""

from presentation import display
from terminal import width
import scenario_ledgers


LABELS = {"pozemky": "pozemky", "stavby": "stavby a jednotky"}
FILINGS = {"prvniPriznani": "První přiznání", "priznaniSeZmenami": "Přiznání se změnami",
           "oznameni": "Jen oznámení, že u úřadu už žádnou nemovitost nemáte,"}


def duties(part):
    """Podani a platby u jednoho financniho uradu."""
    for entry in part["podani"]:
        yield f"{FILINGS[entry['druh']]} do {entry['lhuta']} · {', '.join(entry['nemovitosti'])}"
    if not part["podani"]:
        yield "Přiznání nepodáváte, žádná nemovitost nemá uvedenou změnu"
    yield from (f"Platba {display(entry['castka'])} Kč do {entry['splatnost']}" for entry in part["platby"])
    if part["bezPlateb"]:
        yield part["bezPlateb"]


def calculate(data):
    result, records = [], []
    for record, item, name, solve in scenario_ledgers.inputs(data, "nemovitosti"):
        if extra := sorted(set(item) - {"nemovitosti"}):
            raise ValueError(f"{name} obsahuje vedle nemovitosti také {', '.join(extra)}. Rozdělte je do dvou scénářů.")
        result.append({"nazev": name, **solve()})
        records.append(record)
    return {"rok": data["rok"], "varianty": result, "vstup": {"rok": data["rok"], "varianty": records}}


def checked(data, purpose, notes, skipped=()):
    return scenario_ledgers.checked(data, "nemovitosti", purpose, notes, skipped, calculate,
                                    lambda tax: tax["celkem"], assumption_notices)


def assumption_notices(tax):
    """Uzemi a pozemky, u kterych mistni koeficient nikdo nezadal."""
    return [dict(id="nemovitosti.koeficient", druh="predpoklad", pole="nemovitosti." + entry["predpokladPole"],
                 zprava=entry["predpoklad"]) for entry in tax["predpoklady"]]


def row_value(value):
    if isinstance(value, dict):
        return f"{value['citatel']}/{value['jmenovatel']}"
    return display(value)


def totals(part):
    return (f"{display(part['celkem'])} Kč, z toho pozemky {display(part['pozemky'])} Kč, "
            f"stavby a jednotky {display(part['stavby'])} Kč")


def form_table(term, entries):
    """Cislo radku a hodnota zustanou vedle sebe. Na sirsi obrazovce je vice dvojic v radce."""
    headers = ["Řádek", "Hodnota"]
    size = width(headers[0]) + max(width(headers[1]), *(width(value) for _, value in entries))
    columns = min(4, len(entries), max(1, (term.columns + 2) // (size + 4)))
    rows = []
    for i in range(0, len(entries), columns):
        row = [part for pair in entries[i:i + columns] for part in pair]
        rows.append(row + [""] * (2 * columns - len(row)))
    return term.table(headers * columns, rows, right=range(columns * 2))


def lines(tax, term):
    """Dan, listy s radky priznani, uplatnena osvobozeni a nemovitosti mimo listy."""
    def line(text, style=""):
        return term.line(text, style) if term else text

    yield line(f"Daň {totals(tax)}", "accent")
    for part in tax["kraje"]:
        indent = "  " if part["kraj"] else ""
        if part["kraj"]:
            yield line(f"{part['kraj']} · {totals(part)}")
        yield from (line(f"{indent}Nejnižší daň za podíl {display(part[kind])} Kč · {LABELS[kind]}") for kind in part["nejnizsiDan"])
        yield from (line(indent + duty) for duty in duties(part))
    yield from (line(f"Území {entry['uzemi']} · {', '.join(entry['nemovitosti'])} · {entry['predpoklad']}") for entry in tax["predpoklady"])
    for sheet in tax["listy"]:
        yield line(f"List {sheet['pismeno']} · {sheet['predmet']} · {sheet['uzemi']} · {', '.join(sheet['nemovitosti'])}  "
                   f"daň {display(sheet['dan'])} Kč", "bold")
        entries = [(number, row_value(value)) for number, value in sorted(sheet["radky"].items())]
        if entries:
            yield form_table(term, entries) if term else "  " + "  ".join(f"ř. {number} {value}" for number, value in entries)
    for relief in tax["osvobozeni"]:
        state = "" if relief["trva"] else ", letos neplatí"
        last = f", poslední rok {relief['posledniRok']}" if "posledniRok" in relief else ""
        claim = ", uplatněte ho v přiznání" if relief["uplatnitVPriznani"] and relief["trva"] else ""
        yield line(f"Osvobození {relief['id']} podle písmene {relief['pismeno']}){last}{state}{claim}")
    yield from (line(f"Mimo přiznání {entry['id']} · {entry['duvod']}") for entry in tax["mimoListy"])


def text(result, term):
    def title(tax):
        return term.line(f"Nemovitosti {result['rok']} · {tax['nazev']}", "bold") if term else tax["nazev"]

    return "\n\n".join("\n".join([title(tax), *lines(tax, term)]) for tax in result["varianty"])
