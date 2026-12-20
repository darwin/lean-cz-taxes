"""Soukromy adresar scenare a volani cz-tax mimo koren projektu."""

import shutil
import subprocess
import unittest

from . import ROOT, temporary_directory

EXAMPLES = ROOT / "examples/scenare"
UNSIGNED_DPP = 'dpp = [{"platce":1,"mesic":1,"odmeny":[10000],"prohlaseni":false}]'


class ScenarioCase(unittest.TestCase):
    def setUp(self):
        self.root = temporary_directory(self)

    def write(self, code, name="plán.md"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# Podklady\n\n```dane\n{code}\n```\n", encoding="utf-8")
        return path

    def copy_csv(self, case):
        for path in (ROOT / "tests/e2e/zadani" / case).glob("*.csv"):
            shutil.copyfile(path, self.root / path.name)

    def cli(self, *args, error=False):
        result = subprocess.run([ROOT / "cz-tax", *args], cwd=self.root, capture_output=True,
                                text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 1 if error else 0, result.stderr)
        self.assertEqual(result.stdout if error else result.stderr, "")
        return result.stderr if error else result.stdout
