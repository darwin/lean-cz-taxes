#!/usr/bin/env python3
"""Soubezna kontrola: zadna sada ani test nevypadne a kazde selhani se projevi v navratovem kodu."""

from contextlib import redirect_stdout
import io
import sys
import tomllib
import unittest

from fixtures import ROOT, temporary_directory

import run_checks
from run_checks import Step, check, listed, suite_steps

SUITE = """import unittest
class Sample(unittest.TestCase):
    def test_a(self): pass
    def test_b(self): pass
    def test_c(self): self.assertTrue({passes})
class Inherited(Sample):
    def test_d(self): pass
if __name__ == "__main__":
    unittest.main()
"""


class RunChecksTests(unittest.TestCase):
    def setUp(self):
        self.folder = temporary_directory(self)

    def suite(self, name="test_sample", passes=True):
        (self.folder / f"{name}.py").write_text(SUITE.format(passes=passes))
        return name

    def outcome(self, *todo, jobs=2):
        output = io.StringIO()
        with redirect_stdout(output):
            failed = check(todo, jobs)
        return failed, output.getvalue()

    def test_every_suite_is_listed_once(self):
        """Nova sada se musi objevit v seznamu, nebo mit uvedeny vlastni recept."""
        files = {path.stem for path in (ROOT / "tests").glob("test_*.py")}
        known = [*run_checks.DOCUMENTATION, *run_checks.SUITES, *run_checks.SEPARATE]
        self.assertEqual(len(known), len(set(known)))
        self.assertEqual(files, set(known))
        self.assertLessEqual(run_checks.PARTS.keys() | run_checks.ISOLATED.keys(), files)
        lean = {path.name for path in (ROOT / "tests").glob("*.lean")}
        self.assertEqual(lean, set(run_checks.LEAN))

    def test_programs_are_built_first(self):
        lakefile = tomllib.loads((ROOT / "model/lakefile.toml").read_text(encoding="utf-8"))
        # Knihovna nastroju nad zmenenym modelem neni program, ale plati pro ni totez.
        programs = {program["name"] for program in lakefile["lean_exe"]} | {"RuleChanges"}
        self.assertEqual(set(run_checks.PROGRAMS), programs - set(lakefile["defaultTargets"]))

    def test_parts_cover_suite(self):
        name = self.suite()
        names = listed(name, self.folder)
        self.assertEqual(len(names), 7)
        for parts in (1, 2, 3, 7, 20):
            with self.subTest(parts=parts):
                todo = suite_steps(name, parts, self.folder)
                self.assertEqual(len(todo), min(parts, 7))
                self.assertEqual(sum(step.tests for step in todo), 7)
                if parts > 1:
                    self.assertEqual(sorted(test for step in todo for test in step.command[3:]), sorted(names))
                failed, output = self.outcome(*todo)
                self.assertFalse(failed, output)
                self.assertIn("testů 7, chyb 0.", output)

    def test_failure_does_not_stop_others(self):
        todo = [*suite_steps(self.suite("test_broken", passes=False), folder=self.folder), *suite_steps(self.suite(), folder=self.folder),
                Step("nastroj", (sys.executable, "-c", "print('nalez'); raise SystemExit(3)")), Step("vypis", (sys.executable, "-c", "print('pokryti')"))]
        failed, output = self.outcome(*todo, jobs=1)
        self.assertTrue(failed)
        self.assertIn("AssertionError: False is not true", output)
        self.assertIn("pokryti", output)
        self.assertRegex(output, r"ok +[\d.]+ s  test_sample, testů 7")
        self.assertRegex(output.split("Kroků")[1], r" 4, testů 14, chyb 2\.[^\n]*\n  test_broken: návratový kód 1\n  nastroj: návratový kód 3\n$")

    def test_missing_tests_are_reported(self):
        """Uspesny navratovy kod nestaci, pocet testu musi odpovidat."""
        step, = suite_steps(self.suite(), folder=self.folder)
        failed, output = self.outcome(Step(step.label, (*step.command, "Sample.test_a"), tests=step.tests))
        self.assertTrue(failed)
        self.assertIn("test_sample: proběhlo 1 testů z 7", output)
        failed, output = self.outcome(Step("prazdny", (sys.executable, "-c", ""), tests=1))
        self.assertIn("prazdny: proběhlo 0 testů z 1", output)

    def test_unreadable_suite(self):
        (self.folder / "test_bad.py").write_text("import chybejici_modul\n")
        (self.folder / "test_empty.py").write_text("import unittest\n")
        for name in ("test_bad", "test_empty"):
            with self.subTest(name=name), self.assertRaisesRegex(SystemExit, f"Sadu {name} nejde načíst"):
                listed(name, self.folder)


if __name__ == "__main__":
    unittest.main()
