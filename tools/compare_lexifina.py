#!/usr/bin/env python3
"""Porovna synteticke ceske pripady za rok 2026 pres CLI obou modelu."""

import argparse
from dataclasses import dataclass, field
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from test_cli import DPFO, ROOT, amount, table_lines


ORDINARY = (
    ("dilci zaklad § 7", "seProfit_dilciZaklad7"),
    ("zaklad dane § 5", "taxBase_zakladDane"),
    ("nezdanitelne casti § 15", "deductions_nezdanitelneCasti15"),
    ("zaklad zaokr. § 16/2", "roundedBase16"),
    ("dan § 16", "tax16"),
    ("uplatnene slevy § 35ba", "slevy35ba"),
    ("uplatnena sleva na dite", "childSleva35c"),
    ("rocni narok na bonus", "bonus35c"),
    ("dan poplatnika § 16ab", "pitBeforeBonus"),
)
SELF_EMPLOYED = ORDINARY + (
    ("duchodove: pojistne OSVC § 7/1", "social_socialniPojisteni"),
    ("zdravotni: pojistne OSVC § 2", "health_zdravotniPojisteni"),
)
FLAT_TAX = (
    ("pausalni: pasmo pausalni dane § 7a/6", "pausalBand"),
    ("pausalni: pausalni dan § 7a/6", "pit"),
    ("pausalni: duchodove pojistne § 5b/3", "social_socialniPojisteni"),
    ("pausalni: zdravotni pojistne § 3a/5", "health_zdravotniPojisteni"),
)


@dataclass
class Case:
    name: str
    variant: dict
    adult: dict
    household: dict = field(default_factory=dict)
    rows: tuple = ORDINARY
    differences: dict = field(default_factory=dict)
    disposals: tuple = ()
    wages_only: str = ""

    def global_input(self):
        household = {"id": self.name, "country": "CZ", "year": 2026, "married": False,
                     "adults": [{"age": 40, **self.adult}], "children": [], **self.household}
        return {"schema": "global/2.0", "kind": "household", "entity": "household",
                "country": "CZ", "year": 2026, "id": self.name,
                "household": household, "disposals": self.disposals}


# Pro kazdou sazbu jsou meze prvni a posledni trzba s rozdilnou ucasti ve srovnavane revizi.
PARTICIPATION_WINDOWS = (
    (80, "remeslo", 587601, 587604),
    (60, "zivnost", 293801, 293802),
    (40, "jine", 195867, 195868),
    (30, "najemObchodni", 167886, 167887),
)


def boundary_cases():
    for rate, activity, first, last in PARTICIPATION_WINDOWS:
        for receipts in range(first - 3, last + 4):
            profit = Decimal(receipts) * (100 - rate) / 100
            external = receipts - receipts * rate // 100
            differences = {"seProfit_dilciZaklad7": (profit, external)} if profit != external else {}
            if first <= receipts <= last:
                differences["social_socialniPojisteni"] = (0, 18877)
            yield Case(f"hranice-{rate}-{receipts}", {"zamestnani": 600000, "osvc": {activity: receipts},
                       "pojistne": {"duchodoveVedlejsiMesicu": 12}},
                       {"wages": 600000, "czSelfReceipts": receipts, "czExpenseRate": rate},
                       rows=(SELF_EMPLOYED[0], SELF_EMPLOYED[-2]), wages_only="mzda-600000", differences=differences)


def cases():
    for wage in (205699, 205700, 600000, 1762812, *range(1762897, 1762904), 2000000):
        yield Case(f"mzda-{wage}", {"zamestnani": wage}, {"wages": wage})
    for wage in range(134397, 134404):
        yield Case(f"bonus-{wage}", {"zamestnani": wage, "osobni": {"deti": [False, False]}},
                   {"wages": wage}, {"children": [{"age": 8}, {"age": 5}]})
    yield Case("dar-10000", {"zamestnani": 600000, "odpocty": {"dary": 10000}},
               {"wages": 600000}, {"charitable": 10000})
    yield Case("dar-300000", {"zamestnani": 1000000, "odpocty": {"dary": 300000}},
               {"wages": 1000000}, {"charitable": 300000}, differences={
                   "deductions_nezdanitelneCasti15": (300000, 150000),
                   "roundedBase16": (700000, 850000), "tax16": (105000, 127500),
                   "pitBeforeBonus": (74160, 96660)})
    yield Case("najem-1", {"zamestnani": 300099, "najem": {"prijmy": 1}},
               {"wages": 300099}, {"rentalIncome": 1}, differences={
                   "taxBase_zakladDane": (Decimal("300099.7"), 300100),
                   "roundedBase16": (300000, 300100), "tax16": (45000, 45015),
                   "pitBeforeBonus": (14160, 14175)})

    insurance = {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12}
    for profit in (373941, 373953, 587604, 587605):
        business = {"zivnost": profit, "vydaje": "skutecne", "skutecneVydaje": 0}
        yield Case(f"zisk-{profit}", {"osvc": business, "pojistne": insurance},
                   {"selfEmployment": profit}, rows=SELF_EMPLOYED)
    yield Case("zivnost-60", {"osvc": {"zivnost": 1500000}, "pojistne": insurance},
               {"czSelfReceipts": 1500000, "czExpenseRate": 60}, rows=SELF_EMPLOYED)

    secondary = {"duchodoveVedlejsiMesicu": 12, "zdravotniMinimumMesicu": 0}
    for profit in (117520, 117521):
        business = {"zivnost": profit, "vydaje": "skutecne", "skutecneVydaje": 0}
        yield Case(f"vedlejsi-{profit}", {"zamestnani": 600000, "osvc": business, "pojistne": secondary},
                   {"wages": 600000, "selfEmployment": profit}, rows=SELF_EMPLOYED, wages_only="mzda-600000")
    yield Case("vedlejsi-pausal-60", {"zamestnani": 600000, "osvc": {"zivnost": 293801}, "pojistne": secondary},
               {"wages": 600000, "czSelfReceipts": 293801, "czExpenseRate": 60},
               rows=SELF_EMPLOYED, wages_only="mzda-600000", differences={
                   "seProfit_dilciZaklad7": (Decimal("117520.4"), 117521),
                   "taxBase_zakladDane": (Decimal("717520.4"), 717521),
                   "social_socialniPojisteni": (0, 18877)})
    yield from boundary_cases()
    for band, receipts, activity, rate in ((1, 1500000, "zivnost", 60), (2, 1500001, "zivnost", 60),
                                            (3, 2000000, "jine", 40)):
        yield Case(f"pasmo-{band}", {"osvc": {activity: receipts}, "pausalniRezim": {"pasmo": band}},
                   {"czRegime": "pausal", "czPausalBand": band, "czSelfReceipts": receipts,
                    "czExpenseRate": rate}, rows=FLAT_TAX)

    # dpfo prebira vysledek casoveho testu, czglobal dostane obe data kazdeho prodeje.
    for name, proceeds, sold, short in (("limit", 100000, "2026-03-16", True),
                                        ("vyroci", 100001, "2026-03-16", True),
                                        ("po-vyroci", 100001, "2026-03-17", False)):
        other = {"cpUhrn": proceeds, "cpPrijmy": proceeds if short else 0,
                 "cpNaklady": 80000 if short else 0}
        sale = {"person": 0, "kind": "listedShares", "proceeds": proceeds, "cost": 80000,
                "acquired": "2023-03-16", "date": sold}
        yield Case(f"akcie-{name}", {"zamestnani": 600000, "ostatni": other}, {"wages": 600000},
                   rows=(("dan poplatnika § 16ab", "1100"),), disposals=(sale,))


def local_table(samples):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "varianty.json"
        variants = [dict(case.variant, nazev=case.name) for case in samples]
        path.write_text(json.dumps({"varianty": variants}), encoding="utf-8")
        output = subprocess.check_output([DPFO, path], text=True, encoding="utf-8")
    rows = {}
    for line in table_lines(output):
        label, *cells = (cell.strip() for cell in line.split(" | "))
        if label in rows or len(cells) != len(samples):
            raise ValueError(f"Neplatný řádek dpfo {label!r}")
        rows[label] = cells
    if rows["Varianta"] != [f"{i}. {case.name}" for i, case in enumerate(samples, 1)]:
        raise ValueError("Nesouhlasí názvy nebo pořadí variant dpfo")
    return rows


def compare(samples, executable):
    rows = local_table(samples)
    lines = "".join(json.dumps(case.global_input()) + "\n" for case in samples)
    output = subprocess.check_output([executable, "--global"], input=lines, text=True, encoding="utf-8")
    results = [json.loads(line) for line in output.splitlines()]
    if [r["id"] for r in results] != [case.name for case in samples]:
        raise ValueError("Nesouhlasí počet, názvy nebo pořadí výsledků czglobal")
    results_by_name = {r["id"]: r for r in results}

    matching = known = unexpected = comparisons = 0
    for i, (case, result) in enumerate(zip(samples, results)):
        if (result["country"], result["currency"], str(result["taxYear"])) != ("CZ", "CZK", "2026"):
            raise ValueError(f"{case.name} má jiné období, zemi nebo měnu")
        person, = result["pit"]["detail"]["persons"]
        # Osobni pit uz odecetl bonus. § 16ab je v nasem modelu pred bonusem i pred § 38b.
        values = {**person, **result["byOecd"], "pitBeforeBonus": person["pit"] + person["bonus35c"]}
        if case.wages_only:
            # V obou variantach je stejna pojistena mzda nad minimem a soucet zakladu pod maximem.
            employee, = results_by_name[case.wages_only]["pit"]["detail"]["persons"]
            for key in ("social_socialniPojisteni", "health_zdravotniPojisteni"):
                values[key] -= employee[key]
        observed = {}
        for label, key in case.rows:
            local = amount(rows[label][i])
            external = values[key]
            if type(external) is not int:
                raise ValueError(f"{case.name} má nečíselný nebo neceločíselný výstup {key}")
            comparisons += 1
            if local != external:
                observed[key] = (local, external)
            if key in case.differences or local != external:
                print(f"{case.name} | {label} | dpfo {local} | Lexifina {external}")
        if case.name.startswith("hranice-") and observed:
            first = next(iter(observed))
            local_pension = amount(rows["duchodove: pojistne OSVC § 7/1"][i])
            print(f"{case.name} | první rozdíl {first} | rozdíl pojistného Lexifina − dpfo "
                  f"{values['social_socialniPojisteni'] - local_pension} Kč")
        if observed != case.differences:
            print(f"{case.name} vyžaduje revizi. Očekávané rozdíly {case.differences}", file=sys.stderr)
            unexpected += 1
        elif observed:
            known += 1
        else:
            matching += 1
    print(f"{len(samples)} scénářů, {comparisons} porovnání. "
          f"Úplná shoda {matching}, známé odchylky {known}, k revizi {unexpected}.")
    return int(unexpected > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lexifina", type=Path, help="kořen lokální kopie lexifina/lean-tax-models")
    args = parser.parse_args()
    project = args.lexifina.resolve() / "global/europe/cz/lean"
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip()
    print(f"Lexifina {revision}", flush=True)
    for directory, target in ((ROOT, "dpfo"), (project, "czglobal")):
        subprocess.run(["lake", "--log-level=error", "build", target], cwd=directory, check=True)
    return compare(list(cases()), project / ".lake/build/bin/czglobal")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, ArithmeticError, subprocess.CalledProcessError) as error:
        sys.exit(f"Porovnání selhalo. {error}")
