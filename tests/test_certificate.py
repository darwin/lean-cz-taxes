#!/usr/bin/env python3
"""Dukaz rocniho vypoctu. Jadro Leanu musi vysledky potvrdit a zmenenou castku odmitnout."""

from collections import defaultdict
import json
import re
import subprocess
import unittest
from unittest.mock import patch

from fixtures.scenario import EXAMPLES, ScenarioCase

import certificate
from case_records import check_record, read_record, record_paths
from external_cases import annual_input
from model_cli import cell_value, model_output, money_json, run_model
from private_files import OutsideError

TRADE = {"osvc": {"zivnost": 800000, "vydaje": "pausal"}, "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}}


# Radky tabulky s potvrzenymi castkami.
ROWS = {"dan": "rocni dan minus narok na bonus", "pausal": "pausalni: dan a pojistne za rok",
        "zdravotni": "zdravotni: pojistne OSVC § 2", "duchodove": "duchodove: pojistne OSVC § 7/1"}


class CertificateTests(ScenarioCase):
    def compare(self, proved, data):
        """Potvrzena castka je tataz, kterou uzivateli ukaze rocni vypocet."""
        kinds = set()
        variants = run_model(data)["varianty"]
        self.assertEqual([v["nazev"] for v in proved["varianty"]], [v["nazev"] for v in variants])
        for shown, computed in zip(proved["varianty"], variants):
            self.assertTrue(shown["potvrzeno"])
            for result in shown["potvrzeno"]:
                kind = re.match("[a-z]+", result["veta"])[0]
                kinds.add(kind)
                self.assertEqual(result["castka"], cell_value(computed["radky"].get(ROWS[kind], "-")), (shown["nazev"], kind))
        return kinds

    def test_recorded_cases(self):
        """Vsechny dolozene rocni vstupy. Rok tvori jeden soubor, protoze vetsinu casu zabere nacteni knihoven."""
        groups = defaultdict(list)
        for path in record_paths():
            record = read_record(path)
            if check_record(record, path.parent.name)[0] != "dpfo":
                continue
            for number, case in enumerate(record["priklady"], 1):
                data = annual_input(case)
                variant, = data.pop("varianty")
                groups[money_json(data)].append(dict(variant, nazev=f"{path.stem} {number}"))
        self.assertEqual({json.loads(key)["rok"] for key in groups}, set(range(2020, 2028)))
        kinds = set()
        for key, variants in groups.items():
            data = dict(json.loads(key), varianty=variants)
            with self.subTest(key):
                proved, _ = certificate.prove(data)
                self.assertEqual(len(proved["varianty"]), len(variants))
                kinds |= self.compare(proved, data)
        self.assertEqual(kinds, ROWS.keys())

    def test_other_branches(self):
        """Vstupy, ktere v dolozenych pripadech nejsou."""
        income = {"najem": {"prijmy": 300000, "vydaje": "pausal"}, "pausalniRezim": {"pasmo": 1, "mesicu": 12, "prirazka": True}}
        cases = {
            "withSurcharge": {"rok": 2027, "varianty": [dict(TRADE, **income)]},
            "def obdobi : Params": {"rok": 2028, "odhad": {"rustPrumerneMzdy": 5, "rustMinimalniMzdy": 10}, "varianty": [TRADE]},
            "some ((": {"rok": 2026, "varianty": [{"ostatni": {"cpPrijmy": 60000.25, "cpNaklady": 1000, "cpUhrn": 100000.55}}]},
            "enrolled := true": {"rok": 2026, "varianty": [
                {"zamestnani": 600000, "osvc": {"zivnost": 80000}, "pojistne": {"duchodoveVedlejsiMesicu": 12, "duchodovaPrihlaska": True}}]},
        }
        for expected, data in cases.items():
            with self.subTest(expected):
                proved, source = certificate.prove(data)
                self.assertIn(expected, source)
                self.assertEqual(proved["odhad"], "odhad" in data)
                self.compare(proved, data)

    def test_refuted(self):
        """Zmenena castka, vynechany dukaz ani pridany axiom neprojdou. Ostatni vety souboru zustanou potvrzene."""
        source = json.loads(model_output({"rok": 2026, "varianty": [TRADE, dict(TRADE, zamestnani=100000)]}, "dukaz"))["zdroj"]
        proof = "  decide +kernel\n\n#print axioms {}\n"
        for name, forged in [("zdravotni1_overeno", "  sorry\n\n#print axioms {}\n"),
                             ("duchodove1_overeno", "  exact lez _\n\n#print axioms {}\n")]:
            self.assertEqual(source.count(proof.format(name)), 1)
            source = source.replace(proof.format(name), forged.format(name))
        tax = re.search(r"\n  annualNet := (\d+)", source)
        source = source[:tax.start(1)] + str(int(tax[1]) + 1) + source[tax.end(1):]
        source = source.replace("open CzLaw.Zdp.Dpfo\n", "open CzLaw.Zdp.Dpfo\n\naxiom lez (p : Prop) : p\n", 1)
        self.assertEqual(certificate.verify(source)[0], ["dan1_overeno", "zdravotni1_overeno", "duchodove1_overeno"])

    def test_broken_file(self):
        """Chyba mimo vety nebo veta schovana v komentari znehodnoti cely soubor."""
        source = json.loads(model_output({"rok": 2026, "varianty": [{}]}, "dukaz"))["zdroj"]
        self.assertEqual(certificate.verify(source + "\n#check neexistuje\n")[0], ["soubor"])
        self.assertEqual(certificate.verify(source.replace("-- daň", "/- daň", 1))[0], ["dan1_overeno"])
        with patch("certificate.verify", return_value=(["dan1_overeno"], "")), self.assertRaises(OutsideError) as raised:
            certificate.prove({"rok": 2026, "varianty": [{"nazev": "Práce"}]})
        self.assertIn("nepotvrdilo. Práce, daň z příjmů", str(raised.exception))
        self.assertEqual(raised.exception.kind, "dukaz")
        with patch("certificate.verify", return_value=(["soubor"], "SOUKROMÝ-VSTUP")), self.assertRaises(OutsideError) as raised:
            certificate.prove({"rok": 2026, "varianty": [{}]})
        self.assertNotIn("SOUKROMÝ-VSTUP", str(raised.exception))

    def test_missing_lean(self):
        with patch("certificate.run_lake", side_effect=FileNotFoundError), self.assertRaisesRegex(OutsideError, "chybí v PATH"):
            certificate.verify("")
        with patch("certificate.run_lake", side_effect=subprocess.TimeoutExpired("lake", 1)), \
                self.assertRaisesRegex(OutsideError, "nedokončilo"):
            certificate.verify("")
        missing = subprocess.CompletedProcess([], 1, "", "error: unknown module prefix 'CzLaw'")
        with patch("certificate.run_lake", return_value=missing), self.assertRaisesRegex(OutsideError, "./alenka sestav"):
            certificate.verify("")

    def test_command(self):
        plan = self.write('rok 2026\n\nvarianta "Práce -/ a /- živnost"\n    osvc.zivnost = 800000\n'
                          "    tok.prijato = 800000\n    tok.zaplaceno = 100000")
        text = self.cli("dukaz", plan, "--vystup", "dukaz.lean")
        saved = self.root / "dukaz.lean"
        self.assertEqual(saved.stat().st_mode & 0o777, 0o600)
        self.assertEqual(certificate.verify(saved.read_text(encoding="utf-8"))[0], [])
        self.assertIn("Práce -/ a /- živnost", text)
        self.assertIn("bez důkazu: peněžní tok", text)
        self.assertIn(certificate.SCOPE, text)
        self.assertIn("už existuje", self.cli("dukaz", plan, "--vystup", "dukaz.lean", error=True))
        shown = json.loads(self.cli("proof", plan, "--json"))
        self.assertTrue(shown["ok"])
        self.assertNotIn("zdroj", shown)
        self.compare(shown, json.loads(self.cli("preloz", plan)))

    def test_other_scenarios(self):
        for name, reason in [("spolecnik", "jen roční varianty"), ("roky", "jen roční varianty"), ("dph", "příkaz dph"),
                             ("nemovitosti", "příkaz nemovitosti"), ("kontrakty", "příkaz vyklady")]:
            with self.subTest(name):
                self.assertIn(reason, self.cli("dukaz", EXAMPLES / f"{name}.md", error=True))


if __name__ == "__main__":
    unittest.main()
