#!/usr/bin/env python3
from pathlib import Path
import sys

from cli_help import CliParser, decimal_amount
from model_cli import money_json, read_scenarios
from scenario_names import field_path
from scan import AMOUNTS, Series, metric, plain, reached


def seek(options, scenarios, path, amount, target, lo, hi, variant=0, against=None, at_most=False, step=1000, cash="auto"):
    """Souvisle intervaly hodnot pole, na kterych castka cile dosahne, s hodnotami na obou stranach hranic."""
    series = Series(options, scenarios, path, cash)
    value = metric(series, variant, amount, against)
    intervals = reached(series, value, target, lo, hi, step, at_most)

    def point(x):
        series.load([x])
        return {"pole": x, "castka": plain(value(x))}
    found = []
    for first, last in intervals:
        item = {"od": point(first), "do": point(last)}
        if first > lo:
            item["pred"] = point(first - 1)
        if last < hi:
            item["za"] = point(last + 1)
        found.append(item)
    series.load([lo, hi])
    return {"rok": options["rok"], "varianta": series.names[variant], "pole": path, "castka": amount,
            "proti": None if against is None else series.names[against],
            "cil": target, "podminka": "nejvyse" if at_most else "alespon", "rozsah": [point(lo), point(hi)],
            "pruchod": series.coverage(lo, hi), "krok": step, "intervaly": found}


def main():
    parser = CliParser(description="Najít hodnoty vstupního pole, při kterých výsledek dosáhne cíle.",
                       epilog="Podrobnosti najdete v doc/nastroje.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="roční scénář v Markdownu nebo JSON")
    parser.add_argument("--varianta", type=int, default=1, help="pořadí vstupní varianty od 1")
    parser.add_argument("--proti", type=int, help="pořadí varianty, jejíž částka se odečte")
    parser.add_argument("--pole", type=field_path, required=True, help="např. osvc.zivnost")
    parser.add_argument("--castka", choices=AMOUNTS, default="tokPoOdvodech",
                        help="sledovaná částka, výchozí je to, co zbude po odvodech")
    parser.add_argument("--cil", type=decimal_amount, required=True, help="cílová částka v Kč")
    parser.add_argument("--nejvyse", action="store_true", help="hledat hodnoty, při kterých částka cíl nepřekročí")
    parser.add_scan_range()
    parser.add_cash_option()
    args = parser.parse_args()
    if not 0 <= args.od < args.do or args.krok < 1:
        parser.error("rozsah musí být neprázdný a krok kladný")
    options, scenarios = read_scenarios(args.soubor)
    for index in (args.varianta, args.proti):
        if index is not None and not 1 <= index <= len(scenarios):
            parser.error("pořadí označuje neexistující variantu")
    result = seek(options, scenarios, args.pole, args.castka, plain(args.cil), args.od, args.do,
                  args.varianta - 1, None if args.proti is None else args.proti - 1, args.nejvyse, args.krok, args.tok)
    print(money_json(result))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, IndexError, TypeError, ArithmeticError) as error:
        sys.exit(f"Cíl nelze dohledat: {error}")
