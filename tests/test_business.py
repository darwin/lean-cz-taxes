"""Regrese samostatnych firemnich vypoctu nad stejnymi vstupy jako CLI."""

import json
import unittest

from fixtures import ROOT

from model_cli import run_model
import owner


def term(year):
    return {"od": f"{year}-01-01", "do": f"{year}-12-31"}


def company(profit, year=2026, **fields):
    return run_model({"druh": "sro", "rezident": True, **term(year), "vysledek": profit, **fields}, "dppo")


class CompanyTests(unittest.TestCase):
    def test_owner(self):
        plan = json.loads((ROOT / "examples/spolecnik.json").read_text())
        rows = owner.compare(plan)["varianty"]
        self.assertEqual(len(rows), 288)
        for row in rows:
            self.assertEqual(row["cistyPrijem"], row["hrubaMzda"] + row["cistePodily"]
                             + row["zahraniciPoSrazce"] - row["danOsoby"] - row["danMimoPriznani"]
                             - row["socialni"] - row["zdravotni"])
            for firm, out in zip(plan["firmy"], row["firmy"]):
                self.assertEqual(out["poDani"] + out["dan"] + out["naklad"], firm["vysledekPredMzdou"])
                self.assertEqual(out["hrubyPodil"] + out["ostatnimHrube"] + out["nerozdeleno"], firm["starsiZisk"])

        base, second, first, foreign = rows[0], rows[1], rows[3], rows[9]
        self.assertEqual((base["hrubaMzda"], base["danOsoby"], base["cistyPrijem"]), (1080000, 131160, 823560))
        self.assertEqual((first["cistyPrijem"], second["cistyPrijem"]), (951060, 951060))
        self.assertEqual(first["firmy"][0]["ostatnimHrube"], 350000)
        self.assertEqual(second["firmy"][1]["ostatnimHrube"], 150000)
        self.assertEqual((foreign["zapocet"], foreign["cistyPrijem"]), (10000, 908560))
        self.assertEqual(rows[72]["hrubaMzda"] - base["hrubaMzda"], 6 * 30000)
        self.assertEqual(rows[72]["firmy"][1], base["firmy"][1])
        self.assertEqual(rows[18]["firmy"][1]["naklad"], 0)

    def test_owner_limits(self):
        data = json.loads((ROOT / "examples/spolecnik.json").read_text())
        firm = data["firmy"][0]
        for patch in ({"vyplaty": [1000001]}, {"vyplaty": [1]}, {"podilNaZisku": 101},
                      {"mzdyPoPololeti": [[0, 0]]}, {"starsiZisk": True}, {"fond": True}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                owner.compare(dict(data, firmy=[dict(firm, **patch)]))
        with self.assertRaises(ValueError):
            owner.compare(dict(data, firmy=[firm, firm]))
        single = dict(firm, nazev="</script><script>1</script>", vyplaty=[0], mzdyPoPololeti=[[60000, 60000]])
        result = owner.compare({"rok": 2026, "firmy": [single]})
        self.assertEqual(len(result["varianty"]), 1)
        self.assertNotIn(single["nazev"], owner.page(result))

    def test_base(self):
        for name in ("dppdp9", "dppd10"):
            cases = json.loads((ROOT / "validation/formulare" / (name + ".json")).read_text())
            for case in cases["priklady"]:
                result = company(case["zadano"]["10"], case["obdobi"])
                self.assertEqual(result["zaokrouhleno"], case["hodnoty"]["270"])
                self.assertEqual(result["dan"], case["hodnoty"]["340"])
                self.assertEqual(result["vyplaceno"], 0)
        self.assertEqual(company(0)["dan"], 0)
        self.assertEqual(company(-1000)["ztraty"]["vznikla"], 1000)
        for kwargs in ({"druh": "fond"}, {"rezident": False}, {"do": "2026-10-25"}):
            with self.assertRaises(ValueError):
                company(0, **kwargs)

    def test_reconciliation(self):
        costs = [{"id": "dar", "duvod": "osvobozeno", "castka": 5000},
                 {"id": "doprava", "duvod": "souvisejici", "vynos": "dar", "castka": 500},
                 {"id": "vecere", "duvod": "reprezentace", "castka": 7000}]
        for entries in (costs, costs[::-1]):
            self.assertEqual(company(-500, polozky=entries)["poUpravach"], 2000)
        self.assertEqual(company(1000, polozky=costs[:2])["ztraty"]["vznikla"], 3500)
        self.assertEqual(company(5000, polozky=[dict(costs[0], duvod="samostatnyZaklad")])["dan"], 750)
        for wrong in (costs + costs, costs[1:]):
            with self.assertRaises(ValueError):
                company(0, polozky=wrong)
        insurance = {"id": "prosinec", "duvod": "pojistneFirmy", "castka": 5000, "zaplaceno": "2026-02-01"}
        self.assertEqual(company(0, 2025, polozky=[insurance])["upravy"], 5000)
        self.assertEqual(company(0, 2025, polozky=[dict(insurance, zaplaceno="2026-01-31")])["upravy"], 0)
        self.assertEqual(company(0, polozky=[dict(insurance, puvodniKonec="2025-12-31")])["upravy"], -5000)

    def test_assets(self):
        card = {"id": "server", "druh": "vec", "zarazeno": "2024-01-01", "skupina": 1,
                "zatrideni": "CZ-CPA 26.20", "nadRok": True, "metoda": "rovnomerna", "cena": 120000,
                "ucetniOdpis": 48000, "odepsano": 72000, "let": 2}

        def asset(**fields):
            return company(0, majetek=[{**card, **fields}])["majetek"][0]

        self.assertEqual(company(0, majetek=[card])["upravy"], 0)
        self.assertEqual(asset()["zustatek"], 0)
        self.assertEqual(asset(metoda="zrychlena", odepsano=93334)["zustatek"], 0)
        self.assertEqual(asset(prerusit=True)["dalsi"]["let"], 2)
        self.assertEqual(asset(zhodnoceni=90000)["odpis"], 69930)
        sold = asset(vyrazeni="2026-04-04")
        self.assertEqual((sold["odpis"], sold["uznanyZustatek"], sold["dalsi"]), (24000, 24000, None))
        self.assertFalse(asset(cena=80000, odepsano=0)["zpusobile"])
        car = dict(druh="m1", skupina=2, zatrideni="CZ-CPA 29.10.2", zarazeno="2026-03-01",
                   cena=3000000, odepsano=0, let=0)
        self.assertEqual(asset(**car)["uznanyOdpis"], 220000)
        special = asset(**car, metoda="mimoradna", prvniOdpisovatel=True, bezemisni=True)
        self.assertEqual((special["odpis"], special["uznanyOdpis"]), (1350000, 900000))
        with self.assertRaises(ValueError):
            asset(zatrideni="")

    def test_improvement_in_first_year(self):
        """§ 29 odst. 1: zhodnoceni dokoncene v prvnim roce odpisovani je soucasti vstupni ceny."""
        card = dict(id="stroj", druh="vec", zarazeno="2026-03-10", skupina=2, zatrideni="CZ-CPA 28.41", nadRok=True,
                    cena=1000000, ucetniOdpis=0)

        def asset(**fields):
            return company(0, majetek=[{**card, **fields}])["majetek"][0]

        for method, amount in (("rovnomerna", 132000), ("zrychlena", 240000)):
            with self.subTest(method=method):
                first = asset(metoda=method, zhodnoceni=200000)
                self.assertEqual((first["odpis"], first["dalsi"]["zvysenaCena"]), (amount, False))
                self.assertEqual(first["dalsi"], asset(metoda=method, cena=1200000)["dalsi"])
        later = asset(metoda="rovnomerna", zarazeno="2025-03-10", odepsano=110000, let=1, zhodnoceni=200000)
        self.assertEqual((later["odpis"], later["dalsi"]["zvysenaCena"]), (240000, True))

    def test_founded_during_year(self):
        """§ 38a odst. 6: dan za cast roku se pro zalohy prepocte na dvanact mesicu."""
        whole, part = (company(990000, **fields)["vyuctovani"] for fields in ({}, {"mesicuPrijmu": 8}))
        self.assertEqual((whole["saldo"], whole["lhuta"]), (part["saldo"], part["lhuta"]))
        self.assertEqual((whole["posledniZnamaDan"], part["posledniZnamaDan"]), (207900, 311850))
        self.assertEqual((whole["zalohy"][0]["castka"], part["zalohy"][0]["castka"]), (52000, 78000))
        for months in (0, 13):
            with self.assertRaisesRegex(ValueError, "mesicuPrijmu: očekávám 1 až 12"):
                company(990000, mesicuPrijmu=months)

    def test_profit_below_minimum_wage(self):
        with self.assertRaisesRegex(ValueError, "zadejte mesicniMzda 0"):
            run_model(dict(rok=2026, zisk=300000), "sro")
        with self.assertRaisesRegex(ValueError, "mesicniMzda: minimální mzda za plný měsíc činí 22400"):
            run_model(dict(rok=2026, zisk=300000, mesicniMzda=10000), "sro")
        self.assertEqual(run_model(dict(rok=2026, zisk=300000, mesicniMzda=0), "sro")["dividenda"]["net"], 201450)

    def test_loss(self):
        oldest = {**term(2021), "poradi": 5, "stanovena": 5000, "pouzito": 2000, "pozadovano": 4500}
        other = {**oldest, **term(2025), "poradi": 1, "zmena": {"hlasy": 26, "stejnaCinnost": 80}}
        rows = company(4000, ztraty=[oldest, other])["ztraty"]["drivejsi"]
        self.assertEqual([(r["uplatneno"], r["dalsi"]) for r in rows], [(3000, 0), (1000, 2000)])
        for fields in ({"vzdani": True}, {"zmena": {"hlasy": 26, "stejnaCinnost": 79}}, {**term(2020), "poradi": 6}):
            self.assertEqual(company(5000, ztraty=[dict(other, **fields)])["odecetZtrat"], 0)
        with self.assertRaises(ValueError):
            company(5000, ztraty=[dict(oldest, poradi=1)])
        back = [{**term(2026 - n), "poradi": n, "zaklad": 20000000, "pozadovano": 20000000} for n in [2, 1]]
        loss = company(-32000000, stanovenaZtrata=32000000, zpet=back)["ztraty"]
        self.assertEqual(loss["zpetCelkem"], 30000000)
        self.assertEqual(loss["dostupna"], 2000000)
        self.assertEqual(loss["zpet"][1]["snizeniDane"], 2100000)
        self.assertTrue(company(-1000, soucasne=True, zpet=back)["ztraty"]["cekaNaStanoveni"])

    def test_2023(self):
        self.assertEqual(company(1000123, 2023)["dan"], 190000)
        fiscal = dict(od="2023-04-01", do="2024-03-31", podani="elektronicky")
        annual = company(1000000, 2023, **fiscal)
        self.assertEqual((annual["dan"], annual["vyuctovani"]["lhuta"]["den"]), (190000, "2024-08-01"))
        first = dict(id="pc", druh="vec", zarazeno="2023-01-02", skupina=1, zatrideni="CZ-CPA 26.20",
                     nadRok=True, metoda="mimoradna", prvniOdpisovatel=True, cena=120000, ucetniOdpis=0)
        start, = company(0, 2023, majetek=[first])["majetek"]
        end, = company(0, 2024, majetek=[dict(first, **start["dalsi"])])["majetek"]
        self.assertEqual((start["odpis"], end["odpis"], end["zustatek"]), (110000, 10000, 0))
        for bad in [dict(first, skupina=3), dict(first, prvniOdpisovatel=False), dict(first, prerusit=True)]:
            with self.assertRaises(ValueError):
                company(0, 2023, majetek=[bad])
        car = dict(first, druh="m1", skupina=2, zarazeno="2024-01-02", cena=3000000, metoda="rovnomerna")
        asset, = company(0, 2023, majetek=[car], **fiscal)["majetek"]
        self.assertEqual(asset["uznanyOdpis"], 330000)

    def test_historical_owner(self):
        for year, tax in [(2020, 95580), (2021, 62160), (2022, 59160), (2023, 59160)]:
            firm = dict(nazev="Dílna", podilNaZisku=100, vysledekPredMzdou=1802800,
                        mzdyPoPololeti=[[50000, 50000]], starsiZisk=810000, vyplaty=[810000])
            row, = owner.compare(dict(rok=year, firmy=[firm]))["varianty"]
            self.assertEqual((row["firmy"][0]["dan"], row["danOsoby"]), (190000, tax))
            payout = run_model(dict(rok=year, zisk=1802800, mesicniMzda=50000), "sro")["mzdaAZbylaDividenda"]
            self.assertEqual(payout["payroll"]["withheldAdvances"], tax)
            self.assertEqual(row["cistyPrijem"], payout["net"])

    def test_extraordinary_2020(self):
        first = dict(id="pc", druh="vec", zarazeno="2020-01-02", skupina=1, zatrideni="CZ-CPA 26.20",
                     nadRok=True, metoda="mimoradna", prvniOdpisovatel=True, cena=120000, ucetniOdpis=0)
        start, = company(0, 2020, majetek=[first])["majetek"]
        end, = company(0, 2021, majetek=[dict(first, **start["dalsi"])])["majetek"]
        self.assertEqual((start["odpis"], end["odpis"], end["zustatek"]), (110000, 10000, 0))

    def test_2024(self):
        self.assertEqual(company(1000000, 2024)["dan"], 210000)
        fiscal = company(1000000, 2024, od="2024-04-01", do="2025-03-31", podani="elektronicky")
        self.assertEqual((fiscal["obdobi"]["druh"], fiscal["dan"]), ("hospodarsky", 210000))
        self.assertEqual(fiscal["vyuctovani"]["lhuta"]["den"], "2025-08-01")

    def test_owner_2024(self):
        firm = dict(nazev="Dílna", podilNaZisku=100, vysledekPredMzdou=1802800,
                    mzdyPoPololeti=[[50000, 50000]], starsiZisk=790000, vyplaty=[790000])
        row, = owner.compare(dict(rok=2024, firmy=[firm]))["varianty"]
        out, = row["firmy"]
        self.assertEqual(out["naklad"], 802800)
        standalone = company(firm["vysledekPredMzdou"] - out["naklad"], 2024)
        self.assertEqual((out["dan"], out["poDani"], out["srazka"]), (standalone["dan"], 790000, 118500))
        payout = run_model(dict(rok=2024, zisk=1802800, mesicniMzda=50000), "sro")["mzdaAZbylaDividenda"]
        self.assertEqual(row["cistyPrijem"], payout["net"])

    def test_assets_2024(self):
        car = dict(id="auto", druh="m1", zarazeno="2024-01-01", skupina=2, zatrideni="CZ-CPA 29.10.2",
                   nadRok=True, metoda="mimoradna", prvniOdpisovatel=True, bezemisni=True,
                   cena=3000000, ucetniOdpis=0)
        first, = company(0, 2024, majetek=[car])["majetek"]
        self.assertEqual((first["odpis"], first["uznanyOdpis"]), (1650000, 1100000))
        second, = company(0, 2025, majetek=[dict(car, **first["dalsi"])])["majetek"]
        # Dvanacty mesic prvniho useku a jedenact mesicu druheho. Uznavaji se presne dve tretiny.
        self.assertEqual((second["odpis"], second["uznanyOdpis"]), (1250000, {"citatel": 2500000, "jmenovatel": 3}))
        final, = company(0, 2026, majetek=[dict(car, **second["dalsi"])])["majetek"]
        self.assertEqual((final["odpis"], final["dalsi"]["uznano"]), (100000, 2000000))
        # § 30e odst. 5: zhodnoceni s vlastnimi odpisy prebira pomer vozidla dve tretiny.
        upgrade = dict(id="zhodnoceni", druh="m1", zarazeno="2024-06-01", skupina=2, zatrideni="CZ-CPA 29.10.2",
                       nadRok=True, metoda="rovnomerna", cena=300000, ucetniOdpis=0, cenaVozidla=3000000)
        part, = company(0, 2024, majetek=[upgrade])["majetek"]
        self.assertEqual((part["odpis"], part["uznanyOdpis"]), (33000, 22000))
        part, = company(0, 2025, majetek=[dict(upgrade, **part["dalsi"])])["majetek"]
        self.assertEqual((part["odpis"], part["uznanyOdpis"]), (66750, 44500))
        part, = company(0, 2024, majetek=[dict(upgrade, cenaVozidla=2000000)])["majetek"]
        self.assertEqual(part["uznanyOdpis"], 33000)
        for bad in [dict(upgrade, druh="vec"), dict(upgrade, cenaVozidla=0), dict(upgrade, zhodnoceni=90000),
                    dict(car, cenaVozidla=3000000)]:
            with self.assertRaisesRegex(ValueError, "cenaVozidla"):
                company(0, 2024, majetek=[bad])
        old = dict(car, zarazeno="2023-12-31", let=0, odepsano=0, uznano=0)
        old["bezemisni"] = False
        previous, = company(0, 2024, majetek=[old])["majetek"]
        self.assertEqual((previous["odpis"], previous["uznanyOdpis"]), (1800000, 1800000))
        with self.assertRaises(ValueError):
            company(0, 2024, majetek=[dict(car, bezemisni=False)])
        equipment = dict(id="server", druh="vec", zarazeno="2023-01-01", skupina=1, zatrideni="CZ-CPA 26.20",
                         nadRok=True, metoda="rovnomerna", cena=120000, ucetniOdpis=48000, odepsano=24000, let=1)
        prior, = company(0, 2024, majetek=[equipment])["majetek"]
        self.assertEqual((prior["odpis"], prior["zustatek"]), (48000, 48000))

    def test_fiscal(self):
        data = json.loads((ROOT / "examples/dppo.json").read_text())
        r = run_model(data, "dppo")
        s = r["vyuctovani"]
        self.assertEqual((r["obdobi"]["druh"], r["zaklad"], r["dan"]), ("hospodarsky", 915000, 192150))
        self.assertEqual((s["lhuta"]["den"], s["doplatek"]), ("2027-08-02", 72150))
        self.assertEqual(s["saldo"] + s["zapocteneZalohy"] + s["zapoctenaSrazka"], r["dan"])
        self.assertEqual(s["zalohy"][0]["castka"], 48100)
        self.assertEqual(company(100000, do="2026-06-30", podani="audit")["vyuctovani"]["posledniZnamaDan"], 42000)
        for tax, first in [(30000, 0), (30001, 12100), (150000, 60000), (150001, 37600)]:
            dues = company(0, predchoziDan=tax, podani="audit")["vyuctovani"]["zalohy"]
            self.assertEqual(dues[0]["castka"] if dues else 0, first)
        s = company(0, zapoctenaSrazka=50, predchoziDan=160000, podani="poradce", podano="2027-02-01")["vyuctovani"]
        self.assertEqual((s["lhuta"]["den"], s["preplatek"], len(s["zalohy"])), ("2027-04-01", 50, 1))

    def test_dividend(self):
        data = {"rok": 2026, "zisk": 1000000, "mesicniMzda": 0}
        limited = dict(data, kRozdeleni=600000, vyplatitNejvyse=500000)
        rows = run_model([data, limited, dict(limited, hledatMzdu=True, krokMzdy=5000,
                          polozky=[{"id": "vecere", "duvod": "reprezentace", "castka": 100000}])], "sro")
        full, part, adjusted = [r["dividenda"] for r in rows]
        self.assertEqual((full["dividend"], part["dividend"], part["retained"]), (790000, 500000, 290000))
        self.assertLess(adjusted["profitAfterTax"], part["profitAfterTax"])
        winner = rows[2]["hledani"]["vysledek"]
        self.assertEqual(winner["corporateTax"], (winner["profitAfterWages"] + 100000) // 1000 * 210)


if __name__ == "__main__":
    unittest.main()
