#!/usr/bin/env python3
"""Odmitnuti vet, ktere by v sestaveni prosly jen proto, ze je jadro Leanu nevidelo."""

import os
import unittest
from unittest.mock import patch

import fixtures

import check_kernel as tool
from model_cli import run_lake

# Lean prvni vetu bez kontroly jadra prijme a druha pak podle vypisu axiomu na nicem nestoji.
FORGED = """import Lean
open Lean
set_option debug.skipKernelTC true in
run_meta
  addDecl (.thmDecl { name := `forged, levelParams := [], type := mkNatEq (mkNatLit 1) (mkNatLit 2),
                      value := mkApp2 (.const ``Eq.refl [1]) (.const ``Nat []) (mkNatLit 1) })
theorem consequence : 1 = 2 ∧ 1 = 1 := ⟨forged, rfl⟩
#print axioms consequence
theorem unfinished : 1 = 2 := sorry
theorem honest : 1 = 1 := rfl
"""


class CheckKernelTests(unittest.TestCase):
    def test_forged(self):
        """Podvrzena veta, jeji dusledek, sorry ani chybejici jmeno neprojdou."""
        folder = fixtures.temporary_directory(self)
        source = folder / "Forged.lean"
        source.write_text(FORGED, encoding="utf-8")
        built = run_lake("env", "lean", "-R", folder, "-o", source.with_suffix(".olean"), source, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(built.returncode, 0, built.stdout)
        self.assertIn("'consequence' does not depend on any axioms", built.stdout)
        with patch.dict(os.environ, LEAN_PATH=str(folder)):
            count, reason = tool.checked(["honest"], "Forged")
            self.assertIsNone(reason)
            self.assertGreater(count, 0)
            for name, message in (("forged", "odmítlo"), ("consequence", "odmítlo"), ("unfinished", "sorryAx"), ("missing", "not found")):
                with self.subTest(name):
                    count, reason = tool.checked([name], "Forged")
                    self.assertIsNone(count)
                    self.assertIn(message, reason)

    def test_limits(self):
        """Dukaz, ktery by zaplnil pamet nebo nedobehl, se ukonci."""
        name = "CzLaw.Zdp.Dppo.legal_form_2026"
        for limit, message in (("MEMORY", "paměti"), ("LIMIT", "nedoběhlo")):
            with self.subTest(limit), patch.object(tool, limit, 0):
                self.assertIn(message, tool.checked([name])[1])

    def test_rejected(self):
        """Hledani viniku projde jen vety z modulu, ktery neprosel."""
        theorems = {"A.x": {"modul": "A"}, "A.y": {"modul": "A"}, "B.x": {"modul": "B"}}
        asked = []

        def checked(names):
            asked.append(names)
            return (None, "chyba") if "A.y" in names else (1, None)
        with patch.object(tool, "checked", checked):
            self.assertEqual(tool.rejected(theorems), [("A.y", "chyba")])
        self.assertCountEqual(asked, [["A.x", "A.y"], ["B.x"], ["A.x"], ["A.y"]])


if __name__ == "__main__":
    unittest.main()
