#!/usr/bin/env python3
"""Vypis brokera od radku CSV po rocni dan, doklad a navod EPO."""

import hashlib
import json
import unittest

from fixtures.scenario import EXAMPLES, ScenarioCase
from epo_fields import FULL, from_scenario
from model_cli import money_json, run_model
from scenarios import compile_document
from review import annual


def manual_variants():
    states = [dict(stat="A", prijem=100000, dan=15000, sazbaSmlouvy=15),
              dict(stat="B", prijem=40000, dan=4000, sazbaSmlouvy=10)]
    return [dict(nazev="Obecný", zamestnani=600000, kapital=dict(ostatni=140000),
                 zapocetZahranicniDane=[dict(s, zaklad="obecny") for s in states]),
            dict(nazev="Samostatný", zamestnani=600000, samostatnyZaklad=dict(zahranicniDividendy=140000),
                 zapocetZahranicniDane=[dict(s, zaklad="samostatny") for s in states])]


class BrokerTests(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.csv = self.root / "vypis.csv"
        self.original = (EXAMPLES / "broker/dividendy.csv").read_text()
        self.csv.write_text(self.original)
        self.code = ("rok 2026\nvarianta A\nzamestnani = 600000\nbroker.metodaKurzu = jednotny\n"
                     "broker.zaklad = obecny\nbroker.udalosti = csv vypis.csv")
        self.scenario = self.write(self.code)

    def equivalent(self, docs, manual, exact, forms):
        for path in docs:
            data = compile_document(path).data
            for mode, expected in (("zadne", exact), ("formulare", forms)):
                result = run_model(dict(data, korekce=mode))
                reference = run_model(dict(rok=2026, varianty=manual, korekce=mode))["varianty"]
                self.assertEqual(len(result["varianty"]), len(reference))
                for row, other in zip(result["varianty"], reference):
                    for key in ("castky", "radky", "hranice", "korekce", "platby"):
                        self.assertEqual(row[key], other[key], (path, key, mode))
                checks = annual(result, "dan")
                self.assertEqual([x["hodnota"] for x in checks["polozky"]], expected)

    def guides(self, path, manual):
        for year in (2025, 2026):
            def for_year(data):
                return money_json(data).replace("2026", str(year))

            for v in manual:
                own = self.root / "rucni.json"
                own.write_text(for_year(dict(rok=year, varianty=[v])))
                data = compile_document(path, names=[v["nazev"]]).data
                doc = self.root / "vypis.json"
                doc.write_text(for_year(data))
                plans = [from_scenario(p, None, v["nazev"], FULL) for p in (own, doc, path) if year == 2026 or p != path]
                for plan in plans[1:]:
                    self.assertEqual(plan.gaps, plans[0].gaps)
                    self.assertTrue(any("zápočty" in gap for gap in plan.gaps))
                    if v["nazev"] == "Samostatný":
                        self.assertTrue(any("příloze 4" in gap for gap in plan.gaps))
                    self.assertEqual([(f.key, f.expected, f.action) for f in plan.fields],
                                     [(f.key, f.expected, f.action) for f in plans[0].fields])

    def test_dividends(self):
        paths = [EXAMPLES / "broker.md", EXAMPLES / "broker-csv.md"]
        self.assertEqual(*[compile_document(p).data for p in paths])
        self.equivalent(paths, manual_variants(), [61160, 61160], [61164, 61160])
        for path in paths:
            self.guides(path, manual_variants())

    def test_sources_and_replay(self):
        path = self.write(self.code + "\nvarianta B z A\nbroker.udalosti.rijen.srazka = 200")
        result = json.loads(self.cli("run", path, "--json"))
        a, b = [v["broker"] for v in result["varianty"]]
        self.assertEqual(a["soucty"][0]["danKc"], 15000)
        self.assertEqual(b["soucty"][0], dict(stat="A", prijemKc=100000, danKc=12500, udalosti=["duben", "rijen"]))
        self.assertEqual(b["puvod"]["broker.udalosti.rijen.srazka"]["soubor"], path.name)
        for i, key in enumerate(("duben", "rijen", "kveten"), 2):
            site = b["puvod"][f"broker.udalosti.{key}.castka"]
            self.assertEqual((site["soubor"], site["radek"]), ("vypis.csv", i))
        view = json.loads(self.cli("show", path, "--json", "--varianta", "B"))["varianty"][0]
        self.assertEqual(view["broker"]["soucty"], b["soucty"])
        self.assertIn("duben, rijen", self.cli("show", path))
        saved = self.root / "snimek.json"
        self.cli("snapshot", path, "--out", saved, "--ucel", "dan", "--strict")
        data = json.loads(saved.read_text())
        self.assertEqual(data["podklady"][self.csv.name], hashlib.sha256(self.csv.read_bytes()).hexdigest())
        self.assertEqual(data["vysledek"]["doklady"][0]["varianty"][1]["broker"], b)
        self.csv.unlink()
        self.assertTrue(json.loads(self.cli("compare", saved, "--json"))["shodaVysledku"])

    def test_rounding(self):
        # Dvakrat 1000,60 a 150,10 Kc. Soucet az po prepoctu, nikdy ne po zaokrouhleni na koruny.
        self.csv.write_text(self.original.replace("2000;300;25;1", "4002,4;600,4;25;100"))
        problems = json.loads(self.cli("pending", self.scenario, "--json"))["oddily"][0]["chybi"]
        self.assertEqual([(x["pole"], x["moznosti"]) for x in problems],
                         [("broker.potvrzeni.A.prijem", [2001, 2002]), ("broker.potvrzeni.A.dan", [300, 301])])
        self.assertIn("2001 nebo 2002", self.cli("pending", self.scenario))
        self.assertIn("potvrzeni.A.dan", self.cli("run", self.scenario, "--strict", error=True))
        path = self.write(self.code + '\nvarianta B z A\nbroker.potvrzeni.A.prijem = 2001 zdroj "Doklad"\n'
                          'broker.potvrzeni.A.dan = 301 zdroj "Doklad"')
        result = json.loads(self.cli("run", path, "--json", "--ready"))
        b, = result["varianty"]
        audit = b["broker"]
        self.assertEqual(audit["soucty"][0]["prijemKc"], 2001.2)
        self.assertEqual(audit["vstup"]["kapital"]["ostatni"], 42001)
        self.assertEqual(audit["vstup"]["zapocetZahranicniDane"][0]["dan"], 301)
        self.assertEqual(audit["puvod"]["broker.potvrzeni.A.dan"]["zdroj"], "Doklad")
        self.assertIn("potvrďte 300 nebo 301", self.cli("check", self.write(
            self.code + "\nbroker.potvrzeni.A.dan = 302"), error=True))

    def test_invalid_payments(self):
        for before, after, key in [
                (";300;25", ";;25", "srazka"), (";300;25", ";2001;25", "srazka"),
                (";25;1", ";0;1", "kurz"), (";25;1", ";25;0", "jednotek"),
                (";EUR;", ";CZK;", "kurz"), (";EUR;", ";Eur;", "mena"),
                ("2026-04", "2025-04", "den"), ("2026-04-15", "2026-02-31", "den"),
                (";ano", ";ne", "prostyZapocet"), (";dividenda", ";opce", "druh"),
                (";A;EUR", ";CZ;EUR", "statZdroje"), (";25;1", ";25.1234567;1", "kurz")]:
            with self.subTest(field=key, after=after):
                self.csv.write_text(self.original.replace(before, after, 1))
                error = self.cli("check", self.scenario, error=True)
                self.assertIn("vypis.csv:2:", error)
                self.assertIn("broker.udalosti.duben." + key, error)
        self.csv.write_text(self.original.replace("rijen;", "duben;"))
        self.assertIn("vypis.csv:3:", self.cli("check", self.scenario, error=True))
        self.csv.write_text(self.original)
        for patch in ("kapital.ostatni = 0", "samostatnyZaklad.zahranicniDividendy = 0",
                      "zapocetZahranicniDane = []", "broker.udalosti.rijen.sazbaSmlouvy = 10",
                      "broker.udalosti.rijen.kurz = 20", "broker.udalosti.duben.menaSrazky = USD",
                      "broker.udalosti.duben.castkaKc = 50001"):
            path = self.write(self.code + "\nvarianta B z A\n" + patch)
            self.assertIn(patch.split()[0], self.cli("check", path, error=True))


if __name__ == "__main__":
    unittest.main()
