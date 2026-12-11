#!/usr/bin/env python3
"""Porovna ceske mzdove scenare OECD Taxing Wages za rok 2025 s rocnim vypoctem DPFO."""

import argparse
import csv
from decimal import Decimal
from pathlib import Path
import subprocess

from test_cli import ROOT, amount, variant_table


HOUSEHOLDS = ("S_C0", "S_C2", "C_C0", "C_C2")
WAGES = range(50, 251)


def observations(path):
    pairs = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            if (row["REF_AREA"], row["TIME_PERIOD"], row["FREQ"], row["UNIT_MEASURE"], row["INCOME_SPOUSE"]) != (
                    "CZE", "2025", "A", "XDC", "_Z"):
                continue
            household, level, measure = row["HOUSEHOLD_TYPE"], row["INCOME_PRINCIPAL"], row["MEASURE"]
            if household not in HOUSEHOLDS or measure not in ("GWE", "IT_CG"):
                continue
            if not level.startswith("AW") or not level[2:].isdigit() or int(level[2:]) not in WAGES:
                continue
            key = household, int(level[2:]), measure
            if key in pairs or row["UNIT_MULT"] != "0":
                raise ValueError(f"Duplicitní bod nebo neočekávaná jednotka {key}")
            value = Decimal(row["OBS_VALUE"])
            if not value.is_finite() or (measure == "GWE" and value < 0):
                raise ValueError(f"Neplatná hodnota pro {key}")
            pairs[key] = value
    for household in HOUSEHOLDS:
        for wage in WAGES:
            for measure in ("GWE", "IT_CG"):
                if (household, wage, measure) not in pairs:
                    raise ValueError(f"Chybí {measure} pro {household}, {wage} % průměrné mzdy")
    return pairs


def compare(pairs):
    outside = 0
    for household in HOUSEHOLDS:
        children = [False, False] if household.endswith("C2") else []
        variants = [{"nazev": f"{household} AW{w}", "zamestnani": int(pairs[household, w, "GWE"]),
                     "osobni": {"deti": children}} for w in WAGES]
        rows = variant_table(variants, 2025)
        differences = []
        for wage, tax, bonus in zip(WAGES, rows["dan poplatnika § 16ab"], rows["rocni narok na bonus"]):
            # OECD vykazuje odvedenou dan se zapornym znamenkem. Model zaokrouhluje zaklad na stovky.
            delta = -pairs[household, wage, "IT_CG"] - (amount(tax) - amount(bonus))
            if not 0 <= delta < 15:
                print(f"{household} AW{wage}: rozdíl {delta} Kč")
                outside += 1
            differences.append(delta)
        print(f"{household}: {len(differences)} bodů, OECD minus model {min(differences):.2f} až {max(differences):.2f} Kč")
    return outside


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="export OECD se sloupci GWE a IT_CG v českých korunách")
    args = parser.parse_args()
    pairs = observations(args.csv)
    subprocess.run(["lake", "build", "dpfo"], cwd=ROOT, check=True)
    return int(compare(pairs) != 0)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, ArithmeticError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
