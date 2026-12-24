"""Vypocet a vypis samostatne evidence nemovitosti."""

from presentation import display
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
                                    lambda tax: tax["celkem"], lambda tax: [])


def row_value(value):
    if isinstance(value, dict):
        return f"{value['citatel']}/{value['jmenovatel']}"
    return display(value)


def totals(part):
    return (f"{display(part['celkem'])} Kč, z toho pozemky {display(part['pozemky'])} Kč, "
            f"stavby a jednotky {display(part['stavby'])} Kč")


def lines(tax):
    """Dan, listy s radky priznani, uplatnena osvobozeni a nemovitosti mimo listy."""
    yield f"Daň {totals(tax)}"
    for part in tax["kraje"]:
        indent = "  " if part["kraj"] else ""
        if part["kraj"]:
            yield f"{part['kraj']} · {totals(part)}"
        yield from (f"{indent}Nejnižší daň za podíl {display(part[kind])} Kč · {LABELS[kind]}" for kind in part["nejnizsiDan"])
        yield from (indent + line for line in duties(part))
    for sheet in tax["listy"]:
        yield (f"List {sheet['pismeno']} · {sheet['predmet']} · {sheet['uzemi']} · {', '.join(sheet['nemovitosti'])}  "
               f"daň {display(sheet['dan'])} Kč")
        yield "  " + "  ".join(f"ř. {number} {row_value(value)}" for number, value in sorted(sheet["radky"].items()))
    for relief in tax["osvobozeni"]:
        state = "" if relief["trva"] else ", letos neplatí"
        last = f", poslední rok {relief['posledniRok']}" if "posledniRok" in relief else ""
        claim = ", uplatněte ho v přiznání" if relief["uplatnitVPriznani"] and relief["trva"] else ""
        yield f"Osvobození {relief['id']} podle písmene {relief['pismeno']}){last}{state}{claim}"
    yield from (f"Mimo přiznání {entry['id']} · {entry['duvod']}" for entry in tax["mimoListy"])


def text(result):
    return "\n\n".join("\n".join([tax["nazev"], *lines(tax)]) for tax in result["varianty"])
