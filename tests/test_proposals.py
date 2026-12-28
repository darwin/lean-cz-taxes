#!/usr/bin/env python3
"""Zkouska vet modelu nad hodnotami z navrhu zakona."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from fixtures import ROOT
from fixtures.markdown import blocks
from model_cli import run_lake
from presentation import money, signed

import proposals as tool

OSVC, DPFO, FLAT = "CzLaw.SocialniPojistne.Osvc.", "CzLaw.Zdp.Dpfo.", "CzLaw.Zdp.PausalniRezim."


def run(*args):
    return subprocess.run([sys.executable, "-BEs", ROOT / "tools/proposals.py", *args], capture_output=True, text=True, encoding="utf-8")


def synthetic_bill(increase=100):
    changes = [("35ba/odst_1/pism_a", "creditTaxpayer", "30840", str(30840 + increase)),
               ("16/odst_1/pism_b", "rateHigh", "23", "24")]
    return {"rok": 2026, "obdobi": 10, "tisk": 9999, "verze": "syntetická", "stav": "navrh", "zdroj": "syntetický test",
            "zmeny": [{"zakon": "586/1992", "ustanoveni": path, "uzel": "norma/par_" + path, "deklarace": DPFO + name,
                       "pred": old, "po": new, "text": "Syntetická změna."} for path, name, old, new in changes]}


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
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "navrh.json"
            path.write_text(json.dumps(synthetic_bill()), encoding="utf-8")
            result = run("--vety", "--vzorku", "20", "--navrhy", path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Tisk 10/9999, syntetická, rok 2026", result.stdout)
            self.assertRegex(result.stdout, r"Neplatí: \d+")
            self.assertRegex(result.stdout, r"Platí dál: \d+ z \d+ vět")
            self.assertEqual(run("--vety", "--zpetne", "--navrhy", path).stdout, "")

    def test_bill_impact(self):
        """Na vsech radcich tabulky overime i shodu funkce z dukazu s upravenym modelem."""
        page = (ROOT / "doc/namety/zkouska-navrhu-zakona.md").read_text(encoding="utf-8")
        proof, = [body for _, lang, body in blocks(page) if lang == "lean"]
        wages = [1750000, 1772899, 1772900, 1772999, 1773000, 1800000]
        quotes = tool.law_quotes()
        steps = tool.numeric_steps(synthetic_bill(), quotes)
        for increase in (370, 371):
            steps["kroky"].append(tool.numeric_steps(synthetic_bill(increase), quotes)["kroky"][-1])
        profiles = {"rok": steps["rok"], "korekce": "zadne",
                    "varianty": [dict(nazev=str(w), zamestnani=w, vybranoSrazkou=True) for w in wages]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "mzdy.json"
            path.write_text(json.dumps(profiles), encoding="utf-8")
            states = tool.hypothetical(steps, path)
        for state in states:
            self.assertEqual(len(state), len(wages))
        for wage, *rows in zip(wages, *states):
            before, credit, after, short, enough = (row["castky"]["danPoBonusu"] for row in rows)
            cells = (money(wage), money(before), money(credit), money(after), signed(after - before) + " Kč")
            self.assertIn("| " + " | ".join(cells) + " |", page)
            self.assertLessEqual(enough, before)
            if wage == 1800000:
                self.assertGreater(short, before)
            for increase, tax in ((100, after), (370, short), (371, enough)):
                proof += f"\nexample : proposedTax {wage} {increase} = {tax} := by decide +kernel\n"
        result = run_lake("env", "lean", "--stdin", input=proof, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_change_of_one_year(self):
        """Sazba zmenena pro rok 2026 plati jen v nem. V roce 2025 zustava puvodni a vypocet dobehne."""
        change = {"deklarace": "CzLaw.Zdp.Dppo.corporateRate", "citatel": 22, "jmenovatel": 1, "rok": 2026}
        cases = [{"prikaz": "sro", "vstup": {"rok": year, "zisk": 1000000, "mesicniMzda": 0}} for year in (2025, 2026)]
        with tempfile.TemporaryDirectory() as folder:
            policy, inputs = Path(folder) / "zmena.json", Path(folder) / "pripady.json"
            policy.write_text(json.dumps({"rok": 0, "vypocet": "pripady", "kroky": [[], [change]]}), encoding="utf-8")
            inputs.write_text(json.dumps(cases), encoding="utf-8")
            tool.build_changed_model()
            before, after = tool.run_proposal(policy, inputs)
        self.assertEqual(before[0], after[0])
        self.assertIn("vystup", after[1])
        self.assertNotEqual(before[1], after[1])

    def test_arguments(self):
        for args, message in ((("--vety", "profily.json"), "zadejte profily, nebo volbu --vety"), ((), "zadejte profily, nebo volbu --vety"),
                              (("--vety", "--tisk", "10/11", "--model-navrhu", "model"), "jen u číselných změn")):
            with self.subTest(args):
                result = run(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
