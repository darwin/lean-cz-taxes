#!/usr/bin/env python3
"""Zkouska, zda vety odmitnou pokazene pravidlo."""

import unittest

import fixtures

import mutate_rules as tool

MODULE = "CzLaw.Zdp.Odpisy"


class MutateRulesTests(unittest.TestCase):
    def test_depreciation(self):
        """Hranice, orez i tabulka sazeb. Prezit smeji jen prijate zmeny tabulky."""
        changes, untested = tool.measure([MODULE], ["bounded", "eligible", "schedules"], parallel=2)
        counts = {name: sum(c["deklarace"] == f"{MODULE}.{name}" for c in changes) for name in ("bounded", "eligible", "schedules")}
        self.assertEqual(sum(counts.values()), len(changes))
        # Sest radku tabulky, v kazdem doba a tri sazby, kazda nahoru i dolu.
        self.assertEqual(counts["schedules"], 48)
        self.assertGreater(min(counts["bounded"], counts["eligible"]), 3)
        self.assertEqual(untested, [])
        entries = tool.accepted_changes()[MODULE]
        self.assertEqual(tool.compare(MODULE, changes, entries), [])
        self.assertEqual(len(tool.compare(MODULE, changes, [])), len(entries))
        strict = next(c for c in changes if c["pred"] == f"c.price + c.costs > {MODULE}.threshold")
        self.assertEqual((strict["po"], strict["odmitla"]), (f"c.price + c.costs ≥ {MODULE}.threshold", f"{MODULE}.depreciates_iff"))

    def test_shared_proofs(self):
        """Dukazy vice vet nad touz zmenou. Spolecne pomocne vety se smeji zalozit jen jednou."""
        changes, _ = tool.measure(["CzLaw.Dnv.Priznani"], ["dueAfter"], parallel=1)
        strict = next(c for c in changes if c["pred"] == "due.last.toEpochDay.val < filed.last.toEpochDay.val")
        self.assertEqual((strict["nejasne"], len(strict["prosly"])), ([], 3))

    def test_unknown_selection(self):
        with self.assertRaisesRegex(ValueError, "žádné pravidlo"):
            tool.measure([MODULE], ["nic"], parallel=1)

    def test_state(self):
        base = {"lisiSe": True, "prosly": [], "nejasne": []}
        for entry, expected in (({"odmitla": "a"}, "odmitnuta"), ({"nesestaveno": "a"}, "nesestavena"), (base, "nehlidana"),
                                (dict(base, prosly=["a"]), "nehlidana"), (dict(base, nejasne=["a"]), "nerozhodnuta"),
                                (dict(base, lisiSe=None), "nehlidana"), (dict(base, lisiSe=False, nejasne=["a"]), "beze zmeny")):
            with self.subTest(entry):
                self.assertEqual(tool.state(entry), expected)

    def test_compare(self):
        change = {"deklarace": "a", "pred": "x", "po": "y", "stav": "nehlidana"}
        entry = {"deklarace": "a", "pred": "x", "po": "y", "duvod": "d"}
        self.assertEqual(tool.compare("M", [change], [entry]), [])
        self.assertIn("žádná věta změnu neodmítla", *tool.compare("M", [change], []))
        self.assertIn("přijatou změnu už věta odmítá", *tool.compare("M", [dict(change, stav="odmitnuta")], [entry]))


if __name__ == "__main__":
    unittest.main()
