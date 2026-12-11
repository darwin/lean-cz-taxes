#!/usr/bin/env python3
"""Regrese hledani ciselnych hodnot v citacich."""

from fractions import Fraction
import unittest

from check_quotes import period_errors, stated_values, value_errors as check_values
from source_batch import period_versions


def value_errors(quotes, constants):
    values = {name: [{"amount": v, "year": None} for v in group] for name, group in constants.items()}
    return check_values(quotes, values)


class StatedValuesTests(unittest.TestCase):
    def test_amounts_percentages_and_multiples(self):
        cases = [
            ("základní slevu ve výši 30 840 Kč na poplatníka", {30840}),
            ("nejvýše lze však uplatnit výdaje do částky 1 600 000 Kč", {1600000}),
            ("přesáhne 2 % ze základu daně anebo činí alespoň 1000 Kč.", {2, 1000}),
            ("15 % pro část základu daně do 36násobku průměrné mzdy", {15, 36}),
            ("příjem podle § 6 nebo 7 alespoň ve výši šestinásobku minimální mzdy", {6}),
            ("základu za rok 2024 činí 46 278 Kč.", {46278}),
            ("za rok 2024 činí 1,0581.", {Fraction(10581, 10000)}),
            ("činí 22\u00a0400\u00a0Kč", {22400}),
            ("Výše pojistného činí 13,5 % z vyměřovacího základu", {Fraction(27, 2)}),
            ("se rozumí dvanáctinásobek 50 % průměrné mzdy", {12, 50}),
            ("je částka ve výši čtyřicetiosminásobku průměrné mzdy", {48}),
            ("Rozhodná částka se sníží o jednu dvanáctinu za každý kalendářní měsíc", {12}),
            ("rozhodná částka činí 2,4násobek částky", {Fraction(12, 5)}),
            ("činí 1 234,50 Kč", {Fraction(2469, 2)}),
            ("částka −1 234,50 Kč, sazba 0,25 %", {Fraction(-2469, 2), Fraction(1, 4)}),
            ("Třicetišestinásobek nebo šestinásobek průměrné mzdy", {36, 6}),
            ("do třicetišestinásobku částky", {36}),
            ("nejméně 50 % daňového základu před rokem 2024 a od roku 2024 55 % daňového základu", {50, 55}),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(stated_values(text), expected)

    def test_references_are_not_values(self):
        for text in ("příjem podle § 6 nebo 7", "se použijí § 15 odst. 3 a 4", "let 2022 až 2026",
                     "bodů 1, 2, 7, 10, 17", "přesáhne dobu 3 let"):
            with self.subTest(text=text):
                self.assertEqual(stated_values(text), set())

    def test_value_must_stand_in_own_quote(self):
        quotes = [{"kind": "rule", "ids": ["credit"], "text": "slevu ve výši 30 840 Kč"},
                  {"kind": "rule", "ids": ["limit"], "text": "nepřesáhne 68 000 Kč"},
                  {"kind": "excluded", "ids": ["credit"], "text": "částka 1 000 Kč na jedno včelstvo"}]
        self.assertEqual(value_errors(quotes, {"credit": ["30840"], "limit": ["68000"]}), [])
        for values in ({"credit": ["30480"]}, {"credit": ["68000"]}, {"credit": ["840"]}, {"missing": ["1"]},
                       {"credit": ["1000"]}):
            with self.subTest(values=values):
                self.assertEqual(len(value_errors(quotes, values)), 1)

    def test_amount_must_be_identifiable_within_quote(self):
        context = {"kind": "rule", "ids": ["first", "second"], "text": "15 204 Kč na první, 22 320 Kč na druhé"}
        first = {"kind": "rule", "ids": ["first"], "text": "15 204 Kč na první"}
        second = {"kind": "rule", "ids": ["second"], "text": "22 320 Kč na druhé"}
        values = {"first": ["15204"], "second": ["22320"]}
        self.assertEqual(value_errors([context, first, second], values), [])
        self.assertEqual(len(value_errors([context, first], values)), 1)
        self.assertEqual(len(value_errors([context, first, second], {"first": ["22320"], "second": ["15204"]})), 2)

    def test_year_bound_values(self):
        def check(values, quoted):
            quotes = [{"kind": "rule", "ids": ["p"], "year": year, "text": f"{amount} Kč",
                       "source": "predpis_2025-01-01"} for year, amount in quoted]
            return check_values(quotes, {"p": [{"amount": str(amount), "year": year} for year, amount in values]})
        expected = [(2026, 100), (2027, 200)]
        self.assertEqual(check(expected, expected), [])
        errors = check([(2026, 200), (2027, 100)], expected)
        self.assertEqual(len(errors), 2)
        self.assertIn("2026", errors[0])
        self.assertIn("2027", errors[1])
        same = [(2026, 100), (2027, 100)]
        self.assertEqual(check(same, same), [])

    def test_versions_in_force_during_period(self):
        period = {"from": "2026-01-01", "through": "2026-12-31"}
        dates = ["0000-00-00", "2025-10-01", "2026-01-01", "2026-04-01", "2026-08-01", "2027-01-01"]
        self.assertEqual(period_versions(dates, period), ["2026-01-01", "2026-04-01", "2026-08-01"])
        self.assertEqual(period_versions(["2025-10-01", "2026-04-01", "2027-01-01"], period),
                         ["2025-10-01", "2026-04-01"])

    def test_changed_node_needs_quote_of_each_form(self):
        texts = {"act_2026-01-01": {"a": "stejny", "b": "puvodni"},
                 "act_2026-07-01": {"a": "stejny", "b": "zmeneny"},
                 "act_2026-08-01": {"a": "stejny", "b": "zmeneny"},
                 "act_2020-01-01": {"b": "stary"}, "other_2026-08-01": {"b": "jiny"}}
        versions = ["2026-01-01", "2026-07-01", "2026-08-01"]

        def errors(*cited):
            quotes = [{"ids": ["x"], "source": source, "path": path} for source, path in cited]
            return period_errors(quotes, texts.__getitem__, "act", versions)

        self.assertEqual(errors(("act_2026-08-01", "a"), ("act_2020-01-01", "b"), ("other_2026-08-01", "b")), [])
        self.assertEqual(errors(("act_2026-01-01", "b"), ("act_2026-07-01", "b")), [])
        self.assertEqual(errors(("act_2026-01-01", "b"), ("act_2026-08-01", "b"), ("act_2026-08-01", "b")), [])
        self.assertEqual(len(errors(("act_2026-08-01", "b"))), 1)
        self.assertEqual(len(errors(("act_2026-01-01", "b"))), 2)
        self.assertEqual(len(errors(("act_2026-01-01", "b"), ("act_2020-01-01", "b"))), 2)
        self.assertTrue(errors(("act_2020-01-01", "b")))


if __name__ == "__main__":
    unittest.main()
