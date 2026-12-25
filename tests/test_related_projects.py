#!/usr/bin/env python3
"""Beh nad mistnimi repozitari bez site: vyber, zmeny, prepsana historie, kontrola zpravy a posun revizi."""

import contextlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fixtures import ROOT  # noqa: F401 - zpristupni tools/

import related_projects as tool

IDENTITY = {"GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.com", "GIT_COMMITTER_NAME": "test",
            "GIT_COMMITTER_EMAIL": "test@example.com", "GIT_CONFIG_GLOBAL": os.devnull}


def entry(key, name, **changes):
    return {"id": key, "kind": "project", "title": f"{key}: income tax", "legal_domain": "Income tax",
            "repo": {"url": f"https://github.com/{name}", "licence": "MIT"}, "techniques": [],
            "approach": {"route": "B", "bommarito_level": "L3", "summary": "Tax."}, **changes}


class CandidateTests(unittest.TestCase):
    def test_selection(self):
        technique = [{"id": "calc-properties"}]
        reference = {"route": "A", "bommarito_level": "L1"}
        for expected, changes in (
            (True, {}),
            (True, {"approach": reference, "techniques": technique}),
            (False, {"approach": reference}),
            (False, {"kind": "commentary"}),
            (False, {"title": "Constitution", "legal_domain": "Procedure"}),
            (False, {"repo": {"url": "https://example.com/dane"}}),
            (False, {"repo": {"url": None}}),
            (False, {"repo": {"url": f"https://github.com/{tool.OWN_REPO}"}}),
        ):
            with self.subTest(changes=changes):
                self.assertEqual(tool.candidate(entry("dan", "a/dan", **changes)), expected)


class RunTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for name, value in (("WORK", self.root / "beh"), ("REGISTER", self.root / "projekty.json"),
                            ("TECHNIQUES", self.root / "techniky.md"),
                            ("remote", lambda repo: str(self.root / "github" / repo))):
            patcher = patch.object(tool, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.write_techniques("| T01 | Věta | alfa | navrženo | Poznámka. |")
        self.report = self.root / "zprava.md"
        self.map = {}
        self.publish(entry("alfa", "a/alfa"), entry("beta", "b/beta"))
        self.first = self.commit("a/alfa", {"README.md": "Alfa\n", "Tax.lean": "def rate := 15\n\ntheorem old : True := trivial\n"})
        self.commit("b/beta", {"Tax.lean": "def rate := 20\n"})

    def git(self, repo, *args):
        return subprocess.run(["git", "-C", self.root / "github" / repo, *args], env={**os.environ, **IDENTITY},
                              check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, repo, files, *options):
        folder = self.root / "github" / repo
        if not folder.exists():
            folder.mkdir(parents=True)
            self.git(repo, "init", "-q")
        for name, text in files.items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(text, encoding="utf-8")
        self.git(repo, "add", ".")
        self.git(repo, "commit", "-qm", "zmena " + ", ".join(files), *options)
        return self.git(repo, "rev-parse", "HEAD")

    def publish(self, *entries):
        self.map.update({item["id"]: item for item in entries})
        self.commit(tool.MAP_REPO, {"log.json": json.dumps({"entries": list(self.map.values())}),
                                    "SYNTHESIS.md": f"Souhrn {len(self.map)} projektu, ktery popisuje nove techniky.\n"})

    def call(self, function, *args):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            result = function(*args)
        return result if result is not None else output.getvalue()

    def watch_both(self):
        """Prvni beh: obe rozhodnuti a zprava s odkazy na posouzene revize."""
        self.call(tool.sync)
        self.call(tool.decide, "alfa", tool.WATCH, "Pocita dan.")
        self.call(tool.decide, "beta", tool.WATCH, "Pocita dan.")
        self.write_report()
        self.call(tool.close, self.report)

    def write_techniques(self, *rows):
        tool.TECHNIQUES.write_text("\n".join(("| Číslo |", "| --- |", *rows, "")), encoding="utf-8")

    def write_report(self, extra=""):
        items = tool.load_run()["projekty"].values()
        self.report.write_text("".join(f"[projekt](https://github.com/{item['repo']}/tree/{item['do']})\n"
                                       for item in items) + extra, encoding="utf-8")

    def dossier(self, key):
        return (tool.WORK / "podklady" / f"{key}.md").read_text(encoding="utf-8")

    def register(self):
        return tool.load_register()["projekty"]

    def test_first_run(self):
        self.assertEqual(self.call(tool.sync)["novi"], ["alfa", "beta"])
        self.write_report()
        self.assertEqual(len(tool.report_errors(self.report)), 2)
        self.call(tool.decide, "alfa", tool.WATCH, "Pocita dan.")
        self.call(tool.decide, "beta", tool.SKIP, "Jen odkazy.")
        self.assertIn("První posouzení", self.dossier("alfa"))
        self.write_report()
        self.call(tool.close, self.report)
        self.assertEqual(self.register()["alfa"]["revize"], self.first)
        self.assertNotIn("revize", self.register()["beta"])
        run = self.call(tool.sync)
        self.assertEqual((run["novi"], list(run["projekty"])), ([], ["alfa"]))
        self.assertFalse(tool.changed(run["projekty"]["alfa"]))

    def test_changes(self):
        self.watch_both()
        new = self.commit("a/alfa", {
            "Tax.lean": "def rate := 16\n\ntheorem old : True := trivial\n\ntheorem monotone : True := trivial\n",
            "Meta.lean": 'syntax "tax_cases" : tactic\n', "tools/fuzz.py": "print(1)\n"})
        run = self.call(tool.sync)
        self.assertEqual(run["projekty"]["alfa"], {"repo": "a/alfa", "od": self.first, "do": new})
        text = self.dossier("alfa")
        for expected in ("theorem monotone", "syntax", "`tools/fuzz.py`", f"compare/{self.first}...{new}"):
            self.assertIn(expected, text)
        for unexpected in ("theorem old", "def rate"):
            self.assertNotIn(unexpected, text)
        self.assertFalse((tool.WORK / "podklady/beta.md").exists())

    def test_rewritten_history(self):
        self.watch_both()
        new = self.commit("a/alfa", {"Tax.lean": "theorem rewritten : True := trivial\n"}, "--amend")
        self.git("a/alfa", "reflog", "expire", "--expire=now", "--all")
        self.git("a/alfa", "gc", "-q", "--prune=now")
        item = self.call(tool.sync)["projekty"]["alfa"]
        self.assertEqual((item["od"], item["do"], item["prepsano"]), (self.first, new, True))
        self.assertIn("theorem rewritten", self.dossier("alfa"))
        # Bez mistniho klonu uz puvodni revizi nikdo nema.
        tool.shutil.rmtree(tool.clone("alfa"))
        item = self.call(tool.sync)["projekty"]["alfa"]
        self.assertEqual((item.get("od"), item["ztraceno"]), (None, self.first))

    def test_moved_and_missing_repository(self):
        self.watch_both()
        (self.root / "github/c").mkdir()
        (self.root / "github/a/alfa").rename(self.root / "github/c/alfa")
        tool.shutil.rmtree(self.root / "github/b/beta")
        self.publish(entry("alfa", "c/alfa"))
        run = self.call(tool.sync)
        self.assertEqual((run["projekty"]["alfa"]["repo"], run["projekty"]["alfa"]["od"]), ("c/alfa", self.first))
        self.assertEqual(list(run["chyby"]), ["beta"])
        before = self.register()["beta"]
        self.write_report()
        self.call(tool.close, self.report)
        self.assertEqual(self.register()["beta"], before)
        self.assertEqual(self.register()["alfa"]["repo"], "c/alfa")

    def test_skipped_project_returns_with_new_technique(self):
        self.call(tool.sync)
        for key in ("alfa", "beta"):
            self.call(tool.decide, key, tool.SKIP, "Jen odkazy.")
        self.assertEqual(self.call(tool.sync)["znovu"], [])
        self.publish(entry("beta", "b/beta", techniques=[{"id": "differential"}]))
        self.assertEqual(self.call(tool.sync)["znovu"], ["beta"])
        self.write_report()
        self.assertIn("beta", tool.report_errors(self.report)[0])
        self.call(tool.decide, "beta", tool.SKIP, "Porovnani se netyka dani.")
        self.assertEqual(tool.report_errors(self.report), [])

    def test_report_check(self):
        self.watch_both()
        new = self.commit("a/alfa", {"Tax.lean": "def rate := 16\n\ntheorem monotone :\n    True :=\n  trivial\n"})
        self.call(tool.sync)
        blob = f"https://github.com/a/alfa/blob/{new}/Tax.lean"
        self.write_report(f"Technika T01 [věta]({blob}#L3-L5)\n\n```lean\ntheorem monotone :\n  …\n  trivial\n```\n")
        self.assertEqual(tool.report_errors(self.report), [])
        for extra, message in (
            (f"[x]({blob}#L3-L9)", "tolik řádků"),
            (f"[x]({blob.replace('Tax', 'Jiny')})", "soubor v revizi není"),
            ("[x](https://github.com/a/alfa/blob/main/Tax.lean)", "úplnou revizi"),
            (f"[x](https://github.com/a/alfa/commit/{'0' * 40})", "úplnou revizi"),
            (f"[x]({blob}#L3-L5)\n```lean\ntheorem vymyslena :\n```", "neodpovídá zdroji"),
            (f"[x]({blob}#L1)\n```lean\ntheorem monotone :\n```", "neodpovídá zdroji"),
            ("[x](neexistuje.md)", "místní cíl"),
            ("Technika T77", "T77"),
        ):
            with self.subTest(extra=extra):
                self.write_report(extra)
                errors = tool.report_errors(self.report)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn(message, errors[0])
        commit = f"https://github.com/{tool.OWN_REPO}/commit/{'a' * 40}"
        first, second = ("| T01 | Věta | alfa | navrženo | Poznámka. |", f"| T02 | Test | alfa | [převzato]({commit}) | Poznámka. |")
        self.write_report("Technika T01")
        for rows, message in (([second, first], "patří na konec"), ([first, second.replace("02", "03")], "patří na konec"),
                              ([first, second.replace("převzato", "hotovo")], "T02 potřebuje"), ([first, "| T02 | Test |"], "T02 potřebuje"),
                              ([first, second.replace(f"[převzato]({commit})", "převzato")], "s odkazem na commit"),
                              ([first, second.replace("a" * 40, "a" * 7)], "s odkazem na commit")):
            with self.subTest(rows=rows):
                self.write_techniques(*rows)
                errors = tool.report_errors(self.report)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn(message, errors[0])
        for state in tool.STATES:
            self.write_techniques(first.replace("navrženo", state), second)
            self.assertEqual(tool.report_errors(self.report), [])
        self.report.write_text("Bez odkazů.\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "alfa: zpráva neodkazuje"):
            self.call(tool.close, self.report)
        self.assertEqual(self.register()["alfa"]["revize"], self.first)

    def test_reading(self):
        self.call(tool.sync)
        self.call(tool.decide, "alfa", tool.WATCH, "Pocita dan.")
        for args, expected in ((["show", "alfa", "Tax.lean", "1-1"], f"blob/{self.first}/Tax.lean#L1\n    1 def rate"),
                               (["grep", "alfa", "theorem"], "Tax.lean:3:theorem old"), (["files", "alfa"], "README.md"),
                               (["log", "alfa"], "zmena README.md, Tax.lean")):
            with self.subTest(args=args), patch("sys.argv", ["related_projects.py", *args]):
                self.assertIn(expected, self.call(tool.main))
        with patch("sys.argv", ["related_projects.py", "grep", "alfa", "("]), self.assertRaisesRegex(ValueError, "git grep"):
            self.call(tool.main)


class AgentTests(unittest.TestCase):
    def test_permissions(self):
        command = tool.agent_command(ROOT / "report/zprava.md")
        for option in ("--restricted", "--strict-mcp-config", "dontAsk"):
            self.assertIn(option, command)
        allowed = command[command.index("--allowedTools") + 1:]
        commands = {match[1] for rule in allowed if (match := re.match(r"Bash\(.* (\w+) \*\)", rule))}
        self.assertEqual(commands, {"decide", "files", "grep", "show", "log", "diff", "check"})
        self.assertEqual([rule for rule in allowed if rule.startswith("Edit")],
                         [f"Edit(/{ROOT}/report/zprava.md)", f"Edit(/{ROOT}/doc/sledovani/techniky.md)"])

    def test_report_name(self):
        with TemporaryDirectory() as folder:
            names = []
            for _ in range(3):
                path = tool.free_report(Path(folder), "2026-12-25")
                path.write_text("", encoding="utf-8")
                names.append(path.name)
        self.assertEqual(names, [f"2026-12-25-pribuzne-projekty{suffix}.md" for suffix in ("", "-2", "-3")])


class RegisterTests(unittest.TestCase):
    def test_register(self):
        register = tool.load_register()
        self.assertRegex(register["mapa"]["revize"], tool.SHA)
        for key, project in register["projekty"].items():
            with self.subTest(project=key):
                self.assertTrue(project["duvod"].endswith("."))
                if project["rozhodnuti"] == tool.WATCH:
                    self.assertRegex(project["revize"], tool.SHA)
                else:
                    self.assertEqual(project["rozhodnuti"], tool.SKIP)

    def test_techniques(self):
        known, errors = tool.techniques()
        self.assertTrue(known)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
