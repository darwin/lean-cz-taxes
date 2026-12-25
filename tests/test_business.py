"""Regrese samostatnych firemnich vypoctu nad stejnymi vstupy jako CLI."""

import json
import re
import unittest

from fixtures import ROOT

from model_cli import run_model


def term(year):
    return {"od": f"{year}-01-01", "do": f"{year}-12-31"}


def company(profit, year=2026, **fields):
    return run_model({"druh": "sro", "rezident": True, **term(year), "vysledek": profit, **fields}, "dppo")


class CompanyTests(unittest.TestCase):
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

    def test_reconciliation(self):
        costs = [{"id": "dar", "duvod": "osvobozeno", "castka": 5000},
                 {"id": "doprava", "duvod": "souvisejici", "vynos": "dar", "castka": 500},
                 {"id": "vecere", "duvod": "reprezentace", "castka": 7000}]
        for entries in (costs, costs[::-1]):
            self.assertEqual(company(-500, polozky=entries)["poUpravach"], 2000)
        self.assertEqual(company(1000, polozky=costs[:2])["ztraty"]["vznikla"], 3500)
        self.assertEqual(company(5000, polozky=[dict(costs[0], duvod="samostatnyZaklad")])["dan"], 750)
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
        self.assertFalse(asset(cena=50000, odepsano=0, zhodnoceni=30000)["zpusobile"])
        car = dict(druh="m1", skupina=2, zatrideni="CZ-CPA 29.10.2", zarazeno="2026-03-01",
                   cena=3000000, odepsano=0, let=0)
        self.assertEqual(asset(**car)["uznanyOdpis"], 220000)
        special = asset(**car, metoda="mimoradna", prvniOdpisovatel=True, bezemisni=True)
        self.assertEqual((special["odpis"], special["uznanyOdpis"]), (1350000, 900000))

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
        back = [{**term(2026 - n), "poradi": n, "zaklad": 20000000, "pozadovano": 20000000} for n in [2, 1]]
        loss = company(-32000000, stanovenaZtrata=32000000, zpet=back)["ztraty"]
        self.assertEqual(loss["zpetCelkem"], 30000000)
        self.assertEqual(loss["dostupna"], 2000000)
        self.assertEqual(loss["zpet"][1]["snizeniDane"], 2100000)
        self.assertTrue(company(-1000, soucasne=True, zpet=back)["ztraty"]["cekaNaStanoveni"])

    def test_rejections(self):
        """Kazde odmitnuti v Company.lean vyvola aspon jeden vstup a hlasi svuj duvod, ne jiny."""
        card = dict(id="server", druh="vec", zarazeno="2025-01-01", skupina=1, zatrideni="CZ-CPA 26.20", nadRok=True,
                    metoda="rovnomerna", cena=120000, ucetniOdpis=0, odepsano=24000, let=1)
        new = dict(card, zarazeno="2026-03-01", odepsano=0, let=0)
        car = dict(new, id="auto", druh="m1", skupina=2, zatrideni="CZ-CPA 29.10.2", cena=3000000)
        special = dict(car, metoda="mimoradna", prvniOdpisovatel=True, bezemisni=True)
        earlier = dict(new, zarazeno="2023-03-01", metoda="mimoradna", prvniOdpisovatel=True)
        gift = dict(id="dar", duvod="osvobozeno", castka=5000)
        insurance = dict(id="prosinec", duvod="pojistneFirmy", castka=5000, zaplaceno="2026-02-01")
        loss = {**term(2025), "poradi": 1, "stanovena": 5000, "pozadovano": 4500}
        back = {**term(2025), "poradi": 1, "zaklad": 1000, "pozadovano": 1000}
        assets = lambda *cards, year=2026: [(year, {"majetek": [x]}) for x in cards]
        items = lambda *entries: [(2026, {"polozky": [x]}) for x in entries]
        cases = {
            "určen pro běžnou českou rezidentní": [(2026, {"druh": "fond"}), (2026, {"rezident": False})],
            "nepodporované období DPPO": [(2019, {}), (2028, {})],
            "očekávám souvislé období": [(2026, {"do": "2026-10-25"}), (2026, {"od": "2026-01-02"}), (2026, {"do": "2027-01-31"}),
                                          (2026, {"do": "2025-12-31"})],
            "nesouhlasí datum zařazení nebo vyřazení": assets(dict(new, zarazeno="2027-01-01"), dict(new, vyrazeni="2026-02-28"),
                                                              dict(card, vyrazeni="2025-06-30"), dict(card, vyrazeni="2027-01-01")),
            "čekám vec, stavba nebo m1": assets(dict(card, druh="auto")),
            r"majetek\[0\].zatrideni nesmí být prázdné": assets(dict(card, zatrideni="")),
            "skupina musí být 1 až 6": assets(dict(card, skupina=7)),
            "skupina neodpovídá druhu": assets(dict(card, skupina=0), dict(car, skupina=1)),
            "neznámý způsob odpisování": assets(dict(card, metoda="degresivni")),
            "nulový jmenovatel": assets(dict(card, uznano={"citatel": 1, "jmenovatel": 0})),
            "uznano je povinné": assets(dict(car, zarazeno="2025-03-01", odepsano=330000, let=1)),
            "neplatný počáteční stav odpisů": assets(
                dict(new, odepsano=1), dict(new, let=1), dict(new, zvysenaCena=True), dict(card, odepsano=120001),
                dict(card, uznano=24001), dict(car, prerusit=True),
                dict(car, zarazeno="2024-03-01", odepsano=2500000, uznano=2000001, let=2)),
            "vyžaduje prvního odpisovatele bez přerušení": assets(
                dict(special, prvniOdpisovatel=False), dict(special, zhodnoceni=90000), dict(earlier, druh="stavba"),
                dict(earlier, prerusit=True, odepsano=0, let=0), dict(earlier, zvysenaCena=True, odepsano=0, let=0)),
            "jen skupinu 1 nebo 2": assets(dict(earlier, skupina=3), dict(earlier, zarazeno="2019-12-31"), year=2023),
            "vyžaduje mimořádný odpis bezemisní vozidlo": assets(dict(special, bezemisni=False)),
            "cenaVozidla: samostatná karta": assets(
                dict(new, cenaVozidla=3000000), dict(car, cenaVozidla=0), dict(car, cenaVozidla=3000000, zhodnoceni=90000),
                dict(special, cenaVozidla=3000000)),
            "zhodnoceni: věc do 80 000 Kč": assets(dict(new, cena=50000, zhodnoceni=30001)),
            "ucetniZustatek vyžaduje vyřazení": assets(dict(card, ucetniZustatek=1)),
            "neznámá úprava": items(dict(gift, duvod="sponzoring")),
            "kontrolujte období dočasné úpravy": items(
                dict(gift, zaplaceno="2026-02-01"), dict(gift, puvodniKonec="2025-12-31"), dict(insurance, puvodniKonec="2026-06-30"),
                dict(insurance, puvodniKonec="2025-12-30")),
            "chybí datum platby nebo potvrzení neuhrazeno": items({k: v for k, v in insurance.items() if k != "zaplaceno"}),
            "rozporné neuhrazeno": items(dict(insurance, neuhrazeno=True), dict(gift, neuhrazeno=True)),
            "k nákladu doprava chybí nezahrnutý výnos dar": [
                (2026, {"polozky": others + [dict(id="doprava", duvod="souvisejici", vynos="dar", castka=500)]})
                for others in ([], [dict(gift, duvod="vynos")])],
            "požaduji dřívější období a pořadí od jedné": [(2026, {"ztraty": [dict(loss, **x)]}) for x in ({"poradi": 0}, term(2026))],
            "poradi: nesouhlasí s počtem celých let": [(2026, {"ztraty": [dict(loss, **x)]}) for x in ({"poradi": 2}, term(2024))],
            "použitá ztráta převyšuje stanovenou": [(2026, {"ztraty": [dict(loss, pouzito=5001)]})],
            "podani: čekám radne, elektronicky, poradce nebo audit": [(2026, {"podani": "postou"})],
            "dalsiPodani: čekám radne": [(2026, {"dalsiPodani": "postou"})],
            "podano musí být po konci období": [(2026, {"podano": "2026-12-31"})],
            "mesicuPrijmu: očekávám 1 až 12": [(2026, {"mesicuPrijmu": n}) for n in (0, 13)],
            "stanovenaZtrata přesahuje vzniklou": [(2026, {"stanovenaZtrata": 1001})],
            "vyžaduje celý rok od roku 2020": [
                (2021, {"zpet": [dict(back, **term(2019), poradi=2)]}), (2026, {"zpet": [dict(back, od="2025-02-01")]})],
            "soucasne vyžaduje zpětné uplatnění": [(2026, {"soucasne": True})],
            "zpet vyžaduje stanovenou ztrátu": [(2026, {"zpet": [back]})],
        }
        # Dalsi podminky zaruci, ze zpetne obdobi lezi mezi rokem 2020 a pocitanym rokem, ktery uz je podporovany.
        unreachable = {"{a.path}.zpet: nepodporované období pro přepočet daně"}
        seen = []
        for message, inputs in cases.items():
            for year, fields in inputs:
                with self.subTest(message, fields=fields), self.assertRaisesRegex(ValueError, message) as caught:
                    company(-1000, year, **fields)
                seen.append(str(caught.exception))
        source = (ROOT / "model/CzTax/Company.lean").read_text(encoding="utf-8")
        templates = set(re.findall(r'throw (?:s!)?"([^"]*)"', source))
        self.assertEqual(len(re.findall(r"\bthrow\b", source)), len(re.findall(r'throw (?:s!)?"', source)))
        pattern = lambda text: ".*".join(map(re.escape, re.split(r"\{[^}]*\}", text)))
        silent = {text for text in templates if not any(re.search(pattern(text), error) for error in seen)}
        self.assertEqual(silent, unreachable)

    def test_repeated_ids(self):
        entry = dict(id="dar", duvod="osvobozeno", castka=5000)
        with self.assertRaisesRegex(ValueError, "duplicitní položka dar"):
            company(0, polozky=[entry, entry])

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
        car = dict(first, druh="m1", skupina=2, zarazeno="2024-01-02", cena=3000000, metoda="rovnomerna")
        asset, = company(0, 2023, majetek=[car], **fiscal)["majetek"]
        self.assertEqual(asset["uznanyOdpis"], 330000)

    def test_partner_by_year(self):
        """Propojeny plan jedineho spolecnika odpovida samostatne dani firmy i srovnani mzdy a podilu."""
        subjects = {"jan": {"druh": "osoba", "nazev": "Jan"}, "dilna": {"druh": "firma", "nazev": "Dílna"}}
        for year, tax, payout in [(2020, 95580, 810000), (2021, 62160, 810000), (2022, 59160, 810000),
                                  (2023, 59160, 810000), (2024, 59160, 790000)]:
            firm = {"ucast": {"jan": {"podilNaZisku": 100}}, "vysledekPredMzdou": 1802800, "mzda": {"jan": 50000},
                    "starsiZisk": payout, "vyplataZisku": payout}
            plan = {"rok": year, "druh": "propojeny", "subjekty": subjects,
                    "varianty": [{"nazev": "Výplata", "udaje": {"jan": {"prohlaseniU": "dilna"}, "dilna": firm}}]}
            with self.subTest(year=year):
                row, = run_model(plan, "propojene")["varianty"]
                person, result = row["osoby"]["jan"], row["firmy"]["dilna"]
                self.assertEqual((result["naklad"], result["poDani"]), (802800, payout))
                self.assertEqual(result["dan"], company(1000000, year)["dan"])
                self.assertEqual(person["srazka"], payout * 15 // 100)
                alone = run_model({"rok": year, "zisk": 1802800, "mesicniMzda": 50000}, "sro")["mzdaAZbylaDividenda"]
                self.assertEqual((person["danPoBonusu"], alone["payroll"]["withheldAdvances"]), (tax, tax))
                self.assertEqual(person["tokPoOdvodech"], alone["net"])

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
        old = dict(car, zarazeno="2023-12-31", let=0, odepsano=0, uznano=0)
        old["bezemisni"] = False
        previous, = company(0, 2024, majetek=[old])["majetek"]
        self.assertEqual((previous["odpis"], previous["uznanyOdpis"]), (1800000, 1800000))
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
