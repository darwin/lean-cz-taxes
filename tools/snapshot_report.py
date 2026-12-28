"""Souhrn a vystupy porovnani snimku v JSON, prostem textu a terminalu."""

from model_cli import money_json
from presentation import numeric, signed
import years


STATUS = {"pridano": "přidáno", "odebrano": "odebráno"}


def comparison_summary(old, new, diff):
    """Zmenu dokladu oddelime od zmeny castek. U obou stran zachovame ucel a omezeni srovnani."""
    def side(snapshot):
        return {"verzeAlenky": snapshot["model"].get("verzeAlenky"), "kontrola": snapshot["vysledek"]["kontrola"]}

    counts = {key: len(items) for key, items in diff.items() if isinstance(items, list) and items}
    keys = ("rok", "nazev", "subjekt", "otazka", "id", "rezim", "stav", "castky", "platby")
    amounts = [{key: row[key] for key in keys if key in row} for row in diff["vysledky"]
               if "castky" in row or "platby" in row or "stav" in row]
    return {"schema": "cz-tax.snapshot-summary/1", "prepocet": diff["prepocet"],
            "shodaVstupu": diff["shodaVstupu"], "shodaVysledku": diff["shodaVysledku"],
            "pred": side(old), "po": side(new), "poctyZmen": counts, "castkyAPlatby": amounts,
            "nedostupne": diff.get("nedostupne", [])}


def introduction(diff):
    lines = ["Přepočet uloženého vstupu" if diff["prepocet"] else "Porovnání dvou snímků"]
    lines.append("Přeložený vstup se shoduje." if diff["shodaVstupu"] else "Přeložený vstup se změnil.")
    lines.append("Výsledek včetně dokladů se shoduje." if diff["shodaVysledku"]
                 else "Výsledek nebo doklad se změnil.")
    if diff.get("nedostupne"):
        lines.append("Přepočet nedostupný pro " + ", ".join(diff["nedostupne"]) + ". Doklad zůstává ve snímku.")
    elif diff["shodaVstupu"] and not diff["shodaVysledku"]:
        if any("castky" in v or "platby" in v for v in diff["vysledky"]):
            lines.append("Při stejném zadání se změnily částky nebo platby. Porovnejte níže uvedené řádky a pravidla.")
        else:
            lines.append("Částky i platby zůstaly stejné. Rozdíl je v podrobnostech výsledku nebo dokladu.")
    if diff["model"] and not diff["shodaVstupu"]:
        lines.append("Změnil se i model. Pro oddělení jeho vlivu přepočítejte původní snímek příkazem snimek porovnej bez druhého souboru.")
    if diff["podklady"] and diff["shodaVstupu"]:
        lines.append("Změnily se podklady, ale přeložené údaje zůstaly stejné.")

    return lines


def result_label(row):
    name = f"{row['rok']} / {row['nazev']}"
    return f"{name} / {row['id']} / {row['rezim']}" if "rezim" in row else name


def amount_delta(entry):
    before, after = entry.get("pred"), entry.get("po")
    if type(before) is int and type(after) is int:
        return after - before
    return None


def details(diff):
    lines = []

    def show(item):
        def side(key):
            return money_json(item[key]) if key in item else "—"
        return f"{item['pole']}  {side('pred')} → {side('po')}"

    for entry in diff["model"]:
        lines.append("Model / " + show(entry))
    for entry in diff["vstupy"]:
        kind = "Vazba" if entry in diff.get("vazby", []) else "Vstup"
        lines.append(kind + " / " + show(entry))
    for entry in diff["udaje"]:
        lines.append("Původ a jistota / " + show(entry))
    for entry in diff["prehled"]:
        title = "Rozhodnutí" if entry["pole"].startswith(("zaver.", "rozhodnuti.", "skupiny.")) else "Přehled let"
        lines.append(title + " / " + show(entry))
    for entry in diff.get("podrobnosti", []):
        lines.append("Podrobnosti / " + show(entry))
    for section, label in (("podklady", "Podklady"), ("predpisy", "Znění předpisů"), ("pravidla", "Citace"),
                           ("vety", "Věty"), ("vyklady", "Výklady"), ("prenosy", "Přenosy mezi roky"),
                           ("kontrola", "Rozsah odpovědi")):
        if diff[section]:
            lines.append(label + "  " + ", ".join(item["pole"] for item in diff[section]))
    for v in diff["vysledky"]:
        status = STATUS.get(v.get("stav"))
        lines.append(result_label(v) + (f" ({status})" if status else ""))
        for section, title in (("castky", "Částky v Kč"), ("platby", "Platby"), ("radky", "Řádky"),
                               ("korekce", "Korekce"), ("deklarace", "Deklarace"), ("vyklady", "Výklady"),
                               ("pouziteVyklady", "Použité výklady"), ("vetev", "Větev")):
            for entry in v.get(section, []):
                change = ""
                if section == "castky" and (delta := amount_delta(entry)) is not None:
                    change = f" ({delta:+d} Kč)"
                lines.append(f"  {title} / {show(entry)}{change}")
    return lines


def explanation(diff):
    return "\n".join(introduction(diff) + details(diff))


def comparison(term, diff, detail):
    intro = introduction(diff)
    lines = [term.line(intro[0], "bold")]
    for message, key in zip(intro[1:3], ("shodaVstupu", "shodaVysledku")):
        lines.append(term.line(message, "ok" if diff[key] else "warn"))
    lines.extend(term.line(note, "warn") for note in intro[3:])
    blocks = ["\n".join(lines)]
    groups = {"vstupy": "Vstupní pole", "udaje": "Původ a jistota", "vysledky": "Výsledky osob",
              "prehled": "Přehled let", "prenosy": "Přenosy", "kontrola": "Rozsah odpovědi",
              "model": "Model", "podklady": "Podklady", "predpisy": "Znění předpisů",
              "pravidla": "Citace", "vety": "Věty", "vyklady": "Výklady", "podrobnosti": "Podrobnosti"}
    counts = [[title, str(len(diff[key]))] for key, title in groups.items() if diff.get(key)]
    if counts:
        blocks.append(term.table(["Oblast", "Změněné položky"], counts, right=(1,)))
    if detail:
        blocks.extend(term.line(line) for line in details(diff))
    else:
        for record in diff["vysledky"]:
            state = STATUS.get(record.get("stav"))
            blocks.append(term.line(result_label(record) + (f" · {state}" if state else ""), "bold"))
            if not state:
                rows = []
                for item in record.get("castky", []):
                    rows.append([years.AMOUNTS.get(item["pole"], item["pole"]),
                                 numeric(item.get("pred")), numeric(item.get("po")), signed(amount_delta(item))])
                if rows:
                    blocks.append(term.table(["Částka v Kč", "Před", "Po", "Rozdíl"], rows, right=(1, 2, 3), focus=3))
        if counts:
            blocks.append(term.line("Všechny změny zobrazí --detail.", "dim"))
    return "\n\n".join(blocks)
