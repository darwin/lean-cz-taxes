#!/usr/bin/env python3
"""Zakonne pojisteni odpovednosti zamestnavatele: sazebnik podle vyhlasky, zaklad ctvrtleti, prvni zamestnanec a naklad firmy."""

from fractions import Fraction
import json
from math import ceil
import unittest

from fixtures.scenario import ScenarioCase, spaced

import linked
import linked_years
from model_cli import ROOT, run_model
from scenario_catalog import load_catalog

ANNEX = ROOT / "sources/esbirka/sb-1993-125/2012-01-01.jsonl"
RATE = "CzLaw.UrazovePojisteni.Zamestnavatel."


def firm(insurance=None, year=2026, wages=None, **fields):
    subjects = {"pekarna": {"druh": "firma", "nazev": "Pekárna"}}
    data = {"pekarna": {"starsiZisk": 0, "vyplataZisku": 0} | fields}
    if insurance is not None:
        data["pekarna"]["urazovePojisteni"] = insurance
    if wages:
        data["pekarna"]["mzda"] = wages
    for who, wage in (wages or {}).items():
        months = [m for m, amount in enumerate(wage, 1) if amount] if isinstance(wage, list) else list(range(1, 13))
        subjects[who] = {"druh": "osoba", "nazev": who}
        data[who] = {"prohlaseniU": {"pekarna": months}}
    return {"druh": "propojeny", "rok": year, "subjekty": subjects, "varianty": [{"nazev": "A", "udaje": data}]}


def compute(*args, **options):
    return run_model(firm(*args, **options), "propojene")["varianty"][0]


def report(*args, **options):
    return compute(*args, **options)["firmy"]["pekarna"]["urazovePojisteni"]


def rates(codes):
    """Sazby mnoha kodu jednim behem, kazdy ma vlastni firmu."""
    subjects = {f"f{i}": {"druh": "firma", "nazev": code} for i, code in enumerate(codes)}
    data = {f"f{i}": {"starsiZisk": 0, "vyplataZisku": 0, "urazovePojisteni": {"okec": code}} for i, code in enumerate(codes)}
    result = run_model({"druh": "propojeny", "rok": 2026, "subjekty": subjects, "varianty": [{"nazev": "A", "udaje": data}]}, "propojene")
    firms = result["varianty"][0]["firmy"]
    return {code: Fraction(str(firms[f"f{i}"]["urazovePojisteni"]["sazbaPromile"])) for i, code in enumerate(codes)}


def premium(base, permille):
    return max(100, ceil(base * Fraction(str(permille)) / 1000))


def annex():
    """Skupiny a sazby primo z uredniho textu prilohy. Radek bez sazby pokracuje ve skupine predchoziho."""
    with ANNEX.open(encoding="utf-8") as file:
        table = next(r["text"] for r in map(json.loads, file) if r["type"] == "Tabulka")
    found, rate = {}, None
    for line in table.splitlines()[1:]:
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) > 2:
            rate = Fraction(cells[2].replace(",", "."))
        code = cells[0].split(" ")[0]
        if "-" in code:
            first, last = code.split("-")
            assert first[:-1] == last[:-1]
            found |= {first[:-1] + str(n): rate for n in range(int(first[-1]), int(last[-1]) + 1)}
        elif code:
            found[code] = rate
    return found


class RateTests(unittest.TestCase):
    def test_official_annex(self):
        """Kazda skupina prilohy ma v modelu svou sazbu, i kdyz ji zadame bez tecek nebo s doplnenymi nulami."""
        groups = annex()
        self.assertEqual((len(groups), len(set(groups.values()))), (101, 6))
        # Pod kodem 24.12 priloha jmenuje protektorovani pneumatik, ktere je v klasifikaci 25.12.
        groups["25.12"] = groups.pop("24.12")
        self.assertEqual(rates(list(groups)), groups)
        self.assertEqual(rates([code.replace(".", "").ljust(6, "0") for code in groups]),
                         {code.replace(".", "").ljust(6, "0"): rate for code, rate in groups.items()})

    def test_unlisted_and_exceptions(self):
        other, service, office = (Fraction(x) for x in ("5.6", "4.2", "2.8"))
        self.assertEqual(rates(["15.81", "52", "24.12", "92.53", "92.51", "75.24", "74.87"]),
                         {"15.81": other, "52": other, "24.12": other, "92.53": other, "92.51": office, "75.24": service,
                          "74.87": other})

    def test_catalog_choices(self):
        """Katalog nabizi prave sazby prilohy, model kazdou z nich prijme."""
        choices = load_catalog()["skupiny"]["urazovePojisteni"]["pole"]["sazbaPromile"]["hodnoty"]
        # Rizikove cinnosti a ostatni cinnosti maji v priloze radek bez kodu.
        self.assertEqual({Fraction(str(x)) for x in choices}, set(annex().values()) | {Fraction("5.6"), Fraction("10.5")})
        for rate in choices:
            with self.subTest(rate=rate):
                self.assertEqual(report({"sazbaPromile": rate})["sazbaPromile"], rate)

    def test_ambiguous_code(self):
        for code in ("15", "17.25", "27", "61.1", "74"):
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, "zadejte podrobnější kód"):
                rates([code])


class PremiumTests(unittest.TestCase):
    def test_joint_base(self):
        """Jedna platba z uhrnu zakladu vsech zamestnancu za predchozi ctvrtleti."""
        wages = {"dana": [40001] * 6 + [50000] * 6, "petr": 36001}
        result = report({"sazbaPromile": 5.6, "zakladMinulehoCtvrtleti": 210000}, wages=wages)
        bases = [210000, 3 * 76002, 3 * 76002, 3 * 86001]
        self.assertEqual([p["zaklad"] for p in result["platby"]], bases)
        self.assertEqual([p["castka"] for p in result["platby"]], [premium(base, 5.6) for base in bases])
        self.assertEqual(result["zaRok"], sum(p["castka"] for p in result["platby"]))
        self.assertEqual(result["zaklady"], [*bases[1:], 3 * 86001])

    def test_base_above_annual_cap(self):
        """Nad rocnim stropem se socialni pojistne neplati, pojisteni odpovednosti ano."""
        for year in (2020, 2026, 2027):
            with self.subTest(year=year):
                row = compute({"sazbaPromile": 4.2, "zakladMinulehoCtvrtleti": 1500000}, year=year, wages={"dana": 500000},
                              )["firmy"]["pekarna"]
                self.assertEqual([p["zaklad"] for p in row["urazovePojisteni"]["platby"]], [1500000] * 4)
                self.assertEqual([p["castka"] for p in row["urazovePojisteni"]["platby"]], [6300] * 4)
                self.assertEqual(row["mzdoveMesice"][11]["socialniFirmy"], 0)

    def test_minimum_and_zero_base(self):
        """Bez zakladu plati firma minimum, dokud nekoho zamestnava. Prah je u 100 Kc."""
        idle = report({"sazbaPromile": 2.8, "zakladMinulehoCtvrtleti": 0, "dalsiZamestnanci": [{"mesice": list(range(1, 13)), "zaklad": 0}]})
        self.assertEqual([p["castka"] for p in idle["platby"]], [100] * 4)
        for base, amount in ((35714, 100), (35715, 101), (71429, 201)):
            with self.subTest(base=base):
                self.assertEqual(report({"sazbaPromile": 2.8, "zakladMinulehoCtvrtleti": base, "dalsiZamestnanci": [
                    {"mesice": [1], "zaklad": 0}]})["platby"][0]["castka"], amount)

    def test_small_job_has_no_base(self):
        """Mzda pod rozhodnym prijmem nezaklada ucast na pojisteni, vztah samotny ano."""
        result = report({"sazbaPromile": 50.4, "novyZamestnavatel": True}, wages={"dana": 3000})
        self.assertEqual([(p["zaklad"], p["castka"]) for p in result["platby"]], [(0, 100)] * 4)

    def test_first_employee(self):
        """Prvni zaklad se pouzije zpetne i dopredu, obe platby maji stejny den."""
        result = report({"sazbaPromile": 5.6}, wages={"dana": [0] * 4 + [30000] * 8})
        self.assertEqual([(p["ctvrtleti"], p["zaklad"], p["splatnost"]["den"]) for p in result["platby"]],
                         [(2, 60000, "2026-07-31"), (3, 60000, "2026-07-31"), (4, 90000, "2026-10-31")])
        late = report({"sazbaPromile": 5.6}, wages={"dana": [0] * 11 + [30000]})
        self.assertEqual([(p["ctvrtleti"], p["zaklad"], p["splatnost"]["den"]) for p in late["platby"]], [(4, 30000, "2027-01-31")])

    def test_end_and_restart(self):
        """Za ctvrtleti bez zamestnance se neplati, po nem zacina firma znovu jako novy zamestnavatel."""
        result = report({"sazbaPromile": 7, "zakladMinulehoCtvrtleti": 90000}, wages={"dana": [30000] * 4 + [0] * 5 + [40000] * 3})
        self.assertEqual([(p["ctvrtleti"], p["zaklad"], p["splatnost"]["den"]) for p in result["platby"]],
                         [(1, 90000, "2026-01-31"), (2, 90000, "2026-04-30"), (4, 120000, "2027-01-31")])
        self.assertEqual(result["zaklady"], [90000, 30000, None, 120000])
        ended = report({"sazbaPromile": 7, "zakladMinulehoCtvrtleti": 90000})
        self.assertEqual((ended["platby"], ended["zaRok"]), ([], 0))

    def test_other_employees(self):
        """Dalsi zamestnanci rozsiri zaklad, neplacene volno udrzi pojisteni."""
        more = [{"mesice": [2, 3, 4], "zaklad": 20000}, {"mesice": [7], "zaklad": 0}]
        result = report({"sazbaPromile": 8.4, "zakladMinulehoCtvrtleti": 0, "dalsiZamestnanci": more},
                        wages={"dana": [30000] * 3 + [0] * 9})
        self.assertEqual(result["zaklady"], [130000, 20000, 0, None])
        self.assertEqual([p["castka"] for p in result["platby"]], [100, premium(130000, 8.4), premium(20000, 8.4)])

    def test_company_cost(self):
        """Sazba meni jen naklad a dan firmy, nikoli cistou mzdu ani mesicni odvody."""
        wages = {"dana": 40000, "petr": 30000}
        def run(insurance):
            return compute(insurance, wages=wages, vysledekPredMzdou=5000000)
        plain, low, high = run(None), *(run({"sazbaPromile": x, "zakladMinulehoCtvrtleti": 210000}) for x in (2.8, 50.4))
        for trial, rate in ((low, 2.8), (high, 50.4)):
            with self.subTest(rate=rate):
                self.assertEqual(trial["osoby"], plain["osoby"])
                row, base = trial["firmy"]["pekarna"], plain["firmy"]["pekarna"]
                self.assertEqual(row["urazovePojisteni"]["zaRok"], 4 * premium(210000, rate))
                self.assertEqual(row["naklad"] - base["naklad"], 4 * premium(210000, rate))
                self.assertEqual(row["zmenaNakladu"] - base["zmenaNakladu"], 4 * premium(210000, rate))
                self.assertEqual(row["mzdoveMesice"], base["mzdoveMesice"])
                self.assertLess(row["dan"], base["dan"])
        self.assertNotIn("urazovePojisteni", plain["firmy"]["pekarna"])
        booked = compute({"sazbaPromile": 2.8, "zakladMinulehoCtvrtleti": 210000}, wages=wages, vysledekPredMzdou=5000000,
                         zauctovaneMzdy=low["firmy"]["pekarna"]["naklad"])["firmy"]["pekarna"]
        self.assertEqual(booked["zmenaNakladu"], 0)

    def test_due_dates(self):
        """Terminy vraci tytez dny. Vyhlaska vikend neposouva."""
        payments = report({"sazbaPromile": 5.6, "zakladMinulehoCtvrtleti": 1}, wages={"dana": 40000})["platby"]
        shared = run_model({"rok": 2026}, "terminy")["urazovePojisteni"]
        self.assertEqual([p["splatnost"] | {"ctvrtleti": p["ctvrtleti"]} for p in payments], shared)
        for year in range(2020, 2028):
            self.assertEqual([x["den"] for x in run_model({"rok": year}, "terminy")["urazovePojisteni"]],
                             [f"{year}-{day}" for day in ("01-31", "04-30", "07-31", "10-31")])

    def test_errors(self):
        wages = {"dana": 40000}
        base = {"sazbaPromile": 5.6, "zakladMinulehoCtvrtleti": 0}
        for message, insurance in (
                ("zadejte buď okec, nebo sazbaPromile", {"zakladMinulehoCtvrtleti": 0}),
                ("zadejte buď okec, nebo sazbaPromile", base | {"okec": "55"}),
                ("vyhláška zná jen", base | {"sazbaPromile": 5.5}),
                ("očekávám kód OKEČ", {"okec": "5", "novyZamestnavatel": True}),
                ("očekávám kód OKEČ", {"okec": "pekárna", "novyZamestnavatel": True}),
                ("okec", {"okec": 15.81, "novyZamestnavatel": True}),
                ("součet základů za říjen až prosinec 2025", {"sazbaPromile": 5.6}),
                ("nový zaměstnavatel nemá", base | {"novyZamestnavatel": True}),
                ("mesice je povinné", base | {"dalsiZamestnanci": [{"zaklad": 0}]}),
                ("aspoň jeden měsíc", base | {"dalsiZamestnanci": [{"mesice": [], "zaklad": 0}]}),
                ("zaklad je povinné", base | {"dalsiZamestnanci": [{"mesice": [1]}]})):
            with self.subTest(message=message, insurance=insurance), self.assertRaisesRegex(ValueError, message):
                report(insurance, wages=wages)

    def test_years(self):
        """V rade let se zaklad IV. ctvrtleti prenese, vlastni udaj ma prednost."""
        def entry(year, insurance, wages):
            plan = firm(insurance, year=year, wages=wages)
            return {"rok": year, "varianta": plan["varianty"][0] | {"subjekty": plan["subjekty"]}}
        def second(first_wages, **given):
            data = {"druh": "propojeny", "roky": [
                entry(2026, {"sazbaPromile": 5.6, "novyZamestnavatel": True}, first_wages),
                entry(2027, {"sazbaPromile": 5.6} | given, {"dana": 40000})]}
            year = linked_years.calculate(data, "auto", [], False)["roky"][1]
            moved, = [c for c in year["prenosy"] if ".urazovePojisteni." in c["pole"]]
            payment = year["vysledek"]["varianty"][0]["firmy"]["pekarna"]["urazovePojisteni"]["platby"][0]
            return moved["pole"], moved["hodnota"], moved["stav"], payment["zaklad"], payment["splatnost"]["den"]
        prior, fresh = ("pekarna.urazovePojisteni." + key for key in ("zakladMinulehoCtvrtleti", "novyZamestnavatel"))
        regular = {"dana": [40000] * 9 + [50000] * 3}
        self.assertEqual(second(regular), (prior, 150000, "automaticky", 150000, "2027-01-31"))
        self.assertEqual(second(regular, zakladMinulehoCtvrtleti=170000), (prior, 170000, "zadano", 170000, "2027-01-31"))
        self.assertEqual(second({"dana": [40000] * 6 + [0] * 6}), (fresh, True, "automaticky", 120000, "2027-04-30"))

    def test_receipt(self):
        """Doklad cituje pouzitou sazbu a pravidla, vyklady kodu jen pri vyberu podle cinnosti."""
        for year in (2020, 2027):
            for insurance, coded in (({"okec": "55"}, True), ({"sazbaPromile": 4.2}, False)):
                with self.subTest(year=year, coded=coded):
                    data = firm(insurance | {"novyZamestnavatel": True}, year=year, wages={"dana": 40000})
                    result = linked.calculate(data, "dan", ["dana"], False, detailed=True)
                    self.assertIn("55 | Pohostinství a ubytování", result["pravidla"][RATE + "serviceRate"][0]["text"])
                    self.assertTrue({RATE + rule for rule in ("premium", "minimumPremium", "payment", "dueDay")} <= result["pravidla"].keys())
                    self.assertTrue({"accident.cap", "accident.rounding", "accident.due"} <= result["vyklady"].keys())
                    self.assertEqual({RATE + "rateOf" in result["pravidla"], "accident.hazardous" in result["vyklady"]}, {coded})
                    self.assertIn(RATE + "premium_minimum", result["vety"])


class ToolTests(ScenarioCase):
    def test_example(self):
        path = ROOT / "examples/scenare/odvody.md"
        data = json.loads(self.cli("spocitej", path, "--json"))
        first, second = (v["firmy"]["pekarna"] for v in data["varianty"])
        regular, higher = 3 * 100002, 3 * 116002
        self.assertEqual([p["zaklad"] for p in first["urazovePojisteni"]["platby"]], [290000, *[regular] * 3])
        self.assertEqual([p["zaklad"] for p in second["urazovePojisteni"]["platby"]], [290000, regular, regular, higher])
        self.assertEqual([p["castka"] for p in first["urazovePojisteni"]["platby"]], [1624, *[premium(regular, 5.6)] * 3])
        year = first["mzdoveOdvody"]["zaRok"]
        self.assertEqual(first["naklad"], year["cisteMzdy"] + year["celkem"] - year["zbyvaBonus"] + first["urazovePojisteni"]["zaRok"])
        shown = self.cli("spocitej", path)
        self.assertIn("pekarna · úrazové pojištění za rok 6 667 Kč · sazba 5,6 ‰", shown)
        self.assertNotIn("1. čtvrtletí", shown)
        detail = self.cli("spocitej", path, "--detail")
        self.assertIn("pekarna · 1. čtvrtletí · úrazové pojištění 1 624 Kč · ze základu 290 000 Kč · do 2026-01-31", detail)
        self.assertIn("úrazové pojištění 1 624 Kč", spaced(self.cli("zprava", path, "--html")))
        derived = data["varianty"][0]["odvozeno"]
        for target in ("firmy.pekarna.naklad", "firmy.pekarna.urazovePojisteni"):
            self.assertTrue({"pekarna.urazovePojisteni.okec", "pekarna.mzda.dana"} <= set(derived[target]))


if __name__ == "__main__":
    unittest.main()
