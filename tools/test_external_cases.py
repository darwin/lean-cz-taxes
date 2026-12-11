#!/usr/bin/env python3
"""Regrese formatu zaznamu vnejsich pripadu a porovnani s modelem."""

from decimal import Decimal
from fractions import Fraction
import json
import unittest

from external_cases import (CaseError, EXAMPLES, check_case, check_record, collect, compare, evaluate, family,
                            form_number, path_value, read_record, record_paths, text_values)


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.form = read_record(EXAMPLES / "formulare" / "dpfdp7.json")
        self.command, self.selectors = check_record(self.form, "formulare")

    def rejected(self, record=None, case=None):
        record = record or self.form
        with self.assertRaises(CaseError):
            command, selectors = check_record(record)
            check_case(record, command, selectors, case or record["priklady"][0])

    def test_record_needs_source_and_case(self):
        source = self.form["zdroj"]
        self.rejected(dict(self.form, priklady=[]))
        self.rejected(dict(self.form, zdroj=dict(source, struktura=" ")))
        self.rejected(dict(self.form, zdroj=dict(source, druh="odhad")))
        self.rejected(dict(self.form, prikaz="scan"))
        self.rejected(dict(self.form, mimoModel=[{"nazev": "priloha", "duvod": " "}]))
        with self.assertRaises(CaseError):
            check_record(self.form, "priklady")
        example = dict(self.form, zdroj={"druh": "vyuka", "nazev": "cviceni", "url": "https://example.org/"})
        self.assertEqual(check_record(example, "priklady")[0], "dpfo")
        with self.assertRaises(CaseError):
            check_record(dict(example, zdroj=dict(example["zdroj"], struktura="1")))

    def test_case_needs_verification_and_computed_row(self):
        case = self.form["priklady"][0]
        self.rejected(case=dict(case, obdobi=2000, srovnatelnost=" "))
        self.rejected(case=dict(case, zadano=case["hodnoty"]))
        self.rejected(case=dict(case, overeno="9. 12. 2026"))
        self.rejected(case=dict(case, vstup={}))
        self.rejected(case={k: v for k, v in case.items() if k != "zadano"})
        self.rejected(case=dict(case, odchylky={"duvod": "", "model": {"54": 1}}))
        same = dict(case, odchylky={"duvod": "bez rozdilu", "model": {"60": case["hodnoty"]["60"]}})
        self.rejected(case=same)

    def test_difference_needs_recorded_reason(self):
        case = self.form["priklady"][0]
        lookup, declared = evaluate(self.command, [case])[0]
        self.assertEqual(compare(self.form, self.command, self.selectors, case, lookup), (8, 1))
        self.assertIn("CzLaw.Zdp.Dpfo.giftDeduction", declared)
        unexplained = {k: v for k, v in case.items() if k != "odchylky"}
        with self.assertRaisesRegex(CaseError, "radek 54"):
            compare(self.form, self.command, self.selectors, unexplained, lookup)
        stale = dict(case, odchylky={"duvod": "uz neplati", "model": {"54": Decimal("90042.6"), "60": 1}})
        with self.assertRaisesRegex(CaseError, "radek 60.*podle zapsane odchylky"):
            compare(self.form, self.command, self.selectors, stale, lookup)

    def test_numbers_stay_exact(self):
        self.assertEqual(json.dumps(form_number("9007199254740993.0")), "9007199254740993")
        self.assertEqual(form_number("90042.6"), Decimal("90042.6"))
        self.assertEqual(Fraction(form_number("90042.6")), Fraction(450213, 5))

    def test_selectors(self):
        output = {"priznani": {"den": "2027-05-03"}, "zalohy": [{"den": "2027-02-08"}, {"den": "2027-03-08"}]}
        self.assertEqual(path_value(output, "priznani.den"), "2027-05-03")
        self.assertEqual(path_value(output, "zalohy[1].den"), "2027-03-08")
        self.assertEqual(text_values("Obrat za rok 2025: 2 000 001 Kc\nPlatcovstvi DPH: nevznika\ncelkem: 8 716"),
                         {"Obrat za rok 2025": 2000001, "Platcovstvi DPH": "nevznika", "celkem": 8716})
        self.assertEqual(family("mzda 11: cista mzda"), "mzda N: cista mzda")
        self.assertEqual(family("DPP 2/12: srazka"), "DPP N/N: srazka")
        self.assertEqual(family("zdravotni: zaloha 7"), "zdravotni: zaloha N")
        self.assertEqual(family("dilci zaklad § 7"), "dilci zaklad § 7")

    def test_other_commands(self):
        record = {"zdroj": {"druh": "uredni-priklad", "nazev": "lhuty", "url": "https://example.org/"}, "prikaz": "terminy",
                  "radky": {"priznani": {"nazev": "Lhuta priznani", "model": "priznani.den"}},
                  "priklady": [{"nazev": "elektronicke podani", "popis": "Priznani za rok 2026 podane elektronicky.", "obdobi": 2026,
                                "overeno": "2026-12-11", "obdobiModelu": 2026, "vstup": {"rok": 2026, "lhutaPriznani": 4},
                                "hodnoty": {"priznani": "2027-05-03"}}]}
        command, selectors = check_record(record, "priklady")
        lookup, declared = evaluate(command, record["priklady"])[0]
        self.assertEqual(compare(record, command, selectors, record["priklady"][0], lookup), (1, 0))
        self.assertIn("CzLaw.DanovyRad.Deadlines.filingDeadline", declared)
        self.assertNotIn("CzLaw.DanovyRad.Deadlines.taxDueDay", declared)

    def test_every_record_counts(self):
        """Odebrani kterehokoli zaznamu zmeni souhrn."""
        paths = record_paths()
        self.assertTrue(any(path.parent.name == "formulare" for path in paths))
        self.assertTrue(any(path.parent.name == "priklady" for path in paths))
        sources, _, _, errors = collect(paths[:1])
        self.assertEqual((len(sources), errors), (1, []))
        self.assertGreater(sources[0]["pripady"], 0)
        self.assertGreater(sources[0]["dopocitane"], 0)


if __name__ == "__main__":
    unittest.main()
