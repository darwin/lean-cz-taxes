#!/usr/bin/env python3
"""Vystup cz-tax na skutecnem pseudoterminalu i po presmerovani."""

from concurrent.futures import ThreadPoolExecutor
import errno
import fcntl
import json
import os
import re
import struct
import subprocess
import termios
import unittest

from model_cli import ROOT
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


class TerminalTests(ScenarioCase):
    def tty(self, *args, columns=80, stderr=False, status=0, **env):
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
                proc = subprocess.run([ROOT / "cz-tax", *args], cwd=self.root, env=environment,
                                      stdout=subprocess.PIPE if stderr else slave,
                                      stderr=slave if stderr else subprocess.PIPE, timeout=90)
            finally:
                os.close(slave)
            output = result.result(timeout=5)
        self.assertEqual(proc.returncode, status, (output[:400], proc.stderr))
        return output, (proc.stdout if stderr else proc.stderr).decode("utf-8")

    def fits(self, output, columns):
        for line in COLOR.sub("", output).splitlines():
            self.assertLessEqual(width(line), columns, line)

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
        self.assertIn("plan.md:42:5", pending)
        self.assertIn("Potvrzení od spolku", pending)
        err, output = self.tty("check", PLAN, stderr=True, status=1)
        self.assertEqual(output, "")
        for part in ("Čekám na dar", "odpocty.dary", "plan.md:42:5", "--ready", "\033[1;31m"):
            self.assertIn(part, err)
        self.assertEqual(self.tty("check", PLAN, "--plain", stderr=True, status=1)[0],
                         self.cli("check", PLAN, error=True))
        err, _ = self.tty("check", PLAN, "--json", stderr=True, status=1)
        self.assertEqual(json.loads(err)["chyby"][0]["pole"], "odpocty.dary")
        self.assertEqual(err, self.cli("check", PLAN, "--json", error=True))
        syntax, _ = self.tty("preklep", stderr=True, status=2)
        self.assertIn("--help", syntax)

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
        self.assertIn("uver.md:8:1", output)


if __name__ == "__main__":
    unittest.main()
