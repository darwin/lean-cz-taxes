#!/usr/bin/env python3
"""Vystup cz-tax na skutecnem pseudoterminalu i po presmerovani."""

from concurrent.futures import ThreadPoolExecutor
import errno
import fcntl
import io
import json
import os
import re
import struct
import subprocess
import termios
import threading
import unittest
from unittest.mock import patch

from model_cli import ROOT
from progress import Progress, track
from terminal import Terminal, width
from test_scenarios import EXAMPLES, ScenarioCase

OSVC = EXAMPLES / "osvc.md"
PLAN = ROOT / "examples/denik/2026/plan.md"
YEARS = ROOT / "examples/denik/vyhled.md"
COLOR = re.compile(r"\033\[[0-9;]*m")


def read_terminal(master):
    """Linux ukonci cteni EIO, macOS koncem proudu."""
    chunks = []
    try:
        while True:
            try:
                chunk = os.read(master, 8192)
            except OSError as error:
                if error.errno == errno.EIO:
                    break
                raise
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks).decode("utf-8").replace("\r\n", "\n")
    finally:
        os.close(master)


class TerminalCase(ScenarioCase):
    def tty(self, *args, columns=80, stderr=False, status=0, answers=None, **env):
        environment = dict(os.environ, TERM="xterm-256color")
        for key in ("NO_COLOR", "COLUMNS", "FORCE_COLOR"):
            environment.pop(key, None)
        environment.update(env)
        master, slave = os.openpty()
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, columns, 0, 0))
        # Pseudoterminal cteme soubezne i pro vystupy vetsi nez jeho vyrovnavaci pamet.
        with ThreadPoolExecutor(1) as pool:
            result = pool.submit(read_terminal, master)
            try:
                if answers is not None:
                    os.write(master, answers.encode("utf-8"))
                proc = subprocess.run([ROOT / "cz-tax", *args], cwd=self.root, env=environment,
                                      stdin=slave if answers is not None else subprocess.DEVNULL,
                                      stdout=subprocess.PIPE if stderr else slave,
                                      stderr=slave if stderr else subprocess.PIPE, timeout=8 if answers is not None else 90)
            finally:
                os.close(slave)
            output = result.result(timeout=5)
        self.assertEqual(proc.returncode, status, (output[:400], proc.stderr))
        return output, (proc.stdout if stderr else proc.stderr).decode("utf-8")

    def fits(self, output, columns):
        for line in COLOR.sub("", output).splitlines():
            self.assertLessEqual(width(line), columns, line)


class TerminalTests(TerminalCase):
    def test_init(self):
        menu, err = self.tty("init", "--list", columns=80)
        self.assertFalse(err)
        self.assertRegex(menu, COLOR)
        self.assertIn("zamestnani", menu)
        self.fits(menu, 80)
        # Chybna sablona i rok se daji opravit. Prazdna cesta potvrdi navrzene umisteni.
        output, error = self.tty("init", answers="nic\n1\n2019\n2025\n\n", HOME=str(self.root))
        self.assertFalse(error)
        self.assertEqual(output.count("Vyberte jednu"), 2)
        self.assertIn("pending", output)
        path = self.root / "moje-dane/2025/osvc.md"
        self.assertIn("# Živnost v roce 2025", path.read_text(encoding="utf-8"))
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        output, error = self.tty("init", "--rok", "2026", "dva roky.md", answers="roky\n", NO_COLOR="1")
        self.assertFalse(error)
        self.assertNotRegex(output, COLOR)
        self.assertIn("pending 'dva roky.md'", output)
        self.assertIn("rok 2027 z 2026", (self.root / "dva roky.md").read_text(encoding="utf-8"))

    def test_init_noninteractive(self):
        # Ani pri pripojenem terminalu nesmi agent cekat na odpoved.
        output, error = self.tty("init", "--json", answers="", status=1)
        self.assertFalse(output)
        self.assertIn("--sablona", json.loads(error)["chyby"][0]["zprava"])
        output, error = self.tty("init", "--rok", "2026", "--sablona", "osvc", answers="")
        self.assertFalse(error)
        self.assertEqual(output, (ROOT / "examples/sablony/osvc.md").read_text(encoding="utf-8"))
        _, error = self.tty("init", "nový.md", "--sablona", "osvc", answers="\x04", status=1)
        self.assertIn("přerušeno", error)
        self.assertFalse((self.root / "nový.md").exists())

    def test_styles_and_redirection(self):
        for args in [("check", OSVC), ("pending", PLAN), ("show", OSVC), ("--help",), ("run", "--help")]:
            styled, err = self.tty(*args)
            self.assertEqual(err, "")
            self.assertRegex(styled, COLOR)
            self.fits(styled, 80)
            mono = COLOR.sub("", styled)
            self.assertEqual(self.tty(*args, NO_COLOR="1")[0], mono)
            self.assertEqual(self.tty("--no-color", *args)[0], mono)
        plain = self.cli("check", OSVC)
        self.assertEqual(self.tty("check", OSVC, TERM="dumb")[0], plain)
        self.assertEqual(self.tty("check", OSVC, "--plain")[0], plain)
        self.assertEqual(self.tty("--plain", "check", OSVC)[0], plain)
        self.assertEqual(self.tty("check", OSVC, "--no-color")[0], "✓ " + plain.replace(". Rok", ".  Rok"))
        self.assertEqual(self.tty("check", OSVC, stderr=True), ("", plain))

    def test_pending_and_location(self):
        pending, _ = self.tty("pending", PLAN, columns=48)
        self.fits(pending, 48)
        self.assertLess(pending.index("Čekám na dar"), pending.index("Leden"))
        self.assertIn("plan.md:43:5", pending)
        self.assertIn("Potvrzení od spolku", pending)
        err, output = self.tty("check", PLAN, stderr=True, status=1)
        self.assertEqual(output, "")
        for part in ("Čekám na dar", "odpocty.dary", "plan.md:43:5", "--ready", "\033[1;31m"):
            self.assertIn(part, err)
        self.assertEqual(self.tty("check", PLAN, "--plain", stderr=True, status=1)[0],
                         self.cli("check", PLAN, error=True))
        err, _ = self.tty("check", PLAN, "--json", stderr=True, status=1)
        self.assertEqual(json.loads(err)["chyby"][0]["pole"], "odpocty.dary")
        self.assertEqual(err, self.cli("check", PLAN, "--json", error=True))
        syntax, _ = self.tty("preklep", stderr=True, status=2)
        self.assertIn("--help", syntax)

    def test_unknown_field(self):
        path = self.write('rok 2026\nvarianta "A"\npouzij "udaje.md"')
        self.write("    osvc.zivnsot = 987654", "udaje.md")
        error, _ = self.tty("check", path, stderr=True, columns=48, status=1)
        self.fits(error, 48)
        self.assertIn("osvc.zivnsot\n     ^^^^^^^", COLOR.sub("", error))
        self.assertIn("udaje.md:4:5", error)
        self.assertIn("`zivnost`", error)
        self.assertNotIn("987654", error)
        issue, = json.loads(self.cli("check", path, "--json", error=True))["chyby"]
        self.assertEqual(issue["pole"], "$.varianty[0].osvc.zivnsot")
        self.assertIn("`zivnost`", issue["zprava"])
        self.assertNotIn("^", issue["zprava"])
        self.write("osvc.xyz = 1", "udaje.md")
        self.assertNotIn("Možná", self.cli("check", path, error=True))
        self.assertIn("`varianta`", self.cli("check", self.write('rok 2026\nvarinata "A"'), error=True))

    def test_safe_and_narrow(self):
        path = self.write('rok 2026\nvarianta "Široká 界\\u001b[0m"\nodpocty.dary = ? zdroj "Spolek"\n'
                          'varianta "Stejná" z "Široká 界\\u001b[0m"')
        err, _ = self.tty("check", path, "--no-color", columns=28, stderr=True, status=1)
        self.fits(err, 28)
        self.assertNotIn("\033", err)
        self.assertNotIn("--ready", err)
        self.assertIn("Stejná", err)
        self.assertEqual(err.count("odpocty.dary"), 1)
        self.assertEqual(width("e\u0301界"), 3)
        table = Terminal(22, False).table(["Pole", "Údaj"], [["A" * 60, "10 000"]])
        self.fits(table, 22)
        self.assertEqual(table.count("A"), 60)

    def test_show(self):
        output, _ = self.tty("show", PLAN, "--varianta", "Skutečnost", columns=48)
        self.fits(output, 48)
        self.assertIn("odpocty.uroky", output)
        self.assertIn("2027-01-11", output)
        self.assertIn("Verze scénáře 1", output)
        self.assertIn("uver.md:9:1", output)

    def test_run_width_and_detail(self):
        for size in (32, 48, 80, 110):
            table, err = self.tty("run", OSVC, columns=size)
            self.fits(table, size)
            self.assertEqual(err, "")
            self.assertIn("390 072", table)
            self.assertIn("109 928", table)
            self.assertEqual("Zdravotní" in table, size >= 80)
            self.assertNotIn("§ 35ba", table)
        detail, _ = self.tty("run", OSVC, "--detail", columns=48)
        self.fits(detail, 48)
        self.assertIn("§ 35ba", detail)
        self.assertIn("Rozdíl odvodů", detail)
        self.assertEqual(self.tty("run", OSVC, "--plain")[0], self.cli("run", OSVC))
        for args in [("run", OSVC, "--json"), ("compile", OSVC), ("years", YEARS, "--json")]:
            self.assertEqual(self.tty(*args), (self.cli(*args), ""))

    def test_purpose_and_incomplete(self):
        path = self.write('rok 2026\nvarianta "A"\nzamestnani = 600000\n'
                          'varianta "B" z "A"\nplatbyDane.srazeneZalohy = 60000')
        output, _ = self.tty("run", path, "--ucel", "doplatek")
        self.assertIn("Doplatek DPFO", output)
        self.assertIn("-840", output)
        self.assertIn("Omezení", output)
        err, _ = self.tty("run", path, "--strict", stderr=True, status=1)
        self.assertIn("mzdyPoMesicich", err)
        self.assertNotIn("Traceback", err)
        diff, _ = self.tty("diff", path, "--ucel", "odvody")
        self.assertIn("Nesrovnatelné", diff)
        self.assertNotIn("Rozdíl  0", diff)
        diff, _ = self.tty("diff", path, "--ucel", "dan")
        self.assertIn("Daň po bonusu", diff)
        self.assertIn("  0", COLOR.sub("", diff))

    def test_differences(self):
        output, _ = self.tty("diff", PLAN, "--ready", "--ucel", "odvody", columns=48)
        self.fits(output, 48)
        self.assertIn("Proti variantě", output)
        self.assertIn("+18 636", output)
        self.assertIn("−5 302", output)
        self.assertIn("Vynecháno", output)
        self.assertEqual(output.count("odpocty.uroky"), 1)
        details, _ = self.tty("diff", OSVC, "--detail", columns=48)
        self.fits(details, 48)
        self.assertIn("osvc.vydaje", details)
        self.assertIn("−31 896", details)
        self.assertIn("+31 896", details)

    def test_components_and_corrections(self):
        from scenario_views import correction_value
        agreement, _ = self.tty("run", ROOT / "examples/zkousky/2026-12-12-osobni/10/plan.md", "--ucel", "odvody")
        self.assertIn("Daň DPP mimo přiznání", agreement)
        self.assertIn("1 500", agreement)
        corrected, _ = self.tty("run", ROOT / "doc/halere.md", "--ucel", "duchodove", "--strict")
        self.assertIn("167 603,40", corrected)
        self.assertEqual(correction_value({"citatel": 1, "jmenovatel": 3}), "1/3")
        errors, _ = self.tty("check", EXAMPLES / "roky.md", "--strict", stderr=True, status=1)
        self.assertEqual(errors.count("mzdyPoMesicich"), 1)
        self.assertEqual(errors.count("roky.md:"), 3)

    def test_series(self):
        output, _ = self.tty("years", YEARS, "--ucel", "odvody", columns=48)
        self.fits(output, 48)
        for label in ("473 082", "S odhadem", "Skutečnost", "13 600", "mesicPrehledu"):
            self.assertIn(label, output)
        detail, _ = self.tty("years", YEARS, "--detail")
        self.assertIn("2026/plan.md", detail)
        self.assertIn("Lhůta", detail)
        self.assertIn("původ rok 2026", detail)
        self.assertEqual(self.tty("years", YEARS, "--plain")[0], self.cli("years", YEARS))

    def test_comparison(self):
        old, new = self.root / "plan.json", self.root / "nakonec.json"
        for value, target in [(600000, old), (700000, new)]:
            source = self.write(f'rok 2026\nvarianta "A"\nzamestnani = {value}')
            output, _ = self.tty("snapshot", source, "--out", target, "--ucel", "dan")
            self.assertIn("✓ Uloženo", output)
            self.assertTrue(target.is_file())
        same, _ = self.tty("compare", old)
        self.assertIn("včetně dokladů se shoduje", same)
        changes, _ = self.tty("compare", old, new, columns=48)
        self.fits(changes, 48)
        self.assertIn("Vstupní pole", changes)
        self.assertIn("+15 000", changes)
        self.assertIn("daň po bonusu", changes)
        detail, _ = self.tty("compare", old, new, "--detail")
        self.assertIn("danPoBonusu", detail)
        self.assertIn("varianty[0].zamestnani", detail)
        self.assertEqual(self.tty("compare", old, new, "--plain")[0], self.cli("compare", old, new))
        self.assertEqual(self.tty("compare", old, new, "--json")[0], self.cli("compare", old, new, "--json"))

    def test_artifacts(self):
        for flags in [(), ("--html", "--no-progress")]:
            progress, report = self.tty("report", OSVC, *flags, stderr=True, NO_COLOR="1")
            self.assertEqual(report, self.cli("report", OSVC, *flags))
            self.assertNotIn("\033", progress)
            if flags:
                self.assertEqual(progress, "")
            elif progress:
                self.assertTrue(progress.endswith("\r"))
        for flags in [(), ("--json",)]:
            progress, raw = self.tty("snapshot", OSVC, *flags, stderr=True)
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
