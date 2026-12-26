#!/usr/bin/env python3
"""Mesicni odvody zamestnavatele: poradi souctu a zaokrouhleni, pojistovny, bonusy, splatnosti a uhrady."""

from fractions import Fraction
import json
from math import ceil
import unittest

from fixtures.scenario import ScenarioCase, spaced

import linked
from model_cli import ROOT, run_model

CHILDREN = ("ema", "filip", "hugo")


def plan(wages, year=2026, insurers=None, paid=None, parent=None, **people):
    """Firma s mesicnimi mzdami. Rodic uplatni tri deti uz v mesicni zaloze."""
    subjects = {"pekarna": {"druh": "firma", "nazev": "Pekárna"}}
    data = {"pekarna": {"mzda": wages, "rozpisOdvodu": True, "starsiZisk": 0, "vyplataZisku": 0}}
    if paid is not None:
        data["pekarna"]["uhrazeneOdvody"] = paid
    for who, wage in wages.items():
        months = [m for m, amount in enumerate(wage, 1) if amount] if isinstance(wage, list) else list(range(1, 13))
        subjects[who] = {"druh": "osoba", "nazev": who}
        data[who] = {"prohlaseniU": {"pekarna": months}, "pojistovna": (insurers or {}).get(who, "vzp")} | people.get(who, {})
    if parent:
        data[parent]["detiUPlatce"] = True
        for child in CHILDREN:
            subjects[child] = {"druh": "osoba", "nazev": child}
            data[child] = {"pouzeEvidence": True}
        subjects["doma"] = {"druh": "domacnost", "nazev": "Doma"}
        data["doma"] = {"clenove": [parent, *CHILDREN], "deti": {
            child: {"rodice": [parent], "uplatnuje": parent, "poradi": i} for i, child in enumerate(CHILDREN, 1)}}
    return {"druh": "propojeny", "rok": year, "subjekty": subjects, "varianty": [{"nazev": "A", "udaje": data}]}


def compute(data):
    return run_model(data, "propojene")["varianty"][0]


def report(*args, **options):
    return compute(plan(*args, **options))["firmy"]["pekarna"]["mzdoveOdvody"]


def pick(result, kind, month, insurer=None):
    found = [p for p in result["platby"] if (p["druh"], p["mesic"], p.get("pojistovna")) == (kind, month, insurer)]
    assert len(found) == 1, (kind, month, insurer, found)
    return found[0]


def up(base, thousandths):
    return ceil(Fraction(base * thousandths, 1000))


def exact(value):
    return Fraction(value["citatel"], value["jmenovatel"]) if isinstance(value, dict) else Fraction(value)


class RemittanceTests(unittest.TestCase):
    def test_joint_rounding(self):
        """Pojistne firmy z uhrnu, pojistne zamestnancu a zdravotni za kazdeho zvlast."""
        result = report({"dana": 40001, "petr": 36001}, insurers={"petr": "cpzp"})
        social = pick(result, "socialni", 3)
        self.assertEqual(social["zaFirmu"], up(40001 + 36001, 248))
        self.assertEqual(up(40001, 248) + up(36001, 248) - social["zaFirmu"], 1)
        self.assertEqual(social["zeMzdy"], up(40001, 71) + up(36001, 71))
        self.assertEqual(social["castka"], social["zaFirmu"] + social["zeMzdy"])
        self.assertEqual([pick(result, "zdravotni", 3, k)["castka"] for k in ("vzp", "cpzp")], [up(40001, 135), up(36001, 135)])
        same = report({"dana": 40001, "petr": 36001})
        self.assertEqual(pick(same, "zdravotni", 3, "vzp")["castka"], up(40001, 135) + up(36001, 135))

    def test_shares(self):
        """Soucasti sazby daji s vyrovnanim presne pojistne pred slevami. Pred rokem 2024 zamestnanec neplati nemocenske."""
        for year, sickness in ((2020, 21), (2022, 21), (2023, 21), (2024, 27), (2025, 27), (2026, 27), (2027, 27)):
            with self.subTest(year=year):
                payment = pick(report({"dana": 40001, "petr": 36001}, year=year), "socialni", 5)
                shares = {k: exact(v) for k, v in payment["slozky"].items()}
                base = 40001 + 36001
                self.assertEqual([shares[k] * 1000 for k in ("nemocenske", "duchodove", "politikaZamestnanosti")],
                                 [base * sickness, base * 280, base * 12])
                self.assertGreaterEqual(shares["zaokrouhleni"], 0)
                self.assertEqual(sum(shares.values()), payment["castka"])

    def test_company_cost(self):
        """Naklad firmy se rozdeli na ciste mzdy a odvody. Bonus nad ramec zaloh plati firma ze sveho."""
        for year in range(2020, 2028):
            for parent in (None, "petr"):
                with self.subTest(year=year, parent=parent):
                    firm = compute(plan({"dana": 41003, "petr": [0, 0, *[23001] * 6, 33007, 33007, 3000, 0]}, year=year,
                                        parent=parent))["firmy"]["pekarna"]
                    total = firm["mzdoveOdvody"]["zaRok"]
                    self.assertEqual(firm["naklad"], total["cisteMzdy"] + total["celkem"] - total["zbyvaBonus"])
                    kinds = [total[k] for k in ("socialni", "zdravotni", "zalohy", "srazky") if k in total]
                    self.assertEqual(sum(kinds), total["celkem"])
                    self.assertEqual(sum(p["castka"] for p in firm["mzdoveOdvody"]["platby"]), total["celkem"])
                    months = firm["mzdoveMesice"]
                    self.assertEqual(sum(m["socialniFirmy"] + m["socialniLidi"] for m in months), total["socialni"])
                    self.assertEqual(sum(m["zdravotniFirmy"] + m["zdravotniLidi"] for m in months), total["zdravotni"])

    def test_single_employee(self):
        """OECD Taxing Wages: jednotlivec s prumernou mzdou, pojistne zamestnance 67 836 Kc a firmy 197 652 Kc."""
        result = report({"dana": 48728}, year=2025)
        premiums = [p for p in result["platby"] if p["druh"] in ("socialni", "zdravotni")]
        self.assertEqual((sum(p["zeMzdy"] for p in premiums), sum(p["zaFirmu"] for p in premiums)), (67836, 197652))
        self.assertNotIn("slevaFirmy", premiums[0])

    def test_insurer_change(self):
        result = report({"dana": 30000}, insurers={"dana": {"vzp": [1, 2, 3], "rbp": list(range(4, 13))}})
        self.assertEqual([p["pojistovna"] for p in result["platby"] if p["druh"] == "zdravotni"], ["vzp"] * 3 + ["rbp"] * 9)

    def test_bonus(self):
        """Bonus snizi odvod zaloh, zbytek dalsi odvody tehoz roku."""
        alone = report({"petr": 24000}, parent="petr")
        first, second = pick(alone, "zalohy", 1), pick(alone, "zalohy", 2)
        # 15 % z 24 000 Kc bez slevy 2 570 Kc dava 1 030 Kc, zvyhodneni na tri deti je 5 447 Kc mesicne.
        self.assertEqual([first[k] for k in ("srazeno", "bonusy", "prevedenyBonus", "castka", "zbyvaBonus")], [0, 4417, 0, 0, 4417])
        self.assertEqual((second["prevedenyBonus"], second["zbyvaBonus"]), (4417, 8834))
        self.assertEqual(alone["zaRok"]["zbyvaBonus"], 12 * 4417)
        joined = report({"petr": 24000, "dana": [0] * 6 + [90000] * 6}, parent="petr")
        july = pick(joined, "zalohy", 7)
        self.assertEqual((july["prevedenyBonus"], july["srazeno"], july["castka"]), (6 * 4417, 10930, 0))
        self.assertEqual(july["zbyvaBonus"], 7 * 4417 - 10930)
        paid = sum(p["castka"] for p in joined["platby"] if p["druh"] == "zalohy")
        self.assertEqual(paid - joined["zaRok"]["zbyvaBonus"], 6 * 10930 - 12 * 4417)

    def test_monthly_children_keep_annual_tax(self):
        data = plan({"petr": 24000}, parent="petr")
        monthly = compute(data)["osoby"]["petr"]
        del data["varianty"][0]["udaje"]["petr"]["detiUPlatce"]
        annual = compute(data)
        self.assertEqual([monthly[k] for k in ("danPoBonusu", "tokPoOdvodech")],
                         [annual["osoby"]["petr"][k] for k in ("danPoBonusu", "tokPoOdvodech")])
        self.assertEqual(pick(annual["firmy"]["pekarna"]["mzdoveOdvody"], "zalohy", 1)["srazeno"], 1030)

    def test_child_months(self):
        """Dite s narokem az od cervence nesmi snizit zalohu za cerven."""
        data = plan({"petr": 60000}, parent="petr")
        home = data["varianty"][0]["udaje"]["doma"]
        for child in ("filip", "hugo"):
            del home["deti"][child]
        before = [pick(compute(data)["firmy"]["pekarna"]["mzdoveOdvody"], "zalohy", m)["castka"] for m in (6, 7)]
        home["deti"]["ema"]["mesice"] = list(range(7, 13))
        after = [pick(compute(data)["firmy"]["pekarna"]["mzdoveOdvody"], "zalohy", m)["castka"] for m in (6, 7)]
        self.assertEqual((after[0] - before[0], after[1] - before[1]), (1267, 0))

    def test_small_income(self):
        """Dan z malych prijmu se do roku 2026 odvadi zvlast, od roku 2027 v uhrnu zaloh."""
        for year, kinds in ((2026, {"srazky"}), (2027, {"zalohy"})):
            result = report({"dana": 3000}, year=year, dana={"prohlaseniU": {}})
            taxes = [p for p in result["platby"] if p["druh"] in ("zalohy", "srazky")]
            self.assertEqual({p["druh"] for p in taxes}, kinds)
            self.assertEqual([p["castka"] for p in taxes], [450] * 12)
        self.assertNotIn("srazky", result["zaRok"])

    def test_discounts(self):
        """Sleva firmy z uhrnu, slevy zamestnancu jednotlive. Slozky rozepisuji pojistne pred slevami."""
        month = {"castka": 24001, "hodiny": {"tydne": 20, "odpracovano": 80}}
        claim = {"druh": "zaZamestnance", "duvod": "vek55", "platce": "pekarna", "od": "2026-01-01", "oznameno": "2026-01-05"}
        retired = {"druh": "starobniDuchodce", "platce": "pekarna", "od": "2026-01-01", "zadost": "2026-01-05"}
        result = report({"eva": month, "petr": month}, eva={"slevyPojistneho": [claim]}, petr={"slevyPojistneho": [claim, retired]})
        payment = pick(result, "socialni", 1)
        self.assertEqual((payment["slevaFirmy"], payment["slevaZamestnancu"]), (up(48002, 50), up(24001, 65)))
        self.assertEqual(sum(map(exact, payment["slozky"].values())), payment["castka"] + payment["slevaFirmy"] + payment["slevaZamestnancu"])

    def test_due_dates(self):
        result = report({"dana": 40000, "petr": 3000}, petr={"prohlaseniU": {}})
        dates = [pick(result, kind, 1, who)["splatnost"]["den"] for kind, who in
                 (("socialni", None), ("zdravotni", "vzp"), ("zalohy", None), ("srazky", None))]
        self.assertEqual(dates, ["2026-02-20", "2026-02-20", "2026-02-20", "2026-03-31"])
        shared = run_model({"rok": 2026}, "terminy")["mzdoveOdvody"]
        for payment in result["platby"]:
            due = dict(shared[payment["druh"]][payment["mesic"] - 1])
            del due["mesic"]
            self.assertEqual(payment["splatnost"], due)
        self.assertEqual(set(run_model({"rok": 2027}, "terminy")["mzdoveOdvody"]), {"socialni", "zdravotni", "zalohy", "sporeni"})

    def test_paid(self):
        paid = [{"druh": "socialni", "mesic": 1, "castka": 10000}, {"druh": "socialni", "mesic": 1, "castka": 2761},
                {"druh": "zdravotni", "mesic": 2, "castka": 5000, "pojistovna": "vzp"},
                {"druh": "zdravotni", "mesic": 2, "castka": 400, "pojistovna": "ozp"}]
        result = report({"dana": 40000}, paid=paid)
        january = pick(result, "socialni", 1)
        self.assertEqual((january["castka"], january["uhrazeno"], january["rozdil"]), (12760, 12761, 1))
        self.assertEqual([pick(result, "zdravotni", 2, k)["rozdil"] for k in ("vzp", "ozp")], [-400, 400])
        self.assertEqual(pick(result, "zdravotni", 2, "ozp")["castka"], 0)
        self.assertNotIn("rozdil", pick(result, "socialni", 2))
        self.assertEqual(result["zaRok"]["uhrazeno"], 18161)

    def test_errors(self):
        wages = {"dana": 40000}
        social = {"druh": "socialni", "mesic": 1, "castka": 1}
        for message, options in (
                ("chybí zdravotní pojišťovna v měsíci 7", dict(insurers={"dana": {"vzp": list(range(1, 7))}})),
                ("dvě pojišťovny v měsíci 6", dict(insurers={"dana": {"vzp": list(range(1, 7)), "ozp": list(range(6, 13))}})),
                ("očekávám vzp, vozp", dict(insurers={"dana": "VZP"})),
                ("druh: očekávám", dict(paid=[social | {"druh": "dan"}])),
                ("mesic musí být měsíc", dict(paid=[social | {"mesic": 13}])),
                ("patří jen ke zdravotnímu", dict(paid=[social | {"pojistovna": "vzp"}])),
                ("pojistovna", dict(paid=[social | {"druh": "zdravotni"}])),
                ("od roku 2027", dict(year=2027, paid=[social | {"druh": "srazky"}]))):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                report(wages, **options)
        data = plan(wages, paid=[social])
        firm = data["varianty"][0]["udaje"]["pekarna"]
        del firm["rozpisOdvodu"]
        with self.assertRaisesRegex(ValueError, "rozpisOdvodu = ano"):
            compute(data)
        del firm["uhrazeneOdvody"]
        self.assertNotIn("mzdoveOdvody", compute(data)["firmy"]["pekarna"])
        del firm["mzda"]
        with self.assertRaisesRegex(ValueError, "firma nevyplácí mzdu"):
            compute(data)

    def test_receipt(self):
        """Doklad nese pravidla i citace platne v danem roce."""
        for year, text in ((2025, "nejpozději do 20. dne kalendářního měsíce, v němž povinnost srazit zálohy vznikla"),
                           (2027, "Záloha odváděná plátcem daně je splatná v poslední den lhůty")):
            with self.subTest(year=year):
                result = linked.calculate(plan({"dana": 40000}, year=year), "dan", ["dana"], False, detailed=True)
                due = result["pravidla"]["CzLaw.Zdp.Mzdy.wageAdvanceDue"]
                self.assertTrue(any(text in cite["text"] for cite in due))
                self.assertIn("remittance.bonus", result["vyklady"])
                self.assertIn("CzLaw.SocialniPojistne.Zamestnanec.shares_total", result["vety"])


class ToolTests(ScenarioCase):
    def test_example(self):
        path = ROOT / "examples/scenare/odvody.md"
        data = json.loads(self.cli("spocitej", path, "--json"))
        first, second = (v["firmy"]["pekarna"]["mzdoveOdvody"] for v in data["varianty"])
        self.assertEqual(pick(first, "socialni", 1)["rozdil"], 1)
        self.assertEqual([pick(first, "zdravotni", 1, k)["rozdil"] for k in ("vzp", "cpzp")], [0, 0])
        self.assertEqual([pick(v, "zalohy", 7)["castka"] for v in (first, second)], [1873, 4273])
        shown = self.cli("spocitej", path)
        self.assertIn("pekarna · 1. měsíc · sociální pojistné 31 903 Kč · uhrazeno 31 904 Kč · přeplatek 1 Kč", shown)
        self.assertNotIn("do 2026-02-20", shown)
        self.assertIn("zdravotní pojistné ČPZP 3 240 Kč · za firmu 2 160 Kč, ze mzdy 1 080 Kč · do 2026-02-20",
                      self.cli("spocitej", path, "--detail"))
        self.assertIn("bonusy 4 417 Kč", spaced(self.cli("zprava", path, "--html")))


if __name__ == "__main__":
    unittest.main()
