#!/usr/bin/env python3
from pathlib import Path
import sys

from cli_help import CliParser
from model_cli import differences, money_json, read_scenarios, run_model
from scan import Series, UnreachableBoundary, crossing, plain

KINDS = {"strop": "strop", "mez": "mez", "prah": "práh"}


def reserves(options, scenario, cash="auto", assessed=None):
    """Hranice kazdeho poplatnika varianty. Zmenu za hranici dohleda v prvnim poli, ktere velicinu meni."""
    if assessed is None:
        assessed = run_model(dict(options, varianty=[scenario]))["varianty"]
    result = []
    searched = {}
    for person in assessed:
        rows = []
        for boundary in person["hranice"]:
            row = dict(boundary)
            if len(assessed) == 1 and boundary["pole"]:
                path = boundary["pole"][0]
                if path not in searched:
                    series = Series(options, [scenario], path, cash)
                    series.record(series.start[0], assessed)
                    searched[path] = series
                series = searched[path]
                try:
                    found = crossing(series, 0, boundary)
                except UnreachableBoundary as error:
                    row["omezeni"] = str(error)
                    found = None
                if found:
                    before, after = found
                    start = series.start[0]
                    row.update(menenePole=path, pred=before, po=after,
                               zmenaPole=plain((after if start <= before else before) - start),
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
        lines.extend(f"  {b['id']} – {b['omezeni']}" for b in variant["hranice"] if "omezeni" in b)
        lines.append("")
    return "\n".join(lines)


def main():
    parser = CliParser(description="Změřit vzdálenost k zákonným hranicím a rozdíl částek po jejich překročení.",
                       epilog="Podrobnosti najdete v doc/nastroje.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="roční scénář v Markdownu nebo JSON")
    parser.add_argument("--varianta", type=int, help="pořadí vstupní varianty od 1")
    parser.add_cash_option()
    parser.add_argument("--json", action="store_true", help="strojový výstup místo tabulky")
    args = parser.parse_args()
    options, scenarios = read_scenarios(args.soubor)
    if args.varianta is not None:
        if not 1 <= args.varianta <= len(scenarios):
            parser.error("--varianta označuje neexistující variantu")
        scenarios = [scenarios[args.varianta - 1]]
    variants = [person for scenario in scenarios for person in reserves(options, scenario, args.tok)]
    if args.json:
        print(money_json({"rok": options["rok"], "varianty": variants}))
    else:
        print(table(variants), end="")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, IndexError, TypeError, ArithmeticError) as error:
        sys.exit(f"Rezervy nelze spočítat: {error}")
