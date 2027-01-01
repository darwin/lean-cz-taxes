#!/usr/bin/env python3
"""Regrese formatu zaznamu vnejsich pripadu a porovnani s modelem."""

from decimal import Decimal
from fractions import Fraction
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from fixtures import ROOT

from case_comparison import Comparison, evidence, prepare, required_evidence
from case_model import evaluate, path_value, text_values
from case_records import VALIDATION, CaseError, check_case, check_record, form_number, read_record, record_paths
from case_summary import Coverage, family, project_scope, rule_declarations, summary
from external_cases import collect
from mutate_constants import CaseRequest, batch_report, mutations, step_size


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.form = read_record(VALIDATION / "formulare" / "dpfdp7.json")
        self.command, self.selectors = check_record(self.form, "formulare")

    def test_project_scope(self):
        quotes = [dict(kind="rule", ids=["a", "b"]), dict(kind="rule", ids=["a"]), dict(kind="input", ids=["c"])]
        rules = rule_declarations(quotes)
        self.assertEqual(rules, {"a", "b"})
        czech, english = project_scope([dict(pripady=2), dict(pripady=3)], rules, quotes,
                                       {"a": dict(druh="obecna"), "b": dict(druh="priklad"), "c": dict(druh="obecna")})
        self.assertEqual([line.split("|")[2].strip() for line in czech[2:]], ["2", "3", "3", "5"])
        self.assertEqual([line.split("|")[2].strip() for line in english[2:]], ["3", "2", "3", "5"])
        self.assertIn("2 obecných a 1 konkrétních", czech[3])
        self.assertIn("2 with parameters and 1 about concrete cases", english[2])

    def test_linked_sources(self):
        for file, field in [("podnikmag-fond", "majetek"), ("poradce-holding", "rezie"), ("pohoda-fond", "srazka")]:
            record = read_record(VALIDATION / "priklady" / (file + ".json"))
            command, selectors = check_record(record, "priklady")
            case, = record["priklady"]
            lookup, declared, _ = evaluate(command, [case])[0]
            self.assertFalse(declared)
            prepare(record, command, selectors, case).compare(lookup)
            self.assertTrue(declared)
            case["hodnoty"][field] += 1
            with self.assertRaisesRegex(CaseError, "ocekavano"):
                prepare(record, command, selectors, case).compare(lookup)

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

    def test_ruling_names_its_support(self):
        """U rozsudku musi byt videt, odkud vysledek je a cim ho soud podlozil. Jinam tyto udaje nepatri."""
        ruling = {"cj": "1 Afs 37/2023-30", "den": "2024-01-31", "bod": "1 a 24", "opora": "potvrdil", "dalsiPostup": "neoveren"}
        source = {"druh": "rozsudek", "nazev": "rozhodnuti", "url": "https://example.org/"}
        record = dict(self.form, zdroj=source)
        case = {k: v for k, v in dict(self.form["priklady"][0], url="https://example.org/1", rozhodnuti=ruling).items()
                if k != "overujeKorekce"}
        command, selectors = check_record(record, "rozsudky")
        self.assertTrue(check_case(record, command, selectors, case))
        for change in ({"opora": "tvrdi zalobce"}, {"bod": " "}, {"den": "31. 1. 2024"}, {"cj": "1 Afs 37/2023"}):
            self.rejected(record, dict(case, rozhodnuti=dict(ruling, **change)))
        self.rejected(record, {k: v for k, v in case.items() if k != "url"})
        self.rejected(record, {k: v for k, v in case.items() if k != "rozhodnuti"})
        self.rejected(record, dict(case, rozhodnuti={k: v for k, v in ruling.items() if k != "dalsiPostup"}))
        self.rejected(case=dict(self.form["priklady"][0], rozhodnuti=ruling))
        with self.assertRaises(CaseError):
            check_record(record, "priklady")

    def test_empty_value_is_not_a_difference(self):
        """Zdroj muze dolozit i to, ze hodnota nevznikla, treba den prekroceni limitu."""
        case = self.form["priklady"][0]
        empty = dict(case, hodnoty=dict(case["hodnoty"], **{"60": None}))
        self.assertIn("60", check_case(self.form, self.command, self.selectors, empty))
        self.rejected(case=dict(empty, odchylky={"duvod": "bez rozdilu", "model": {"60": None}}))

    def test_difference_needs_recorded_reason(self):
        case = self.form["priklady"][0]
        lookup, declared, _ = evaluate(self.command, [case])[0]
        self.assertEqual(prepare(self.form, self.command, self.selectors, case).compare(lookup), (8, 1))
        self.assertIn("CzLaw.Zdp.Dpfo.giftDeduction", declared)
        unexplained = {k: v for k, v in case.items() if k != "odchylky"}
        with self.assertRaisesRegex(CaseError, "radek 54"):
            prepare(self.form, self.command, self.selectors, unexplained).compare(lookup)
        stale = dict(case, odchylky={"duvod": "uz neplati", "model": {"54": Decimal("90042.6"), "60": 1}})
        with self.assertRaisesRegex(CaseError, "radek 60.*podle zapsane odchylky"):
            prepare(self.form, self.command, self.selectors, stale).compare(lookup)

    def test_form_evidence_and_separate_modes(self):
        path = VALIDATION / "formulare" / "dpfdp7-prilohy.json"
        record = read_record(path)
        case = next(c for c in record["priklady"] if c["obdobi"] == 2025 and c["hodnoty"].get("101") == 279339)
        command, selectors = check_record(record)
        exact = {k: v for k, v in case.items() if k != "overujeKorekce"}
        exact.update(korekce="zadne", duvodKorekci="Zkouška přesné hodnoty")
        check_case(record, command, selectors, exact)
        self.rejected(record, dict(exact, duvodKorekci=" "))
        self.rejected(record, dict(case, korekce="neznama"))
        self.rejected(record, dict(case, overujeKorekce={"x": "64"}))
        self.rejected(record, dict(case, odhad={}))
        (form, _, changes), (original, _, none) = evaluate(command, [case, exact])
        self.assertEqual((form(selectors["113"]), original(selectors["113"]), none), (111736, Fraction(558678, 5), []))
        name = str(path.relative_to(ROOT))
        self.assertEqual(evidence(name, case, selectors, changes, original), {("formular.vydaje-7", name, 2025)})
        for source, applied, baseline in [(name, [], original), (name, changes, form), ("jiny.json", changes, original)]:
            with self.assertRaises(CaseError):
                evidence(source, case, selectors, applied, baseline)
        self.assertEqual(required_evidence([{"id": "x", "doklad": name, "overenoProObdobi": [2025, 2026]}]),
                         {("x", name, 2025), ("x", name, 2026)})

    def test_numbers_stay_exact(self):
        self.assertEqual(json.dumps(form_number("9007199254740993.0")), "9007199254740993")
        self.assertEqual(form_number("90042.6"), Decimal("90042.6"))
        self.assertEqual(Fraction(form_number("90042.6")), Fraction(450213, 5))

    def test_selectors(self):
        output = {"priznani": {"den": "2027-05-03"}, "zalohy": [{"den": "2027-02-08"}, {"den": "2027-03-08"}]}
        self.assertEqual(path_value(output, "priznani.den"), "2027-05-03")
        self.assertEqual(path_value(output, "zalohy[1].den"), "2027-03-08")
        self.assertEqual(text_values("Obrat za rok 2025: 2 000 001 Kč\nPlátcovství DPH: nevzniká\ncelkem: 8 716"),
                         {"Obrat za rok 2025": 2000001, "Plátcovství DPH": "nevzniká", "celkem": 8716})
        self.assertEqual(family("mzda 11: cista mzda"), "mzda N: cista mzda")
        self.assertEqual(family("DPP 2/12: srazka"), "DPP N/N: srazka")
        self.assertEqual(family("zdravotni: zaloha 7"), "zdravotni: zaloha N")
        self.assertEqual(family("dilci zaklad § 7"), "dilci zaklad § 7")

    def test_zero_advances_without_other_variants(self):
        case = {"obdobiModelu": 2026, "varianta": {"osvc": {"zivnost": 1500000},
                                                   "osobni": {"deti": [False, False]}}}
        lookup, _, _ = evaluate("dpfo", [case])[0]
        self.assertEqual(lookup("zalohy § 38a: posledni znama povinnost"), 21636)
        self.assertEqual(lookup("zalohy § 38a: pocet v dalsim obdobi"), 0)
        self.assertIsNone(lookup("zalohy § 38a: vyse jedne zalohy"))

    def test_interleaved_annual_batches(self):
        cases = [dict(obdobiModelu=year, varianta={"poradi": i}, **options) for i, (year, options) in enumerate([
            (2025, {}), (2026, {}), (2025, {"odhad": {"mzda": 1}}), (2025, {"korekce": "zadne"}),
            (2025, {"korekce": "formulare"}), (2026, {}), (2025, {"odhad": {"mzda": 1}})])]
        batches = []

        def run(command, path, data):
            self.assertEqual((command, path), ("--json", "-"))
            variants = data["varianty"]
            batches.append((data["rok"], data.get("odhad"), data["korekce"], [v["poradi"] for v in variants]))
            return json.dumps({"varianty": [dict(radky=v, deklarace=[], korekce=[]) for v in variants]})

        with patch("case_model.run", run):
            results = evaluate("dpfo", cases)
        self.assertEqual(batches, [(2025, None, "formulare", [0, 4]), (2026, None, "formulare", [1, 5]),
                                   (2025, {"mzda": 1}, "formulare", [2, 6]), (2025, None, "zadne", [3])])
        self.assertEqual([result.lookup("poradi") for result in results], list(range(len(cases))))

    def test_expanded_variant_cannot_shift_other_results(self):
        case = {"obdobiModelu": 2025, "varianta": {}}
        with patch("case_model.run", return_value='{"varianty": [{}, {}]}'):
            with self.assertRaisesRegex(CaseError, "vice sloupcu"):
                evaluate("dpfo", [case])

    def test_other_commands(self):
        record = {"zdroj": {"druh": "uredni-priklad", "nazev": "lhuty", "url": "https://example.org/"}, "prikaz": "terminy",
                  "radky": {"priznani": {"nazev": "Lhuta priznani", "model": "priznani.den"}},
                  "priklady": [{"nazev": "elektronicke podani", "popis": "Priznani za rok 2026 podane elektronicky.", "obdobi": 2026,
                                "overeno": "2026-12-11", "obdobiModelu": 2026, "vstup": {"rok": 2026, "lhutaPriznani": 4},
                                "hodnoty": {"priznani": "2027-05-03"}}]}
        command, selectors = check_record(record, "priklady")
        lookup, declared, _ = evaluate(command, record["priklady"])[0]
        self.assertNotIn("CzLaw.DanovyRad.Deadlines.filingDeadline", declared)
        self.assertEqual(prepare(record, command, selectors, record["priklady"][0]).compare(lookup), (1, 0))
        self.assertIn("CzLaw.DanovyRad.Deadlines.filingDeadline", declared)
        self.assertNotIn("CzLaw.DanovyRad.Deadlines.taxDueDay", declared)

    def test_flat_bands_use_the_base_for_the_year(self):
        prefix = "CzLaw.SocialniPojistne.Osvc."
        bases = {prefix + band + "BandMonthlyBase" + suffix for band in ("second", "third") for suffix in ("2023", "Later")}
        for year, suffix in [(2023, "2023"), (2024, "Later")]:
            annual = [dict(obdobiModelu=year, varianta={"osvc": {"jine": amount}, "pausalniRezim": {"pasmo": band}})
                      for band, amount in enumerate((800000, 1200000, 1800000), 1)]
            monthly = [dict(vstup={"rok": year, "pasmo": band}) for band in (1, 2, 3)]
            for command, cases in [("dpfo", annual), ("pausalni-zaloha", monthly)]:
                with self.subTest(year=year, command=command):
                    declared = [result.declared & bases for result in evaluate(command, cases)]
                    self.assertEqual(declared, [set(), {prefix + "secondBandMonthlyBase" + suffix},
                                                {prefix + "thirdBandMonthlyBase" + suffix}])

    def test_every_record_counts(self):
        """Odebrani kterehokoli zaznamu zmeni souhrn."""
        paths = record_paths()
        self.assertTrue(any(path.parent.name == "formulare" for path in paths))
        self.assertTrue(any(path.parent.name == "priklady" for path in paths))
        self.assertTrue(any(path.parent.name == "rozsudky" for path in paths))
        coverage, errors = collect(paths[:1])
        sources = coverage.sources
        self.assertEqual((len(sources), errors), (1, []))
        self.assertGreater(sources[0]["pripady"], 0)
        self.assertGreater(sources[0]["dopocitane"], 0)

    def test_only_successful_comparisons_count(self):
        labels = ["mzda 1: dan", "mzda 2: dan"]
        rows = {"sum": {"nazev": "Součet", "model": {"plus": labels}}, "other": {"nazev": "Jiný", "model": "x"}}
        case = dict(popis="Test", obdobi=2026, obdobiModelu=2026, overeno="2026-12-01", varianta={}, zadano={})
        record = dict(self.form, radky=rows, priklady=[
            dict(case, nazev="shoda", hodnoty={"sum": 3}), dict(case, nazev="neshoda", hodnoty={"other": 2})])
        output = {"varianty": [
            dict(radky=dict(zip(labels, [1, 2])), deklarace=["a"], korekce=[]),
            dict(radky={"x": 1}, deklarace=["b"], korekce=[])]}
        with patch("external_cases.read_record", return_value=record), patch("external_cases.run", return_value="[]"), \
                patch("case_model.run", return_value=json.dumps(output)):
            coverage, errors = collect([VALIDATION / "formulare" / "test.json"])
        self.assertEqual(len(errors), 1)
        self.assertIn("test.json: neshoda: radek other", errors[0])
        self.assertEqual(coverage.touched, {"a"})
        self.assertEqual(coverage.rows, {"mzda N: dan"})
        self.assertEqual(coverage.computed_rows, coverage.rows)
        source, = coverage.sources
        self.assertEqual((source["pripady"], source["hodnoty"], source["dopocitane"]), (1, 1, 1))

    def test_row_with_a_computed_result_is_not_input_only(self):
        coverage = Coverage()
        source = coverage.add_source("test.json", self.form, "dpfo")
        for month, given in [(1, {"tax": 10, "income": 20}), (2, {"income": 30})]:
            selectors = {key: f"mzda {month}: {label}" for key, label in [("tax", "dan"), ("income", "prijem"), ("net", "cista")]}
            coverage.add_case(source, Comparison({"zadano": given}, selectors), set(), (3, 0))
        self.assertEqual(coverage.computed_rows, {"mzda N: dan", "mzda N: cista"})
        lines, _ = summary(coverage, set(), [*selectors.values(), "mzda 1: bonus"])
        self.assertEqual(lines[-2:], ["Radky porovnane pouze se zadanim zdroje (1):", "  mzda N: prijem"])


class CompanyCoverageTests(unittest.TestCase):
    def declared(self, **card):
        data = {"rok": 2025, "mesicniMzda": 0, "majetek": [card]}
        with patch("case_model.run", return_value='{"majetek": [{"zpusobile": true}]}'):
            return evaluate("sro", [{"vstup": data}])[0].declared

    def test_vehicle_limit_depends_on_acquisition(self):
        car = {"druh": "m1", "skupina": 2, "metoda": "rovnomerna"}
        old = self.declared(**car, zarazeno="2023-12-31")
        new = self.declared(**car, zarazeno="2024-01-01")
        self.assertIn("CzLaw.Zdp.Odpisy.annual", old & new)
        self.assertEqual(new - old, {"CzLaw.Zdp.Odpisy.vehicleLimit"})
        self.assertNotIn("CzLaw.Zdp.Odpisy.priceRatio", new)
        self.assertNotIn("CzLaw.Zdp.Odpisy.earlyRate", new)


class VatCoverageTests(unittest.TestCase):
    def declared(self, data, result):
        output = result if isinstance(result, str) else json.dumps(result)
        with patch("case_model.run", return_value=output):
            return evaluate("dph", [{"vstup": data}])[0].declared

    def test_registration_only(self):
        old = self.declared({"rok": 2024, "plneni": []}, "Obrat za rok 2024: 0 Kč")
        new = self.declared({"rok": 2025, "plneni": []}, "Obrat za rok 2025: 0 Kč")
        self.assertEqual(old - new, {"CzLaw.Dph.Tuzemsko.application"})
        self.assertEqual(new - old, {"CzLaw.Dph.Registrace.immediateLimit"})
        self.assertNotIn("CzLaw.Dph.Tuzemsko.periods", old | new)

    def test_import_is_not_a_service_or_eu_acquisition(self):
        purchase = {"plneni": "zbozi", "odkud": "tretiZeme", "dodavatel": "ostatniNeusazeny", "ucel": "plny"}
        rules = self.declared({"rok": 2025, "nakupy": [purchase]}, {"nakupy": [dict(purchase, dovoz={})]})
        self.assertIn("CzLaw.Dph.Zbozi.Import.base", rules)
        self.assertNotIn("CzLaw.Dph.PrijateSluzby.scope", rules)
        self.assertNotIn("CzLaw.Dph.Zbozi.acquiredOn", rules)

    def test_acquisition_date_needs_a_taxable_purchase(self):
        purchase = {"plneni": "zbozi", "odkud": "jinyStatEU", "dodavatel": "registrovanyVEu", "ucel": "plny"}
        data = {"rok": 2024, "nakupy": [purchase]}
        below = self.declared(data, {"nakupy": [dict(purchase, udalosti=[])]})
        above = self.declared(data, {"nakupy": [dict(purchase, udalosti=[{"radek": 3}])]})
        self.assertIn("CzLaw.Dph.Zbozi.acquisitionLimit", below & above)
        self.assertEqual(above - below, {"CzLaw.Dph.Zbozi.declaredOn", "CzLaw.Dph.Zbozi.acquiredOn"})

    def test_shipment_and_export(self):
        sale = {"druh": "zbozi", "odberatel": "registrovanyVEu", "kam": "jinyStatEU"}
        shipped = self.declared({"rok": 2024, "prodeje": [sale]},
                                {"prodeje": [dict(sale, rezim="dodaniDoEu")], "souhrnnaHlaseni": [{}]})
        export = dict(sale, odberatel="mimoEu", kam="tretiZeme")
        exported = self.declared({"rok": 2024, "prodeje": [export]}, {"prodeje": [dict(export, rezim="vyvoz")]})
        self.assertIn("CzLaw.Dph.Zbozi.suppliedOn", shipped & exported)
        self.assertNotIn("CzLaw.Dph.PoskytnuteSluzby.ownScope", shipped | exported)
        self.assertIn("CzLaw.Dph.Zbozi.declaredOn", shipped - exported)
        self.assertIn("CzLaw.Dph.Zbozi.reportPeriod", shipped - exported)

    def test_unpaid_purchase_needs_output(self):
        data = {"rok": 2026, "nakupy": [{"datum": "2026-01-02", "splatnost": "2026-01-29", "ucel": "kraceny"}]}
        before = self.declared(data, {"nakupy": [{}]})
        after = self.declared(data, {"nakupy": [{"neuhrazeno": {"zmeny": [{"nejpozdeji": "2027-01-01"}]}}]})
        self.assertIn("CzLaw.Dph.Kraceni.settlement", before)
        self.assertIn("CzLaw.Dph.Pohledavky.longGrace", after - before)
        self.assertIn("CzLaw.Dph.Pohledavky.restoreLimit", after - before)
        self.assertNotIn("CzLaw.Dph.Pohledavky.increaseLimit", after)

    def test_small_claim_without_purchases(self):
        """Nabidka opravy u prodeje pouziva klic neuhrazeno stejne jako nakup. Vstup pritom nakupy mit nemusi."""
        sale = {"datum": "2026-01-10", "splatnost": "2026-01-31"}
        offer = {"prodeje": [{"nedobytnost": {"moznaOprava": {"neuhrazeno": 10000}}}], "nakupy": []}
        before, after = (self.declared({"rok": year, "prodeje": [sale]}, offer) for year in (2026, 2027))
        self.assertIn("CzLaw.Dph.NedobytnePohledavky.smallEnough", before & after)
        self.assertIn("CzLaw.Dph.NedobytnePohledavky.smallClaim2026", before - after)
        self.assertIn("CzLaw.Dph.NedobytnePohledavky.smallClaim", after - before)
        self.assertNotIn("CzLaw.Dph.Pohledavky.grace", before | after)

    def test_reminder_uses_delivery_day(self):
        step = {"duvod": "vyzvy", "datum": "2026-12-30"}
        sale = {"datum": "2025-01-02", "nedobytnost": [step]}
        data = {"rok": 2026, "prodeje": [sale]}
        before = self.declared(data, {"zmeny": []})
        step["doruceno"] = "2027-01-02"
        after = self.declared(data, {"zmeny": []})
        self.assertIn("CzLaw.Dph.NedobytnePohledavky.longReminder", before - after)
        self.assertIn("CzLaw.Dph.NedobytnePohledavky.shortReminder", after - before)


class MutationTests(unittest.TestCase):
    def test_batch_compares_exact_values_and_missing_rows(self):
        comparison = Comparison({"hodnoty": {"1": Decimal("0.3")}}, {"1": {"plus": ["a", "b"]}})
        case = CaseRequest("zdroj.json: soucet", "dpfo", {}, comparison)
        baseline = [{"vystup": [{"a": "0,1", "b": "1/5"}]}]
        same = [{"vystup": [{"a": "0,2", "b": "1/10"}]}]
        changed = [{"vystup": [{"a": "0,1", "b": "1/4"}]}]
        missing = [{"vystup": [{"a": "0,1"}]}]
        failed = [{"chyba": "mimo rozsah"}]
        skipped = {"nesestaveno": "chyba sestaveni"}
        report = list(batch_report([case], [baseline, same, changed, missing, failed, skipped]))
        self.assertEqual(report, [{"zachytily": []}, *[{"zachytily": [case.label]}] * 3, skipped])
        for invalid in [missing, failed]:
            with self.assertRaisesRegex(ValueError, "zdroj.json: soucet: chyba:"):
                list(batch_report([case], [invalid]))
        with self.assertRaisesRegex(CaseError, "radek 1 .*ocekavano"):
            list(batch_report([case], [changed]))

    def test_smallest_step(self):
        self.assertEqual(step_size(Fraction(30840)), 1)
        self.assertEqual(step_size(Fraction(15)), 1)
        self.assertEqual(step_size(Fraction(146, 5)), Fraction(1, 10))
        self.assertEqual(step_size(Fraction(10581, 10000)), Fraction(1, 10000))
        values = {"CzLaw.A.rate": [{"amount": "27/2", "year": None}], "CzLaw.B.wage": [{"amount": "43682", "year": 2025}]}
        self.assertEqual(mutations(values, ["wage"]), [("CzLaw.B.wage", 2025, 43682, 43683), ("CzLaw.B.wage", 2025, 43682, 43681)])
        self.assertEqual([step[3] for step in mutations(values, ["CzLaw.A.rate"])], [Fraction(68, 5), Fraction(67, 5)])

    def test_known_guards(self):
        """Zmenu sazby 15 % zachyti zaznamy EPO, zmenu rozhodne castky tabulka CSSZ."""
        result = subprocess.run([sys.executable, "-BEs", ROOT / "tools/mutate_constants.py", "--json", "--deklarace",
                                 "CzLaw.Zdp.Dpfo.rateBasic", "--deklarace", "decisiveMultiple"],
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual([(entry["deklarace"].rpartition(".")[2], entry["zmena"]) for entry in report],
                         [("decisiveMultiple", "2.5"), ("decisiveMultiple", "2.3"), ("rateBasic", "16"), ("rateBasic", "14")])
        for entry in report:
            sources = {case.split(":")[0] for case in entry["zachytily"]}
            expected = "dpfdp7.json" if entry["deklarace"].endswith("rateBasic") else "cssz-rozhodne-castky-2025.json"
            self.assertIn(expected, sources, entry)
        thresholds = [entry for entry in report if entry["deklarace"].endswith("decisiveMultiple")]
        self.assertTrue(all(len(entry["zachytily"]) >= 36 for entry in thresholds))


if __name__ == "__main__":
    unittest.main()
