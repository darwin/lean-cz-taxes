#!/usr/bin/env python3
"""Regrese skutecne vyzkousenych rozhovoru. Modely agentu v CI nespoustime."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from model_cli import ROOT
from scenarios import compile_document

CASES = ROOT / "examples/zkousky"
# Ocekavane vysledky syntetickych prikladu v poradi variant nebo let.
VISITS = {
    "01": ("tok", [692088, 769664]),
    "02": ("doplatek", [-2840, -5840]),
    "03": ("dan", [65160, 72660]),
    "04": ("duchodove", [17948, 0]),
    "05": ("dan", [6960, 5160]),
    "06": ("dan", [59160, 59160, 69660]),
    "07": ("dan", [31236, 29886]),
    "08": ("tok", [471240, 493260]),
    "09": ("odvody", [133632, 136632]),
    "10": ("dan-celkem", [1500, 0]),
}


def query(path, command, *args):
    proc = subprocess.run([ROOT / "cz-tax", command, path, "--json", *args],
                          text=True, encoding="utf-8", capture_output=True, timeout=90)
    if proc.returncode:
        raise AssertionError(f"{path}: {proc.stderr}")
    return json.loads(proc.stdout)


def calculate(path, purpose, command):
    return query(path, command, "--strict", "--ucel", purpose)


class VisitTests(unittest.TestCase):
    def test_published_results(self):
        table = (CASES / "README.md").read_text(encoding="utf-8").splitlines()
        for name, (purpose, values) in VISITS.items():
            with self.subTest(case=name):
                row, = [line for line in table if line.startswith(f"| [{name} ")]
                amounts = [f"{n:,}".replace(",", " ").replace("-", "−") for n in values]
                self.assertIn(f"]({name}/plan.md) | `{purpose}` | {' a '.join(amounts[:-1])} | {amounts[-1]} |", row)

    def two_visits(self, root, name):
        purpose, expected = VISITS[name]
        path = root / name / "plan.md"
        text = path.read_text(encoding="utf-8")
        original, _ = text.split("\n<!-- dalsi-navsteva -->\n")
        doc = compile_document(path)
        key = "roky" if doc.series else "varianty"
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / path.name
            for extra in path.parent.glob("*.md"):
                if extra.name != path.name:
                    shutil.copyfile(extra, first.parent / extra.name)
            first.write_text(original, encoding="utf-8")
            self.assertEqual(compile_document(first).data[key], doc.data[key][:-1])
            initial = calculate(first, purpose, "check")["kontrola"]["polozky"]
        current = calculate(path, purpose, "years" if doc.series else "run")
        items = current["kontrola"]["polozky"]
        self.assertEqual(initial, items[:-1])
        self.assertEqual([item["hodnota"] for item in items], expected)
        if doc.series:
            self.assertEqual([year["ztraty"] for year in current["roky"]],
                             [[], [{"rok": 2025, "uplatneno": 50000, "proDalsiRok": 30000}],
                              [{"rok": 2025, "uplatneno": 30000, "proDalsiRok": 0}]])
        else:
            self.assertEqual(doc.sections[-1].base, doc.sections[0].name)
            self.assertEqual(current["varianty"][-1]["zaklad"], items[0]["nazev"])
        if name == "04":
            clean = calculate(path.with_name("cisty.md" if root == CASES else "model.md"), purpose, "check")
            self.assertEqual(clean["kontrola"]["polozky"][0]["hodnota"], 0)
            pair, = calculate(path, purpose, "diff")
            self.assertEqual(pair["rozdily"][0]["ucast"], {"pred": "ano", "po": "ne"})
        if name == "07":
            source = "rodina-2026.md" if root == CASES else "rodina.md"
            self.assertEqual(doc.sections[0].sources["odpocty.uroky"].file, source)
            self.assertEqual(doc.sections[1].sources["odpocty.uroky"].file, "plan.md")
            before, after = query(path, "pending")["oddily"]
            # V prvni serii byl odhad pouze v proze, v opakovani i primo u hodnoty.
            estimates = [] if root == CASES else [("odpocty.uroky", source)]
            self.assertEqual([(x["pole"], x["soubor"]) for x in before["odhady"]], estimates)
            self.assertEqual(after["odhady"], [])
        if name == "09":
            self.assertEqual([x["odhady"] for x in query(path, "pending")["oddily"]], [[], []])
            self.assertIn("rok.odhad", [n["id"] for n in current["kontrola"]["upozorneni"]])

    def test_returning_clients(self):
        for root in (CASES, CASES / "opakovani"):
            self.assertEqual({p.parent.name for p in root.glob("*/plan.md")}, set(VISITS))
            for name in VISITS:
                with self.subTest(root=root.name, case=name):
                    self.two_visits(root, name)


if __name__ == "__main__":
    unittest.main()
