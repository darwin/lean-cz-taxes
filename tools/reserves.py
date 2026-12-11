#!/usr/bin/env python3
"""Vypise zakonne hranice, ktere se tykaji varianty, s rezervou a se zmenou castek za hranici."""

import argparse
from pathlib import Path
import sys

from model_cli import differences, money_json, read_scenarios, run_model
from scan import Series, crossing, plain

KINDS = {"strop": "strop", "mez": "mez", "prah": "práh"}


def reserves(year, scenario, cash="auto"):
    """Hranice kazdeho poplatnika varianty. Zmenu za hranici dohleda po korune v prvnim poli, ktere velicinu meni."""
    assessed = run_model({"rok": year, "varianty": [scenario]})["varianty"]
    result = []
    searched = {}
    for person in assessed:
        rows = []
        for boundary in person["hranice"]:
            row = dict(boundary)
            if len(assessed) == 1 and boundary["pole"]:
                path = boundary["pole"][0]
                series = searched.setdefault(path, Series(year, [scenario], path, cash))
                found = crossing(series, 0, boundary)
                if found:
                    before, after = found
                    start = int(series.start[0])
                    row.update(menenePole=path, pred=before, po=after,
                               zmenaPole=(after if start <= before else before) - start,
                               rozdil={k: (None if v is None else plain(v))
                                       for k, v in differences(series.at(before)[0], series.at(after)[0]).items()})
            rows.append(row)
        result.append({"nazev": person["nazev"], "hranice": rows})
    return result


def amount(value):
    if value is None:
        return "-"
    text = f"{value:,.2f}" if value != int(value) else f"{int(value):,}"
    return text.replace(",", " ").replace(".", ",")


def table(variants):
    header = ["hranice", "ustanovení", "druh", "hodnota", "mez", "rezerva", "pole", "změna pole", "za hranicí: odvody", "za hranicí: tok"]
    lines = []
    for variant in variants:
        rows = [header]
        for b in variant["hranice"]:
            change = b.get("rozdil", {})
            rows.append([b["id"], b["ustanoveni"], KINDS[b["druh"]], amount(b["hodnota"]), amount(b["mez"]), amount(b["rezerva"]),
                         b.get("menenePole", "-"), amount(b.get("zmenaPole")), amount(change.get("odvody")),
                         amount(change.get("tokPoOdvodech"))])
        widths = [max(len(row[i]) for row in rows) for i in range(len(header))]
        lines.append(variant["nazev"])
        for row in rows:
            cells = [cell.ljust(w) if i in (0, 1, 2, 6) else cell.rjust(w) for i, (cell, w) in enumerate(zip(row, widths))]
            lines.append("  " + " | ".join(cells).rstrip())
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("soubor", type=Path)
    parser.add_argument("--varianta", type=int, help="pořadí vstupní varianty od 1")
    parser.add_argument("--tok", choices=("auto", "prijato", "zaplaceno", "beze-zmeny"), default="auto")
    parser.add_argument("--json", action="store_true", help="strojový výstup místo tabulky")
    args = parser.parse_args()
    data = read_scenarios(args.soubor)
    scenarios = data["varianty"]
    if args.varianta is not None:
        if not 1 <= args.varianta <= len(scenarios):
            parser.error("--varianta označuje neexistující variantu")
        scenarios = [scenarios[args.varianta - 1]]
    year = data.get("rok", 2026)
    variants = [person for scenario in scenarios for person in reserves(year, scenario, args.tok)]
    if args.json:
        print(money_json({"rok": year, "varianty": variants}))
    else:
        print(table(variants), end="")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, IndexError, TypeError, ArithmeticError) as error:
        sys.exit(f"Rezervy nelze spočítat: {error}")
