#!/usr/bin/env python3
"""Trvala smlouva ceskych a anglickych prikazu nezavisla na zdroji napovedy."""

import argparse
import json
import subprocess
import unittest

from fixtures import ROOT
from fixtures.scenario import EXAMPLES, ScenarioCase

from cli_parser import command_parser
from completion import branches


class AliasTests(ScenarioCase):
    def test_start(self):
        self.assertEqual(self.cli("zaloz", "--seznam", "--json"), self.cli("init", "--list", "--json"))
        templates = json.loads(self.cli("--json", "zaloz", "--seznam"))["sablony"]
        for item in templates:
            name = item["sablona"]
            self.assertEqual(self.cli("zaloz", "--sablona", name, "--rok", "2026", "--json"),
                             self.cli("init", "--template", name, "--year", "2026", "--json"))

    def test_json_position(self):
        for args in [("--version",), ("diagnostika",), ("doctor",),
                     ("over", EXAMPLES / "osvc.md"), ("check", EXAMPLES / "osvc.md"),
                     ("spocitej", EXAMPLES / "osvc.md", "--souhrn"), ("run", EXAMPLES / "osvc.md", "--summary"),
                     ("epo", "navod", EXAMPLES / "osvc.md", "--varianta", "Skutečné výdaje")]:
            with self.subTest(command=args[0]):
                result = self.cli("--json", *args)
                self.assertEqual(result, self.cli(*args, "--json"))
                self.assertIsInstance(json.loads(result), dict)
        for args in [(), ("--version", "--překlep"), ("--version", "sestav"), ("zprava", "plan.md"),
                     ("epo", "navod", "plan.md", "--html", "--vystup", "plan.html"), ("epo", "anonymizuj", "a.xml"), ("build",)]:
            with self.subTest(bad=args):
                result = subprocess.run([ROOT / "alenka", "--json", *args], cwd=self.root, capture_output=True, text=True)
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertEqual(json.loads(result.stderr)["chyby"][0]["druh"], "prikaz")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_commands(self):
        parser, commands = command_parser()
        paths = {path.replace(":", " "): child for path, child in branches(commands)
                 if not any(isinstance(a, argparse._SubParsersAction) for a in child._actions)}
        covered = set()
        for cz, en, arguments in [
            ("zaloz", "init", "--json"), ("katalog", "catalog", ""), ("otazky", "pending", "plan.md"),
            ("ukaz", "show", "plan.md"), ("preloz", "compile", "plan.md"), ("over", "check", "plan.md"),
            ("spocitej", "run", "plan.md"), ("porovnej", "diff", "plan.md"), ("roky", "years", "plan.md"),
            ("dph", "vat", "plan.md"), ("nemovitosti", "property", "plan.md"),
            ("prehled", "health-report", "plan.md"), ("vyklady", "interpretations", "plan.md"),
            ("dukaz", "proof", "plan.md"), ("kontrakty", "contracts", "plan.md"), ("zprava", "report", "plan.md"),
            ("snimek vytvor", "snapshot", "plan.md"), ("snimek porovnej", "compare", "a.json b.json"),
            ("epo navod", "epo guide", "plan.md"), ("epo over", "epo check", "plan.md a.xml"),
            ("epo export", "epo export", "plan.md --out a.xml"), ("epo prepocitej", "epo recalculate", "a.xml b.p7s"),
            ("epo anonymizuj", "epo anonymize", "a.xml"),
            ("sestav", "build", ""),
            ("diagnostika", "doctor", ""), ("doplnovani", "completion", "fish"),
        ]:
            with self.subTest(cz=cz, en=en):
                self.assertIs(paths[cz], paths[en])
                self.assertEqual(parser.parse_args([*cz.split(), *arguments.split()]),
                                 parser.parse_args([*en.split(), *arguments.split()]))
                covered.update((cz, en))
        self.assertEqual(covered, paths.keys())

    def test_options(self):
        parser, commands = command_parser()
        shared = {"--help", "--version", "--plain", "--no-color", "--no-progress",
                  "--json", "--html", "--detail", "--nace"}
        pairs = set()
        for child in [parser, *(sub for _, sub in branches(commands))]:
            for action in child._actions:
                flags = [f for f in action.option_strings if f.startswith("--") and f not in shared]
                if flags:
                    self.assertEqual(len(flags), 2, (child.prog, flags))
                    pairs.add(tuple(flags))
        self.assertEqual(pairs, {
            ("--seznam", "--list"), ("--sablona", "--template"), ("--rok", "--year"),
            ("--vystup", "--out"), ("--koren", "--root"), ("--zaklad", "--base"),
            ("--ke-sdileni", "--share"),
            ("--pripravene", "--ready"), ("--striktni", "--strict"), ("--varianta", "--variant"),
            ("--ceske-nazvy", "--czech-names"),
            ("--subjekt", "--subject"), ("--ucel", "--purpose"), ("--pruzkum", "--survey"),
            ("--souhrn", "--summary"), ("--predani", "--handover"), ("--vety", "--theorems"),
            ("--vyklady", "--interpretations"), ("--obe-korekce", "--both-corrections"),
            ("--formy", "--forms"), ("--formular", "--form"), ("--fu", "--tax-office"),
            ("--ptam-se-pro-kamarada", "--asking-for-a-friend"),
        })

    def test_results(self):
        self.assertEqual(self.cli("diagnostika", "--json"), self.cli("doctor", "--json"))
        source = EXAMPLES / "osvc.md"
        investor = EXAMPLES / "investor.md"
        expected = self.cli("preloz", investor, "--ceske-nazvy")
        self.assertEqual(expected, self.cli("compile", investor, "--czech-names"))
        self.assertEqual(expected, self.cli("preloz", investor, "--czech-names"))
        self.assertIn("investicniVypis", expected)
        self.assertEqual(self.cli("preloz", investor), self.cli("compile", investor))
        self.assertEqual(self.cli("zprava", source, "--ke-sdileni", "--varianta", "První pásmo", "--html"),
                         self.cli("report", source, "--share", "--variant", "První pásmo", "--html"))
        expected = self.cli("spocitej", source, "--ucel", "tok", "--striktni", "--souhrn", "--json")
        self.assertEqual(expected, self.cli("run", source, "--purpose=tok", "--strict", "--summary", "--json"))
        self.assertEqual(expected, self.cli("run", source, "--ucel", "tok", "--strict", "--souhrn", "--json"))
        self.assertEqual(self.cli("snimek", "vytvor", source), self.cli("snapshot", source))
        self.assertEqual(self.cli("epo", "navod", source, "--varianta", "Skutečné výdaje", "--json"),
                         self.cli("epo", "guide", source, "--variant", "Skutečné výdaje", "--json"))
        xml = ROOT / "examples/epo-bez-daru.xml"
        self.assertEqual(self.cli("epo", "anonymizuj", xml), self.cli("epo", "anonymize", xml))
        self.assertEqual(self.cli("epo", "prepocitej", xml, "--ptam-se-pro-kamarada"),
                         self.cli("epo", "recalculate", xml, "--asking-for-a-friend"))

    def test_views_and_years(self):
        source = EXAMPLES / "vyklady.md"
        self.assertEqual(self.cli("vyklady", source, "--obe-korekce", "--ucel", "dan", "--json"),
                         self.cli("interpretations", source, "--both-corrections", "--purpose", "dan", "--json"))
        period = EXAMPLES / "premie.md"
        self.assertEqual(self.cli("porovnej", period, "--vyklady", "--striktni"),
                         self.cli("diff", period, "--interpretations", "--strict"))
        linked = EXAMPLES / "roky-holdingu.md"
        self.assertEqual(self.cli("roky", linked, "--subjekt", "most", "--detail"),
                         self.cli("years", linked, "--subject", "most", "--detail"))

    def test_calculation_hint(self):
        for example, command in [("osvc", "spocitej"), ("dite", "spocitej"), ("roky", "roky"),
                                 ("roky-holdingu", "roky"), ("dph", "dph"), ("nemovitosti", "nemovitosti")]:
            with self.subTest(example=example):
                source = EXAMPLES / f"{example}.md"
                result = self.cli("over", source, "--json")
                self.assertEqual(result, self.cli("check", source, "--json"))
                self.assertEqual(json.loads(result)["dalsiPrikaz"], command)

    def test_snapshot_summary(self):
        path = self.root / "plan.json"
        self.cli("snimek", "vytvor", EXAMPLES / "osvc.md", "--ucel", "tok", "--vystup", path)
        expected = self.cli("snimek", "porovnej", path, "--json", "--souhrn")
        self.assertEqual(self.cli("compare", path, "--json", "--summary"), expected)
        self.assertTrue(json.loads(expected)["shodaVysledku"])
        for flags in [[], ["--json", "--detail"]]:
            result = subprocess.run([ROOT / "alenka", "snimek", "porovnej", path, "--souhrn", *flags],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("--souhrn", result.stderr)
            self.assertNotIn("--vety", result.stderr)

    def test_earlier_years(self):
        for year in (2020, 2021, 2022, 2023, 2024):
            self.check_earlier_year(year)

    def test_epo_help(self):
        for cz, en in [("navod", "guide"), ("over", "check")]:
            help_text = self.cli("epo", cz, "--help")
            self.assertEqual(help_text, self.cli("epo", en, "--help"))
            for entry in ("2020 DPFDP5/DPFZC1", "2021–2023 DPFDP6/DPFZC1", "2024–2026 DPFDP7/DPFZC2"):
                self.assertIn(entry, " ".join(help_text.split()))

    def check_earlier_year(self, year):
        path = self.root / "rok.md"
        path.write_text(f"```alenka\nverze 1\nrok {year}\nvarianta Mzda\n    zamestnani = 1800000\n```\n", encoding="utf-8")
        self.assertEqual(self.cli("epo", "navod", path, "--json"), self.cli("epo", "guide", path, "--json"))
        self.assertEqual(self.cli("spocitej", path, "--json"), self.cli("run", path, "--json"))

    def test_errors(self):
        def error(*args):
            result = subprocess.run([ROOT / "alenka", *args, "--json"], cwd=self.root, capture_output=True, text=True)
            self.assertEqual((result.returncode, result.stdout), (2, ""))
            self.assertEqual(json.loads(result.stderr)["chyby"][0]["druh"], "prikaz")
            return result.stderr

        source = EXAMPLES / "osvc.md"
        error("over", source, "--ceske-nazvy")
        error("run", source, "--czech-names")
        expected = error("over", source, "--pripravene", "--varianta", "A")
        self.assertEqual(expected, error("check", source, "--ready", "--variant", "A"))
        self.assertEqual(expected, error("over", source, "--ready", "--varianta", "A"))
        for cz, en in [
                (("spocitej", source, "--souhrn", "--vety"), ("run", source, "--summary", "--theorems")),
                (("porovnej", source, "--obe-korekce"), ("diff", source, "--both-corrections")),
                (("snimek", "porovnej", "a.json", "--souhrn", "--detail"), ("compare", "a.json", "--summary", "--detail"))]:
            with self.subTest(command=cz):
                self.assertEqual(error(*cz), error(*en))
        hint = error("zaloz", "--sablona", "osvcx")
        self.assertIn("`osvc`", hint)
        self.assertEqual(json.loads(hint)["chyby"][0]["navrh"], "osvc")
        self.assertEqual(hint, error("init", "--template", "osvcx"))
        for cz, en, typo, option in [
                ("spocitej", "run", "--variatna", "--varianta"),
                ("porovnej", "diff", "--purpsoe", "--purpose"),
                ("epo navod", "epo guide", "--formualr", "--formular"),
                ("snimek vytvor", "snapshot", "--subjct", "--subject")]:
            with self.subTest(command=cz, typo=typo):
                hint = error(*cz.split(), source, typo + "=Soukromé")
                self.assertEqual(hint, error(*en.split(), source, typo, "Soukromé"))
                self.assertIn("`" + option + "`", hint)
                self.assertEqual(json.loads(hint)["chyby"][0]["navrh"], option)
                self.assertNotIn("Soukromé", hint)
        ambiguous = error("over", source, "--stri")
        self.assertIn("Nejednoznačná", ambiguous)
        self.assertIn("--striktni", ambiguous)
        self.assertIn("--strict", ambiguous)
        self.assertEqual(ambiguous, error("check", source, "--stri"))

    def test_scenario_hints(self):
        for example, cz, en, name, expected in [
                ("osvc", "--varianta", "--variant", "Skutecne vydaje", "Skutečné výdaje"),
                ("pruzkum", "--pruzkum", "--survey", "Co me letos ceka", "Co mě letos čeká"),
                ("spolecnik", "--subjekt", "--subject", "jna", "jan")]:
            path = EXAMPLES / (example + ".md")
            failure = self.cli("over", path, cz, name, "--json", error=True)
            self.assertEqual(failure, self.cli("check", path, en, name, "--json", error=True))
            self.assertEqual(json.loads(failure)["chyby"][0]["navrh"], expected)
        path = self.write('rok 2026\nvarianta "Plan A"\n  zamestnani = 120000\nvarianta "Plan B"\n  zamestnani = 130000')
        failure = json.loads(self.cli("over", path, "--varianta", "Plan", "--json", error=True))
        self.assertNotIn("navrh", failure["chyby"][0])
        self.assertEqual(failure["dalsiPrikaz"], "otazky")

    def test_renamed_strict_option(self):
        source = EXAMPLES / "osvc.md"
        for args in [("kontrakty", source, "--prisne"), ("over", "--prisne", source, "--json"),
                     ("snimek", "vytvor", source, "--prisne", "--json")]:
            with self.subTest(args=args):
                result = subprocess.run([ROOT / "alenka", *args], cwd=self.root, capture_output=True, text=True)
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                message = result.stderr
                if "--json" in args:
                    issue, = json.loads(message)["chyby"]
                    self.assertEqual(issue["druh"], "prikaz")
                    message = issue["zprava"]
                self.assertIn("--prisne", message)
                self.assertIn("Použijte --striktni", message)

    def test_names_are_not_rewritten_in_data(self):
        parser, _ = command_parser()
        args = parser.parse_args(["porovnej", "--variant", "run", "--varianta=--root", "--", "--out"])
        self.assertEqual(args.varianta, ["run", "--root"])
        self.assertEqual(str(args.file), "--out")
        args = parser.parse_args(["over", "--varianta=--prisne", "--", "--prisne"])
        self.assertEqual(args.varianta, ["--prisne"])
        self.assertEqual(str(args.file), "--prisne")
        args = parser.parse_args(["snimek", "--plain", "porovnej", "snapshot", "compare"])
        self.assertTrue(args.plain)
        self.assertEqual(args.command, "compare")
        self.assertEqual([str(args.file), str(args.other)], ["snapshot", "compare"])


if __name__ == "__main__":
    unittest.main()
