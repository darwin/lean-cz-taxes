#!/usr/bin/env python3
"""Rozpracovane varianty, zdroje udaju a prevzeti uzavreneho roku."""

from decimal import Decimal
import json
import unittest

from scenarios import ScenarioError, compile_document
from test_scenarios import ScenarioCase


class PlanningTests(ScenarioCase):
    def result(self, *args, error=False):
        return json.loads(self.cli(*args, "--json", error=error), parse_float=Decimal)

    def test_evidence_and_confirmation(self):
        self.write('odpocty.dary = ~10 000 Kč zdroj "Plán #1"  # poznámka', "zdroje/dary.md")
        path = self.write('''rok 2026
pouzij "zdroje/dary.md"
varianta "Plán"
    zamestnani = 600000
varianta "Oprava" z "Plán"
    odpocty.dary = 10000 zdroj "Spolek" potvrzeno 2027-01-30
varianta "Bez" z "Plán"
    odeber odpocty.dary''')
        plan, final, none = self.result("pending", path)["oddily"]
        note, = plan["odhady"]
        self.assertEqual((note["stav"], note["zdroj"], note["soubor"]), ("odhad", "Plán #1", "zdroje/dary.md"))
        self.assertEqual(final["odhady"] + none["odhady"], [])
        a, b, c = self.result("show", path)["varianty"]
        self.assertEqual(a["puvod"]["odpocty.dary"]["stav"], "odhad")
        self.assertEqual(b["puvod"]["odpocty.dary"]["potvrzeno"], "2027-01-30")
        self.assertNotIn("odpocty.dary", c["puvod"])
        self.assertIn("Spolek, potvrzeno 2027-01-30", self.cli("show", path))
        flags = ("--ucel", "dan", "--strict")
        control = self.result("check", path, *flags)["kontrola"]
        self.assertEqual([n["id"] for n in control["upozorneni"]], ["vstup.odhad"])
        self.assertEqual(control, self.result("run", path, *flags)["kontrola"])
        self.assertIn("vstup.odhad", self.cli("report", path, *flags))
        raw = self.cli("compile", path)
        self.assertNotIn("zdroj", raw)
        self.assertNotIn("potvrzeno", raw)
        self.assertEqual(json.loads(raw)["varianty"][0]["odpocty"]["dary"], 10000)

    def test_ready_and_named(self):
        path = self.write('''rok 2026
varianta "Neznámá"
    zamestnani = ?
    odpocty.dary = ~10 000 Kč
varianta "Také čeká" z "Neznámá"
    odeber odpocty.dary
varianta "S potvrzením" z "Neznámá"
    zamestnani = 600 000 zdroj "Potvrzení"
varianta "Další" z "S potvrzením"
    zamestnani = 610000
varianta "Jiná"
    zamestnani = 650000''')
        self.assertEqual(len(self.result("check", path, error=True)["chyby"]), 1)
        self.assertEqual(self.result("run", path, "--varianta", "Také čeká", error=True)["chyby"][0]["pole"],
                         "zamestnani")
        self.assertIn("není", self.cli("run", path, "--varianta", "X", error=True))
        selected = self.result("compile", path, "--ready")["varianty"]
        self.assertEqual(selected[0], {"nazev": "S potvrzením", "zamestnani": 600000, "odpocty": {"dary": 10000}})
        self.assertEqual(selected[1]["zaklad"], "S potvrzením")
        self.assertEqual(len(selected), 3)
        check = self.result("check", path, "--ready", "--ucel", "dan", "--strict")
        self.assertEqual([v["nazev"] for v in check["kontrola"]["vynechane"]], ["Neznámá", "Také čeká"])
        single, = self.result("run", path, "--varianta", "Další")["varianty"]
        self.assertEqual(single["nazev"], "Další")
        pair, = self.result("diff", path, "--varianta", "Další", "--ucel", "dan")
        self.assertEqual(pair["rozdily"][0]["danPoBonusu"], 1500)
        self.assertEqual(len(self.result("show", path, "--varianta", "Další", "--varianta", "Jiná")["varianty"]), 2)
        self.assertIn("vynecháno", self.cli("report", path, "--ready", "--ucel", "dan"))
        path = self.write('rok 2026\nvarianta "X"\nzamestnani = ?')
        self.assertIn("pending", self.cli("run", path, "--ready", error=True))

    def test_pending_series(self):
        path = self.write('''roky
rok 2025
    zamestnani = ~600 000
    platbyDane.srazeneZalohy = ?
rok 2026 z 2025
    odpocty.dary = ? zdroj "Spolek"''')
        first, second = self.result("pending", path)["oddily"]
        self.assertEqual(first["odhady"], second["odhady"])
        self.assertEqual([n["pole"] for n in second["chybi"]], ["odpocty.dary"])
        self.assertEqual(len(self.result("years", path, error=True)["chyby"]), 2)
        self.assertIn("souvislá", self.cli("check", path, "--ready", error=True))

    def test_invalid_notes(self):
        for value in ['~?', '? potvrzeno 2027-02-01', '~1 potvrzeno 2026-03-01',
                      '1 potvrzeno 2026-02-29', '1 zdroj ""', '1 zdroj "X" zdroj "Y"', '1 zdroj "X\\nY"']:
            with self.subTest(value=value), self.assertRaises(ScenarioError):
                compile_document(self.write('rok 2026\nvarianta "A"\nzamestnani = ' + value))
        path = self.write('rok 2026\nvarianta "A"\nosvc.vydaje = "text potvrzeno 2026-02-01"')
        self.assertEqual(compile_document(path).data["varianty"][0]["osvc"]["vydaje"], "text potvrzeno 2026-02-01")

    def test_snapshot_notes(self):
        source = self.write('rok 2026\nvarianta "Plán"\nzamestnani = ~600000 zdroj "Rozpočet"\n'
                            'varianta "Bez údajů"\nzamestnani = ?')
        a, b = self.root / "plan.json", self.root / "potvrzeno.json"
        flags = ("--varianta", "Plán", "--ucel", "dan", "--strict")
        self.cli("snapshot", source, *flags, "--out", a)
        self.assertEqual(json.loads(a.read_bytes())["udaje"][0]["zamestnani"]["zdroj"], "Rozpočet")
        source.write_text(source.read_text(encoding="utf-8").replace('~600000 zdroj "Rozpočet"',
                          '600000 zdroj "Výplatní pásky" potvrzeno 2027-01-10'), encoding="utf-8")
        self.cli("snapshot", source, *flags, "--out", b)
        source.unlink()
        self.assertTrue(self.result("compare", a)["shodaVysledku"])
        changes = self.result("compare", a, b)
        self.assertTrue(changes["shodaVstupu"])
        self.assertEqual(changes["vysledky"], [])
        self.assertEqual(changes["udaje"][0]["po"]["potvrzeno"], "2027-01-10")


if __name__ == "__main__":
    unittest.main()
