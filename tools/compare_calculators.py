# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#   "osvc-kalkulacka @ https://github.com/fertek/osvc-kalkulacka/archive/77b69f94a65b34ac4be6cd3647afde5dce7a4953.tar.gz",
#   "openfisca-czechia @ https://github.com/vlki/openfisca-czechia/archive/9ed947e8c008ecc9abdbdc0dfb43564a75746a02.tar.gz",
#   "openfisca-core==44.7.1",
#   "numpy==2.4.6",
# ]
# ///
"""Porovna oba rezimy korekci s osvc-kalkulacka a OpenFisca Czechia na syntetickych vstupech."""

from decimal import Decimal
import subprocess

from openfisca_core.simulations import SimulationBuilder
from openfisca_czechia import CountryTaxBenefitSystem
from osvc_kalkulacka.config import load_builtin_year_rules
from osvc_kalkulacka.core import compute, compute_insurance
from osvc_kalkulacka.models import Inputs, Section7Item

from model_cli import ROOT, amount, variant_table


def around(*bounds):
    return {bound + step for bound in bounds for step in (-1, 0, 1)}


def premiums(result):
    return {"zdravotni: pojistne OSVC § 2": result.zp_annual_due_czk,
            "duchodove: pojistne OSVC § 7/1": result.sp_annual_due_czk,
            "duchodove: ucast na pojisteni § 10": result.sp_required}


def business_cases(year, rules):
    # Prvni zisk nad minimem zakladu a nad minimem platby pro obe pojistna,
    # rozhodna castka, hranice vyssi sazby a prijmu pro bonus.
    minima, threshold, high, bonus = {
        2025: ((355528, 355530, 558685, 558697), 111736, 1676052, 124800),
        2026: ((373942, 373948, 587605, 587615), 117521, 1762812, 134400),
    }[year]
    for activity in ("primary", "secondary"):
        main = activity == "primary"
        insurance = ({"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12} if main else
                     {"duchodoveVedlejsiMesicu": 12, "zdravotniMinimumMesicu": 0})
        # Primo zadany zisk oddeli zaokrouhleni pojistneho od zaokrouhleni vydaju.
        boundaries = around(*minima) if main else around(threshold)
        for profit in sorted(set(range(0, 1000001, 100000)) | boundaries):
            result = compute_insurance(Inputs((), (), activity_type=activity), rules, profit)
            business = {"zivnost": profit, "vydaje": "skutecne", "skutecneVydaje": 0}
            variant = {"nazev": f"{activity}-zisk-{profit}", "osvc": business, "pojistne": insurance}
            rows = premiums(result)
            if main and profit == 0:
                variant["pojistne"] = {"duchodoveHlavniMesicu": 12, "duchodoveZalohy": {},
                                       "zdravotniZalohy": {"dosavadniZaloha": 0}}
                for month in range(1, 13):
                    rows[f"zdravotni: zaloha {month}"] = result.zp_min_monthly_advance_czk
                for period in result.sp_min_advance_periods:
                    for month in range(period.from_month, period.to_month + 1):
                        rows[f"duchodove: zaloha {month}"] = period.amount_czk
            yield variant, rows

        # U zivnosti nad 2 mil. je strop vydaju 1 200 000 Kc.
        if main:
            receipts = set(range(100000, 3100000, 100000))
            receipts |= around(2000000, 1200000 + high, 1200000 + (high // 100 + 1) * 100)
        else:
            receipts = around(threshold * 5 // 2, threshold * 5 // 2 - 1)
        for child, grid in ((False, receipts), (True, around(bonus) if main else ())):
            for gross in sorted(grid):
                item = Section7Item(gross, Decimal("0.60"))
                result = compute(Inputs((item,), (12,) if child else (), activity_type=activity), rules)
                tax = result.tax
                variant = {"nazev": f"{activity}-trzba-{gross}", "osvc": {"zivnost": gross},
                           "pojistne": insurance, "osobni": {"deti": [False] if child else []}}
                yield variant, {**premiums(result.insurance), "dilci zaklad § 7": tax.base_profit_czk,
                                "dan § 16": tax.tax_before_credits_czk,
                                "dan poplatnika § 16ab": tax.tax_final_czk,
                                "rocni narok na bonus": tax.bonus_to_pay_czk}


def employment_cases():
    period = "2026-10"
    people, homes, cases = {}, {}, []
    grids = {"hpp": set(range(10000, 210000, 10000)) | around(11200, 25200, 146900, 146901),
             "dpp": {5000, 10000, 15000, 30000} | around(11200, 12000),
             "dpc": around(4500)}
    for kind, grid in grids.items():
        for status in ("bez", "podpis", "dite"):
            signed, child = status != "bez", status == "dite"
            for gross in sorted(grid):
                name = f"{kind}-{status}-{gross}"
                job = {"mesic": 10, "prohlaseni": signed, "osobni": {"deti": [False] if child else []}}
                variant = {"nazev": name}
                if kind == "dpp":
                    variant["dpp"] = [dict(job, platce=1, odmeny=[gross])]
                else:
                    variant["mzdyPoMesicich"] = [dict(job, hrubaMzda=gross)]
                cases.append((variant, kind))
                people[name] = {
                    "hruby_prijem_ze_zamestnani_1": {period: gross},
                    "typ_pracovni_smlouvy_zamestnani_1": {period: kind},
                    "podepsane_prohlaseni_u_zamestnavatele": {period: "zamestnavatel_a" if signed else "zadny"},
                    "uplatnuje_danove_zvyhodneni_na_vyzivovane_deti": {period: child},
                    "vyjimka_z_minimalniho_zdravotniho_pojisteni": {period: True},
                }
                members = [name]
                if child:
                    members.append(name + "-dite")
                    people[members[-1]] = {"vek": {period: 4}, "je_nezaopatrene_dite": {period: True}}
                homes[name] = {"clenove": members}
    simulation = SimulationBuilder().build_from_entities(CountryTaxBenefitSystem(),
                                                         {"osoby": people, "domacnosti": homes})
    advance = simulation.calculate("zaloha_na_dan_z_prijmu_osoby", period)
    bonus = simulation.calculate("danovy_bonus_osoby", period)
    withheld = simulation.calculate("srazkova_dan_ze_zamestnani_1", period)
    insured = simulation.calculate("povinnost_odvodu_socialniho_pojisteni_ze_zamestnani_1", period)
    social = simulation.calculate("odvod_socialniho_pojisteni_zamestnance_ze_zamestnani_1", period)
    health = simulation.calculate("odvod_zdravotniho_pojisteni_zamestnance_ze_zamestnani_1", period)
    indexes = {name: i for i, name in enumerate(simulation.populations["osoba"].ids)}
    for variant, kind in cases:
        i = indexes[variant["nazev"]]
        # OpenFisca vykazuje bonus i se zapornym znamenkem v zaloze.
        tax = max(0, advance[i].item())
        if kind == "dpp":
            rows = {"DPP 1/10: ucast": insured[i].item(), "DPP 1/10: srazka": withheld[i].item(),
                    "DPP 1/10: zaloha": tax, "DPP 1/10: bonus": bonus[i].item()}
        else:
            rows = {"mzda 10: zaloha po slevach": tax, "mzda 10: bonus na dite": bonus[i].item(),
                    "mzda 10: srazka": withheld[i].item()}
            if kind == "hpp":
                rows["mzda 10: socialni zamestnance"] = social[i].item()
                rows["mzda 10: zdravotni zamestnance"] = health[i].item()
        yield variant, rows


def compare(source, year, cases, *, mode):
    variants, results = zip(*cases)
    table = variant_table(variants, year, mode=mode)
    differences = {}
    for column, (variant, rows) in enumerate(zip(variants, results)):
        for label, external in rows.items():
            cell = table[label][column]
            model = {"ano": True, "ne": False}[cell] if isinstance(external, bool) else amount(cell)
            if model != external:
                differences[year, variant["nazev"], label] = model, external
    print(f"{source} {year}: {len(variants)} případů, {sum(map(len, results))} hodnot, "
          f"{len(differences)} odchylek")
    return differences


# Zaokrouhleni procentnich vydaju. Vzdy dvojice (cisty model, osvc-kalkulacka).
KNOWN_WITHOUT_CORRECTIONS = {
    (2025, "primary-trzba-1999999", "dilci zaklad § 7"): (Decimal("799999.6"), 800000),
    (2025, "primary-trzba-1999999", "dan § 16"): (119985, 120000),
    (2025, "primary-trzba-1999999", "dan poplatnika § 16ab"): (89145, 89160),
    (2025, "primary-trzba-124799", "dilci zaklad § 7"): (Decimal("49919.6"), 49920),
    (2025, "primary-trzba-124801", "dilci zaklad § 7"): (Decimal("49920.4"), 49920),
    (2025, "secondary-trzba-279338", "dilci zaklad § 7"): (Decimal("111735.2"), 111735),
    (2025, "secondary-trzba-279339", "duchodove: pojistne OSVC § 7/1"): (0, 17948),
    (2025, "secondary-trzba-279339", "duchodove: ucast na pojisteni § 10"): (False, True),
    (2025, "secondary-trzba-279339", "dilci zaklad § 7"): (Decimal("111735.6"), 111736),
    (2025, "secondary-trzba-279341", "dilci zaklad § 7"): (Decimal("111736.4"), 111736),
    (2026, "primary-trzba-1999999", "dilci zaklad § 7"): (Decimal("799999.6"), 800000),
    (2026, "primary-trzba-1999999", "dan § 16"): (119985, 120000),
    (2026, "primary-trzba-1999999", "dan poplatnika § 16ab"): (89145, 89160),
    (2026, "primary-trzba-134399", "dilci zaklad § 7"): (Decimal("53759.6"), 53760),
    (2026, "primary-trzba-134401", "dilci zaklad § 7"): (Decimal("53760.4"), 53760),
    (2026, "secondary-trzba-293801", "dilci zaklad § 7"): (Decimal("117520.4"), 117520),
    (2026, "secondary-trzba-293802", "duchodove: pojistne OSVC § 7/1"): (0, 18877),
    (2026, "secondary-trzba-293802", "duchodove: ucast na pojisteni § 10"): (False, True),
    (2026, "secondary-trzba-293802", "dilci zaklad § 7"): (Decimal("117520.8"), 117521),
    (2026, "secondary-trzba-293803", "dilci zaklad § 7"): (Decimal("117521.2"), 117521),
}


def check(batches, *, mode, expected):
    differences = {}
    for source, year, cases in batches:
        differences.update(compare(source, year, cases, mode=mode))
    for key in sorted(differences.keys() | expected.keys()):
        if differences.get(key) != expected.get(key):
            print(f"{key} (model, kalkulačka) – očekáváno {expected.get(key, 'shoda')}, "
                  f"zjištěno {differences.get(key, 'shoda')}")
    return differences == expected


def main():
    subprocess.run(["lake", "build", "dpfo"], cwd=ROOT, check=True)
    rules = load_builtin_year_rules()
    # Oba rezimy porovname s tymiz vysledky vnejsich kalkulacek.
    batches = [("osvc-kalkulacka", year, list(business_cases(year, rules[year]))) for year in (2025, 2026)]
    batches.append(("OpenFisca Czechia", 2026, list(employment_cases())))
    print("S formulářovými korekcemi")
    forms_ok = check(batches, mode="formulare", expected={})
    print("Kontrola známých odchylek čistého modelu bez korekcí")
    clean_ok = check(batches, mode="zadne", expected=KNOWN_WITHOUT_CORRECTIONS)
    return int(not (forms_ok and clean_ok))


if __name__ == "__main__":
    raise SystemExit(main())
