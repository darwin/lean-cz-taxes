#!/usr/bin/env python3
"""Zkouska druheho cteni bez volani druheho modelu."""

import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import fixtures

import second_reading as tool

RECORD = tool.RECORDS / "srazka-z-podilu.json"


def codex(answer, items=("reasoning", "agent_message"), code=0):
    """Nahrada za spusteni druheho modelu. Odpoved zapise tam, kam by ji zapsal on."""
    def run(command, **options):
        run.command, run.prompt = [str(part) for part in command], options["input"]
        run.files = list(Path(options["cwd"]).iterdir())
        if answer is not None:
            Path(command[command.index("-o") + 1]).write_text(json.dumps(answer), encoding="utf-8")
        events = "\n".join(json.dumps({"type": "item.completed", "item": {"type": item}}) for item in items)
        return subprocess.CompletedProcess(command, code, events, "potíž")
    return run


def antigravity(answer, items=("user_input", "agent_response", "finish"), code=0):
    """Nahrada za Antigravity CLI. Odpoved prijde v posledni udalosti, pouzity nastroj ma vlastni krok."""
    def run(command, **options):
        run.command, run.prompt = [str(part) for part in command], command[command.index("-p") + 1]
        run.files = [path for path in Path(options["cwd"]).rglob("*") if path.is_file()]
        run.agent = run.files[0].read_text(encoding="utf-8")
        steps = [{"step_type": "tool", "tool_name": item} if item == "search_web" else {"step_type": item} for item in items]
        events = [{"event": "init", "init": {}}, *({"event": "step_update", "step_update": step} for step in steps),
                  {"event": "result", "result": {} if answer is None else {"structured_output": answer}}]
        return subprocess.CompletedProcess(command, code, "\n".join(map(json.dumps, events)), "potíž")
    return run


class SecondReadingTests(unittest.TestCase):
    def setUp(self):
        self.record = tool.read_record(RECORD)
        self.answers = [case["odpoved"] for case in self.record["pripady"]]
        # Zaznamenany rozdil vznikl proto, ze model odpovida jinak.
        self.differs = next(i for i, case in enumerate(self.record["pripady"]) if "rozdil" in case)
        self.answers[self.differs] = "2026-02-28"

    def test_assignment_hides_the_model(self):
        """Druhy ctenar nesmi videt nazev pravidla, vypocet, nas vysledek ani posouzeni."""
        for path in sorted(tool.RECORDS.glob("*.json")):
            record = tool.read_record(path)
            text = tool.assignment(record)
            with self.subTest(path.name):
                self.assertNotIn(record["pravidlo"].rsplit(".", 1)[-1], text)
                self.assertNotIn("CzLaw", text)
                for case in record["pripady"]:
                    self.assertIn(case["zadani"], text)
                    for hidden in ("lean", "duvod", "rozdil"):
                        self.assertNotIn(case.get(hidden) or "CzLaw", text)

    def test_law_text(self):
        text = tool.law_text("sb-1992-586/2026-08-01", ["par_38d/odst_3"])
        self.assertTrue(text.startswith("[par_38d/odst_3] (3) Plátce daně je povinen sraženou daň odvést"))
        # Paragraf 38 nesmi pribrat 38a.
        self.assertNotIn("par_38a", tool.law_text("sb-1992-586/2026-08-01", ["par_38"]))
        with self.assertRaisesRegex(ValueError, "par_999 ve znění není"):
            tool.law_text("sb-1992-586/2026-08-01", ["par_999"])

    def test_record_errors(self):
        self.assertEqual(tool.record_errors(self.record, self.answers), [])
        self.assertIn("chybí vysvětlení", *tool.record_errors(self.record, ["2026-01-01", *self.answers[1:]]))
        same = [case["odpoved"] for case in self.record["pripady"]]
        self.assertEqual(tool.record_errors(self.record, same), [f"případ {self.differs + 1}: rozdíl už neplatí"])
        changed = copy.deepcopy(self.record)
        changed["otazka"] += " Navíc."
        self.assertIn("čtení zopakujte", *tool.record_errors(changed, self.answers))
        changed = copy.deepcopy(self.record)
        changed["opomenuto"][1]["posouzeni"] = " "
        self.assertEqual(tool.record_errors(changed, self.answers), ["opomenuto 2: chybí posouzení"])
        unread = {key: self.record[key] for key in tool.FIELDS}
        self.assertIn("druhé čtení chybí", *tool.record_errors(unread, self.answers))

    def test_reading(self):
        """Nove cteni nahradi odpovedi a smaze posouzeni, ktera patrila k tem starym."""
        count = len(self.record["pripady"])
        answer = {"pripady": [{"cislo": i + 1, "odpoved": " 2026-01-01 ", "jistota": "jiste", "duvod": "důvod"} for i in range(count)],
                  "opomenuto": ["podmínka"]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "zaznam.json"
            path.write_bytes(RECORD.read_bytes())
            run = codex(answer)
            with mock.patch.object(tool.subprocess, "run", run):
                tool.read_again(path, "gpt-6", "low")
            record = tool.read_record(path)
            self.assertEqual(run.prompt, tool.assignment(self.record))
            self.assertEqual(run.files, [])
            self.assertEqual(run.command[run.command.index("--sandbox") + 1], "read-only")
            self.assertEqual(run.command[run.command.index("--web-search") + 1], "disabled")
            self.assertEqual({case["odpoved"] for case in record["pripady"]}, {"2026-01-01"})
            self.assertFalse(any("rozdil" in case for case in record["pripady"]))
            self.assertEqual(record["opomenuto"], [{"podminka": "podmínka", "posouzeni": ""}])
            self.assertEqual(record["cteni"]["otisk"], tool.fingerprint(record))
            run = antigravity(answer)
            with mock.patch.object(tool.subprocess, "run", run):
                tool.read_again(path, "gemini-4", "high")
            self.assertEqual(run.prompt, tool.assignment(self.record))
            self.assertEqual([file.name for file in run.files], ["ctenar.md"])
            self.assertIn('tools: ["finish"]', run.agent)
            self.assertIn("excludeDefaultComponents: true", run.agent)
            self.assertEqual(run.command[run.command.index("--agent") + 1], "ctenar")
            reading = tool.read_record(path)["cteni"]
            self.assertEqual((reading["model"], reading["effort"]), ("gemini-4", "high"))
            before = path.read_bytes()
            fewer = dict(answer, pripady=answer["pripady"][1:])
            for model, reply, message in (
                    ("gpt-6", codex(fewer), "nesedí na počet"), ("gemini-4", antigravity(fewer), "nesedí na počet"),
                    ("gpt-6", codex(answer, items=("command_execution", "agent_message")), "nástroje .command_execution"),
                    ("gemini-4", antigravity(answer, items=("search_web", "finish")), "nástroje .search_web"),
                    ("gpt-6", codex(None), "neodpověděl"), ("gemini-4", antigravity(None), "neodpověděl"),
                    ("gpt-6", codex(answer, code=1), "neodpověděl"), ("gemini-4", antigravity(answer, code=1), "neodpověděl"),
                    ("claude-opus-5-5", codex(answer), "druhým čtenářem být nemůže")):
                with self.subTest(model=model, message=message), mock.patch.object(tool.subprocess, "run", reply):
                    with self.assertRaisesRegex(ValueError, message):
                        tool.read_again(path, model, "low")
                    self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
