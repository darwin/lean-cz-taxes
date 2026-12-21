#!/usr/bin/env python3
"""Shoda zapisu scenaru, primeho JSON, rozbaleni a puvodu udaju."""

import json
import subprocess
import unittest

from fixtures.names import CSV_INPUT, FUTURES, MARKDOWN, OLD
from fixtures.scenario import ScenarioCase
from model_cli import MODEL_BIN, money_json, read_input, run_model
import snapshots


class NameTests(ScenarioCase):
    def test_existing_input(self):
        path = self.write(MARKDOWN)
        self.assertEqual(self.cli("preloz", path), money_json(OLD) + "\n")
        rows = run_model(OLD)["varianty"]
        self.assertEqual([r["castky"]["danPoBonusu"] for r in rows], [59163, 59160])
        self.assertEqual(rows[0]["broker"]["soucty"][0],
                         {"prijemKc": 50000, "danKc": 7500, "stat": "A", "udalosti": ["call"]})
        self.assertNotIn("broker", rows[1])

    def test_existing_csv(self):
        (self.root / "broker.csv").write_text(FUTURES, encoding="utf-8")
        path = self.write(CSV_INPUT)
        data = json.loads(self.cli("preloz", path))
        row, = run_model(data)["varianty"]
        self.assertEqual(row["pouziteVyklady"][0]["id"], "derivatives.contracts.mechanism")
        position, = json.loads(self.cli("kontrakty", path, "--json"))["varianty"]
        self.assertEqual(position["celkem"], -40000)
        origin = position["puvod"]["broker.kontrakty.den.nastroj"]
        self.assertEqual((origin["soubor"], origin["radek"], origin["sloupec"]), ("broker.csv", 3, 3))

    def test_repeated_key(self):
        # Ruzne vstupni body mely ruzna pravidla uz pred pridanim dalsich jmen.
        raw = '{"rok":2026,"varianty":[{"nazev":"A","zamestnani":1,"zamestnani":600000}]}'
        path = self.root / "vstup.json"
        path.write_text(raw, encoding="utf-8")
        self.assertEqual(read_input(path)["varianty"][0]["zamestnani"], 600000)
        with self.assertRaisesRegex(ValueError, "Opakovaný klíč"):
            snapshots.read_input(path)
        res = subprocess.run([MODEL_BIN, "--data", "-"], text=True, input=raw, capture_output=True)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("duplicate object key", res.stderr)


if __name__ == "__main__":
    unittest.main()
