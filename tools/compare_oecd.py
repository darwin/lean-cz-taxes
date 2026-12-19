#!/usr/bin/env python3
"""Porovna ceske mzdove scenare OECD Taxing Wages za zvoleny rok prijmu s rocni dani, pojistnym a cistou mzdou modelu.

OECD pocita v halerich a nezaokrouhluje. Model zaokrouhluje zaklad dane na stovky dolu a pojistne kazdy mesic
nahoru. Rozdil proto musi lezet v mezich, ktere skript odvodi ze zaokrouhlovacich pravidel, a to u vsech bodu.
"""

import argparse
import csv
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import subprocess

from model_cli import ROOT, amount, variant_table


HOUSEHOLDS = ("S_C0", "S_C2", "C_C0", "C_C2")
# Osm standardnich domacnosti v DF_TW_COU, vcetne tri paru se dvema vydelky.
HOUSEHOLD_KEYS = {
    ("S_C0", "AW67", "_Z"), ("S_C0", "AW100", "_Z"), ("S_C0", "AW167", "_Z"),
    ("S_C2", "AW67", "_Z"), ("C_C2", "AW100", "NOEARN_UNEMP"),
    ("C_C0", "AW100", "AW67"), ("C_C2", "AW100", "AW67"), ("C_C2", "AW100", "AW100"),
}
WAGES = range(50, 251)
MEASURES = ("GWE", "IT_CG", "EESSC", "ERSSC", "NWE", "LC", "CB")
MONTHS = 12
# Sazby, ze kterych vychazi OECD: socialni pojistne zamestnance a zamestnavatele, zdravotni pojistne celkem.
EMPLOYEE_SOCIAL, EMPLOYER_SOCIAL, HEALTH = Fraction(71, 1000), Fraction(248, 1000), Fraction(135, 1000)
BASIC_RATE = Fraction(15, 100)


class Interval:
    """Uzavreny interval rozdilu OECD minus model v Kc."""

    def __init__(self, low, high):
        self.low, self.high = Fraction(low), Fraction(high)

    def __add__(self, other):
        return Interval(self.low + other.low, self.high + other.high)

    def __neg__(self):
        return Interval(-self.high, -self.low)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, factor):
        return Interval(self.low * factor, self.high * factor)

    def __contains__(self, value):
        return self.low <= value <= self.high

    def __str__(self):
        return f"{float(self.low):.2f} az {float(self.high):.2f} Kc"


# Mesicni mzda je dvanactina rocni mzdy OECD v celych Kc dolu, rocne tedy chybi mene nez 12 Kc.
SHORTFALL = Interval(0, MONTHS)
# Zaokrouhleni nahoru prida za mesic mene nez korunu.
UP = Interval(0, 1) * MONTHS
# Tretina zamestnance se pocita z celkoveho pojistneho zaokrouhleneho nahoru a sama se zaokrouhli nahoru.
EMPLOYEE_THIRD_UP = Interval(0, Fraction(1, 3) + 1) * MONTHS
BOUNDS = {
    # Model zaokrouhli zaklad na stovky dolu, dan je proto nizsi nejvyse o 15 % ze stovky.
    "IT_CG": Interval(0, 100) * BASIC_RATE,
    "EESSC": SHORTFALL * (EMPLOYEE_SOCIAL + HEALTH / 3) - UP - EMPLOYEE_THIRD_UP,
    # Zamestnavatel plati zbytek zdravotniho pojistneho po odecteni tretiny zamestnance.
    "ERSSC": SHORTFALL * (EMPLOYER_SOCIAL + HEALTH * 2 / 3) - UP - (UP - EMPLOYEE_THIRD_UP),
}
# Dan z rocni mzdy slozene z mesicnich mezd: k zaokrouhleni zakladu pribude chybejici cast mzdy.
MONTHLY_TAX = (SHORTFALL + Interval(0, 100)) * BASIC_RATE
BOUNDS["NWE"] = SHORTFALL - BOUNDS["EESSC"] - MONTHLY_TAX
BOUNDS["LC"] = SHORTFALL + BOUNDS["ERSSC"]


def rows(path, year):
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            if (row["REF_AREA"], row["TIME_PERIOD"], row["FREQ"], row["UNIT_MEASURE"]) != ("CZE", str(year), "A", "XDC"):
                continue
            if row["UNIT_MULT"] != "0":
                raise ValueError("Neočekávaná jednotka pozorování")
            value = Decimal(row["OBS_VALUE"])
            if not value.is_finite():
                raise ValueError("Neplatná hodnota pozorování")
            yield row, Fraction(value)


def observations(path, year):
    points = {}
    for row, value in rows(path, year):
        household, level, measure = row["HOUSEHOLD_TYPE"], row["INCOME_PRINCIPAL"], row["MEASURE"]
        if row["INCOME_SPOUSE"] != "_Z" or household not in HOUSEHOLDS or measure not in MEASURES:
            continue
        if not level.startswith("AW") or not level[2:].isdigit() or int(level[2:]) not in WAGES:
            continue
        key = household, int(level[2:]), measure
        if key in points or (measure == "GWE" and value < 0):
            raise ValueError(f"Duplicitní bod nebo neplatná hodnota {key}")
        points[key] = value
    for household in HOUSEHOLDS:
        for wage in WAGES:
            for measure in MEASURES:
                if (household, wage, measure) not in points:
                    raise ValueError(f"Rok {year} – chybí {measure} pro {household}, {wage} % průměrné mzdy")
    return points


def monthly_variant(name, gross, children):
    wage = int(gross / MONTHS)
    return {"nazev": name, "osobni": {"deti": children},
            "mzdyPoMesicich": [{"mesic": month, "hrubaMzda": wage} for month in range(1, MONTHS + 1)]}


def model_amounts(table, column):
    """Rocni castky jedne osoby z tabulky modelu ve stejnem cleneni jako OECD."""
    def cell(label):
        return Fraction(amount(table[label][column]))
    employee = cell("mzdy: socialni zamestnance") + cell("mzdy: zdravotni zamestnance")
    employer = cell("mzdy: pojistne zamestnavatele")
    tax = cell("dan poplatnika § 16ab") - cell("rocni narok na bonus")
    gross = cell("dilci zaklad § 6")
    return {"IT": tax, "EESSC": employee, "ERSSC": employer, "NWE": gross - employee - tax, "LC": gross + employer}


class Report:
    def __init__(self):
        self.outside = 0

    def check(self, label, measure, delta, bound, differences):
        if delta not in bound:
            print(f"{label} {measure}: rozdíl {float(delta):.2f} Kč mimo {bound}")
            self.outside += 1
        differences.setdefault(measure, []).append(delta)

    def summary(self, title, differences, bounds):
        for measure, values in differences.items():
            print(f"{title} {measure}: {len(values)} bodů, OECD minus model {float(min(values)):.2f} až "
                  f"{float(max(values)):.2f} Kč, mez {bounds[measure]}")


def compare(points, report, year):
    for household in HOUSEHOLDS:
        children = [False, False] if household.endswith("C2") else []
        annual = variant_table([{"nazev": f"{household} AW{w}", "zamestnani": int(points[household, w, "GWE"]),
                                 "osobni": {"deti": children}} for w in WAGES], year)
        monthly = variant_table([monthly_variant(f"{household} AW{w}", points[household, w, "GWE"], children)
                                 for w in WAGES], year)
        differences = {}
        for column, wage in enumerate(WAGES):
            label = f"{household} AW{wage}"

            def oecd(measure):
                return points[household, wage, measure]
            # OECD vykazuje odvedenou dan a pojistne se zapornym znamenkem.
            tax = Fraction(amount(annual["dan poplatnika § 16ab"][column]) - amount(annual["rocni narok na bonus"][column]))
            report.check(label, "IT_CG", -oecd("IT_CG") - tax, BOUNDS["IT_CG"], differences)
            model = model_amounts(monthly, column)
            report.check(label, "EESSC", -oecd("EESSC") - model["EESSC"], BOUNDS["EESSC"], differences)
            report.check(label, "ERSSC", -oecd("ERSSC") - model["ERSSC"], BOUNDS["ERSSC"], differences)
            # Cista mzda OECD obsahuje pridavek na dite, ktery model nepocita.
            report.check(label, "NWE", oecd("NWE") - oecd("CB") - model["NWE"], BOUNDS["NWE"], differences)
            report.check(label, "LC", oecd("LC") - model["LC"], BOUNDS["LC"], differences)
        report.summary(household, differences, BOUNDS)


def household_observations(path, year):
    households = {}
    for row, value in rows(path, year):
        key = row["HOUSEHOLD_TYPE"], row["INCOME_PRINCIPAL"], row["INCOME_SPOUSE"]
        if row["MEASURE"] in households.setdefault(key, {}):
            raise ValueError(f"Duplicitní pozorování {key} {row['MEASURE']}")
        households[key][row["MEASURE"]] = value
    if missing := HOUSEHOLD_KEYS - households.keys():
        raise ValueError(f"Rok {year} – chybí domácnosti {sorted(missing)}")
    if extra := households.keys() - HOUSEHOLD_KEYS:
        raise ValueError(f"Rok {year} – neznámé domácnosti {sorted(extra)}")
    return households


def compare_households(households, report, year):
    """Kazdy vydelek je samostatna varianta. Zvyhodneni na deti uplatnuje hlavni vydelek, stejne jako u OECD."""
    wages = {level: values["GEBT"] for (household, level, spouse), values in households.items()
             if (household, spouse) == ("S_C0", "_Z")}
    keys = sorted(households)
    earners, variants = [], []
    for household, principal, spouse in keys:
        levels = [principal] + ([spouse] if spouse.startswith("AW") else [])
        if any(level not in wages for level in levels):
            raise ValueError(f"Chybí mzda jednotlivce pro {household} {principal} {spouse}")
        # OECD uvadi castky na sest desetinnych mist, soucet dvou mezd se proto muze lisit v poslednim miste.
        if abs(sum(wages[level] for level in levels) - households[household, principal, spouse]["GEBT"]) > Fraction(1, 100000):
            raise ValueError(f"Hrubé mzdy {household} {principal} {spouse} nedávají úhrn domácnosti")
        children = [False, False] if household.endswith("C2") else []
        earners.append(range(len(variants), len(variants) + len(levels)))
        variants += [monthly_variant(f"{household} {principal} {spouse} {i}", wages[level], children if i == 0 else [])
                     for i, level in enumerate(levels)]
    table = variant_table(variants, year)
    measures = {"CGITFP": ("IT", MONTHLY_TAX), "EECSSC": ("EESSC", BOUNDS["EESSC"]), "ERCSSC": ("ERSSC", BOUNDS["ERSSC"]),
                "THP": ("NWE", BOUNDS["NWE"]), "LC": ("LC", BOUNDS["LC"])}
    differences, bounds = {}, {}
    for key, columns in zip(keys, earners):
        people = [model_amounts(table, column) for column in columns]
        for measure, (field, bound) in measures.items():
            value = households[key][measure]
            # Cisty prijem domacnosti OECD obsahuje davky, ktere model nepocita.
            if measure == "THP":
                value -= households[key]["CTGG"]
            limit = bound * len(people)
            name = f"{measure} ({len(people)} výdělky)" if len(people) > 1 else measure
            bounds[name] = limit
            report.check(" ".join(key), name, value - sum(person[field] for person in people), limit, differences)
    report.summary("domácnosti", differences, bounds)
    return len(keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="rozklad mezd OECD (DF_TW_DECOMP) v českých korunách")
    parser.add_argument("--domacnosti", type=Path, help="tabulky domácností OECD (DF_TW_COU) v českých korunách")
    parser.add_argument("--rok", type=int, choices=(2025, 2026), default=2025, help="rok příjmů (výchozí 2025)")
    args = parser.parse_args()
    points = observations(args.csv, args.rok)
    households = household_observations(args.domacnosti, args.rok) if args.domacnosti else None
    subprocess.run(["lake", "build", "dpfo"], cwd=ROOT, check=True)
    report = Report()
    print(f"Rok příjmů {args.rok}, {len(HOUSEHOLDS) * len(WAGES)} mzdových scénářů")
    compare(points, report, args.rok)
    if households:
        count = compare_households(households, report, args.rok)
        print(f"domácnosti: {count} domácností")
    return int(report.outside != 0)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, ArithmeticError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
