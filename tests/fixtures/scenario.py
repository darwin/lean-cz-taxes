"""Soukromy adresar scenare a volani alenka mimo koren projektu."""

import json
import re
import shutil
import subprocess
import unittest

from . import ROOT, temporary_directory

from scenarios import compile_document

EXAMPLES = ROOT / "examples/scenare"
UNSIGNED_DPP = 'dpp = [{"platce":1,"mesic":1,"odmeny":[10000],"prohlaseni":false}]'


def spaced(page):
    """Stranka s obycejnymi mezerami. Castky v ni drzi pohromade nezlomitelne a hledani by je jinak nenaslo."""
    return page.replace("\u00a0", " ")


class ScenarioCase(unittest.TestCase):
    def setUp(self):
        self.root = temporary_directory(self)

    def write(self, code, name="plán.md"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# Podklady\n\n```alenka\n{code}\n```\n", encoding="utf-8")
        return path

    def compiled(self, code, **options):
        return compile_document(self.write(code), **options)

    def problem(self, code, *args):
        """Prvni chyba. Misto je radek a sloupec v bloku scenare, chyba modelu ma pred polem i poradi varianty."""
        first = json.loads(self.cli("over", self.write(code), "--json", *args, error=True))["chyby"][0]
        field = re.sub(r"^\$(\.varianty\[1\])?\.", "", first.get("pole", ""))
        return first["zprava"], code.splitlines()[first["radek"] - 4].strip(), first["sloupec"], field

    def copy_csv(self, case):
        for path in (ROOT / "tests/e2e/zadani" / case).glob("*.csv"):
            shutil.copyfile(path, self.root / path.name)

    def cli(self, *args, error=False):
        result = subprocess.run([ROOT / "alenka", *args], cwd=self.root, capture_output=True,
                                text=True, encoding="utf-8")
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.returncode, 1 if error else 0, result.stderr)
        self.assertEqual(result.stdout if error else result.stderr, "")
        return result.stderr if error else result.stdout
