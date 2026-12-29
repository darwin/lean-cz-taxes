#!/usr/bin/env python3
"""Vystup alenka na skutecnem pseudoterminalu i po presmerovani."""

import io
import json
import os
import shlex
import subprocess
import threading
import unittest
from unittest.mock import patch

from fixtures import ROOT
from fixtures.console import COLOR, OSVC, PLAN, YEARS, TerminalCase
from fixtures.scenario import EXAMPLES, UNSIGNED_DPP

from progress import Progress, track
from scenario_init import catalogue
from terminal import Terminal, fold, width, wrap


class TerminalTests(TerminalCase):
    def test_input_names(self):
        for command, example, label in (("ukaz", "hotovost", "investicniVypis.kontrakty.den.nastroj"),
                                        ("porovnej", "broker", "investicniVypis.zaklad"),
                                        ("over", "investor", "eva.investicniVypis.zustatky")):
            options = ["--detail"] if command == "porovnej" else []
            output, error = self.tty(command, EXAMPLES / (example + ".md"), *options, columns=120, NO_COLOR="1")
            self.assertFalse(error)
            self.assertIn(label, output)
            self.fits(output, 120)
            if command == "ukaz":
                self.assertIn('"futures"', output)
                self.assertIn("kontrakty/udalosti.csv:5:3", output)

    def test_start(self):
        output, error = self.tty()
        self.assertFalse(error)
        self.assertRegex(output, COLOR)
        self.fits(output, 80)
        self.assertLess(len(output.splitlines()), 20)
        plain = self.cli()
        self.assertEqual(COLOR.sub("", output), plain)
        self.assertEqual(self.tty("--no-color")[0], plain)
        self.assertEqual(self.tty("--plain")[0], plain)
        narrow, _ = self.tty(columns=44, NO_COLOR="1")
        self.fits(narrow, 44)
        for step in ("sestav", "diagnostika", "porovnej examples/scenare/osvc.md", "zaloz", "--help"):
            self.assertIn("./alenka " + step, plain)
            self.assertIn("./alenka " + step, narrow)
        self.assertIn("doc/rychly-start.md", plain)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_version(self):
        info = json.loads(self.cli("--version", "--json"))
        for size in (32, 80):
            output, error = self.tty("--version", columns=size)
            self.assertFalse(error)
            self.assertRegex(output, COLOR)
            self.fits(output, size)
            plain = COLOR.sub("", output)
            self.assertIn("Alenka " + info["verzeAlenky"], plain)
            self.assertIn("vývojová verze" if info["vyvojova"] else "stabilní vydání", plain)
            for key in ("zdroje", "program"):
                self.assertIn(info[key][:12], plain)
            self.assertEqual(self.tty("--version", "--no-color", columns=size)[0], plain)
            diagnostic, _ = self.tty("diagnostika", columns=size)
            self.assertTrue(diagnostic.startswith(output))
            self.fits(diagnostic, size)
        self.assertEqual(self.tty("--version", "--plain")[0], self.cli("--version"))
        for args in (("--version", "--json"), ("--json", "diagnostika")):
            self.assertEqual(self.tty(*args, columns=32), (self.cli(*args), ""))

    def test_init(self):
        menu, err = self.tty("zaloz", "--seznam", columns=80)
        self.assertFalse(err)
        self.assertRegex(menu, COLOR)
        self.assertIn("zamestnani", menu)
        self.fits(menu, 80)
        templates = json.loads(self.cli("zaloz", "--seznam", "--json"))["sablony"]
        rows = COLOR.sub("", menu).splitlines()[2:]
        self.assertEqual(len(rows), len(templates))
        for row, item in zip(rows, templates):
            years = item["roky"]
            self.assertEqual(row.split()[0], item["sablona"])
            self.assertTrue(row.endswith(f"{years[0]}–{years[-1]}"), row)
        self.assertIn(", ".join(map(str, templates[0]["roky"])), self.cli("zaloz", "--seznam"))
        periods = {year: {"acts": []} for year in [2020, 2021, 2024]}
        sparse = catalogue(periods, False, Terminal(80, False))
        self.assertIn("2020, 2021, 2024", sparse)
        self.assertNotIn("2020–2024", sparse)
        self.assertRegex(sparse, r"roky .* 2020\n")
        # Chybna sablona i rok se daji opravit. Prazdna cesta potvrdi navrzene umisteni.
        output, error = self.tty("zaloz", answers="nic\n1\n2019\n2025\n\n", HOME=str(self.root))
        self.assertFalse(error)
        self.assertEqual(output.count("Vyberte jednu"), 2)
        path = self.root / "moje-dane/2025/osvc.md"
        self.assert_command(output, "otazky", path)
        self.assertIn("# Živnost v roce 2025", path.read_text(encoding="utf-8"))
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        output, error = self.tty("zaloz", "--rok", "2026", "dva roky.md", answers="roky\n", NO_COLOR="1")
        self.assertFalse(error)
        self.assertNotRegex(output, COLOR)
        self.assert_command(output, "otazky", "dva roky.md")
        self.assertIn("rok 2027 z 2026", (self.root / "dva roky.md").read_text(encoding="utf-8"))

    def test_init_noninteractive(self):
        # Ani pri pripojenem terminalu nesmi agent cekat na odpoved.
        output, error = self.tty("zaloz", "--json", answers="", status=1)
        self.assertFalse(output)
        self.assertIn("--sablona", json.loads(error)["chyby"][0]["zprava"])
        output, error = self.tty("zaloz", "--rok", "2026", "--sablona", "osvc", answers="")
        self.assertFalse(error)
        self.assertEqual(output, (ROOT / "examples/sablony/osvc.md").read_text(encoding="utf-8"))
        _, error = self.tty("zaloz", "nový.md", "--sablona", "osvc", answers="\x04", status=1)
        self.assertIn("přerušeno", error)
        self.assertFalse((self.root / "nový.md").exists())

    def test_styles_and_redirection(self):
        for args in [("over", OSVC), ("otazky", PLAN), ("ukaz", OSVC), ("--help",), ("spocitej", "--help")]:
            styled, err = self.tty(*args)
            self.assertEqual(err, "")
            self.assertRegex(styled, COLOR)
            self.fits(styled, 80)
            mono = COLOR.sub("", styled)
            self.assertEqual(self.tty(*args, NO_COLOR="1")[0], mono)
            self.assertEqual(self.tty("--no-color", *args)[0], mono)
        plain = self.cli("over", OSVC)
        self.assertEqual(self.tty("over", OSVC, TERM="dumb")[0], plain)
        self.assertEqual(self.tty("over", OSVC, "--plain")[0], plain)
        self.assertEqual(self.tty("--plain", "over", OSVC)[0], plain)
        status = self.tty("over", OSVC, "--no-color")[0]
        self.assertIn("✓ V pořádku.", status)
        self.assertIn("Kolik zbude", status)
        self.assert_command(status, "spocitej", OSVC, label="Výpočet")
        self.assertEqual(self.tty("over", OSVC, stderr=True), ("", plain))

    def test_pending_and_location(self):
        pending, _ = self.tty("otazky", PLAN, columns=48)
        self.fits(pending, 48)
        self.assertLess(pending.index("Čekám na dar"), pending.index("Leden"))
        self.assertIn("plan.md:43:5", pending)
        self.assertIn("Potvrzení od spolku", pending)
        err, output = self.tty("over", PLAN, stderr=True, status=1)
        self.assertEqual(output, "")
        for part in ("Čekám na dar", "odpocty.dary", "plan.md:43:5", "--pripravene", "\033[1;31m"):
            self.assertIn(part, err)
        self.assertEqual(self.tty("over", PLAN, "--plain", stderr=True, status=1)[0],
                         self.cli("over", PLAN, error=True))
        err, _ = self.tty("over", PLAN, "--json", stderr=True, status=1)
        self.assertEqual(json.loads(err)["chyby"][0]["pole"], "odpocty.dary")
        self.assertEqual(err, self.cli("over", PLAN, "--json", error=True))
        syntax, _ = self.tty("preklep", stderr=True, status=2)
        self.assertIn("--help", syntax)

    def test_summary_and_hints(self):
        template = ROOT / "examples/sablony/osvc.md"
        self.assertEqual(self.cli("otazky", template).count("osvc.zivnost"), 1)
        self.assertEqual(len(json.loads(self.cli("otazky", template, "--json"))["oddily"]), 2)
        owner = EXAMPLES / "spolecnik.md"
        text = self.tty("porovnej", owner, NO_COLOR="1")[0]
        self.fits(text, 80)
        self.assertLess(len(text.splitlines()), 30)
        for part in ("+127 500", "−50 610", "Δ jan", "Základ 1", "kolik zbude"):
            self.assertIn(part, text)
        self.assertIn("Skupina firem", self.tty("porovnej", owner, "--detail")[0])
        self.fits(self.tty("spocitej", owner, columns=32)[0], 32)
        for args, hint, status in [
                (("dif",), "diff", 2), (("porovnj",), "porovnej", 2),
                (("zaloz", "--sablona", "osvcx"), "osvc", 2),
                (("spocitej", OSVC, "--varianta", "Skutecne vydaje"), "Skutečné výdaje", 1),
                (("katalog", "varianta", "osvc.vydaj"), "vydaje", 2),
                (("over", owner, "--subjekt", "jna"), "jan", 1)]:
            error = self.tty(*args, stderr=True, status=status)[0]
            self.assertIn("`" + hint + "`", COLOR.sub("", error))
        error, _ = self.tty("spocitej", YEARS, stderr=True, status=1)
        self.assert_command(error, "roky", YEARS)

    def test_command_help(self):
        for command, typo, hint in [
                (("porovnej", OSVC), "--detial", "--detail"),
                (("epo", "navod", OSVC), "--formualr", "--formular"),
                (("snimek", "porovnej", "stary.json"), "--detial", "--detail")]:
            with self.subTest(command=command):
                message, output = self.tty(*command, typo, stderr=True, columns=48, status=2)
                self.assertFalse(output)
                self.fits(message, 48)
                self.assertIn("`" + hint + "`", message)
                self.assertIn("./alenka " + " ".join(command[:-1]) + " --help", message)
        for spelling, flag in [("verze", "--version"), ("nápověda", "--help")]:
            self.assertIn("`" + flag + "`", self.tty(spelling, stderr=True, status=2)[0])
        # Volba jineho prikazu ani nazev souboru za -- nejsou preklepy ve volbach.
        self.assertNotIn("--detail", self.tty("over", OSVC, "--detial", stderr=True, status=2)[0])
        message, _ = self.tty("porovnej", OSVC, "--", "--detial", "--json", stderr=True, status=2)
        self.assertIn("Neznámé argumenty", message)
        self.assertNotIn("--detail", message)
        self.assertIn("Nápověda", message)

    def test_closed_pipe(self):
        with subprocess.Popen([ROOT / "alenka", "spocitej", OSVC, "--json"], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE) as proc:
            proc.stdout.close()
            self.assertEqual(proc.wait(timeout=30), 0)
            self.assertEqual(proc.stderr.read(), b"")

    def test_unknown_field(self):
        path = self.write('rok 2026\nvarianta "A"\npouzij "udaje.md"')
        self.write("    osvc.zivnsot = 987654", "udaje.md")
        error, _ = self.tty("over", path, stderr=True, columns=48, status=1)
        self.fits(error, 48)
        self.assertIn("osvc.zivnsot\n     ^^^^^^^", COLOR.sub("", error))
        self.assertIn("udaje.md:4:5", error)
        self.assertIn("`zivnost`", error)
        self.assertNotIn("987654", error)
        issue, = json.loads(self.cli("over", path, "--json", error=True))["chyby"]
        self.assertEqual(issue["pole"], "$.varianty[0].osvc.zivnsot")
        self.assertEqual(issue["navrh"], "zivnost")
        self.assertIn("`zivnost`", issue["zprava"])
        self.assertNotIn("^", issue["zprava"])
        self.write("osvc.xyz = 1", "udaje.md")
        self.assertNotIn("Možná", self.cli("over", path, error=True))
        self.assertIn("`varianta`", self.cli("over", self.write('rok 2026\nvarinata "A"'), error=True))

    def test_next_command(self):
        for path, target in [(OSVC, "spocitej"), (YEARS, "roky"), (PLAN, "otazky"),
                             (EXAMPLES / "zapocet.md", "vyklady"), (EXAMPLES / "nemovitosti.md", "nemovitosti"),
                             (ROOT / "examples/sablony/dph.md", "otazky"), (EXAMPLES / "dph-najem.md", "dph")]:
            command = "roky" if path == OSVC else "spocitej"
            failure = self.cli(command, path, "--json", error=True)
            self.assertEqual(json.loads(failure)["dalsiPrikaz"], target)
            self.assertNotIn(str(path.parent), failure)
            for columns in (60, 32):
                with self.subTest(path=path.name, columns=columns):
                    error, _ = self.tty(command, path, stderr=True, columns=columns, status=1, NO_COLOR="1")
                    self.fits(error, columns)
                    self.assert_command(error, target, path, columns=columns)

    def test_next_command_with_dashes(self):
        path = self.write('rok 2026\nvarianta "-Plán A"\nzamestnani = 120000', "-rodinný plán.md")
        flags = ["--varianta=-Plán A", "--ucel", "dan", "--striktni", "--", path.name]
        output, _ = self.tty("over", *flags, columns=240, NO_COLOR="1")
        command = shlex.split(output.splitlines()[-1])
        self.assertEqual(command, ["Výpočet", str(ROOT / "alenka"), "spocitej", *flags])
        self.assertIn("-Plán A", self.cli(*command[2:]))

    def test_safe_and_narrow(self):
        path = self.write('rok 2026\nvarianta "Široká 界\\u001b[0m"\nodpocty.dary = ? zdroj "Spolek"\n'
                          'varianta "Stejná" z "Široká 界\\u001b[0m"')
        err, _ = self.tty("over", path, "--no-color", columns=28, stderr=True, status=1)
        self.fits(err, 28)
        self.assertNotIn("\033", err)
        self.assertNotIn("--pripravene", err)
        self.assertIn("Stejná", err)
        self.assertEqual(err.count("odpocty.dary"), 1)
        self.assertEqual(width("e\u0301界"), 3)
        table = Terminal(22, False).table(["Pole", "Údaj"], [["A" * 60, "10 000"]])
        self.fits(table, 22)
        self.assertEqual(table.count("A"), 60)

    def test_amount_wrap(self):
        for size in range(32, 101):
            term = Terminal(size, False)
            text = term.pair("První pásmo", "Při řádné úhradě ve stejném pásmu zbude 390 056 Kč. "
                             "Paušální zálohy (109 944 Kč) jsou o 16 Kč vyšší než roční odvody.")
            self.fits(text, size)
            for value in ("390 056 Kč", "(109 944 Kč)", "16 Kč"):
                self.assertIn(value, text)
        self.assertEqual(wrap("Rozdíl −1 234 567,89 Kč", 16), ["Rozdíl", "−1 234 567,89 Kč"])
        self.assertEqual(wrap("Sazba je 15 %", 11), ["Sazba je", "15 %"])
        self.assertEqual(wrap("Záloha 100 000 Kč", 8), ["Záloha", "100 000", "Kč"])
        self.assertEqual(wrap("Roky 2020 2021", 10), ["Roky 2020", "2021"])
        self.assertEqual(wrap("Nejlépe dilna.mzda.jan = 50 000", 24), ["Nejlépe", "dilna.mzda.jan = 50 000"])
        self.assertEqual(wrap("Volba osvc.zivnost += 200 000", 25), ["Volba", "osvc.zivnost += 200 000"])

    def test_headings(self):
        """Dlouhou cestu v zahlavi zalomime za teckou, castku ani rovnitko od ni neoddelime. Spolecny nadpis konci nad svymi sloupci."""
        for title, size, expected in (
                ("jan.zahranicniDividenda.zahrnout", 24, ["jan.zahranicniDividenda.", "zahrnout"]),
                ("rodina.deti.klara.uplatnuje", 16, ["rodina.deti.", "klara.uplatnuje"]),
                ("dilna.vyplataZisku = 300 000", 22, ["dilna.vyplataZisku", "= 300 000"]),
                ("Nejvyšší možná ztráta", 12, ["Nejvyšší", "možná ztráta"]), ("S. r. o. Novák", 9, ["S. r. o.", "Novák"])):
            self.assertEqual(fold(title, size), expected)
        heads = ["dilna.mzda.jan", "atelier.vyplataZisku", "120 000", "1 440 000", "Nejvyšší možná ztráta"]
        rows = [["50 000", "1 000 000", "1", "2", "0"], ["[30 000, 50 000]", "0", "3", "4", "15"]]
        for size, height in ((90, 5), (74, 6), (60, 7)):
            text = Terminal(size, False).table(heads, rows, right=(2, 3, 4), folded=True, group=("jan.zahranicniDividenda.zahrnout", 3))
            self.fits(text, size)
            lines = text.splitlines()
            self.assertEqual(len(lines), height)
            title = next(line for line in lines if "1 440 000" in line)
            self.assertEqual(lines[0].index("zahrnout") + len("zahrnout"), title.index("1 440 000") + len("1 440 000"))
        self.assertEqual(Terminal(40, False).table(heads, rows, folded=True, narrow=lambda: "jinak"), "jinak")

    def test_show(self):
        output, _ = self.tty("ukaz", PLAN, "--varianta", "Skutečnost", columns=48)
        self.fits(output, 48)
        self.assertIn("odpocty.uroky", output)
        self.assertIn("2027-01-11", output)
        self.assertIn("Verze scénáře 1", output)
        self.assertIn("uver.md:9:1", output)

    def test_show_yearly_transfer(self):
        path = EXAMPLES / "roky.md"
        terminal, _ = self.tty("ukaz", path, columns=100, NO_COLOR="1")
        self.assertIn("z roku 2025 · nevyuzita letosni ztrata", terminal)
        self.assertIn("↳ drivejsiZtraty[0].zustatek z roku 2025 (nevyuzita letosni ztrata)", self.cli("ukaz", path))

    def test_run_width_and_detail(self):
        for size in (32, 48, 80, 110):
            table, err = self.tty("spocitej", OSVC, columns=size)
            self.fits(table, size)
            self.assertEqual(err, "")
            self.assertIn("390 072", table)
            self.assertIn("109 928", table)
            self.assertEqual("Zdravotní" in table, size >= 80)
            self.assertNotIn("§ 35ba", table)
        detail, _ = self.tty("spocitej", OSVC, "--detail", columns=48)
        self.fits(detail, 48)
        self.assertIn("§ 35ba", detail)
        self.assertIn("Rozdíl odvodů", detail)
        self.assertEqual(self.tty("spocitej", OSVC, "--plain")[0], self.cli("spocitej", OSVC))
        for args in [("spocitej", OSVC, "--json"), ("preloz", OSVC), ("roky", YEARS, "--json")]:
            self.assertEqual(self.tty(*args), (self.cli(*args), ""))

    def test_purpose_and_incomplete(self):
        path = self.write('rok 2026\nvarianta "A"\nzamestnani = 600000\n'
                          'varianta "B" z "A"\nplatbyDane.srazeneZalohy = 60000\nvarianta "C" z "A"\nzamestnani = 660000')
        output, _ = self.tty("spocitej", path, "--ucel", "doplatek")
        self.assertIn("Doplatek DPFO", output)
        self.assertIn("−840", output)
        self.assertIn("Omezení", output)
        err, _ = self.tty("spocitej", path, "--striktni", stderr=True, status=1)
        self.assertIn("mzdyPoMesicich", err)
        self.assertNotIn("Traceback", err)
        diff, _ = self.tty("porovnej", path, "--ucel", "odvody", NO_COLOR="1")
        self.assertRegex(diff, r"\nB +A +0\n")
        self.assertRegex(diff, r"\nC +A +Nesrovnatelné\n")
        diff, _ = self.tty("porovnej", path, "--ucel", "dan")
        self.assertIn("Daň po bonusu", diff)
        self.assertIn("  0", COLOR.sub("", diff))

    def test_ledgers(self):
        for command, name, flags, expected in [
                ("nemovitosti", "nemovitosti", (), ("Daň 1 282 Kč", "Řádek", "1/3", "328")),
                ("dph", "dph", ("--formy",), ("Přiznání k DPH · v Kč", "1 260", "2027-01-25", "ř. 40", "Čistá částka v Kč")),
                ("dph", "obchod", (), ("atelier", "dilna", "Přiznání k DPH · v Kč", "2027-01-25"))]:
            args = (command, EXAMPLES / (name + ".md"), *flags)
            for size in (32, 80):
                with self.subTest(name=name, size=size):
                    output, err = self.tty(*args, columns=size, NO_COLOR="1")
                    self.assertFalse(err)
                    self.fits(output, size)
                    for part in expected:
                        self.assertIn(part, " ".join(output.split()))
            self.assertEqual(self.tty(*args, "--plain")[0], self.cli(*args))

    def test_differences(self):
        output, _ = self.tty("porovnej", PLAN, "--pripravene", "--ucel", "odvody", columns=48)
        self.fits(output, 48)
        self.assertIn("Proti variantě", output)
        self.assertIn("+18 636", output)
        self.assertIn("−5 302", output)
        self.assertIn("Vynecháno", output)
        self.assertEqual(output.count("odpocty.uroky"), 1)
        details, _ = self.tty("porovnej", OSVC, "--detail", columns=48)
        self.fits(details, 48)
        self.assertIn("osvc.vydaje", details)
        self.assertIn("−31 896", details)
        self.assertIn("+31 896", details)

    def test_components_and_corrections(self):
        from scenario_views import correction_value
        path = self.write(f'rok 2026\nvarianta "Dohoda"\n{UNSIGNED_DPP}')
        agreement, _ = self.tty("spocitej", path, "--ucel", "odvody")
        self.assertIn("Daň DPP mimo přiznání", agreement)
        self.assertIn("1 500", agreement)
        corrected, _ = self.tty("spocitej", ROOT / "doc/halere.md", "--ucel", "duchodove", "--striktni")
        self.assertIn("167 603,40", corrected)
        self.assertEqual(correction_value({"citatel": 1, "jmenovatel": 3}), "1/3")
        errors, _ = self.tty("over", EXAMPLES / "roky.md", "--striktni", stderr=True, status=1)
        self.assertEqual(errors.count("mzdyPoMesicich"), 1)
        self.assertEqual(errors.count("roky.md:"), 3)

    def test_series(self):
        output, _ = self.tty("roky", YEARS, "--ucel", "odvody", columns=48)
        self.fits(output, 48)
        for label in ("473 082", "S odhadem", "Skutečnost", "13 600", "mesicPrehledu"):
            self.assertIn(label, output)
        detail, _ = self.tty("roky", YEARS, "--detail")
        self.assertIn("2026/plan.md", detail)
        self.assertIn("Lhůta", detail)
        self.assertIn("původ rok 2026", detail)
        self.assertEqual(self.tty("roky", YEARS, "--plain")[0], self.cli("roky", YEARS))

    def test_transfer_table(self):
        source = EXAMPLES / "roky-historie.md"
        output, _ = self.tty("roky", source)
        self.fits(output, 80)
        table = COLOR.sub("", output)
        self.assertLess(len(table.splitlines()), 30)
        self.assertIn("1 040 097", table)
        self.assertIn("Ztráta na vstupu", table)
        self.assertRegex(table, r"2022 → 2023 +80 000 +— +0 / 2 841 +233 466 / 2 627")
        self.assertRegex(table, r"2022 → 2024 +30 000 +— +— +—")
        self.assertRegex(table, r"2024 → 2025 +— +2 × 18 900 +550 000 / 3 852 +275 000 / 2 968")
        narrow, _ = self.tty("roky", source, columns=32, NO_COLOR="1")
        self.fits(narrow, 32)
        self.assertIn("Důchodové  0 / 2 841", narrow)
        self.assertIn("2022 → 2024\nZtráta na vstupu  30 000\n\n2023 → 2024", narrow)
        field = "pojistne.duchodoveZalohy.prehled.danovyZaklad"
        self.assertNotIn(field, table)
        self.assertIn(field, self.tty("roky", source, "--detail")[0])
        self.assertIn(field, self.cli("roky", source))
        # Dlouhy vypis pretece pres vyrovnavaci pamet pseudoterminalu.
        args = ("roky", source, "--detail", "--plain")
        self.assertEqual(self.tty(*args)[0], self.cli(*args))

    def test_linked_years(self):
        source = EXAMPLES / "roky-holdingu.md"
        summary = self.tty("roky", source, NO_COLOR="1")[0]
        self.fits(summary, 80)
        self.assertIn("Most [most] → Most investice [most]", summary)
        self.assertRegex(summary, r"DPPO +46 200 +63 000 +63 000")
        self.assertRegex(summary, r"Přijato po srážkách +0 +85 000 +0")
        self.assertIn("čeká na výplatu 2026-01-12 · 500 000 Kč", summary)
        self.assertIn("Přenosy k potvrzení", summary)
        self.assertRegex(summary, r"2025 → 2026 +most\.dppo\.zalohy +splatnost 2026-06-15 +18 500")
        self.assertRegex(summary, r"2026 → 2027 +most\.starsiZisk +účetní stav +0")
        self.assertIn("2026-08-01", summary)
        self.assertIn("--detail", summary)
        chosen = self.tty("roky", source, "--subjekt", "dilna", "--ucel", "dppo", NO_COLOR="1")[0]
        self.assertRegex(chosen, r"DPPO +0 +0 +16 800")
        self.assertNotIn("most", chosen)
        self.assertNotIn("Náklady na mzdy", chosen)
        for flag in ("--plain", "--json"):
            self.assertEqual(self.tty("roky", source, flag)[0], self.cli("roky", source, flag))

    def test_linked_missing_year(self):
        from linked_report import compact_years
        data = json.loads(self.cli("roky", EXAMPLES / "roky-holdingu.md", "--json"))
        middle = data["roky"][1]
        middle["vysledek"]["vyber"].remove("most")
        summary = compact_years(Terminal(80, False), data)
        self.assertRegex(summary, r"DPPO +46 200 +— +63 000")
        self.assertNotIn("2026-06-15", summary)
        self.assertIn("2027-06-15", summary)

    def test_linked_wrapping(self):
        source = EXAMPLES / "roky-holdingu.md"
        self.fits(self.tty("roky", source, columns=32)[0], 32)
        for args in [("roky", source, "--detail"), ("ukaz", source),
                     ("spocitej", EXAMPLES / "spolecnik.md", "--detail")]:
            with self.subTest(command=args[0]):
                output = self.tty(*args, columns=32, NO_COLOR="1")[0]
                self.fits(output, 32)
                self.assertEqual("".join(output.split()), "".join(self.cli(*args).split()))
        self.fits(self.tty("over", source, columns=32)[0], 32)

    def test_transfer_sources(self):
        from scenario_views import transfer_table
        term = Terminal(100, False)
        self.assertEqual(transfer_table(term, [{"rok": 2026, "prenosy": []}]), "")
        transfers = [
            {"pole": "drivejsiZtraty[0].zustatek", "puvod": 2022, "hodnota": 10000},
            {"pole": "drivejsiZtraty[1].zustatek", "puvod": 2023, "hodnota": 20000},
            {"pole": "pojistne.zdravotniZalohy.prehled.vymerovaciZaklad", "puvod": 2025, "hodnota": 0},
            {"pole": "dalsiPole", "puvod": 2025, "hodnota": 700},
        ]
        table = transfer_table(term, [{"rok": 2026, "prenosy": transfers}])
        self.assertRegex(table, r"2022 → 2026 +10 000")
        self.assertRegex(table, r"2023 → 2026 +20 000")
        self.assertIn("dalsiPole", table)
        self.assertRegex(table, r"2025 → 2026 +— +0 / — +700")
        self.assertNotIn("Důchodové", table)

    def test_comparison(self):
        old, new = self.root / "plan.json", self.root / "nakonec.json"
        for value, target in [(600000, old), (700000, new)]:
            source = self.write(f'rok 2026\nvarianta "A"\nzamestnani = {value}')
            output, _ = self.tty("snimek", "vytvor", source, "--vystup", target, "--ucel", "dan")
            self.assertIn("✓ Uloženo", output)
            self.assertTrue(target.is_file())
        same, _ = self.tty("snimek", "porovnej", old)
        self.assertIn("včetně dokladů se shoduje", same)
        args = ("snimek", "porovnej", old, new)
        changes, _ = self.tty(*args, columns=48)
        self.fits(changes, 48)
        self.assertIn("Vstupní pole", changes)
        self.assertIn("+15 000", changes)
        self.assertIn("daň po bonusu", changes)
        detail, _ = self.tty(*args, "--detail")
        self.assertIn("danPoBonusu", detail)
        self.assertIn("varianty[0].zamestnani", detail)
        self.assertEqual(self.tty(*args, "--plain")[0], self.cli(*args))
        self.assertEqual(self.tty(*args, "--json")[0], self.cli(*args, "--json"))

    def test_artifacts(self):
        for flags in [(), ("--html", "--no-progress")]:
            progress, report = self.tty("zprava", OSVC, *flags, stderr=True, NO_COLOR="1")
            self.assertEqual(report, self.cli("zprava", OSVC, *flags))
            self.assertNotIn("\033", progress)
            if flags:
                self.assertEqual(progress, "")
            elif progress:
                self.assertTrue(progress.endswith("\r"))
        for flags in [(), ("--json",)]:
            progress, raw = self.tty("snimek", "vytvor", OSVC, *flags, stderr=True)
            self.assertEqual(progress, "")
            self.assertEqual(json.loads(raw)["schema"], "cz-tax.snapshot/1")

    def test_progress(self):
        steps = []
        self.assertEqual(list(track([1, 2, 3], "Roky", lambda *args: steps.append(args))), [1, 2, 3])
        self.assertEqual(steps, [("Roky", n, 3) for n in range(4)])
        painted = threading.Event()
        advanced = threading.Event()

        class Stream(io.StringIO):
            def write(self, text):
                size = super().write(text)
                painted.set()
                if "2/3" in text:
                    advanced.set()
                return size

        with patch("sys.stderr", Stream()) as stream, patch.dict(os.environ, {"COLUMNS": "40"}):
            with Progress(Terminal(40, True)):
                pass
            self.assertEqual(stream.getvalue(), "")
            progress = Progress(Terminal(40, True))
            progress.delay = 0.01
            with self.assertRaises(KeyboardInterrupt), progress as notify:
                self.assertTrue(painted.wait(2))
                self.assertIn("Čtu podklady", stream.getvalue())
                notify("Počítám roky", 2, 3)
                self.assertTrue(advanced.wait(2))
                raise KeyboardInterrupt
            self.assertIn("2/3", stream.getvalue())
            self.assertIn("█", stream.getvalue())
            self.assertRegex(stream.getvalue(), r"\r +\r$")
            self.assertFalse(progress.thread.is_alive())
            self.assertLessEqual(len(progress.frame(0, 7)), 7)


if __name__ == "__main__":
    unittest.main()
