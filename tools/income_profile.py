#!/usr/bin/env python3
"""Projde rozsah jednoho pole a vypise useky se sazbou odvodu, skoky castek a body, kde se varianty protnou."""

import argparse
import csv
from pathlib import Path
import sys

from model_cli import money_json, read_scenarios, single_person_batch
from scan import TOLERANCE, Series, breakpoints, jumps, metric, plain, reached, segments


def profile(options, scenarios, path, lo, hi, step=1000, cash="auto", tolerance=TOLERANCE):
    series = Series(options, scenarios, path, cash)
    assessed = single_person_batch(dict(options, varianty=scenarios))["varianty"]
    variants = []
    values = []
    for i, person in enumerate(assessed):
        charges = metric(series, i, "odvody")
        flow = metric(series, i, "tokPoOdvodech") if person["castky"]["tokPoOdvodech"] is not None else None
        values += [charges] + ([flow] if flow else [])
    points = breakpoints(series, values, lo, hi, step, tolerance)
    for i, person in enumerate(assessed):
        charges = metric(series, i, "odvody")
        flow = metric(series, i, "tokPoOdvodech") if person["castky"]["tokPoOdvodech"] is not None else None
        parts = []
        for part in segments(points, charges, tolerance):
            item = {"od": part["od"], "do": part["do"], "odvodyOd": part["zacatek"], "odvodyDo": part["konec"],
                    "skok": part["skok"], "sazba": part["sazba"]}
            if flow:
                item.update(tokOd=plain(flow(part["od"])), tokDo=plain(flow(part["do"])))
            parts.append(item)
        steps = {}
        for value, key in ((charges, "odvody"), (flow, "tokPoOdvodech")):
            for before, after, change in jumps(points, value, tolerance) if value else []:
                steps.setdefault((before, after), {"pred": before, "po": after})[key] = plain(change)
        for pair, item in steps.items():
            before, after = (series.status[x][i] for x in pair)
            flipped = sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))
            item["hranice"] = [series.boundary(pair[1] if name in after else pair[0], i, name)
                               for name in flipped]
        ordered = [steps[pair] for pair in sorted(steps)]
        variants.append({"nazev": person["nazev"], "useky": parts, "skoky": ordered,
                         "poklesyToku": [s for s in ordered if s.get("tokPoOdvodech", 0) < 0]})
    intersections = []
    for i in range(len(scenarios)):
        for j in range(i + 1, len(scenarios)):
            dearer = reached(series, metric(series, i, "odvody", j), 1, lo, hi, step, False, tolerance)
            for first, last in dearer:
                if first > lo:
                    intersections.append({"pred": first - 1, "od": first, "drazsi": assessed[i]["nazev"], "levnejsi": assessed[j]["nazev"]})
                if last < hi:
                    intersections.append({"pred": last, "od": last + 1, "drazsi": assessed[j]["nazev"], "levnejsi": assessed[i]["nazev"],
                                          "shoda": series.at(last + 1)[i]["odvody"] == series.at(last + 1)[j]["odvody"]})
    return {"rok": options["rok"], "pole": path, "od": lo, "do": hi, "tolerance": tolerance, "varianty": variants,
            "pruchod": series.coverage(lo, hi), "krok": step,
            "pruseciky": sorted(intersections, key=lambda item: item["od"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("soubor", type=Path)
    parser.add_argument("--varianta", type=int, action="append", help="pořadí vstupní varianty od 1, lze opakovat")
    parser.add_argument("--pole", required=True, help="např. osvc.zivnost")
    parser.add_argument("--od", type=int, default=0)
    parser.add_argument("--do", type=int, required=True)
    parser.add_argument("--krok", type=int, default=1000)
    parser.add_argument("--tok", choices=("auto", "prijato", "zaplaceno", "beze-zmeny"), default="auto")
    parser.add_argument("--csv", action="store_true", help="úseky jako CSV místo JSON")
    args = parser.parse_args()
    if not 0 <= args.od < args.do or args.krok < 1:
        parser.error("rozsah musí být neprázdný a krok kladný")
    options, scenarios = read_scenarios(args.soubor)
    if args.varianta:
        if not all(1 <= index <= len(scenarios) for index in args.varianta):
            parser.error("--varianta označuje neexistující variantu")
        scenarios = [scenarios[index - 1] for index in args.varianta]
    result = profile(options, scenarios, args.pole, args.od, args.do, args.krok, args.tok)
    if args.csv:
        if result["pruchod"] == "priblizny":
            print("Přibližný průchod může minout krátké úseky. Pro úplný průchod použijte --krok 1.", file=sys.stderr)
        columns = ["varianta", "od", "do", "odvodyOd", "odvodyDo", "tokOd", "tokDo", "skok", "sazba"]
        writer = csv.DictWriter(sys.stdout, columns, lineterminator="\n")
        writer.writeheader()
        for variant in result["varianty"]:
            for part in variant["useky"]:
                writer.writerow(dict(part, varianta=variant["nazev"], skok="ano" if part["skok"] else "ne"))
    else:
        print(money_json(result))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, IndexError, TypeError, ArithmeticError) as error:
        sys.exit(f"Průběh nelze spočítat: {error}")
