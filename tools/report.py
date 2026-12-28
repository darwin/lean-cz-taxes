#!/usr/bin/env python3
from pathlib import Path
import sys

import matrix_report
import review
from cli_help import CliParser
from model_cli import annual_only, build_receipt, expand_scenarios, read_with_document, with_quotes
from presentation import money
from progress import silent, track
from report_html import html
from report_sections import citation, sections
from reserves import reserves


def markdown(year, parts, outcome=None):
    lines = [f"# Srovnání variant za rok {year}", ""]
    for block in matrix_report.markdown(outcome) if outcome else ():
        lines += [block, ""]
    for part in parts.sections:
        lines += [f"## {part.title}", ""]
        lines += [(f"{i}. " if part.numbered else "- ") + item for i, item in enumerate(part.items, 1)]
        lines.append("")
    return "\n".join(lines)


def render(receipt, parts, as_html, outcome=None):
    return html(receipt, parts, outcome) if as_html else markdown(receipt["rok"], parts, outcome)


def build(source, purpose="auto", strict=False):
    """Doklad, hranice se zmenou za nimi a oddily zpravy pro zadany soubor variant."""
    data, document = read_with_document(source)
    annual_only(data)
    computed, quotes = with_quotes(data)
    control = review.annual(computed, purpose)
    if document:
        review.annotate(control, document.notes())
    if strict:
        review.require(control)
    return build_data(computed, quotes, control, notes=document.notes() if document else None)


def build_data(computed, quotes, control, notify=silent, notes=None, outcome=None):
    options, scenarios = expand_scenarios(computed["vstup"], computed)
    notify("Připravuji doklad")
    receipt = build_receipt(computed, quotes, notes)
    receipt.update(kontrola=control, vstup=computed["vstup"], podklady=notes,
                   pokryti=review.annual(computed, "odvody"))
    people = [[] for _ in scenarios]
    for item, record in zip(control["polozky"], computed["varianty"]):
        people[item["oddil"]].append(record)
    limits = []
    # Hledani za hranici vyzaduje desitky vypoctu na variantu, u vsech kombinaci pruzkumu by trvalo i minuty.
    focus = outcome.focus() if outcome else ()
    chosen = [i for i, scenario in enumerate(scenarios) if not outcome or scenario["nazev"] in focus]
    for i in track(chosen, "Hledám hranice", notify):
        limits.extend(reserves(options, scenarios[i], assessed=people[i]))
    notify("Sestavuji zprávu")
    return receipt, limits, sections(receipt, limits, outcome)


def main():
    parser = CliParser(description="Sestavit zprávu s výsledky, rozdíly variant, pravidly a nejbližšími hranicemi.",
                       epilog="Podrobnosti najdete v doc/nastroje.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="roční scénář v Markdownu nebo JSON")
    parser.add_argument("--html", action="store_true", help="HTML místo Markdownu")
    review.add_options(parser)
    args = parser.parse_args()
    receipt, _, parts = build(args.soubor, args.ucel, args.strict)
    print(render(receipt, parts, args.html), end="")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, IndexError, TypeError, ArithmeticError) as error:
        sys.exit(f"Zprávu nelze sestavit: {error}")
