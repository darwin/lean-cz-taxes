#!/usr/bin/env python3
"""Regrese hledani ciselnych hodnot v citacich."""

from fractions import Fraction
import unittest
from unittest.mock import patch

from fixtures import temporary_directory

import check_quotes
from check_quotes import (by_provision, check_period, documented_end, in_force, provision, stands_whole, stated_values,
                          value_errors as check_values)
from model_cli import run_lake
from source_batch import period_versions


def period_errors(*args):
    return check_period(*args)[0]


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
            ("odchylka nepřesáhne 10 procentních bodů", {10}),
            # Hodiny jsou hodnotou jen v uryvku bez jineho cisla.
            ("překročí v kalendářním měsíci 138 hodin", {138}),
            # Cele cislo v bunce tabulky je hodnotou jen za slovnim popisem.
            ("01 | Zemědělství | 7 02 | Lesnictví", {7}),
            ("55 | Ubytování | 4,2 60-64 | Doprava", {Fraction(21, 5)}),
            ("05 | Rybolov", set()),
            ("minimální mzda pro 40 hodin týdně činí 134,40 Kč za hodinu", {Fraction(672, 5)}),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(stated_values(text), expected)

    def test_amount_needs_whole_number_in_source(self):
        for excerpt, node in (("600 000 Kč", "1 600 000 Kč"), ("5 %", "15 %"), ("5 %", "13,5 %"),
                              ("1,05", "1,0581"), ("5 Kč", "−5 Kč"), ("5 Kč", "- 5 Kč"),
                              ("8 hodin", "138 hodin"),
                              ("šestinásob", "třicetišestinásobek")):
            with self.subTest(excerpt=excerpt, node=node):
                self.assertEqual(stated_values(excerpt, node), set())
                self.assertEqual(stated_values(excerpt, f"{node} nebo {excerpt}."), stated_values(excerpt))
        self.assertEqual(stated_values("− 1 200 Kč", "rozdíl − 1 200 Kč"), {-1200})
        self.assertEqual(stated_values("5 % a 5 %", "15 % a 5 % nebo 5 % a 15 %"), set())

    def test_clipped_cap_in_model_export(self):
        data = check_quotes.law_quotes()
        name = "CzLaw.Zdp.Dpfo.flatCraftCap"
        data["values"][name][0]["amount"] = "600000"
        for quote in data["quotes"]:
            if name in quote["ids"]:
                quote["text"] = "600 000 Kč"
        with patch("check_quotes.law_quotes", return_value=data):
            with self.assertRaisesRegex(SystemExit, "flatCraftCap.*600000"):
                check_quotes.main()

    def test_periods_in_months_and_years(self):
        """Delka lhuty je hodnota, obecna zminka o letech ne."""
        self.assertEqual(stated_values("v období zahrnujícím 60 po sobě jdoucích měsíců"), {60})
        self.assertEqual(stated_values("Lhůta činí 5 let a počíná běžet"), {5})
        self.assertEqual(stated_values("od konce období uplynuly méně než 3 roky"), {3})
        self.assertEqual(stated_values("lhůta se prodlužuje na 10 let"), {10})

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

    def test_shared_rule_in_each_year(self):
        old = "norma/par_16/odst_1"
        new = "norma/hlava_2/par_16/odst_1"
        source = {"act_2025-01-01": {old: "prvni zneni"}, "act_2026-01-01": {new: "prvni zneni"}}
        theorem = {"ids": ["tax16_mono"], "kind": "rule", "source": "act_2026-01-01", "path": new}
        years = ["2025-01-01", "2026-01-01"]
        def errors(*quotes):
            return period_errors(quotes, source.__getitem__, "act", years[:1], years, 2025)
        self.assertEqual(check_period([theorem], source.__getitem__, "act", years[:1], years, 2025), ([], {"tax16_mono"}))
        self.assertNotIn("tax16_mono", check_period([dict(theorem, year=2026)], source.__getitem__, "act", years[:1], years, 2025)[1])
        source["act_2025-01-01"][old] = "starsi zneni"
        self.assertTrue(errors(theorem))
        prior = dict(theorem, source="act_2025-01-01", path=old, year=2025)
        self.assertEqual(errors(theorem, prior), [])
        self.assertTrue(errors(theorem, dict(prior, ids=["jina_veta"])))
        self.assertTrue(errors(theorem, dict(prior, kind="input")))
        self.assertTrue(errors(theorem, dict(prior, year=2026)))

    def test_common_amount_needs_evidence_in_both_years(self):
        dates = ["2025-01-01", "2026-01-01"]
        source = {"act_2025-01-01": {"a": "puvodni strop 100 Kč"}, "act_2026-01-01": {"a": "novy strop 100 Kč"}}
        current = {"ids": ["cap"], "kind": "rule", "source": "act_2026-01-01", "path": "a", "text": "100 Kč"}
        prior = dict(current, source="act_2025-01-01", year=2025)
        def errors(q):
            return period_errors([current, q], source.__getitem__, "act", dates[:1], dates, 2025, {"cap": 100})
        self.assertEqual(errors(prior), [])
        self.assertTrue(errors(dict(prior, text="puvodni strop")))
        source["act_2025-01-01"]["a"] = "puvodni strop 1 100 Kč"
        self.assertTrue(errors(prior))
        source["act_2025-01-01"]["a"] += " a vedlejsi strop 100 Kč"
        self.assertEqual(errors(prior), [])

    def test_part_misfiled_under_appendix(self):
        """Cast zakona, kterou export v jednom zneni vede pod prilohou, patri k norme. Skutecna priloha ne."""
        self.assertEqual(provision("norma/oddil_1/cast_4/par_24/odst_2"), "norma/par_24/odst_2")
        self.assertEqual(provision("prilohy/priloha_2/cast_4:2/par_24/odst_2"), "norma/par_24/odst_2")
        for path in ("prilohy/priloha_2/cast_4/par_24/odst_2", "prilohy/priloha_2/cast_4:2/frag_1", "novela/oddil_2/par_29/bod_12"):
            self.assertEqual(provision(path), path)
        quote = {"source": "sb-1992-592_2026-11-01", "path": "norma/oddil_1/cast_4/par_24/odst_2", "kind": "rule",
                 "ids": ["rule"], "text": "do jednoho měsíce"}
        texts = {"sb-1992-592_2026-01-01": {"prilohy/priloha_2/cast_4:2/par_24/odst_2": "do jednoho měsíce"},
                 "sb-1992-592_2026-11-01": {"norma/oddil_1/cast_4/par_24/odst_2": "do jednoho měsíce"}}
        self.assertEqual(period_errors([quote], texts.__getitem__, "sb-1992-592", ["2026-01-01", "2026-11-01"]), [])
        texts["sb-1992-592_2026-01-01"] = {"prilohy/priloha_2/cast_4:2/par_24/odst_2": "do dvou měsíců"}
        self.assertEqual(period_errors([quote], texts.__getitem__, "sb-1992-592", ["2026-01-01", "2026-11-01"]),
                         ["sb-1992-592 norma/par_24/odst_2: podobu ze zneni 2026-01-01 zadna citace necerpa"])

    def test_excerpt_is_not_cut_inside_word(self):
        node = "zůstatky vytvořených rezerv22a) se zvýší o 5 500 Kč v roce 2027"
        for excerpt in (node, "vytvořených rezerv", "rezerv22a) se zvýší", "o 5 500 Kč", "v roce 2027"):
            with self.subTest(excerpt=excerpt):
                self.assertTrue(stands_whole(excerpt, node))
        for excerpt in ("ořených rezerv", "vytvořených rez", "rezerv22", "5 500 K", "v roce 202", "v roce 2028"):
            with self.subTest(excerpt=excerpt):
                self.assertFalse(stands_whole(excerpt, node))
        self.assertTrue(stands_whole("plat", "příplatek a plat"))

    def test_quoted_form_must_be_in_force(self):
        """Podoba zmenena v prubehu roku 2026 neplatila v roce 2027, i kdyz ji ulozene zneni obsahuje."""
        texts = {"act_2026-01-01": {"norma/par_14": "puvodni"}, "act_2026-07-01": {"norma/par_14": "zmenena"}}
        years = {2026: ["2026-01-01", "2026-07-01"], 2027: ["2026-07-01"]}
        def valid(version, **limits):
            quote = {"source": "act_" + version, "path": "norma/par_14", **limits}
            return in_force(quote, lambda source: by_provision(texts.__getitem__, source), years)
        self.assertTrue(valid("2026-01-01"))
        self.assertTrue(valid("2026-01-01", year=2026))
        self.assertTrue(valid("2026-07-01", year=2027))
        self.assertFalse(valid("2026-01-01", year=2027))
        self.assertFalse(valid("2026-01-01", since="2026-07-01"))
        self.assertFalse(valid("2026-07-01", until="2026-06-30"))

    def test_end_of_effect_needs_evidence(self):
        dates = ["2026-01-01", "2026-07-01"]
        self.assertTrue(documented_end({"until": "2026-06-30"}, dates, ""))
        self.assertFalse(documented_end({"until": "2026-05-31"}, dates, "do 31. května 2025"))
        self.assertTrue(documented_end({"until": "2021-08-02"}, dates, "podá přehled do 2. srpna 2021"))

    def test_wrong_period_in_model_export(self):
        data = check_quotes.law_quotes()
        def first(source, **fields):
            return next(q for q in data["quotes"] if q["source"].startswith(source) and
                        all(q.get(k) == v for k, v in fields.items()))
        first("sb-1992-586_2023", until="2023-12-31")["until"] = "2023-12-30"
        first("sb-1992-589_2020-06-01", year=2020)["year"] = 2027
        with patch("check_quotes.law_quotes", return_value=data):
            with self.assertRaises(SystemExit) as failure:
                check_quotes.main()
        self.assertRegex(str(failure.exception), "nedolozeny konec ucinnosti 2023-12-30")
        self.assertRegex(str(failure.exception), "sb-1992-589_2020-06-01 .* v roce 2027 neplatila")

    def test_provision_introduced_during_period(self):
        dates = ["2025-01-01", "2025-02-15", "2026-01-01"]
        source = {"act_" + d: ({"pravidlo": "stejne"} if i else {}) for i, d in enumerate(dates)}
        quote = {"ids": ["transfer"], "kind": "rule", "source": "act_2026-01-01", "path": "pravidlo"}
        def errors(q):
            return period_errors([q], source.__getitem__, "act", dates[:2], dates, 2025)
        self.assertTrue(errors(quote))
        self.assertEqual(errors(dict(quote, since=dates[1])), [])

    def test_provision_replaced_after_period(self):
        """Pravidlo platne do konce roku nepotrebuje citaci v pozdejsi podobe uzlu, bez omezeni ano."""
        dates = ["2026-01-01", "2027-01-01"]
        source = {"act_2026-01-01": {"mez": "presahly 50 000 Kc"}, "act_2027-01-01": {"mez": "presahly 100 000 Kc"}}
        old = {"ids": ["limit"], "kind": "rule", "source": "act_2026-01-01", "path": "mez"}
        new = {"ids": ["limit2027"], "kind": "rule", "source": "act_2027-01-01", "path": "mez", "since": "2027-01-01"}
        def errors(quotes, year):
            return period_errors(quotes, source.__getitem__, "act", [dates[year - 2026]], dates, year)
        self.assertEqual(errors([old, new], 2027), ["limit: act mez nema v roce 2027 citaci druhu rule"])
        limited = dict(old, until="2026-12-31")
        self.assertEqual((errors([limited, new], 2027), errors([limited, new], 2026)), ([], []))


class AssumptionTests(unittest.TestCase):
    def test_assumption_marked_as_rule_is_refused(self):
        """Predpoklad roku bez vyhlasenych parametru nesmi nest law_rule: kontrola pravidel sestaveni odmitne."""
        source = ("import CzLaw\nnamespace CzLaw.Zdp.Dpfo\ndef Assumption.guess : Int := 1\n"
                  "attribute [law_rule] Assumption.guess\nend CzLaw.Zdp.Dpfo\n"
                  "run_cmd Lean.Elab.Command.liftCoreM CzLaw.checkLawRules\n")
        path = temporary_directory(self) / "Guess.lean"
        path.write_text(source, encoding="utf-8")
        result = run_lake("env", "lean", path, text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Predpoklad CzLaw.Zdp.Dpfo.Assumption.guess nesmi nest law_rule ani citaci", result.stdout + result.stderr)
        # Stejna deklarace bez oznaceni kontrolou projde.
        path.write_text(source.replace("attribute [law_rule] Assumption.guess\n", ""), encoding="utf-8")
        self.assertEqual(run_lake("env", "lean", path, capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
