#!/usr/bin/env python3
"""Mistni odkazy a oznacene spustitelne ukazky v projektove dokumentaci."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

import check_release
import command_reference
import release_docs
from e2e_index import E2E, render
from fixtures import ROOT, gallery
from fixtures.console import TerminalCase
from fixtures.markdown import LINK, anchors, blocks, links, scenario_documents

from check_markdown import documents
from build_model import sources
from cli_parser import command_parser
from doctor import project_version
from epo_recalculation import summary
from model_cli import MODEL_BIN, MODEL, cell_value, run_model
from presentation import amount, money, signed
from scenario_init import TEMPLATES
from scenario_reader import FENCE, LEGACY_TAGS, SUPPORTED_VERSIONS
from terminal import Terminal

MARKER = re.compile(r"<!-- overit(?:: (\w+))? -->")
ADVISERS = ROOT / "doc/pro-danare.md"
LEVIES = ("--ucel", "odvody", "--striktni", "--souhrn", "--json")


@lru_cache(maxsize=None)
def page_anchors(path):
    return anchors(path.read_text(encoding="utf-8"))


def check_link(path, link):
    url = urlsplit(link.strip("<>"))
    if url.scheme or url.netloc:
        return
    target = (path.parent / unquote(url.path)).resolve() if url.path else path
    if not target.is_relative_to(ROOT) or not target.exists():
        raise ValueError("Chybí místní cíl")
    fragment = unquote(url.fragment)
    if not fragment:
        return
    if target.is_dir():
        target = target / "README.md"
    if not target.is_file():
        raise ValueError("Chybí dokument s kotvou")
    line = re.fullmatch(r"L(\d+)(?:-L(\d+))?", fragment)
    if line:
        with target.open(encoding="utf-8") as file:
            if not 1 <= int(line[1]) <= int(line[2] or line[1]) <= sum(1 for _ in file):
                raise ValueError("Rozsah řádků je mimo soubor")
    elif fragment not in page_anchors(target):
        raise ValueError("Chybí kotva")


def example_command(line):
    """Nikdy nespousti uzivatelsky shell. Povoleny je jen vycet mistnich prikazu nad priklady."""
    if re.fullmatch(r"model/\.lake/build/bin/alenka-model (dppo|dph) examples/\1\.json", line):
        return line.split()
    if line in {"python3 -B tools/payment_calendar.py examples/dppo.json --dppo",
                "python3 -B tools/flat_regime.py examples/pausalni-rezim.json"}:
        return [sys.executable, *line.split()[1:]]
    if re.fullmatch(r"\./alenka (dph|nemovitosti|prehled) examples/scenare/[\w-]+\.md( --formy)?( --json)?", line):
        return [ROOT / "alenka", *shlex.split(line)[1:]]
    if re.fullmatch(r"\./alenka katalog(?: [A-Za-z][A-Za-z0-9_]*(?: [A-Za-z][A-Za-z0-9_.]*)?)?( --json)?", line):
        return [ROOT / "alenka", *shlex.split(line)[1:]]
    if re.fullmatch(r"\./alenka zaloz (--seznam|--sablona [a-z]+ --rok [0-9]{4})( --json)?", line):
        return [ROOT / "alenka", *shlex.split(line)[1:]]
    if re.fullmatch(r"\./alenka preloz examples/scenare/[\w-]+\.md --ceske-nazvy", line):
        return [ROOT / "alenka", *shlex.split(line)[1:]]
    if re.fullmatch(r"\./alenka (otazky|over|preloz|ukaz|porovnej|spocitej|roky|zprava|epo navod|kontrakty) "
                    r"(examples/scenare/[\w-]+|doc/(halere|vystup)"
                    r"|examples/denik/(vyhled|2025/skutecnost|2026/plan))\.md"
                    r'( --pripravene| --varianta "[\w -]+")?'
                    r"( --ucel (dan|dan-celkem|odvody|tok|doplatek|duchodove|zdravotni))?( --striktni)?( --json)?"
                    r"( --(detail|no-color|no-progress|plain|vety))?", line):
        return [ROOT / "alenka", *shlex.split(line)[1:]]
    if line in {
            "./alenka dukaz examples/scenare/osvc.md",
            "./alenka vyklady examples/scenare/kontrakty.md --ucel dan --obe-korekce --striktni",
            "./alenka vyklady examples/scenare/kontrakty.md --ucel dan --vety",
            "./alenka vyklady examples/scenare/prirazeni.md --ucel dan --striktni",
            "./alenka porovnej examples/scenare/premie.md --vyklady --ucel dan --obe-korekce --striktni",
            "./alenka zprava examples/scenare/premie.md --vyklady --ucel dan --html",
            "./alenka vyklady examples/scenare/vyklady.md --ucel dan --striktni --obe-korekce",
            "./alenka vyklady examples/scenare/zapocet.md --ucel dan --striktni --obe-korekce",
            './alenka vyklady examples/scenare/vyplata.md --pruzkum "Výplata" --obe-korekce --striktni',
            "./alenka zprava examples/scenare/vyklady.md --vyklady --ucel dan --obe-korekce --html",
            "./alenka porovnej examples/scenare/dite.md --subjekt rodina --ucel dan --striktni",
            './alenka spocitej examples/scenare/uroky.md --pruzkum "Rozdělení v rodině"',
            './alenka spocitej examples/scenare/pruzkum.md --pruzkum "Co mě letos čeká"',
            './alenka porovnej examples/scenare/spolecnik.md --varianta "Vyšší mzda od července" --subjekt atelier',
            './alenka porovnej examples/scenare/spolecnik.md --varianta "Navíc živnost, skutečné výdaje" --subjekt jan --ucel tok --striktni',
            "./alenka porovnej examples/scenare/rodinna-firma.md --subjekt rodina --ucel vyplaty --striktni",
            "./alenka porovnej examples/scenare/fond.md --subjekt hana --ucel vyplaty --detail",
            "./alenka porovnej examples/scenare/holding.md --subjekt hana --ucel vyplaty",
            "./alenka spocitej examples/scenare/holding.md --subjekt most --subjekt atelier --subjekt dilna --ucel vyplaty",
            './alenka spocitej examples/scenare/holding.md --varianta "Včetně účetnictví Mostu" --subjekt most --ucel dppo --striktni',
            "./alenka spocitej examples/scenare/fond-a-holding.md --subjekt studium --subjekt hana --ucel vyplaty"}:
        return [ROOT / "alenka", *shlex.split(line)[1:]]
    if re.fullmatch(r"python3 -B tools/(sensitivity|goal_seek|income_profile)\.py "
                    r"examples/scenare/[\w-]+\.md(?: --[a-z-]+ [\w.]+)*", line):
        return [sys.executable, *line.split()[1:]]
    raise ValueError(f"Nepovolený příkaz v ukázce {line!r}")


class DocumentationTests(TerminalCase):
    def execute(self, args, stdin=None, *, cwd=ROOT):
        result = subprocess.run(args, cwd=cwd, input=stdin, text=True, encoding="utf-8",
                                capture_output=True, timeout=90)
        self.assertEqual(result.returncode, 0, f"{args}\n{result.stderr}\n{result.stdout[:400]}")
        return result.stdout

    def scenario(self, text, command="over", *args):
        # Vzdy soukroma kopie. Neni treba zapisovat do adresare ukazek.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scenar.md"
            path.write_text(text, encoding="utf-8")
            return self.execute([ROOT / "alenka", command, path, *args])

    def test_documented_options(self):
        """V ukazkach i v proze porovname nazvy voleb s CLI bez spousteni prikazu."""
        parser, commands = command_parser()
        for path in documents():
            for number, lang, body in blocks(path.read_text(encoding="utf-8")):
                if lang is None:
                    # Citace replik muze obsahovat i chybny prikaz.
                    if path.name == "rozhovor.md" and body.startswith(">"):
                        continue
                    snippets = re.findall(r"`([^`]+)`", body)
                elif lang in {"bash", "sh", "shell"}:
                    snippets = body.splitlines()
                elif lang == "console":
                    snippets = [line[2:] for line in body.splitlines() if line.startswith("$ ")]
                else:
                    continue
                # Kazdy prikaz v roure ma vlastni parser voleb.
                for snippet in (command for line in snippets for command in line.split(" | ")):
                    # Zaznamy zkousek volaji nastroj jeste zrusenymi jmeny.
                    if not snippet.startswith(("./alenka ", "./berne ", "./cz-tax ")):
                        continue
                    with self.subTest(path=path.relative_to(ROOT), line=number, example=snippet):
                        args = shlex.split(snippet)[1:]
                        current = parser
                        if not args[0].startswith("-"):
                            self.assertIn(args[0], commands)
                            current = commands[args.pop(0)]
                            for action in current._actions:
                                if isinstance(action, argparse._SubParsersAction) and args and not args[0].startswith("-"):
                                    self.assertIn(args[0], action.choices)
                                    current = action.choices[args.pop(0)]
                        for flag in args:
                            if flag.startswith("--"):
                                self.assertIn(flag.partition("=")[0], current._option_string_actions)

    def test_former_name(self):
        """Kontrola voleb prijima kvuli zaznamum i zrusene prikazy. V navodu ani v hlaseni nastroje uz byt nesmi."""
        record = ROOT / "doc/rozhodnuti/0073-2026-12-27-alenka.md"
        pages = [path for path in documents() if path != record and not path.is_relative_to(E2E / "vysledky")]
        for path in [*pages, *(path for path in (ROOT / "tools").iterdir() if path.suffix in {".py", ".html"})]:
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                self.assertNotRegex(line, r"\./(berne|cz-tax)\b|\bberne-model\b|Berně|(?<!lean-)\bcz-taxes\b", f"{path.relative_to(ROOT)}:{number}")

    def test_template_index(self):
        page = (ROOT / "doc/podklady.md").read_text(encoding="utf-8")
        documented = set(re.findall(r"\(\.\./examples/sablony/(\w+)\.md\)", page))
        self.assertEqual(documented, set(TEMPLATES))
        self.assertEqual({p.stem for p in (ROOT / "examples/sablony").glob("*.md")}, set(TEMPLATES))

    def test_command_reference(self):
        self.assertEqual(command_reference.PAGE.read_text(encoding="utf-8"), command_reference.render(),
                         "Spusťte just cli-reference a zkontrolujte rozdíly v doc/prikazy.md.")

    def test_epo_periods(self):
        from epo_xml import FORMS_BY_YEAR, SHORT_FORMS
        from presentation import year_list

        years = year_list(sorted(FORMS_BY_YEAR)).replace("–", " až ")
        self.assertIn(f"**{years}**", (ROOT / "doc/epo.md").read_text(encoding="utf-8"))
        self.assertIn(f"EPO za roky {years}", (ROOT / "doc/README.md").read_text(encoding="utf-8"))
        skill = (ROOT / "skills/alenka-dane/SKILL.md").read_text(encoding="utf-8")
        for code in SHORT_FORMS:
            years = sorted(y for y, (_, short) in FORMS_BY_YEAR.items() if short == code)
            period = year_list(years).replace("–", " až ")
            self.assertIn(f"`--formular {code}` za roky {period}", " ".join(skill.split()))

    def test_links(self):
        issues = []
        count = 0
        for path in documents():
            for n, target in links(path.read_text(encoding="utf-8")):
                try:
                    check_link(path, target)
                    count += 1
                except (ValueError, OSError) as error:
                    issues.append(f"{path.relative_to(ROOT)}:{n}: {error} ({target})")
        self.assertGreater(count, 0)
        self.assertFalse(issues, "\n".join(issues))

    def check_index(self, folder, paths):
        index = (folder / "README.md").read_text(encoding="utf-8")
        files = {path.relative_to(folder).as_posix() for path in paths}
        self.assertEqual(files - set(LINK.findall(index)), set(), f"Doplňte odkazy v {folder.name}/README.md")

    def check_item_pages(self, folder, prefix, items):
        self.assertCountEqual([name for name, _ in items], [path.name for path in folder.glob("*.md")])
        for name, summary in items:
            self.assertRegex(name, rf"^{prefix}_[a-z0-9]+(?:_[a-z0-9]+)*\.md$")
            path = folder / name
            text = path.read_text(encoding="utf-8")
            info = f"{summary} · `{path.stem}`"
            self.assertRegex(text, rf"^# .+\n\n{re.escape(info)}\n\n\S", name)
            self.assertNotIn(f"{prefix}_", text.splitlines()[0], name)

    def test_backlog_index(self):
        index = (ROOT / "BACKLOG.md").read_text(encoding="utf-8")
        items = []
        for section in index.split("\n## ")[1:]:
            state, _, body = section.partition("\n")
            for name in re.findall(r"^- \[[^\]]+\]\(backlog/([^)]+)\)", body, re.M):
                items.append((name, f"[Backlog](../BACKLOG.md) · {state}"))
        self.check_item_pages(ROOT / "backlog", "backlog", items)

    def test_question_index(self):
        folder = ROOT / "doc/otazky"
        index = folder.with_suffix(".md").read_text(encoding="utf-8")
        entries = re.findall(r"\[(\d+)\. [^\]]+\]\(otazky/([^)]+)\) \| ([^|]+) \|", index)
        self.assertTrue(entries)
        items = []
        previous = 0
        for number, name, state in entries:
            self.assertGreater(int(number), previous, name)
            previous = int(number)
            items.append((name, f"[Výkladové otázky](../otazky.md) · Otázka {number} · {state}"))
        self.check_item_pages(folder, "otazka", items)

        # Na tyto kotvy odkazuji i ulozene doklady vykladu CzViews.
        check_link(ROOT / "doc/README.md", "otazky.md#16-celé-koruny-u-zahraničního-zápočtu")
        check_link(ROOT / "doc/README.md", "otazky.md#17-deriváty-v--10")

    def test_decision_index(self):
        folder = ROOT / "doc/rozhodnuti"
        index = (folder / "README.md").read_text(encoding="utf-8")
        # Cisla vyrazenych rozhodnuti mohou v rade chybet.
        expected = []
        previous = 0
        for path in sorted(folder.glob("*.md")):
            if path.name == "README.md":
                continue
            match = re.fullmatch(r"([0-9]{4})-([0-9]{4}-[0-9]{2}-[0-9]{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md", path.name)
            self.assertIsNotNone(match, path.name)
            number, date = match.groups()
            self.assertGreater(int(number), previous, path.name)
            previous = int(number)
            text = path.read_text(encoding="utf-8")
            heading = re.match(rf"# Rozhodnutí {number} – (.+)\n\nDatum: {date} · Stav: ", text)
            self.assertIsNotNone(heading, path.name)
            expected.append(f"| {number} | {date} | [{heading[1]}]({path.name}) |")
        self.assertEqual([line for line in index.splitlines() if re.match(r"\| [0-9]", line)], expected)

    def test_scenario_tags(self):
        """Kontrolujeme i ukazky uvnitr delsi ohradky Markdownu. Prepisy navstev jsou archiv."""
        for path in documents():
            if path.is_relative_to(E2E / "vysledky"):
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                marker = FENCE.fullmatch(line)
                words = marker[2].split() if marker else []
                if words and words[0] in LEGACY_TAGS:
                    self.fail(f"{path.relative_to(ROOT)}:{number}: pro blok scénáře použijte alenka.")

    def test_example_versions(self):
        headers = {f"verze {version}" for version in SUPPORTED_VERSIONS}
        for _, path in scenario_documents():
            text = path.read_text(encoding="utf-8")
            lines = (line.split("#", 1)[0].strip() for _, lang, body in blocks(text)
                     if lang == "alenka" for line in body.splitlines())
            first = next(filter(bool, lines), None)
            if first:
                self.assertIn(first, headers, str(path))

    def test_tools_index(self):
        folder = ROOT / "tools"
        self.check_index(folder, (p for p in folder.iterdir() if p.suffix in {".py", ".lean", ".js", ".css", ".html", ".svg"}))

    def test_suite_index(self):
        folder = ROOT / "tests"
        self.check_index(folder, folder.rglob("*.py"))

    def test_e2e_index(self):
        self.assertEqual((E2E / "README.md").read_text(encoding="utf-8"), render(), "Spusťte just e2e-index")

    def test_cztax_index(self):
        folder = MODEL / "CzTax"
        self.check_index(folder, folder.rglob("*.lean"))

    def json_example(self, command, body):
        data = json.loads(body)
        if command == "dobropis":
            evidence = json.loads((ROOT / "examples/dph.json").read_text(encoding="utf-8"))
            evidence["opravy"] = [data]
            credit, = json.loads(self.execute([MODEL_BIN, "dph", "-"], json.dumps(evidence)))["opravy"]
            self.assertEqual((credit["zaklad"], credit["dan"]), (-1000, -210))
            self.assertEqual(credit["obdobiDodavatele"]["do"], "2026-05-31")
            self.assertEqual(credit["obdobiOdberatele"]["do"], "2026-04-30")
        elif command == "dph" and "plneni" in data:
            self.assertIn("2026-09-11", self.execute([MODEL_BIN, command, "-"], body))
        elif command in (None, "sro", "terminy", "dph", "dppo", "propojene"):
            json.loads(self.execute([MODEL_BIN, command or "--data", "-"], body))
        else:
            self.assertIn(command, {"estimate", "years", "share_lots", "household", "legal_form", "flat_regime"})
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "vstup.json"
                path.write_text(body, encoding="utf-8")
                self.execute([sys.executable, "-B", ROOT / "tools" / f"{command}.py", path])

    def command_example(self, line, check, text):
        if line == "./alenka preloz examples/scenare/hotovost.md --ceske-nazvy | model/.lake/build/bin/alenka-model -":
            source = self.execute(example_command(line.partition(" | ")[0]))
            variant, = json.loads(source)["varianty"]
            self.assertEqual(variant["investicniVypis"]["kontrakty"]["koupe"]["nastroj"], "kupniOpce")
            self.assertEqual(variant["volbaVykladu"]["kontrakty"], "podlePlneni")
            self.assertIn("derivatives.contracts.mechanism", self.execute([MODEL_BIN, "-"], source))
            return
        output = self.execute(example_command(line))
        if line == "./alenka over examples/scenare/spolecnik.md --json":
            control = json.loads(output)["kontrola"]
            self.assertEqual(control["ucel"], "auto")
            self.assertEqual({(item["subjekt"], item["ucel"]) for item in control["polozky"]},
                             {("jan", "tok"), ("atelier", "dppo"), ("dilna", "dppo")})
        if check is None:
            return
        self.assertIn(check, {"cil", "skok"})
        data = json.loads(output)
        self.assertEqual(data["pruchod"], "uplny")
        if check == "cil":
            interval, = data["intervaly"]
            for key in ("pred", "od", "do"):
                point = interval[key]
                self.assertIn(f"| `{key}` | {money(point['pole'])} | {money(point['castka'])} |", text)
        elif check == "skok":
            drop, = data["varianty"][2]["poklesyToku"]
            self.assertIn(f"{money(drop['pred'])} a {money(drop['po'])}", text)
            self.assertIn(f"**{money(-drop['tokPoOdvodech'])}**", text)

    def lean_example(self, path, body):
        output = self.execute(["lake", "env", "lean", "--stdin"], body, cwd=MODEL)
        if path == MODEL / "CzLaw/README.md":
            self.assertIn("783", output.splitlines())

    def test_examples(self):
        checked = set()
        examples = []
        for path in documents():
            pending = None
            text = path.read_text(encoding="utf-8")
            for n, lang, body in blocks(text):
                if pending is None:
                    if lang is None and body.startswith("<!-- overit"):
                        match = MARKER.fullmatch(body)
                        self.assertIsNotNone(match, f"{path}:{n}")
                        pending = n
                        command = match[1]
                    continue
                with self.subTest(path=path.relative_to(ROOT), line=pending):
                    if command:
                        self.assertIn(lang, {"json", "bash"})
                    if lang == "bash":
                        self.assertTrue(body.strip())
                        for line in body.splitlines():
                            if command or line not in checked:
                                examples.append((path, pending, self.command_example, (line, command, text)))
                                checked.add(command or line)
                    elif lang == "json":
                        examples.append((path, pending, self.json_example, (command, body)))
                    elif lang in ("markdown", "alenka"):
                        source = body if lang == "markdown" else f"```{lang}\n{body}\n```"
                        examples.append((path, pending, self.scenario, (source,)))
                    elif lang == "lean":
                        examples.append((path, pending, self.lean_example, (path, body)))
                    else:
                        self.fail(f"Za značkou overit chybí podporovaný blok")
                    checked.add(lang)
                pending = None
            self.assertIsNone(pending, str(path))
        self.assertTrue({"bash", "json", "alenka", "markdown", "lean", "cil", "skok"} <= checked)
        # Ukazky na sobe nezavisi, kazda ma vlastni proces a pripadny docasny adresar.
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = [(path, line, pool.submit(example, *args)) for path, line, example, args in examples]
            for path, line, result in results:
                with self.subTest(path=path.relative_to(ROOT), line=line):
                    result.result()

    def test_readme_sample_matches_scenario(self):
        """Ukazka zmeny i vysledek v README pochazeji z publikovaneho scenare."""
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        scenario = ROOT / "examples/scenare/osvc.md"
        snippet, = [body for _, lang, body in blocks(readme) if lang == "alenka"]
        self.assertIn(snippet, scenario.read_text(encoding="utf-8"))
        sample = readme.split("<!-- vysledek: osvc -->\n```text\n", 1)[1].split("```", 1)[0]
        output, _ = self.tty("porovnej", scenario, "--no-color")
        self.assertEqual(output.split("\n\n")[1] + "\n", sample)
        self.assertIn("+31 896", sample)
        self.assertIn("o 31 896 Kč víc", readme)
        demo = ElementTree.parse(ROOT / "doc/obrazky/porovnani.svg")
        lines = ["".join(el.itertext()) for el in demo.iterfind(".//{*}text[@clip-path]")]
        self.assertEqual(lines, [*snippet.splitlines(), f"./alenka porovnej {scenario.relative_to(ROOT)}"])
        amounts = [el.text for el in demo.iterfind(".//{*}text") if "amount" in el.get("class", "").split()]
        self.assertEqual(amounts, [change + " Kč" for change in re.split(r"  +", sample.splitlines()[2])[-2:]])

    def test_version_badge(self):
        release_docs.check_documents(project_version())
        for sample, label, title in [("2027.10-dev", "vývoj", "Vývojová verze"), ("2027.10", "stable", "Stabilní vydání")]:
            badge = ElementTree.fromstring(release_docs.badge(sample))
            self.assertEqual(badge.findtext("{*}title"), f"{title} {sample}")
            self.assertEqual([el.text for el in badge.iterfind(".//{*}text")], [label, sample])

    def test_release_notice(self):
        notice = release_docs.notice
        first = notice("2027.1-dev", "## Připravujeme 2027.1\n", "README.md")
        self.assertIn("Vývojová verze 2027.1-dev", first)
        self.assertIn("První stabilní vydání", first)
        self.assertIn("větev `dev`", first)
        self.assertNotIn("https://", first)
        self.assertNotIn("[!NOTE]", first)
        for version in ("2027.1", "2027.10"):
            released = f"## Alenka {version}\n"
            stable = notice(version, released, "README.md")
            self.assertTrue(stable.startswith("> [!NOTE]\n"))
            self.assertIn(f"stabilní verze Alenky {version}.", stable)
            self.assertIn("[větvi `dev`](https://github.com/darwin/lean-cz-taxes/tree/dev)", stable)
            self.assertNotIn("[!WARNING]", stable)
            for page in release_docs.PAGES:
                if page != "README.md":
                    self.assertEqual(notice(version, released, page), "")
        log = "## Připravujeme 2027.10\n\n## Alenka 2027.9\n\n## Alenka 2027.8\n"
        next_release = notice("2027.10-dev", log, "doc/rychly-start.md")
        self.assertIn("/blob/v2027.9/doc/rychly-start.md", next_release)
        self.assertIn("/archive/refs/tags/v2027.9.zip", next_release)
        self.assertEqual(release_docs.current_section("2027.10-dev", log), "")
        with self.assertRaisesRegex(ValueError, "CHANGELOG.md"):
            check_release.release_notes(log, "2027.9")
        with self.assertRaisesRegex(ValueError, "chybí popis"):
            check_release.release_notes(log.replace("Připravujeme", "Alenka"), "2027.10")
        code = "```bash\n./alenka sestav\n./alenka diagnostika\n```"
        table = "| Rok | Stav |\n| --- | --- |\n| 2027 | ano |"
        wrapped = f"### Nadpis\n**První** věta\npokračuje.\n\n- Odrážka\n  s [odkazem\n  dál](README.md).\n- Druhá.\n\n{code}\n\n{table}\n"
        self.assertEqual(check_release.release_notes(f"## Alenka 2027.1\n\n{wrapped}", "2027.1"),
                         "### Nadpis\n**První** věta pokračuje.\n\n- Odrážka s [odkazem dál]"
                         "(https://github.com/darwin/lean-cz-taxes/blob/v2027.1/README.md).\n- Druhá."
                         f"\n\n{code}\n\n{table}")
        with self.assertRaisesRegex(ValueError, "novější"):
            notice("2027.9-dev", log.replace("2027.10", "2027.9"), "README.md")

    def test_release_notes(self):
        current = project_version()
        version = current.removesuffix("-dev")
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        if current != version:
            with self.assertRaisesRegex(ValueError, "vývojová verze"):
                check_release.release_notes(changelog, current)
            with self.assertRaisesRegex(ValueError, "CHANGELOG.md"):
                check_release.release_notes(changelog, version)
            if not release_docs.current_section(current, changelog):
                return
            # Popis a odkazy prvniho oddilu vyzkousime uz behem vyvoje.
            changelog = changelog.replace(f"## Připravujeme {version}\n", f"## Alenka {version}\n", 1)
        notes = check_release.release_notes(changelog, version)
        prefix = f"https://github.com/darwin/lean-cz-taxes/blob/v{version}/"
        if current == version:
            self.assertIn(prefix + "doc/rychly-start.md#instalace", notes)
        for _, target in links(notes):
            self.assertTrue(target.startswith(("https://", "http://")), target)
            if target.startswith(prefix):
                self.assertIsNone(check_link(ROOT / "CHANGELOG.md", target.removeprefix(prefix)))
        self.assertNotIn("\n## ", notes)
        with self.assertRaisesRegex(ValueError, "CHANGELOG.md"):
            check_release.release_notes(changelog, "0.0.0")

    def test_gallery(self):
        """Prikazy v galerii odpovidaji ukazkam a kazda zprava uvadi verzi a otisk zdroju modelu."""
        commands = [shlex.split(body) for _, lang, body in blocks(gallery.GUIDE.read_text(encoding="utf-8"))
                    if lang == "bash"]
        expected = []
        for name, args in gallery.COMMANDS.items():
            arguments = [arg.relative_to(ROOT).as_posix() if isinstance(arg, Path) else arg for arg in args]
            expected.append(["./alenka", *arguments, "--html", "--vystup", f"~/{name}.html"])
        self.assertEqual(commands, expected)
        version = project_version()
        inputs = sources()
        for name, body in gallery.pages().items():
            with self.subTest(page=name):
                self.assertIn(version, body)
                self.assertEqual("Vývojová verze" in body, version.endswith("-dev"))
                if name != "index.html":
                    self.assertIn(f"Alenka {version}", body)
                    self.assertIn(f"Zdroje modelu SHA-256 <code>{inputs}</code>", body)
                    self.assertNotIn("alenka-model SHA-256", body)

    def test_quick_start(self):
        text = (ROOT / "doc/rychly-start.md").read_text(encoding="utf-8")
        extra = text.split("<!-- pridat: examples/scenare/osvc.md -->\n````markdown\n")[1].split("````")[0]
        expected = text.split("<!-- vysledek: zakazka -->\n```text\n")[1].split("```")[0]
        base = (ROOT / "examples/scenare/osvc.md").read_text(encoding="utf-8")
        path = self.root / "plan.md"
        path.write_text(base + "\n" + extra, encoding="utf-8")
        selection = (path, "--ucel", "tok", "--striktni")
        check = json.loads(self.cli("over", *selection, "--json"))
        self.assertEqual(len(check["varianty"]), 4)
        result, _ = self.tty("porovnej", *selection, "--no-color")
        self.assertEqual(result.split("\n\n")[1] + "\n", expected)
        delta = "+130 294"
        self.assertIn(delta, expected)

        report = self.root / "srovnani.html"
        command = ("zprava", *selection, "--html", "--vystup", report)
        example = " ".join(map(str, ("./alenka", *command))).replace(str(self.root), "~/moje-dane/2026")
        self.assertIn(example, text.splitlines())
        self.cli(*command)
        page = report.read_text(encoding="utf-8")
        self.assertIn("Další zakázka", page)
        self.assertIn(f"{delta} Kč", page)

    def test_reliability(self):
        page = (ROOT / "doc/spolehlivost.md").read_text(encoding="utf-8")
        path = ROOT / "examples/scenare/najem.md"
        sections = json.loads(self.cli("otazky", path, "--json"))["oddily"]
        self.assertEqual(len(sections), 2)
        self.assertFalse(any(s["chybi"] or s["odhady"] for s in sections))
        change, = json.loads(self.cli("porovnej", path, "--ucel", "dan", "--striktni", "--json"))
        self.assertTrue(change["srovnatelne"])
        self.assertEqual(change["zmeny"], [{"pole": "najem.vydaje", "pred": "pausal", "po": "skutecne"}])
        delta = change["rozdily"][0]["danPoBonusu"]
        self.assertLess(delta, 0)
        self.assertIn(f"**{money(-delta)} méně**", page)

        flow = ("over", path, "--ucel", "tok", "--json")
        check = json.loads(self.cli(*flow))["kontrola"]
        self.assertFalse(check["srovnatelne"])
        errors = json.loads(self.cli(*flow, "--striktni", error=True))["chyby"]
        for issues in (check["upozorneni"], errors):
            self.assertEqual([(i["nazev"], i["id"]) for i in issues], [(s["nazev"], "tok.chybi") for s in sections])
        self.assertIn("`tok.chybi`", page)

    def test_adviser_regime(self):
        """Leden v navodu pro poradce. Vstup do pausalniho rezimu se vrati az tretim rokem."""
        page = ADVISERS.read_text(encoding="utf-8")
        path = ROOT / "examples/pausalni-rezim.json"
        request = json.loads(path.read_text(encoding="utf-8"))
        plan = json.loads(self.execute([sys.executable, "-B", ROOT / "tools/flat_regime.py", path, "--json"]))
        scenario = ROOT / "examples/scenare/pausalni-rezim.md"
        stay, enter = json.loads(self.cli("spocitej", scenario, *LEVIES))["vysledky"]
        self.assertEqual((enter["zaklad"], enter["zmenenaPole"]), (stay["nazev"], ["osvc.prechod.pohledavky"]))
        self.assertEqual(plan["nejlepsi"], "paušální režim, 2. pásmo")
        offer = {option["nazev"]: option["odvody"] for option in plan["volby"]}
        flat = offer[plan["nejlepsi"]]
        years = (stay["castky"]["odvody"], enter["castky"]["odvody"]), (offer["výdaje paušálem"], flat)
        raised, saved = years[0][1] - years[0][0], years[1][0] - flat
        total = [sum(column) for column in zip(*years)]
        for label, (before, after), change in (("Za rok 2026", years[0], f"{signed(raised)} Kč"),
                                               ("Za rok 2027", years[1], f"{signed(-saved)} Kč"),
                                               ("**Za oba roky**", total, f"**{signed(raised - saved)} Kč**")):
            self.assertIn(f"| {label} | {money(before)} | {money(after)} | {change} |", page)
        self.assertTrue(2 * saved < raised < 3 * saved)

        # Zadani obou roku popisuji stejnou klientku. S obratem nad 2 000 000 Kc by byla platkyni DPH a do rezimu
        # by nesmela. Stare faktury o pasmu nerozhodnou.
        first, second = (variant["osvc"] for variant in json.loads(self.cli("preloz", scenario))["varianty"])
        income, unpaid = first["zivnost"], second["prechod"]["pohledavky"]
        self.assertLess(income + unpaid, 2_000_000)
        self.assertEqual([request[part]["osvc"] for part in ("predchoziRok", "odhad")], [{"zivnost": income}] * 2)

        def band(number, received):
            variant = {**request["odhad"], "osvc": {"zivnost": received}, "pausalniRezim": {"pasmo": number}}
            result, = run_model({"rok": 2027, "varianty": [variant]})["varianty"]
            return result
        self.assertEqual([band(2, received)["castky"]["odvody"] for received in (income, income - unpaid)], [flat] * 2)
        self.assertGreater(band(1, income - unpaid)["castky"]["odvody"], flat)

        # Slevu na deti v rezimu neuplatni. Jedno dite vysledek nezmeni, dve uz ano.
        one, two = (run_model({"rok": 2027, "varianty": [{**request["odhad"], "osobni": {"deti": [False] * count}}]})
                    ["varianty"][0]["castky"]["odvody"] for count in (1, 2))
        self.assertTrue(two < flat < one)

        self.assertEqual(plan["lhutaOznameni"]["den"], "2027-01-11")
        margin, = plan["odstupy"]
        advances = cell_value(band(2, income)["radky"]["pausalni: uhrn zaloh § 38lk"])
        text = " ".join(page.split())
        for sentence in (f"za dva roky o {money(raised - saved)} dráž",
                         f"jsem dostala {money(income)} a letos čekám totéž",
                         f"za rok 2027 ušetřila {money(saved)}.", "**do 11. ledna 2027**",
                         "vyplatí, když v režimu zůstane aspoň tři roky.",
                         "uplatňovala i dvě děti, vyšlo by jí druhé pásmo dráž už za samotný rok 2027.",
                         f"U {money(unpaid)} to na dani a pojistném dělá {money(raised)}.",
                         f"příjmy klesly o {money(margin['dolu']['odstup'])} nebo stouply o {money(margin['nahoru']['odstup'])}.",
                         f"za rok 2027 o {money(advances - flat)} víc, než uvádí tabulka"):
            self.assertIn(sentence, text)

    def test_adviser_invoices(self):
        """Brezen v navodu pro poradce. Radky tabulky jsou dvojice ze scenare serazene podle uspory."""
        page = ADVISERS.read_text(encoding="utf-8")
        path = ROOT / "examples/scenare/chybejici-faktury.md"
        # Z rocni mzdy zname jen rozdil, cele odvody prvniho klienta ne. Bez --striktni proto cteme jen jejich slozky.
        results = json.loads(self.cli("spocitej", path, "--ucel", "odvody", "--souhrn", "--json"))["vysledky"]
        self.assertEqual([r["nazev"] for r in results if r["castky"]["odvody"] is None], [r["nazev"] for r in results[:2]])
        inputs = [variant["osvc"] for variant in json.loads(self.cli("preloz", path))["varianty"]]
        rows, savings, bases, invoices = [], [], [], set()
        for before, after, business, invoiced in zip(results[::2], results[1::2], inputs[::2], inputs[1::2], strict=True):
            self.assertEqual((after["zaklad"], after["zmenenaPole"]), (before["nazev"], ["osvc.skutecneVydaje"]))
            invoices.add(invoiced["skutecneVydaje"] - business["skutecneVydaje"])
            # Platce DPH by prisel i o odpocet. Zdravotni sluzby ordinace (pole jine) se do obratu nepocitaji.
            self.assertLess(business.get("zivnost", 0), 2_000_000)
            saved = [before["castky"][key] - after["castky"][key] for key in ("danPoBonusu", "zdravotni", "duchodove")]
            self.assertEqual(sum(saved), -after["rozdil"])
            bases.append(business.get("zivnost", 0) + business.get("jine", 0) - business["skutecneVydaje"])
            savings.append(sum(saved))
            cells = [before["nazev"], money(bases[-1]), *map(money, saved), f"**{money(savings[-1])}**"]
            rows.append("| " + " | ".join(cells) + " |")
        self.assertIn("\n".join(rows) + "\n\n", page)
        invoice, = invoices
        self.assertIn(f"každému chybí faktura k platbě {money(invoice)}.", page)
        self.assertIn(f"osvc.skutecneVydaje += {money(invoice)}\n", page)
        self.assertEqual(savings, sorted(savings, reverse=True))
        self.assertEqual(bases[0], min(bases))
        self.assertEqual((savings[0] > 50_000, savings[-1]), (True, 0))

        # Priklad dava smysl, jen kdyz by zadnemu klientovi nevysly lip vydaje procentem.
        variants = json.loads(self.cli("preloz", path))["varianty"]
        clients = variants[::2]
        flat = [dict(client, osvc=dict(client["osvc"], vydaje="pausal")) for client in clients]
        costs = run_model({"rok": 2026, "varianty": clients + flat})["varianty"]
        for actual, percentage in zip(costs[:len(clients)], costs[len(clients):], strict=True):
            self.assertGreater(percentage["castky"]["odvody"], actual["castky"]["odvody"])

        # Castka, od ktere u vedlejsi cinnosti odpadne cele duchodove pojistne.
        def pension(expenses):
            shop = dict(variants[0], osvc=dict(variants[0]["osvc"], skutecneVydaje=inputs[0]["skutecneVydaje"] + expenses))
            result, = run_model({"rok": 2026, "varianty": [shop]})["varianty"]
            return result["castky"]["duchodove"]
        enough = 62_480
        self.assertEqual(pension(enough), 0)
        self.assertGreater(pension(enough - 1), 0)
        text = " ".join(page.split())
        for sentence in (f"E-shop vede zaměstnanec se mzdou {money(variants[0]['zamestnani'])}.", f"na dani ušetří celých {money(invoice * 15 // 100)}.",
                         f"klesne pod rozhodnou částku {money(bases[0] - enough + 1)} a", f"Stačí k tomu doložit {money(enough)}."):
            self.assertIn(sentence, text)

    def test_adviser_return(self):
        """Pred podanim. Vynechany dar neodhali prepocet priznani, ale az porovnani se scenarem. Zkracene ho ukazuje i README."""
        page = ADVISERS.read_text(encoding="utf-8")
        xml = ROOT / "examples/epo-bez-daru.xml"
        self.assertIn("Sedí", self.cli("epo", "prepocitej", xml))
        # Az na dar jde o stejnou klientku jako v lednu.
        self.cli("epo", "over", ROOT / "examples/scenare/pausalni-rezim.md", xml, "--varianta", "Zůstane u výdajového paušálu")
        output, _ = self.tty("epo", "over", ROOT / "examples/scenare/dar-v-podkladech.md", xml, "--json", status=1)
        rows = [row for row in json.loads(output)["radky"] if row["stav"] != "shoda"]
        gift, balance = rows[0], rows[-1]
        self.assertEqual((gift["radek"], gift["epo"], balance["radek"]), ("46", None, "91"))
        shown = [f"| {row['radek']} | {row['nazev']} | {money(row['scenar'])} | {'—' if row['epo'] is None else money(row['epo'])} |"
                 for row in rows if row["radek"] in {"46", "56", "91"}]
        self.assertIn("\n".join(shown) + "\n\n", page)
        text = " ".join(page.split())
        extra = money(balance["epo"] - balance["scenar"])
        for sentence in (f"potvrzení o daru {money(gift['scenar'])}.", f"a přesto by klientka zaplatila o {extra} víc.",
                         f"Bez druhé kontroly by klientka zaplatila o {extra} víc."):
            self.assertIn(sentence, text)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"{shown[0]}\n{shown[-1]}\n\n", readme)
        for sentence in (f"Programátorka darovala {money(gift['scenar'])} a", f"**Bez kontroly by zaplatila o {extra} víc.**"):
            self.assertIn(sentence, readme)
        # Zaver vypisu za celou slozku sklada stejna funkce jako prikaz.
        folder = [{"vysledek": "nesedi" if number == 42 else "sedi", "soubory": [number]} for number in range(1, 61)]
        self.assertIn("```text\n" + "\n".join(summary(folder, None, Terminal(80, False))) + "```", page)

    def test_adviser_exams(self):
        """Pocty ve vete o zkouskach Komory danovych poradcu pochazeji ze zaznamu."""
        records = [json.loads((ROOT / f"validation/priklady/kdp-zkousky-2025-{term}.json").read_text(encoding="utf-8"))
                   for term in ("jaro", "podzim")]
        # Radek bez pole model zaznam jen cituje, s vypoctem se neporovnava.
        compared = [row for record in records for case in record["priklady"] for row in case["hodnoty"]
                    if "model" in record["radky"][row]]
        self.assertIn(f"porovnali {len(compared)} hodnot. Liší se jediná", " ".join(ADVISERS.read_text(encoding="utf-8").split()))
        deviations = [case["odchylky"]["model"] for record in records for case in record["priklady"] if "odchylky" in case]
        self.assertEqual([list(row) for row in deviations], [["danPredZaokrouhlenim"]])

    def test_survey_sample(self):
        """Zapis pruzkumu i jeho tabulka v navodu pochazeji z publikovaneho scenare."""
        guide = (ROOT / "doc/scenare.md").read_text(encoding="utf-8").split("### Průzkum celých variant\n")[1].split("\n## ")[0]
        example = ROOT / "examples/scenare/pruzkum.md"
        snippet, = [body for _, lang, body in blocks(guide) if lang == "alenka"]
        self.assertIn(snippet, example.read_text(encoding="utf-8"))
        sample = guide.split("<!-- vysledek: pruzkum -->\n```text\n")[1].split("```")[0]
        output, _ = self.tty("spocitej", example, "--pruzkum", "Co mě letos čeká", "--no-color", columns=100)
        self.assertTrue(output.startswith(sample), sample)
        self.assertIn("10 208 Kč.", sample)
        # Pruzkum hodnot poli ma stejnou podobu.
        family = (ROOT / "doc/propojene-scenare.md").read_text(encoding="utf-8")
        sample = family.split("<!-- vysledek: uroky -->\n```text\n")[1].split("```")[0]
        output, _ = self.tty("spocitej", ROOT / "examples/scenare/uroky.md", "--pruzkum", "Rozdělení v rodině", "--no-color", columns=100)
        self.assertTrue(output.startswith(sample), sample)
        self.assertIn("dum.uplatnuje = jan“.", sample)

    def test_gift_settlement(self):
        page = (ROOT / "doc/tahak.md").read_text(encoding="utf-8")
        example, = [body for _, lang, body in blocks(page) if lang == "markdown"]
        options = ("--ucel", "doplatek", "--striktni", "--json")
        variants = json.loads(self.scenario(example, "spocitej", *options))["varianty"]
        before, after = (v["platby"]["doplatekDane"] for v in variants)
        change, = json.loads(self.scenario(example, "porovnej", *options))
        delta = change["rozdily"][0]["doplatekDane"]
        self.assertLess(after, before)
        self.assertLess(before, 0)
        self.assertEqual(delta, after - before)
        self.assertIn(f"Bez daru vychází přeplatek **{money(-before)}**", page)
        self.assertIn(f"s darem **{money(-after)}**", page)
        self.assertIn(f"změna salda o **−{money(-delta)}**", page)

    def test_article_results(self):
        def annual(page):
            data = self.execute([ROOT / "alenka", "spocitej", f"doc/{page}.md", "--json"])
            return json.loads(data)["varianty"]

        a, b = annual("vystup")
        self.assertEqual([v["castky"]["danPoBonusu"] for v in (a, b)], [59160, 59160])
        self.assertEqual([v["platby"]["doplatekDane"] for v in (a, b)], [None, -840])
        corrected, = annual("halere")
        self.assertEqual(corrected["korekce"][0]["id"], "formular.vydaje-7")
        clean = (ROOT / "doc/halere.md").read_text(encoding="utf-8").replace(
            "rok 2025\n", 'rok 2025\nkorekce = "zadne"\n')
        original, = json.loads(self.scenario(clean, "spocitej", "--json"))["varianty"]
        self.assertEqual([v["castky"]["duchodove"] for v in (original, corrected)], [0, 17948])

    def test_loss_timing(self):
        page = (ROOT / "doc/namety/kdy-uplatnit-ztratu.md").read_text(encoding="utf-8")
        line, = [body for _, lang, body in blocks(page) if lang == "alenka"]

        def plan(year, claim=None, *, high=False, missed_order=False):
            source = (ROOT / f"examples/scenare/roky-{year}.md").read_text(encoding="utf-8")
            if claim is not None:
                header = f"rok {year + 1} z {year}\n"
                entry = line.replace("2024", str(year)).replace('"uplatnit": 0', f'"uplatnit": {claim}')
                source = source.replace(header, header + entry + "\n")
            if high:
                source = source.replace("osvc.zivnost = 450 000", "osvc.zivnost = 2 400 000")
            if missed_order:
                source = source.replace("osvc.zivnost = 950 000", "osvc.zivnost = 400 000")
            return json.loads(self.scenario(source, "roky", "--ucel", "odvody", "--striktni", "--json"))

        def total(result):
            return result["soucet"]["danPoBonusu"]

        automatic, partial, later = (plan(2024, claim) for claim in (None, 25000, 0))
        for result in (automatic, partial, later):
            first, second = result["roky"][1:3]
            self.assertEqual(second["ztraty"][0]["proDalsiRok"], 0)
            cells = [first["ztraty"][0]["uplatneno"], first["castky"]["danPoBonusu"],
                     second["ztraty"][0]["uplatneno"], second["castky"]["danPoBonusu"], total(result)]
            self.assertIn("| " + " | ".join(map(money, cells)) + " |", page)
        self.assertGreater(total(automatic), total(partial))
        self.assertGreater(total(partial), total(later))
        saving = total(automatic) - total(later)
        self.assertIn(f"snížil součet daní o **{money(saving)}**", page)
        self.assertEqual(total(plan(2023)) - total(plan(2023, 0)), saving)
        early, late = (plan(2024, claim, missed_order=True) for claim in (None, 0))
        self.assertEqual([r["roky"][2]["ztraty"][0]["proDalsiRok"] for r in (early, late)], [30000, 80000])
        self.assertEqual(total(early) - total(late), saving)
        self.assertEqual(early["roky"][3]["castky"]["danPoBonusu"] - late["roky"][3]["castky"]["danPoBonusu"], saving)
        cost = total(plan(2024, 0, high=True)) - total(plan(2024, high=True))
        self.assertGreater(cost, 0)
        self.assertIn(f"zvýšil součet daní o **{money(cost)}**", page)

    def test_uncertain_interest(self):
        page = (ROOT / "doc/namety/nezname-udaje.md").read_text(encoding="utf-8")
        data = json.loads(self.execute([ROOT / "alenka", "ukaz", "examples/scenare/domacnost.md",
                                        "--ucel", "dan", "--striktni", "--json"]))
        inputs = [row["vstup"] for row in data["varianty"]]
        amounts = range(48000, 48101)
        variants = [dict(v, nazev=f"{i} {v['nazev']}", odpocty=dict(v["odpocty"], uroky=i))
                    for i in amounts for v in inputs]
        rows = run_model({"rok": data["rok"], "korekce": data["korekce"], "varianty": variants})["varianty"]
        self.assertEqual(len(rows), 2 * len(amounts))
        for interest, low, high in zip(amounts, rows[::2], rows[1::2]):
            bases = [cell_value(v["radky"]["zaklad dane § 5"]) for v in (low, high)]
            self.assertEqual(bases, [600000, 650001])
            before, after = (v["castky"]["danPoBonusu"] for v in (low, high))
            self.assertEqual(after - before, 7515 if interest == 48001 else 7500, interest)
            if interest in (48000, 48001, 48100):
                cells = (interest, before, after, after - before)
                self.assertIn("| " + " | ".join(map(money, cells)) + " |", page)

    def test_shared_example(self):
        page = (ROOT / "doc/namety/sdileni-prikladu.md").read_text(encoding="utf-8")
        options = ("--ucel", "dan", "--striktni", "--json")
        original = self.execute([ROOT / "alenka", "spocitej", "examples/scenare/domacnost.md", *options])

        def effect(output, shared=False):
            pair = json.loads(output)["varianty"]
            sales = [next(b for b in v["hranice"] if b["id"] == "cennePapiry") for v in pair]
            self.assertEqual([b["splneno"] for b in sales], [True, False])
            price = sales[1]["hodnota"] - sales[0]["hodnota"]
            low, high = (v["radky"]["dilci zaklad § 10"] for v in pair)
            self.assertEqual(low, 0)
            self.assertGreater(high, low)
            before, after = (v["castky"]["danPoBonusu"] for v in pair)
            if shared:
                wage = pair[0]["radky"]["dilci zaklad § 6"]
                self.assertIn(f"| {money(wage)} | {money(low)} → {money(high)} | {money(before)} | {money(after)} |", page)
            return price, after - before

        price, tax = effect(original)
        self.assertGreater(tax, price)
        price, tax = effect(self.scenario(page, "spocitej", *options), shared=True)
        self.assertGreater(tax, price)
        self.assertIn(f"o {money(price)} a roční daň o **{money(tax)}**", page)
        self.assertIn(f"přírůstek ceny o **{money(tax - price)}**", page)
        no_wage = page.replace("zamestnani = 300 000 Kč", "zamestnani = 0 Kč")
        self.assertEqual(effect(self.scenario(no_wage, "spocitej", *options), shared=True), (price, 0))

    def test_linked_tables(self):
        def scenarios(name):
            output = self.execute([ROOT / "alenka", "ukaz", f"examples/scenare/{name}.md", "--json"])
            return json.loads(output)["varianty"]

        def verify(article, label, *values):
            cells = [label, *(money(n).replace("-", "−") for n in values)]
            self.assertIn("| " + " | ".join(cells) + " |", article.replace("**", ""))

        family = (ROOT / "doc/propojene-scenare.md").read_text(encoding="utf-8")
        for row in scenarios("dite"):
            people = row["osoby"]
            parent = row["udaje"]["rodina"]["deti"]["klara"]["uplatnuje"].capitalize()
            verify(family, money(people["eva"]["hrubaMzda"]) + " | " + parent,
                   people["jan"]["danPoBonusu"], people["eva"]["danPoBonusu"],
                   row["domacnosti"]["rodina"]["danPoBonusu"])
        output = self.execute([ROOT / "alenka", "spocitej", "examples/scenare/uroky.md", "--pruzkum", "Rozdělení v rodině", "--json"])
        taxes = {tuple(row["volby"][k] for k in ("eva.zamestnani", "rodina.deti.klara.uplatnuje", "dum.uplatnuje")):
                 row["domacnosti"]["rodina"]["danPoBonusu"] for row in json.loads(output)["varianty"]}
        for parent in ("jan", "eva"):
            for wage, claim in ((120000, "o {} víc"), (144000, "o {} víc"), (240000, "o {} dráž")):
                extra = taxes[wage, parent, "rovnymDilem"] - taxes[wage, parent, "jan"]
                self.assertIn(claim.format(money(extra)), " ".join(family.split()))
        for share in ("jan", "rovnymDilem", "eva"):
            for wage in (144000, 240000):
                self.assertEqual(taxes[wage, "jan", share], taxes[wage, "eva", share])
        for row in scenarios("spolecnik")[:5]:
            jan = row["osoby"]["jan"]
            others = sum(company["ostatnimHrube"] for company in row["firmy"].values())
            verify(family, row["nazev"], jan["vyplaty"], others, jan["tokPoOdvodech"])
        output = self.execute([ROOT / "alenka", "spocitej", "examples/scenare/spolecnik.md", "--pruzkum", "Výplaty", "--json", "--souhrn"])
        survey = json.loads(output)["matice"]
        dividend, = [item for item in survey["prispevky"] if item["zmena"].startswith("jan.zahranicniDividenda")]
        self.assertEqual({dividend["sama"], dividend["nejmene"]["hodnota"], dividend["nejvice"]["hodnota"]}, {85000})
        self.assertIn(f"Janovi zbude o {money(85000)} víc při každé", " ".join(family.split()))
        # Nabidka, kterou navod doporucuje jako zaklad, a jeji nahrada vychazeji pro Jana stejne.
        best, = [row for row in survey["kombinace"] if row["nejlepsi"] and row["kdyby"] == ["jan.zahranicniDividenda.zahrnout = ne"]]
        self.assertEqual(best["volba"][2:], ["atelier.vyplataZisku = 1 000 000", "dilna.vyplataZisku = 600 000"])
        nets = {row["hodnota"] for row in survey["kombinace"] if row["kdyby"] == best["kdyby"] and row["volba"][:2] == best["volba"][:2]
                and row["volba"][2:] in (["atelier.vyplataZisku = 500 000", "dilna.vyplataZisku = 600 000"],
                                         ["atelier.vyplataZisku = 1 000 000", "dilna.vyplataZisku = 300 000"])}
        self.assertEqual(len(nets), 1)
        payments = (ROOT / "doc/fond-a-holding.md").read_text(encoding="utf-8")
        for row in scenarios("holding")[:2]:
            hana = row["osoby"]["hana"]
            verify(payments, row["nazev"], hana["hrubePodily"], hana["srazka"], hana["vyplaty"],
                   row["firmy"]["most"]["nerozdeleno"])
        # Fond ukazuje i README. Castky podle mesice plati pro obe poradi prijemcu.
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for row in scenarios("fond"):
            for transfer in row["prevody"]:
                month = {"zari": "Září", "listopad": "Listopad"}[transfer["id"]]
                verify(payments, month, *(transfer[k] for k in ("zeZisku", "zMajetku", "srazka", "ciste")))
                verify(readme, month, *(transfer[k] for k in ("zeZisku", "srazka", "ciste")))
            first, second = row["prevody"]
            self.assertEqual(first["hrube"], second["hrube"])
            for sentence in (f"vyplatit po {money(first['hrube'])}, jednomu v září", f"rozdělit {money(first['ziskPred'])}, zbytek",
                             f"až v listopadu, má o {money(second['ciste'] - first['ciste'])} víc."):
                self.assertIn(sentence, readme)

    def test_year_parameters(self):
        """Prehledy hodnot podle roku se porovnaji s konstantami modelu."""
        def rows(name, heading):
            text = (ROOT / "doc" / name).read_text(encoding="utf-8").partition(f"## {heading}\n")[2].partition("\n## ")[0]
            cells = [re.sub(r"\[([^]]+)]\([^)]+\)", r"\1", line).strip("| ").split(" | ")
                     for line in text.splitlines() if line.startswith("| ")]
            return {row[0]: row[1:] for row in cells[2:]}

        def rates(values):
            *first, last = map(str, values)
            return f"{', '.join(first)} a {last} %"

        code = """import CzLaw
open CzLaw CzLaw.Zdp CzLaw.Zdp.Dpfo CzLaw.SocialniPojistne CzLaw.DanovyRad.Deadlines
def child (p : Params) (older : Nat) : Int := childrenBenefit (kidsFrom older [false]) p.superGross
def advance (p : Params) : Int := match PausalniRezim.monthlyByYear p.wageYear .first with
  | .ok parts => parts.total | .error _ => 0
#eval IO.println s!"{Params.all.map fun p => ([p.averageWage, p.minimumWage, rateThreshold p, taxpayerCredit p,
  child p 1, child p 2, p.giftMaxPct, otherIncomeExemptLimit p.period, occasionalGiftLimit p.period, p.filingLimit,
  p.employeeLimit, (10 * Zamestnanec.employeeRate p.period).num, agreementThreshold p, wageThreshold p,
  Osvc.annualDecisiveAmount p, Osvc.baseSharePct p.wageYear, Osvc.mainMinimumPct p.wageYear, advance p,
  Dppo.corporateRate p.period] : List Int)}"
#eval IO.println s!"{Params.all.map fun p => Dph.Tuzemsko.rates (dayOf p.year 7 1)}"
#eval IO.println s!"{Params.all.map fun p => [1, 12].map (Dph.Registrace.rollingLimit p.year)}"
"""
        output = self.execute(["lake", "env", "lean", "--stdin"], code, cwd=MODEL)
        years, vat, turnover = map(json.loads, output.splitlines())
        percent = {"Nejvyšší odpočet darů ze základu", "Důchodový základ OSVČ z dílčího základu § 7",
                   "Důchodové minimum hlavní OSVČ z průměrné mzdy", "Sazba daně firmy"}
        table = rows("hranice-modelu.md", "Parametry jednotlivých let")
        self.assertEqual(len(table), len(years[0]) + 1)
        for (label, cells), values in zip(table.items(), zip(*years)):
            shown = [f"{value} %" if label in percent else money(value) for value in values]
            if label == "Roční hranice vyšší sazby DPFO":
                shown[0] = "solidární zvýšení nad " + shown[0]
            elif label == "Sociální pojistné zaměstnance":
                shown = [f"{value // 10},{value % 10} %" for value in values]
            elif label == "Měsíční hranice účasti u DPP":
                shown[:5] = ["nad " + value for value in shown[:5]]
            elif label.startswith("Paušální záloha"):
                shown[0] = "nevznikla"
            self.assertEqual(cells, shown, label)
        self.assertEqual(table["Sazby DPH"], [rates(values) for values in vat])
        limits = [money(old) if old == new else f"Do října {money(old)}, od listopadu {money(new)}" for old, new in turnover]
        self.assertEqual(rows("dph.md", "Obrat v letech 2020 až 2024"), {
            str(2020 + n): [f"`obrat{2019 + n}`", limits[n], rates(vat[n])] for n in range(5)})

    def test_payroll_table(self):
        article = (ROOT / "doc/vstup/prijmy.md").read_text(encoding="utf-8")
        output = self.execute([ROOT / "alenka", "spocitej", "examples/scenare/prace.md", "--json"])
        same, different = json.loads(output)["varianty"]
        for label, variant in (("U stejného plátce", same), ("U dvou plátců", different)):
            # Platce 1 vyplaci beznou mzdu, ostatni dohody.
            slips = [p for p in variant["prace"]["vyplaty"] if p["platce"] != 1]
            premium = sum(p["socialniZamestnance"] + p["zdravotniZamestnance"] for p in slips)
            pay = sum(p["ciste"] for p in slips)
            cost = sum(p["naklad"] for p in slips)
            self.assertIn(f"| {label} | {money(premium)} | {money(pay)} | {money(cost)} |", article)
        difference = same["castky"]["tokPoOdvodech"] - different["castky"]["tokPoOdvodech"]
        self.assertIn(f"o {money(difference)} méně", article)

    def test_settlement_table(self):
        article = (ROOT / "doc/vstup/platby.md").read_text(encoding="utf-8")
        output = self.execute([ROOT / "alenka", "spocitej", "examples/scenare/zuctovani.md", "--json"])
        for row in json.loads(output)["varianty"]:
            cells = (row["rocniZuctovani"]["vyplaceno"], row["castky"]["danPoBonusu"], row["castky"]["tokPoOdvodech"])
            line = " | ".join([row["nazev"], *(money(n).replace("-", "−") for n in cells)])
            self.assertIn(f"| {line} |", article)

    def test_premium_discount_table(self):
        article = (ROOT / "doc/vstup/prijmy.md").read_text(encoding="utf-8")
        output = self.execute([ROOT / "alenka", "spocitej", "examples/scenare/slevy.md", "--json"])
        for row in json.loads(output)["varianty"]:
            def total(key):
                return sum(slip.get(key, 0) for slip in row["prace"]["vyplaty"])
            cells = map(total, ("slevaZamestnance", "ciste", "slevaZamestnavatele", "naklad"))
            self.assertIn(f"| {row['nazev']} | " + " | ".join(map(money, cells)) + " |", article)

    def test_hazardous_work_table(self):
        article = (ROOT / "doc/vstup/prijmy.md").read_text(encoding="utf-8")
        output = self.execute([ROOT / "alenka", "spocitej", "examples/scenare/rizikova-prace.md", "--json"])
        rows = json.loads(output)["varianty"]
        net = {row["prace"]["zamestnavatele"][0]["ciste"] for row in rows}
        self.assertEqual(len(net), 1)
        for row in rows:
            employer, = row["prace"]["zamestnavatele"]
            premium = sum(slip["socialniZamestnavatele"] - rows[0]["prace"]["vyplaty"][0]["socialniZamestnavatele"] for slip in row["prace"]["vyplaty"])
            cells = premium, employer.get("prispevekNaSporeni", 0), employer["naklad"]
            self.assertIn(f"| {row['nazev']} | " + " | ".join(map(money, cells)) + " |", article)

    def test_vat_table(self):
        article = (ROOT / "doc/dph.md").read_text(encoding="utf-8")
        output = self.execute([ROOT / "alenka", "dph", "examples/scenare/dph.md", "--json"])
        first, second = json.loads(output)["varianty"]
        for label, variant in (("Zachovám koncovou cenu", first), ("Zachovám cenu bez daně", second)):
            cash = variant["penize"]
            june = variant["priznani"][0]
            values = cash["fakturace"], june["vystup"], june["odpocet"], cash["odvedeno"], cash["tok"]
            self.assertIn(f"| {label} | " + " | ".join(map(amount, values)) + " |", article)

    def test_company_settlement(self):
        company = json.loads(self.execute([MODEL_BIN, "dppo", "examples/dppo.json"]))
        settlement = company["vyuctovani"]
        self.assertEqual(settlement["lhuta"]["den"], "2027-08-02")
        article = (ROOT / "doc/dppo.md").read_text(encoding="utf-8")
        for value in (company["zaklad"], company["dan"], settlement["doplatek"]):
            self.assertIn(money(value), article)
        self.assertIn("2. srpna 2027", article)

    def test_parser(self):
        prose = "Text\n[Dva\nřádky](a.md) a [další](b.md)\n\n[Začátek\n```\n[Kód](c.md)\n```\nkonec](d.md)"
        self.assertEqual(list(links(prose)), [(2, "a.md"), (3, "b.md")])
        path = ROOT / "doc/README.md"
        check_link(path, "vstup.md#doklad-v-json")
        check_link(path, "vstup.md#v%C3%BDchoz%C3%AD-hodnoty")
        for link in ("#neexistuje", "chybi.md", "vstup.md#L999999", "../.."):
            with self.assertRaises(ValueError):
                check_link(path, link)
        self.assertEqual(example_command('./alenka otazky examples/denik/2026/plan.md --varianta "Čekám na dar"')[-1],
                         "Čekám na dar")
        for command in ("rm -rf .", "./alenka spocitej /tmp/test.md", "./alenka spocitej examples/scenare/a.md; id",
                        "./alenka dph ../vlastni.md --formy", "lake exe alenka-model dppo ../vlastni.json",
                        './alenka otazky examples/denik/2026/plan.md --varianta "$(id)"',
                        "python3 -B tools/goal_seek.py ../vlastni.md --cil 100",
                        "python3 -B tools/other.py examples/scenare/osvc.md"):
            with self.assertRaises(ValueError):
                example_command(command)
        self.assertEqual(list(blocks("````markdown\n```alenka\n```\n````")),
                         [(1, "markdown", "```alenka\n```")])
        with self.assertRaises(ValueError):
            list(blocks("~~~alenka\nrok 2026"))


if __name__ == "__main__":
    unittest.main()
