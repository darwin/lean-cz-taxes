#!/usr/bin/env python3
"""Kontrola instalace a doplnovani v dostupnych shellech."""

import json
import shutil
import subprocess
import unittest
from unittest.mock import patch

from fixtures.scenario import ScenarioCase

import doctor
from scenario_cli import command_parser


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
            "fish": ('--no-config', 'complete -C "./cz-tax {args}"'),
            "bash": ('--noprofile', 'COMP_WORDS=(cz-tax {args}); COMP_CWORD=3; _cz_tax; echo "$COMPREPLY"'),
            "zsh": ('-f', 'words=(cz-tax {args}); CURRENT=4; _cz_tax'),
        }
        for shell, (flag, command) in examples.items():
            if not shutil.which(shell):
                continue
            with self.subTest(shell=shell):
                setup = self.cli("completion", shell)
                if shell == "zsh":
                    # Bez interaktivniho editoru zachytime kandidaty pred jejich filtrovanim.
                    setup = 'compdef() { :; }; compadd() { print -l -- "$@"; }\n' + setup
                for fragment, expected in (("run --ucel dop", "doplatek"), ("init --sablona zam", "zamestnani"),
                                           ("epo export --na", "--nace"), ("epo check --fo", "--formular")):
                    query = command.format(args=fragment)
                    actual = subprocess.check_output([shell, flag, "-c", setup + "\n" + query], text=True)
                    self.assertIn(expected, actual.split())
                    self.assertNotIn("--detail", actual)


if __name__ == "__main__":
    unittest.main()
