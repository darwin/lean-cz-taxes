#!/usr/bin/env python3
"""Format soukromych snimku a shoda pri prepoctu ulozeneho vstupu."""

from decimal import Decimal
import hashlib
import unittest
from unittest.mock import patch

from fixtures.scenario import EXAMPLES, ScenarioCase
from model_cli import money_json
import snapshots


class SnapshotTests(ScenarioCase):
    def test_formats(self):
        cases = (
            ("osvc", "cz-tax.snapshot/1", {}),
            ("holding", "cz-tax.snapshot/linked/1", dict(subjects=["dilna", "most"])),
            ("roky-holdingu", "cz-tax.snapshot/linked-years/1", {}),
            ("dph", "cz-tax.snapshot/vat/1", {}),
            ("nemovitosti", "cz-tax.snapshot/property/1", {}),
            ("vyklady", "cz-tax.snapshot/views/1", dict(views=True, both=True, purpose="dan")),
            ("vyplata", "cz-tax.snapshot/views/1", dict(views=True, subjects=["ja"])),
        )
        for name, schema, options in cases:
            with self.subTest(name=name):
                data, files, doc = snapshots.read_input(EXAMPLES / f"{name}.md", views=options.get("views", False))
                saved = snapshots.create(data, files, notes=doc.notes(), **options)
                self.assertEqual(saved["schema"], schema)
                keys = ["schema", "model", "podklady", "vstup", "otiskVstupu", "predpisy", "vysledek"]
                if doc.linked:
                    keys.append("subjekty")
                    self.assertEqual(saved["subjekty"], options.get("subjects", []))
                if any(doc.notes()):
                    keys.append("udaje")
                self.assertEqual(list(saved), keys + ["otisk"])
                path = self.root / f"{name}.json"
                snapshots.save(path, saved)
                original = path.read_bytes()
                self.assertEqual(original, (money_json(saved) + "\n").encode())
                loaded = snapshots.load(path)
                self.assertEqual(saved.pop("otisk"), snapshots.digest(loaded))
                self.assertEqual(saved, loaded)
                pair = snapshots.compare(loaded, loaded, summary=True)
                self.assertFalse(pair["prepocet"])
                self.assertEqual(pair["poctyZmen"], {})
                replay = snapshots.compare(loaded)
                self.assertTrue(replay["prepocet"] and replay["shodaVstupu"] and replay["shodaVysledku"])
                self.assertIsNone(replay["podklady"])
                self.assertEqual(path.read_bytes(), original)

    def test_canonical_input(self):
        data = {"b": [{"y": 0, "x": None}, False], "a": Decimal("12.30")}
        canonical = b'{"a":12.30,"b":[{"x":null,"y":0},false]}'
        expected = hashlib.sha256(canonical).hexdigest()
        self.assertEqual(snapshots.digest(data), expected)
        data["b"].reverse()
        self.assertNotEqual(snapshots.digest(data), expected)
        self.assertEqual(snapshots.changes(dict(a=0, b=None), dict(a=False, c=0)),
                         [dict(pole="a", pred=0, po=False), dict(pole="b", pred=None), dict(pole="c", po=0)])

    def test_both_checksums(self):
        data = dict(schema="cz-tax.snapshot/1", vstup={}, otiskVstupu=snapshots.digest({}))
        data["otisk"] = snapshots.digest(data)
        data["vstup"]["rok"] = 2026
        with self.assertRaisesRegex(ValueError, "Otisk snímku nesouhlasí"):
            snapshots.load_bytes(money_json(data).encode())
        del data["otisk"]
        data["otisk"] = snapshots.digest(data)
        with self.assertRaisesRegex(ValueError, "Otisk snímku nesouhlasí"):
            snapshots.load_bytes(money_json(data).encode())
        with self.assertRaisesRegex(ValueError, "Nepodporovaný formát"):
            snapshots.load_bytes(b'{"schema":"cz-tax.snapshot/2"}')

    def test_model_changed_during_calculation(self):
        data, files, _ = snapshots.read_input(EXAMPLES / "osvc.md")
        with patch("snapshots.version", side_effect=[dict(kod="a"), dict(kod="b")]), \
                self.assertRaisesRegex(ValueError, "Model se během výpočtu změnil"):
            snapshots.create(data, files)

    def test_row_identity(self):
        doc = dict(rok=2026, varianty=[dict(nazev="Plán")])
        other = dict(doc, rok=2027)
        self.assertEqual(list(snapshots.rows(dict(doklady=[doc, other]))), [(2026, "Plán"), (2027, "Plán")])
        with self.assertRaisesRegex(ValueError, "jednoznačné názvy"):
            snapshots.rows(dict(doklady=[doc, doc]))

        # I vetev bez dokladu se porovnava zvlast pro kazdy rezim korekci.
        branch = dict(rok=2026, varianta="Plán", subjekt="ja", otazka="volba", id="a", korekce="formulare")
        views = dict(druh="vyklady", doklady=[], vetve=[branch, dict(branch, korekce="zadne")])
        self.assertEqual(list(snapshots.rows(views)), [(2026, "Plán", "ja", "volba", "a", mode)
                                                     for mode in ("formulare", "zadne")])
        views["vetve"].append(dict(branch, revize=2))
        with self.assertRaisesRegex(ValueError, "více výsledků téže větve"):
            snapshots.rows(views)


if __name__ == "__main__":
    unittest.main()
