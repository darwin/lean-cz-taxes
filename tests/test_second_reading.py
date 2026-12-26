#!/usr/bin/env python3
"""Zkouska druheho cteni bez volani druheho modelu."""

import contextlib
import copy
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import fixtures

import model_readers
import second_reading as tool

NAME = "srazka-z-podilu"
RUN = "2026-12-25-13-15-gemini-4-high"
DAY, REMITTANCE = "586/1992 par_38d/odst_2", "586/1992 par_38d/odst_3"
USAGE = {"input_tokens": 10, "output_tokens": 5}


def codex(answer, items=("reasoning", "agent_message"), code=0):
    """Nahrada za spusteni druheho modelu. Odpoved zapise tam, kam by ji zapsal on."""
    def run(command, **options):
        if command[1:] == ["--version"]:
            return subprocess.CompletedProcess(command, 0, "codex-cli 1.2.3\n", "")
        run.command, run.prompt = [str(part) for part in command], options["input"]
        run.files = list(Path(options["cwd"]).iterdir())
        run.schema = json.loads(Path(command[command.index("--output-schema") + 1]).read_text(encoding="utf-8"))
        if answer is not None:
            Path(command[command.index("-o") + 1]).write_text(json.dumps(answer), encoding="utf-8")
        events = [*({"type": "item.completed", "item": {"type": item}} for item in items), {"type": "turn.completed", "usage": USAGE}]
        return subprocess.CompletedProcess(command, code, "\n".join(map(json.dumps, events)), "potíž")
    return run


def antigravity(answer, items=("user_input", "agent_response", "finish"), code=0, model=None):
    """Nahrada za Antigravity CLI. Odpoved prijde v posledni udalosti, pouzity nastroj ma vlastni krok."""
    def run(command, **options):
        if command[1:] == ["--version"]:
            return subprocess.CompletedProcess(command, 0, "4.5.6\n", "")
        run.command, run.prompt = [str(part) for part in command], command[command.index("-p") + 1]
        run.files = [path for path in Path(options["cwd"]).rglob("*") if path.is_file()]
        run.agent = run.files[0].read_text(encoding="utf-8")
        started = model or command[command.index("--model") + 1]
        steps = [{"step_type": "tool", "tool_name": item} if item == "search_web" else {"step_type": item} for item in items]
        events = [{"event": "init", "init": {"model": started}}, *({"event": "step_update", "step_update": step} for step in steps),
                  {"event": "result", "result": {"usage": USAGE} | ({} if answer is None else {"structured_output": answer})}]
        return subprocess.CompletedProcess(command, code, "\n".join(map(json.dumps, events)), "potíž")
    return run


def claude(answer, items=("StructuredOutput",), code=0, model=None, result="{}"):
    """Nahrada za Claude Code. Pouzity nastroj je blok ve zprave modelu, odpoved prijde v posledni udalosti."""
    def run(command, **options):
        if command[1:] == ["--version"]:
            return subprocess.CompletedProcess(command, 0, "2.3.4 (Claude Code)\n", "")
        run.command, run.prompt, run.environment = command, options["input"], options["env"]
        run.files = list(Path(options["cwd"]).iterdir())
        run.schema = json.loads(command[command.index("--json-schema") + 1])
        blocks = [{"type": "thinking"}, *({"type": "tool_use", "name": item} for item in items)]
        replied = model or command[command.index("--model") + 1]
        events = [{"type": "system"}, *({"type": "assistant", "message": {"model": replied, "content": [block]}} for block in blocks),
                  {"type": "result", "result": result, "usage": USAGE | {"service_tier": "standard"}}
                  | ({} if answer is None else {"structured_output": answer})]
        return subprocess.CompletedProcess(command, code, "\n".join(map(json.dumps, events)), "")
    return run


class SecondReadingTests(unittest.TestCase):
    def setUp(self):
        self.question = tool.load_questions()[NAME]
        self.values = [f"2026-01-0{i}" for i in range(1, len(self.question["pripady"]) + 1)]
        self.computed = [tool.Computed(value, {*self.question["pravidla"]}, {("586/1992", "par_38d/odst_2")}) for value in self.values]
        self.answer = {
            "pripady": [{"cislo": i, "odpoved": f" {value} ", "ustanoveni": [DAY], "jistota": "jiste", "duvod": "důvod"}
                        for i, value in enumerate(self.values, 1)],
            "opomenuto": [{"ustanoveni": REMITTANCE, "podminka": "Výjimka z lhůty."}]}

    def reading(self, model="gemini-4", **changes):
        return {"otazka": NAME, "model": model, "effort": "high", "datum": "2026-12-25", "otisk": tool.fingerprint(self.question),
                "zadani": tool.digest(tool.assignment(self.question)), **copy.deepcopy(self.answer), **changes}

    def assessment(self, **changes):
        topic = {"vec": "Výjimka", "posouzeni": "Neřešíme.", "cteni": [tool.condition_id(self.answer["opomenuto"][0])]}
        return {"rozdily": [], "ustanoveni": [], "podminky": [topic]} | changes

    def findings(self, *readings, **changes):
        readings = [{"beh": f"{reading['model']}-high"} | reading for reading in readings or [self.reading()]]
        return tool.findings(self.question, readings, self.assessment(**changes), self.computed)

    def test_assignment_hides_the_model(self):
        """Druhy ctenar nesmi videt nazev pravidla, vypocet, cizi odpovedi ani posouzeni."""
        for name, question in tool.load_questions().items():
            text = tool.assignment(question)
            with self.subTest(name):
                self.assertNotIn("CzLaw", text)
                for rule in question["pravidla"]:
                    name = rule.rsplit(".", 1)[-1]
                    # Jednoslovne jmeno muze byt i ceske slovo nebo jeho cast, napriklad status nebo place.
                    if not name.islower():
                        self.assertNotIn(name, text)
                for case in question["pripady"]:
                    self.assertIn(case["zadani"], text)
                    self.assertNotIn(case["lean"], text)

    def test_law_text(self):
        (label, text), = tool.law_rows("sb-1992-586/2026-08-01", ["par_38d/odst_3"])
        self.assertEqual(label, REMITTANCE)
        self.assertTrue(text.startswith("(3) Plátce daně je povinen sraženou daň odvést"))
        # Paragraf 38 nesmi pribrat 38a.
        self.assertFalse([label for label, _ in tool.law_rows("sb-1992-586/2026-08-01", ["par_38"]) if "par_38a" in label])
        with self.assertRaisesRegex(ValueError, "par_999 ve znění není"):
            tool.law_rows("sb-1992-586/2026-08-01", ["par_999"])
        labels = tool.labels(self.question)
        self.assertIn("280/2009 par_33/odst_4", labels)
        self.assertNotIn("280/2009 par_33", labels)

    def test_findings(self):
        self.assertEqual(self.findings(), [])
        # Shodne znacky na ruzne hloubce si odpovidaji, jiny odstavec nebo zakon ne.
        cited = {("586/1992", "par_38d/odst_2/pism_a")}
        self.assertTrue(tool.is_cited(DAY, cited))
        self.assertFalse(tool.is_cited("586/1992 par_38d/odst_20", {("586/1992", "par_38d/odst_2")}))
        self.assertFalse(tool.is_cited("280/2009 par_38d/odst_2", cited))

        other = self.reading("gpt-6")
        other["pripady"][3]["odpoved"] = "2026-03-02"
        other["pripady"][0]["ustanoveni"] = [REMITTANCE]
        other["opomenuto"][0]["podminka"] = "Další výjimka."
        difference, provision, condition = self.findings(self.reading(), other)
        self.assertIn("případ 4: model 2026-01-04, druhé čtení 2026-03-02 (gpt-6-high), chybí posouzení", difference)
        self.assertIn(f"ustanovení {REMITTANCE} podle čtení rozhodlo", provision)
        self.assertIn("nemá posouzení", condition)
        self.assertIn("Nejbližší téma: „Výjimka“", condition)
        topics = self.assessment()["podminky"]
        topics[0]["cteni"].append(tool.condition_id(other["opomenuto"][0]))
        explained = {"rozdily": [{"pripad": 4, "odpoved": "2026-03-02", "posouzeni": "x"}],
                     "ustanoveni": [{"ustanoveni": REMITTANCE, "posouzeni": "x"}], "podminky": topics}
        self.assertEqual(self.findings(self.reading(), other, **explained), [])

        # Posouzeni, ktere uz k zadnemu cteni nepatri, nesmi zustat.
        difference, provision, condition = self.findings(**explained)
        self.assertEqual(difference, "případ 4: rozdíl 2026-03-02 už neplatí")
        self.assertEqual(provision, f"ustanovení {REMITTANCE}: posouzení už neplatí")
        self.assertIn("v žádném čtení není", condition)
        self.computed[0] = self.computed[0]._replace(rules=set())
        self.assertEqual(self.findings(), [])
        self.computed = [case._replace(rules=set()) for case in self.computed]
        self.assertEqual(self.findings(), [f"případy nepoužívají pravidlo {rule}" for rule in sorted(self.question["pravidla"])])

    def test_answer_value(self):
        for text, value in ((" 80 000 Kč ", "80000"), ("80\u00a0000", "80000"), ("-1 234,50 Kč", "-1234,50"), ("0 Kč", "0"),
                            ("80 00 Kč", "80 00 Kč"), ("1, 2", "1, 2"), ("2026-01-01", "2026-01-01"), ("ano", "ano")):
            self.assertEqual(tool.answer_value(text), value)

    def test_similar(self):
        """Napoveda bere nejblizsi ustanoveni a u prvnich cteni ho najde v textu."""
        topics = {"výzvy": [["par_46", "odst_1", "pism_i"]], "lhůta": [["par_46", "odst_1", "pism_i", "bod_2"]],
                  "jiné": [["par_46", "odst_3"]]}
        self.assertEqual(tool.similar({"podminka": "§ 46 odst. 1 písm. i) bod 2: lhůta"}, topics), ["lhůta"])
        self.assertEqual(tool.similar({"ustanoveni": "235/2004 par_46/odst_1/pism_a"}, topics), ["výzvy", "lhůta"])
        self.assertEqual(tool.similar({"ustanoveni": "235/2004 par_46/odst_2"}, topics), [])
        self.assertEqual(tool.similar({"podminka": "Bez ustanovení."}, topics), [])

    def test_stale_and_dependent_readings(self):
        """Zastarale cteni se nekontroluje a za platne nezavisle cteni se nepocita."""
        missing = "chybí platné nezávislé čtení, doplňte ho volbou --cti"
        self.assertEqual(self.findings(self.reading("gpt-6")), [missing])
        old = self.reading(otisk="0" * 64)
        old["pripady"][0]["odpoved"] = "jinak"
        self.assertEqual(self.findings(old), [missing])
        before = tool.fingerprint(self.question)
        self.question["otazka"] += " Navíc."
        self.assertNotEqual(tool.fingerprint(self.question), before)
        # Po zmene pokynu cteni dal plati, model ale dostane nove zadani.
        reading = self.reading(beh=RUN)
        with mock.patch.object(tool, "INSTRUCTIONS", "Jiné pokyny."):
            self.assertEqual(self.findings(reading), [])
            self.assertEqual(list(tool.pending({NAME: self.question}, [reading], RUN)), [NAME])
        self.assertEqual(list(tool.pending({NAME: self.question}, [reading], RUN)), [])

    def test_runs(self):
        """Prikaz navaze na posledni beh tehoz modelu a dukladnosti, novy beh precte vsechno od zacatku."""
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder / "cteni").mkdir()
            self.assertRegex(tool.run_name("gemini-4", "high", folder=folder), r"^\d{4}-\d\d-\d\d-\d\d-\d\d-gemini-4-high$")
            for run in ("2026-12-24-23-59-gemini-4-high", RUN, "2026-12-26-08-00-gemini-4-low", "2026-12-26-08-00-gemini-4-neon-high"):
                (folder / "cteni" / f"{run}.jsonl").touch()
            self.assertEqual(tool.run_name("gemini-4", "high", folder=folder), RUN)
            again = tool.run_name("gemini-4", "high", True, folder)
            self.assertGreater(again, RUN)
            reading = self.reading(beh=RUN)
            self.assertEqual(list(tool.pending({NAME: self.question}, [reading], RUN)), [])
            self.assertEqual(list(tool.pending({NAME: self.question}, [reading], again)), [NAME])

    def test_reading(self):
        """Cteni prida radek do souboru sveho behu, drivejsi nechava byt a neplatnou odpoved neulozi."""
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as output:
            folder = Path(folder)

            def read(run, model, names=(NAME,)):
                with mock.patch.object(model_readers.subprocess, "run", run):
                    return tool.read_all(dict.fromkeys(names, self.question), f"2026-12-26-08-30-{model}-low", 1, folder)
            run = codex(self.answer)
            self.assertEqual(read(run, "gpt-6"), 0)
            self.assertEqual(run.prompt, tool.assignment(self.question))
            self.assertEqual(run.files, [])
            self.assertEqual(run.command[run.command.index("--sandbox") + 1], "read-only")
            self.assertEqual(run.command[run.command.index("--web-search") + 1], "disabled")
            conditions = run.schema["properties"]["opomenuto"]["items"]
            self.assertEqual(conditions["properties"]["ustanoveni"]["enum"], tool.labels(self.question))
            run = antigravity(self.answer)
            self.assertEqual(read(run, "gemini-4"), 0)
            self.assertEqual(run.prompt, tool.assignment(self.question))
            self.assertEqual([file.name for file in run.files], ["ctenar.md"])
            self.assertIn('tools: ["finish"]', run.agent)
            self.assertIn("excludeDefaultComponents: true", run.agent)
            self.assertEqual(run.command[run.command.index("--agent") + 1], "ctenar")
            run = claude(self.answer)
            with mock.patch.dict(os.environ, CLAUDE_CODE_EFFORT_LEVEL="max"):
                self.assertEqual(read(run, "claude-5"), 0)
            self.assertEqual(run.prompt, tool.assignment(self.question))
            self.assertEqual(run.files, [])
            self.assertEqual(run.schema, tool.schema(self.question))
            self.assertEqual(run.command[run.command.index("--tools") + 1], "")
            self.assertLess({"--safe-mode", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"}, {*run.command})
            # Promenna z okolni session by prebila dukladnost, pod kterou se cteni ulozi.
            self.assertEqual(run.command[run.command.index("--effort") + 1], "low")
            self.assertNotIn("CLAUDE_CODE_EFFORT_LEVEL", run.environment)
            self.assertIn("PATH", run.environment)
            readings = tool.load_readings(folder)
            self.assertEqual([reading["beh"] for reading in readings],
                             [f"2026-12-26-08-30-{model}-low" for model in ("claude-5", "gemini-4", "gpt-6")])
            self.assertEqual([reading["nastroj"] for reading in readings], ["claude 2.3.4", "agy 4.5.6", "codex 1.2.3"])
            for reading in readings:
                self.assertEqual(reading["spotreba"], USAGE)
                # Odpoved zustava presne tak, jak prisla.
                self.assertEqual({key: reading[key] for key in self.answer}, self.answer)
                self.assertEqual(tool.pending({NAME: self.question}, [reading], reading["beh"]), {})
            files = sorted((folder / "cteni").iterdir())
            before = [path.read_bytes() for path in files]
            read(claude(self.answer), "claude-5")
            self.assertEqual(files[0].read_bytes()[:len(before[0])], before[0])
            self.assertEqual(len(tool.load_readings(folder)), 4)

            before = [path.read_bytes() for path in files]
            fewer = dict(self.answer, pripady=self.answer["pripady"][1:])
            foreign = dict(self.answer, opomenuto=[{"ustanoveni": "586/1992 par_1", "podminka": "x"}])
            private = [dict(self.answer, opomenuto=[{"ustanoveni": REMITTANCE, "podminka": f"Podle {text}."}])
                       for text in ("jmeno.prijmeni@example.cz", "/Users/jmeno/projekt")]
            for model, reply, message in (
                    ("gpt-6", codex(fewer), "nesedí na počet"), ("gemini-4", antigravity(foreign), "mimo zadání"),
                    ("gpt-6", codex(self.answer, items=("command_execution", "agent_message")), "nástroje (command_execution)"),
                    ("gemini-4", antigravity(self.answer, items=("search_web", "finish")), "nástroje (search_web)"),
                    ("gemini-4", antigravity(self.answer, model="gemini-3"), "odpověděl gemini-3"),
                    ("gpt-6", codex(None), "neodpověděl"), ("gemini-4", antigravity(None), "neodpověděl"),
                    ("claude-5", claude(self.answer, items=("Read", "StructuredOutput")), "nástroje (Read)"),
                    ("claude-5", claude(self.answer, model="claude-4"), "odpověděl claude-4"),
                    ("claude-5", claude(None, code=1, result="Došel limit předplatného."), "neodpověděl. Došel limit předplatného."),
                    ("claude-5", claude(self.answer, code=1), "neodpověděl"),
                    *(("claude-5", claude(answer), "e-mail nebo cestu") for answer in private),
                    ("gpt-6", codex(self.answer, code=1), "neodpověděl"),
                    ("gemini-4", antigravity(self.answer, code=1), "neodpověděl")):
                with self.subTest(model=model, message=message):
                    self.assertEqual(read(reply, model), 1)
                    self.assertIn(message, output.getvalue().splitlines()[-1])
                    self.assertEqual([path.read_bytes() for path in files], before)
            with self.assertRaisesRegex(ValueError, "druhým čtenářem být nemůže"):
                read(codex(self.answer), "llama-5")
            # Po nekolika neuspesich uz dalsi otazky nezkousi a prazdny soubor po sobe nenecha.
            with mock.patch.object(tool, "read", side_effect=ValueError("došla kvóta")) as reading:
                self.assertEqual(read(codex(None), "gpt-7", [f"otazka{i}" for i in range(20)]), 20)
            self.assertEqual(reading.call_count, tool.FAILURES)
            self.assertEqual(sorted((folder / "cteni").iterdir()), files)

    def test_loading(self):
        """Poskozeny nebo rucne upraveny zaznam se nenacte."""
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            for name in ("cteni", "posouzeni"):
                (folder / name).mkdir()
            path = folder / "cteni/gemini-4-high.jsonl"
            path.touch()
            with self.assertRaisesRegex(ValueError, "název má být"):
                tool.load_readings(folder)
            path = path.rename(folder / "cteni" / f"{RUN}.jsonl")
            for changed in (self.reading("gemini-5"), {key: value for key, value in self.reading().items() if key != "otisk"},
                            self.reading(poznamka="x")):
                path.write_text(json.dumps(self.reading()) + "\n" + json.dumps(changed) + "\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "řádek 2"):
                    tool.load_readings(folder)
            path = folder / "posouzeni/otazka.json"
            path.write_text(json.dumps(self.assessment()), encoding="utf-8")
            self.assertEqual(tool.load_assessments(folder), {"otazka": self.assessment()})
            path.write_text(json.dumps(self.assessment(rozdily=[{"pripad": 1, "odpoved": "x", "posouzeni": " "}])), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "vyplněná pole"):
                tool.load_assessments(folder)

    def test_overview(self):
        """Dva behy tehoz modelu maji kazdy svuj radek a mohou se rozejit i mezi sebou."""
        first, again = self.reading(beh=RUN), "2026-12-26-08-30-gemini-4-high"
        other = self.reading(beh=again, nastroj="agy 1.7", trvani=20.4)
        other["pripady"][3].update(odpoved="2026-03-02", jistota="sporne")
        old = self.reading(beh=again, nastroj="agy 1.6", otisk="0" * 64)
        text = tool.overview({NAME: self.question}, [first, old, other], {NAME: self.computed})
        self.assertRegex(text, RUN + r" +– +1/1 +6/6 +0 +1 +– +0\n")
        self.assertRegex(text, again + r" +agy 1\.6, agy 1\.7 +1/1 +5/6 +1 +1 +20 +1\n")
        self.assertTrue(text.endswith(f"{NAME}, případ 4\n  2026-01-04  {RUN}\n  2026-03-02  {again}"))
        self.assertIn("nikde nerozcházejí", tool.overview({NAME: self.question}, [first], {NAME: self.computed}))

    def test_uncovered(self):
        """Pravidlo s podminkou potrebuje otazku, nebo duvod. Duvod pro zrusene ci uz dotazovane pravidlo neplati."""
        asked = self.question["pravidla"][0]
        with mock.patch.object(tool, "run_lean", return_value=[[asked, "A.nova", "A.vynechana"]]):
            result = tool.uncovered({NAME: self.question}, {"A.vynechana": "Tabulka.", asked: "x", "A.zrusena": "x"})
        self.assertEqual([line.split(":")[0] for line in result], ["A.nova", "A.zrusena", asked])

    def test_unasked_rule_in_the_model(self):
        """Lean opravdu najde pravidlo, ve kterem rozhoduje podminka, a pouhy soucet vynecha."""
        rules, = tool.run_lean(tool.BRANCHING)
        self.assertIn("CzLaw.Zdp.Dpfo.assessedTax", rules)
        self.assertNotIn("CzLaw.Zdp.Dpfo.credits35ba", rules)

    def test_model_answers(self):
        """Lean k pripadu vrati vysledek i pravidla a ustanoveni, ktera vypocet opravdu pouziva."""
        self.question["pripady"] = self.question["pripady"][:1]
        (result,), = tool.model_answers({NAME: self.question}).values()
        self.assertEqual(result.value, "2026-02-10")
        self.assertIn("CzLaw.Zdp.Dppo.withholdingDay", result.rules)
        self.assertTrue(tool.is_cited(DAY, result.cited))
        self.assertFalse(tool.is_cited("586/1992 par_34/odst_1", result.cited))


if __name__ == "__main__":
    unittest.main()
