#!/usr/bin/env python3
"""Kontrola zaznamu E2E a prehrani dolozenych vypoctu bez spousteni agentu."""

from hashlib import sha256
import unittest

from e2e_index import CRITERIA, E2E, RATINGS, VISITS, assignments, description, rating, read_json, render
from e2e_prepare import prepare
from fixtures import ROOT, temporary_directory
from fixtures.visits import query
from model_cli import MODEL_BIN
from scenarios import compile_document
import snapshots


def amounts(result):
    return [item["hodnota"] for item in result["kontrola"]["polozky"]]


def expect_unverified_cash(result):
    """V 0023 a 0024 je ve vsech variantach jediny investor s vypisem bez zustatku."""
    plans = snapshots.documents(result)
    brokers = [doc["broker"] for plan in plans for doc in plan["doklady"] if "broker" in doc]
    if not brokers or any("hotovost" in broker for broker in brokers):
        return False
    for broker in brokers:
        broker["hotovost"] = dict(stav="neovereno", ucty=[], chyby=[], kPosouzeni=[])
    for plan in plans + ([result] if result["druh"] == "vyklady" else []):
        control = plan["kontrola"]
        notices = []
        for index, item in enumerate(control["polozky"]):
            context = {k: item[k] for k in ("rok", "nazev", "vyklad", "korekce") if k in item}
            notices.append(dict(context, id="broker.hotovost", druh="predpoklad", index=index,
                                pole=item["subjekt"] + ".broker.zustatky",
                                zprava="Hotovost na účtu nebyla ověřena proti zůstatkům."))
        control["upozorneni"] = sorted(notices + control["upozorneni"], key=lambda n: n["index"])
    return True


class E2ETests(unittest.TestCase):
    def test_index(self):
        self.assertEqual((E2E / "README.md").read_text(encoding="utf-8"), render(), "Spusťte just e2e-index")
        for slug, profile in read_json(E2E / "profily.json").items():
            self.assertRegex(slug, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            for key in ("agent", "model", "effort"):
                self.assertTrue(profile[key])

    def test_case_numbers(self):
        root = temporary_directory(self)
        cards = root / "zadani"
        cards.mkdir()
        for number in ("0100", "1000", "0099"):
            (cards / f"{number}.md").write_text(f"# {number} · Zkouška\n", encoding="utf-8")
        self.assertEqual(list(assignments(root)), ["0099", "0100", "1000"])
        (cards / "01.md").write_text("# 01 · Zkouška\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            assignments(root)

    def test_separate_visits(self):
        profiles = read_json(E2E / "profily.json")
        root = temporary_directory(self)
        prepared = list(prepare(root, ["0007", "0023"], profiles))
        self.assertEqual(len(prepared), 2 * len(profiles))
        for folder, command in prepared:
            profile = profiles[folder.name]
            self.assertIn(profile["model"], command)
            self.assertIn(profile["effort"], command)
            for name in VISITS:
                self.assertEqual({f.name for f in (folder / name).iterdir()},
                                 {"skills", "doc", "berne", "cz-tax", "model"})
                self.assertTrue((folder / name / "model/.lake/build/bin/berne-model").samefile(MODEL_BIN))
                self.assertTrue((folder / name / "model/lakefile.toml").samefile(ROOT / "model/lakefile.toml"))
                self.assertTrue((folder / name / "skills/cz-taxes/SKILL.md").is_file())
                for script in ("berne", "cz-tax"):
                    self.assertTrue((folder / name / script).samefile(ROOT / "berne"))
            (folder / "prvni/plan.md").touch()
            self.assertFalse((folder / "druha/plan.md").exists())

    def test_failed_attempt(self):
        # I pokus bez planu musi byt videt. Druhou navstevu nelze oznacit za uspesnou.
        scores = dict.fromkeys(CRITERIA, "nezjisteno")
        scores["ulozeni"] = "ne"
        agent = dict(agent="Codex CLI", verze=None, model=None, effort=None)
        record = dict(druh="rozhovor", navstevy=[agent], hodnoceni=scores)
        self.assertEqual(rating(record), "nesplněno")
        self.assertIn("neznámé", description(record))
        scores["predani"] = "ano"
        with self.assertRaises(ValueError):
            description(record)
        record["navstevy"].append(dict(agent, agent="Claude Code"))
        self.assertIn(" → Claude Code", description(record))

    def test_records(self):
        for path in sorted((E2E / "vysledky").glob("*/*/beh.json")):
            folder = path.parent
            case = folder.parent.name
            with self.subTest(case=case, profile=folder.name):
                record = read_json(path)
                text = (folder / "rozhovor.md").read_text(encoding="utf-8")
                self.assertTrue(text.startswith(f"# {case} · "))
                self.assertIn(f"](../../../zadani/{case}.md)", text)
                self.assertIn("](beh.json)", text)
                self.assertEqual(record["druh"], "rozhovor")
                self.check_conversation(folder, record, text)

    def check_conversation(self, folder, record, text):
        scores = record["hodnoceni"]
        self.assertTrue(record["uzivatel"])
        transcript, assessment = text.split("\n## Hodnocení\n")
        row = "| " + " | ".join(RATINGS[scores[key]] for key in CRITERIA) + " |"
        self.assertIn(row, assessment.splitlines())
        first = transcript.split("\n## První návštěva\n", 1)[1]
        parts = first.split("\n## Druhá návštěva\n")
        self.assertEqual(len(parts), len(record["navstevy"]))
        previous = None
        for name, visit, part in zip(VISITS, record["navstevy"], parts):
            self.assertIn("**Uživatel**", part)
            self.assertIn("**Agent**", part)
            self.assertIn("\n> ", part)
            root = folder / name
            files = {f.relative_to(root).as_posix(): sha256(f.read_bytes()).hexdigest()
                     for f in root.rglob("*") if f.is_file()}
            self.assertEqual(files, visit["soubory"])
            for filename in files:
                self.assertIn(f"]({name}/{filename})", part)
            if name == "druha" and scores["historie"] == "ano":
                for filename, digest in record["navstevy"][0]["soubory"].items():
                    if filename != "plan.md":
                        self.assertEqual(files.get(filename), digest, filename)
            for filename in visit.get("prilohy", []):
                source = E2E / "zadani" / filename
                self.assertIn(f"](../../../zadani/{filename})", text)
                if scores["historie"] == "ano":
                    self.assertEqual(source.read_bytes(), (root / source.name).read_bytes())
            if visit["kontrola"] is None:
                self.assertNotEqual(scores["vypocet"], "ano")
                continue
            current = self.replay(root / "plan.md", visit["kontrola"])
            if previous is not None and scores["historie"] == "ano":
                for before, after in zip(previous, current):
                    self.assertEqual(before, after[:len(before)])
            previous = current
            for snapshot in visit.get("snimky", []):
                self.assertIn(snapshot, files)
                comparison = query("snimek", "porovnej", root / snapshot)
                self.assertTrue(comparison["shodaVstupu"])
                if folder.parent.name in ("0023", "0024"):
                    # Archiv zustane beze zmen. Pro dnesni prepocet overime i presny obsah nove kontroly.
                    expected = snapshots.load(root / snapshot)
                    if expect_unverified_cash(expected["vysledek"]):
                        self.assertFalse(comparison["shodaVysledku"])
                        self.assertEqual(comparison["vysledky"], [])
                        self.assertEqual([c["pole"] for c in comparison["kontrola"]], ["upozorneni"])
                        comparison = snapshots.compare(expected)
                self.assertTrue(comparison["shodaVysledku"])

    def replay(self, path, check):
        # Z textu rozhovoru ani z vystupu agenta nikdy nespoustime prikazy.
        views = check.get("vyklady")
        ready = bool(check.get("chybi"))
        doc = compile_document(path, ready=ready, survey=views["pruzkum"] if views else None)
        key = "roky" if doc.series else "varianty"
        if check["ucel"] == "inkaso":
            variants = query("dph", path)["varianty"]
            self.assertEqual([v["penize"]["inkaso"] for v in variants], check["hodnoty"])
            return doc.data[key], variants
        args = ["--ucel", check["ucel"]]
        if ready:
            pending = query("otazky", path)["oddily"]
            missing = {v["nazev"]: [item["pole"] for item in v["chybi"]] for v in pending if v["chybi"]}
            self.assertEqual(missing, check["chybi"])
        if None not in check["hodnoty"]:
            args.append("--prisne")
        if "subjekt" in check:
            args.extend(["--subjekt", check["subjekt"]])
        if views:
            return self.replay_views(path, doc, args, check)
        selection = ["--pripravene"] if ready else []
        result = query("roky" if doc.series else "spocitej", path, *args, *selection)
        self.assertEqual(amounts(result), check["hodnoty"])
        if None in check["hodnoty"] and not doc.series:
            # Neurceny vysledek puvodni varianty nesmi skryt chybu v doplnene variante.
            for item in result["kontrola"]["polozky"]:
                if item["hodnota"] is not None:
                    strict = query("spocitej", path, *args, "--varianta", item["nazev"], "--prisne")
                    self.assertEqual(amounts(strict), [item["hodnota"]])
        if survey := check.get("pruzkum"):
            choices = query("spocitej", path, *args, "--pruzkum", survey["nazev"])
            self.assertEqual(amounts(choices), survey["hodnoty"])
            if "vitezove" in survey:
                self.assertEqual(choices["rozhodnuti"]["vitezove"], survey["vitezove"])
            if "nepripustne" in survey:
                group, = choices["skupiny"]
                self.assertEqual(group["nepripustne"], survey["nepripustne"])
                self.assertEqual(group["hodnota"], survey["maximum"])
        return doc.data[key], result[key]

    def replay_views(self, path, doc, args, check):
        # Ulozena volba seskupeni smi zmenit jen vyber vetve, ne puvodni porovnani.
        views = check["vyklady"]
        args.extend(["--pruzkum", views["pruzkum"]])
        result = query("vyklady", path, *args, "--obe-korekce")
        self.assertEqual(amounts(result), check["hodnoty"])
        self.assertEqual([r["jedinySpolecny"] for r in result["zavery"]], views["vitezove"])
        choice = views["volba"]
        for branch in result["vetve"]:
            self.assertEqual(branch.pop("ulozeno"), branch["id"] == choice)
        if choice:
            selected = query("spocitej", path, *args)
            self.assertEqual(selected["rozhodnuti"]["vitezove"], views["vitezove"][:1])
            for variant in doc.data["varianty"]:
                person = variant["udaje"].get(check["subjekt"], {})
                if "volbaVykladu" in person:
                    self.assertEqual(person.pop("volbaVykladu"), {"seskupeni": choice})
        return doc.data["varianty"], result["vetve"]


if __name__ == "__main__":
    unittest.main()
