#!/usr/bin/env python3
"""Kontrola instalace a doplnovani v dostupnych shellech."""

import json
import shutil
import subprocess
import unittest
from unittest.mock import patch

import doctor
from scenario_cli import command_parser
from test_scenarios import ScenarioCase


class EnvironmentTests(ScenarioCase):
    def test_doctor(self):
        version = self.cli("--version").strip()
        self.assertIn("cz-tax ", version)
        self.assertIn("dpfo SHA-256", version)
        result = json.loads(self.cli("doctor", "--json"))
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["verze"], version)
        self.assertTrue(all(c["ok"] for c in result["kontroly"]))
        with patch("doctor.DPFO", self.root / "missing"), patch("doctor.shutil.which", return_value=None):
            failed = doctor.inspect()
        self.assertFalse(failed["ok"])
        self.assertIn("lake build", failed["kontroly"][-1]["zprava"])
        self.assertIn("nedostupné", failed["verze"])

    def test_generated_scripts(self):
        _, commands = command_parser()
        for shell in ("fish", "zsh", "bash"):
            with self.subTest(shell=shell):
                text = self.cli("completion", shell)
                for name in commands:
                    self.assertIn(name, text)
                self.assertIn("dan-celkem", text)
                if shutil.which(shell):
                    subprocess.run([shell, "-n"], input=text, text=True, check=True)

    def test_options(self):
        examples = {
            "fish": ('--no-config', 'complete -C "./cz-tax run --ucel dop"'),
            "bash": ('--noprofile', 'COMP_WORDS=(cz-tax run --ucel dop); COMP_CWORD=3; _cz_tax; echo "$COMPREPLY"'),
            "zsh": ('-f', 'words=(cz-tax run --ucel dop); CURRENT=4; _cz_tax'),
        }
        for shell, (flag, command) in examples.items():
            if not shutil.which(shell):
                continue
            with self.subTest(shell=shell):
                setup = self.cli("completion", shell)
                if shell == "zsh":
                    # Bez interaktivniho editoru zachytime kandidaty pred jejich filtrovanim.
                    setup = 'compdef() { :; }; compadd() { print -l -- "$@"; }\n' + setup
                actual = subprocess.check_output([shell, flag, "-c", setup + "\n" + command], text=True)
                self.assertIn("doplatek", actual.split())
                self.assertNotIn("--detail", actual)


if __name__ == "__main__":
    unittest.main()
