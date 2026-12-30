#!/usr/bin/env python3
"""Rocni zuctovani zamestnance: podminky, doplatek, navazne priznani a lhuty."""

import json
import subprocess
import sys
import unittest

from fixtures import ROOT
from fixtures.scenario import ScenarioCase

from model_cli import run_model

CHILDREN = {"deti": [{"poradi": 1}, {"poradi": 2}]}


def job(payer, months, amount, signed=True, kind="pomer", personal=None):
    agreed = {} if kind == "dpp" else {"sjednano": amount}
    credits = {"slevy": True, **({"osobni": personal} if personal else {})} if signed else {}
    return [dict(platce=payer, vztah=1, mesic=m, druh=kind, castka=amount, prohlaseni=signed, **agreed, **credits)
            for m in months]


def settle(*jobs, year=2026, request=True, late=(), filing="zadne", **fields):
    """Jeden poplatnik s rozpisem prace a zadosti o zuctovani."""
    block = {"zadost": request, "dodatecneProhlaseni": list(late), "priznani": filing}
    variant = {"prace": {"osoba": 1, "vztahy": sum(jobs, [])}, "rocniZuctovani": block, **fields}
    return run_model({"rok": year, "varianty": [variant]})["varianty"][0]


def annual(wage, withheld, **fields):
    """Rocni uhrn od jedineho platce s prohlasenim."""
    variant = {"zamestnani": wage, "platbyDane": {"srazeneZalohy": withheld}, "rocniZuctovani": {"zadost": True},
               "priznani": {"soubezniPlatci": False, "prohlaseniUVsech": True}}
    return run_model({"rok": 2026, "varianty": [variant | fields]})["varianty"][0]


class SettlementTests(unittest.TestCase):
    def outcome(self, result, tax, paid, balance=None):
        """Dan po bonusu, vyplata pri zuctovani a radek 91 v jednom."""
        self.assertEqual((result["castky"]["danPoBonusu"], result["rocniZuctovani"]["vyplaceno"],
                          result["platby"]["doplatekDane"]), (tax, paid, balance))

    def test_successive_payers(self):
        jobs = job(1, range(1, 5), 60000), job(2, range(7, 13), 20000)
        settled = settle(*jobs)
        details = settled["rocniZuctovani"]
        self.assertEqual((details["provedeno"], details["platce"], details["prekazky"], details["mzdy"]), (True, 2, [], 360000))
        self.assertEqual(details["danPoSlevach"], 360000 * 15 // 100 - 30840)
        self.assertEqual(details["srazeneZalohy"], 4 * (9000 - 2570) + 6 * (3000 - 2570))
        self.outcome(settled, details["danPoSlevach"], details["srazeneZalohy"] - details["danPoSlevach"])
        refused = settle(*jobs, request=False)
        self.assertEqual(refused["rocniZuctovani"]["prekazky"], ["bez zadosti"])
        self.outcome(refused, details["srazeneZalohy"], 0)
        instead = settle(*jobs, filing="misto")
        self.assertEqual(instead["rocniZuctovani"]["prekazky"], ["poplatnik poda priznani"])
        self.outcome(instead, details["danPoSlevach"], 0, -details["vyplaceno"])
        self.outcome(settle(*jobs, filing="pozdeji"), details["danPoSlevach"], details["vyplaceno"], 0)

    def test_obstacles(self):
        main = job(1, range(1, 13), 40000)
        concurrent = settle(main, job(2, [3], 15000, signed=False))
        self.assertEqual(concurrent["rocniZuctovani"]["prekazky"], ["soubeh platcu", "bez prohlaseni"])
        self.assertTrue(concurrent["rocniZuctovani"]["podavaPriznani"])
        self.assertIsNotNone(concurrent["platby"]["doplatekDane"])
        rent = settle(main, najem={"prijmy": 60000, "vydaje": "pausal"})
        self.assertEqual(rent["rocniZuctovani"]["prekazky"], ["povinne priznani"])
        small = settle(main, najem={"prijmy": 15000, "vydaje": "pausal"})
        self.assertEqual(small["rocniZuctovani"]["prekazky"], [])
        self.assertEqual(small["rocniZuctovani"]["mzdy"], 480000)
        block = {"zadost": True, "doklady": False}
        self.assertEqual(settle(main, rocniZuctovani=block)["rocniZuctovani"]["prekazky"], ["chybi doklady"])

    def test_withheld_agreement(self):
        main, extra = job(1, range(1, 13), 40000), job(2, [3, 4], 6000, signed=False, kind="dpp")
        settled = settle(main, extra)
        self.assertEqual((settled["rocniZuctovani"]["provedeno"], settled["rocniZuctovani"]["mzdy"]), (True, 480000))
        self.assertEqual(settled["castky"]["danDppMimoPriznani"], 1800)
        filed = settle(main, extra, filing="pozdeji", zahrnoutSrazkuDpp=True)
        self.assertEqual(filed["rocniZuctovani"]["mzdy"], 480000)
        self.outcome(filed, 41160 + 1800, 0, 0)

    def test_later_declaration(self):
        jobs = (job(1, [6], 5000, signed=False, kind="dpp") + job(1, [7], 15000, signed=False, kind="dpp") +
                job(1, [8], 10000, kind="dpp"))
        unsigned = settle(jobs, year=2025)
        self.assertEqual(unsigned["rocniZuctovani"]["prekazky"], ["bez prohlaseni"])
        self.outcome(unsigned, 2250, 0)
        signed = settle(jobs, year=2025, late=[1])
        self.assertEqual((signed["rocniZuctovani"]["mzdy"], signed["rocniZuctovani"]["srazeneZalohy"]), (30000, 3000))
        self.assertFalse(signed["castky"]["danDppMimoPriznani"])
        self.outcome(signed, 0, 3000)

    def test_bonus(self):
        # Sestinasobek minimalni mzdy je v roce 2026 celkem 134 400 Kc.
        low = settle(job(1, range(1, 5), 30000, personal=CHILDREN), osobni=CHILDREN)
        monthly = low["rocniZuctovani"]["vyplaceneBonusy"]
        self.assertEqual(monthly, 4 * (3127 - (4500 - 2570)))
        self.assertEqual((low["rocniZuctovani"]["rocniBonus"], low["rocniZuctovani"]["rozdilNaBonusu"]), (0, 0))
        self.outcome(low, -monthly, 0)
        self.outcome(settle(job(1, range(1, 5), 30000, personal=CHILDREN), osobni=CHILDREN, filing="pozdeji"), 0, 0, monthly)
        high = settle(job(1, range(1, 6), 30000, personal=CHILDREN), osobni=CHILDREN)
        details = high["rocniZuctovani"]
        self.assertEqual((details["rocniBonus"], details["doplatekBonusu"]), (12 * 3127, 12 * 3127 - 5 * 1197))
        self.outcome(high, -12 * 3127, details["doplatekBonusu"])

    def test_minimum(self):
        for withheld, paid in ((59210, 0), (59211, 51), (59160, 0), (59100, 0)):
            with self.subTest(withheld=withheld):
                self.outcome(annual(600000, withheld), withheld - paid, paid)
        paid = {"srazeneZalohy": 59211}
        later = annual(600000, 59211, platbyDane=paid, rocniZuctovani={"zadost": True, "priznani": "pozdeji"})
        self.outcome(later, 59160, 51, 0)

    def test_periods(self):
        jobs = job(1, range(1, 7), 30000), job(2, range(7, 13), 50000)
        for year in range(2020, 2028):
            with self.subTest(year=year):
                settled = settle(*jobs, year=year)
                plain = run_model({"rok": year, "varianty": [{"prace": {"osoba": 1, "vztahy": sum(jobs, [])}}]})["varianty"][0]
                self.assertEqual(settled["rocniZuctovani"]["prekazky"], [])
                self.assertNotIn("rocniZuctovani", plain)
                self.assertEqual(settled["castky"], plain["castky"])
        for year, request, done in ((2023, "2024-02-15", "2024-04-02"), (2025, "2026-02-16", "2026-03-31"),
                                    (2026, "2027-02-15", "2027-03-31"), (2027, "2028-02-15", None)):
            with self.subTest(year=year):
                dates = run_model({"rok": year}, "terminy")
                self.assertEqual(dates["zadostRocniZuctovani"]["den"], request)
                self.assertEqual(dates["rocniZuctovani"] and dates["rocniZuctovani"]["den"], done)

    def test_employers(self):
        result = settle(job(1, range(1, 7), 30000), job(2, range(7, 13), 50000))
        employers = result["prace"]["zamestnavatele"]
        self.assertEqual([e["platce"] for e in employers], [1, 2])
        for employer in employers:
            self.assertEqual(employer["naklad"], employer["ciste"] + employer["nepenezni"] + employer["odvodPojistneho"] +
                             employer["odvodDane"])
        self.assertEqual(sum(e["zalohy"] for e in employers), result["rocniZuctovani"]["srazeneZalohy"])

    def test_errors(self):
        main = job(1, range(1, 13), 40000)
        both = main + job(2, [3], 15000, signed=False)
        for message, call in (
                ("ve stejném období platí prohlášení u jiného plátce", lambda: settle(both, late=[2])),
                ("plátce 1 nemá měsíc bez prohlášení", lambda: settle(main, late=[1])),
                ("plátce je uveden dvakrát", lambda: settle(both, late=[2, 2])),
                ("zadost je povinné", lambda: settle(main, rocniZuctovani={})),
                ("musí být zadne, misto nebo pozdeji", lambda: settle(main, filing="ano")),
                ("vracenyPreplatek dopočítá model", lambda: annual(
                    600000, 0, platbyDane={"srazeneZalohy": 62000, "vracenyPreplatek": 1000})),
                ("k ročnímu zamestnani doplňte platbyDane", lambda: run_model(
                    {"rok": 2026, "varianty": [{"zamestnani": 600000, "rocniZuctovani": {"zadost": True}}]})),
                ("doplňte priznani.soubezniPlatci", lambda: annual(600000, 62000, priznani={})),
                ("doplňte priznani.prohlaseniUVsech", lambda: annual(600000, 62000, priznani={"soubezniPlatci": False})),
                ("vypořádá jen přiznání", lambda: annual(
                    600000, 0, platbyDane={"srazeneZalohy": 62000, "ostatniDanoveZalohy": 100})),
                ("volba pro přiznání", lambda: settle(main, zahrnoutSrazkuDpp=True)),
                ("v paušálním režimu", lambda: run_model({"rok": 2026, "varianty": [
                    {"osvc": {"zivnost": 900000}, "pausalniRezim": {"pasmo": 1}, "rocniZuctovani": {"zadost": True}}]}))):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                call()


class ToolTests(ScenarioCase):
    def scenario(self, *lines):
        return self.write("\n".join(["rok 2026", "varianta A", *("  " + line for line in (
            "zamestnani = 600000", "platbyDane.srazeneZalohy = 62000", "priznani.soubezniPlatci = ne",
            "priznani.prohlaseniUVsech = ano", *(lines or ["rocniZuctovani.zadost = ano"])))]))

    def calendar(self, *lines):
        return json.loads(subprocess.check_output([sys.executable, "-BEs", ROOT / "tools/payment_calendar.py",
                                                   self.scenario(*lines), "--json"], text=True, encoding="utf-8"))

    def test_calendar(self):
        settled = self.calendar()
        self.assertEqual([(e["den"], e["udalost"]) for e in settled["udalosti"]],
                         [("2027-02-15", "žádost o roční zúčtování a doklady"),
                          ("2027-03-31", "provedení ročního zúčtování zaměstnavatelem")])
        self.assertIn("vyplatí 2 840 Kč", settled["poznamky"][0])
        self.assertIn("chybí doklady", self.calendar("rocniZuctovani.zadost = ano", "rocniZuctovani.doklady = ne")["poznamky"][0])
        refund = [e for e in self.calendar("rocniZuctovani.zadost = ne", 'rocniZuctovani.priznani = "misto"')["udalosti"] if e["udalost"] == "přeplatek daně"]
        self.assertEqual([e["castka"] for e in refund], [-2840])
        self.assertEqual(self.calendar("rocniZuctovani.zadost = ne")["udalosti"], [])

    def test_report(self):
        control = json.loads(self.cli("spocitej", self.scenario(), "--ucel", "doplatek", "--json"))["kontrola"]
        self.assertEqual([n["id"] for n in control["upozorneni"]], ["zuctovani.doklady", "dan.zuctovani"])
        shown = self.cli("zprava", self.scenario())
        for text in ("Vyplaceno při ročním zúčtování −2 840 Kč", "Konečná daň po bonusu = 59 160 Kč"):
            self.assertIn(text, shown)

    def test_linked_and_years(self):
        fields = ("zamestnani = 600000", "platbyDane.srazeneZalohy = 62000", "priznani.soubezniPlatci = ne",
                  "priznani.prohlaseniUVsech = ano", "rocniZuctovani.zadost = ano")
        linked = "\n".join(["rok 2026", 'osoba jana "Jana"', "varianta A", *("  jana." + f for f in fields),
                            "varianta B z A", "  jana.rocniZuctovani.zadost = ne"])
        plans = json.loads(self.cli("spocitej", self.write(linked), "--json"))["varianty"]
        self.assertEqual([(p["osoby"]["jana"]["danPoBonusu"], p["osoby"]["jana"]["doplatekDane"]) for p in plans],
                         [(59160, None), (62000, None)])
        series = "\n".join(["roky", "rok 2025", *("  " + f for f in fields), "rok 2026", "  zamestnani = 650000"])
        first, second = json.loads(self.cli("roky", self.write(series, "roky.md"), "--json"))["roky"]
        self.assertIn("rocniZuctovani", first["vstup"])
        self.assertNotIn("rocniZuctovani", second["vstup"])

    def test_return_fields(self):
        path = self.scenario("rocniZuctovani.zadost = ano", 'rocniZuctovani.priznani = "pozdeji"')
        guide = json.loads(self.cli("epo", "navod", path, "--json"))
        rows = {f["radek"]: f["scenar"] for f in guide["radky"] if f["radek"] in ("84", "91")}
        self.assertEqual(rows, {"84": 59160, "91": 0})


if __name__ == "__main__":
    unittest.main()
