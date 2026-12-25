#!/usr/bin/env python3
"""Zkouska vet modelu nad hodnotami z navrhu zakona."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import fixtures
from model_cli import ROOT

import proposals as tool

OSVC, DPFO, FLAT = "CzLaw.SocialniPojistne.Osvc.", "CzLaw.Zdp.Dpfo.", "CzLaw.Zdp.PausalniRezim."


def run(*args):
    return subprocess.run([sys.executable, "-BEs", ROOT / "tools/proposals.py", *args], capture_output=True, text=True, encoding="utf-8")


class ProposalTheoremTests(unittest.TestCase):
    def test_enacted_bill(self):
        """Tisk 11 snizil minimum. S puvodnimi 40 % castky pro rok 2026 neplati, monotonie pojistneho ano."""
        change = {"deklarace": OSVC + "mainMinimumPct", "citatel": 40, "jmenovatel": 1}
        rows = {row["veta"]: row for row in tool.theorems(2026, [change], samples=8000, parallel=2)}
        states = {name: row["stav"] for name, row in rows.items()}
        self.assertEqual(set(states.values()), {"plati", "neplati", "nevime"})
        self.assertEqual(states[OSVC + "premiumFor_mono"], "plati")
        # Priklad rozhodne jadro, hranice u trojice parametru az protipriklad pobliz cisla ve vyroku.
        self.assertEqual(states[FLAT + "annual_amounts_2026"], "neplati")
        self.assertEqual(states[FLAT + "trade_flat_cheaper_iff"], "neplati")
        # Dolni mez plati i s vyssim minimem, jeji dukaz ale pouziva konkretni castku.
        self.assertEqual(states[OSVC + "premium_lower_bound_2026"], "nevime")
        self.assertTrue(rows[FLAT + "annual_amounts_2026"]["popis"])

    def test_command(self):
        """Navrh meni dve hodnoty najednou. Veta o obou musi videt obe."""
        changes = [("35ba/odst_1/pism_a", "creditTaxpayer", "30840", "30940"), ("16/odst_1/pism_b", "rateHigh", "23", "24")]
        bill = {"rok": 2026, "obdobi": 10, "tisk": 9999, "verze": "syntetická", "stav": "navrh", "zdroj": "syntetický test",
                "zmeny": [{"zakon": "586/1992", "ustanoveni": path, "uzel": "norma/par_" + path, "deklarace": DPFO + name, "pred": old, "po": new,
                           "text": "Syntetická změna."} for path, name, old, new in changes]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "navrh.json"
            path.write_text(json.dumps(bill), encoding="utf-8")
            result = run("--vety", "--vzorku", "20", "--navrhy", path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Tisk 10/9999, syntetická, rok 2026", result.stdout)
            self.assertRegex(result.stdout, r"Neplatí: \d+")
            self.assertRegex(result.stdout, r"Platí dál: \d+ z \d+ vět")
            self.assertEqual(run("--vety", "--zpetne", "--navrhy", path).stdout, "")

    def test_arguments(self):
        for args, message in ((("--vety", "profily.json"), "zadejte profily, nebo volbu --vety"), ((), "zadejte profily, nebo volbu --vety"),
                              (("--vety", "--tisk", "10/11", "--model-navrhu", "model"), "jen u číselných změn")):
            with self.subTest(args):
                result = run(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
