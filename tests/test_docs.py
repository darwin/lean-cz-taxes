#!/usr/bin/env python3
"""Mistni odkazy a oznacene spustitelne ukazky v projektove dokumentaci."""

import argparse
from functools import lru_cache
from itertools import groupby
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

import command_reference
from e2e_index import E2E, render
from fixtures import ROOT
from fixtures.console import TerminalCase
from fixtures.markdown import blocks, scenario_documents

from check_markdown import documents
from model_cli import DPFO
from report import money
from reserves import amount
from scenario_cli import command_parser
from scenario_init import TEMPLATES
from scenario_reader import SUPPORTED_VERSIONS

# Podporovane jsou odkazy Markdownu v textu, ATX nadpisy a pojmenovane kotvy.
LINK = re.compile(r'\[[^\]]*\]\((<[^>]+>|(?:[^()\s]|\([^)]*\))+)(?:\s+"[^"]*")?\)')
ANCHOR = re.compile(r'<a\s+(?:name|id)="([^"]+)"')
MARKER = re.compile(r"<!-- overit(?:: (\w+))? -->")


def links(text):
    """Popisek odkazu muze pokracovat na dalsim radku tehoz odstavce."""
    for prose, lines in groupby(blocks(text), lambda row: row[1] is None and bool(row[2].strip())):
        if not prose:
            continue
        rows = list(lines)
        paragraph = "\n".join(line for _, _, line in rows)
        for match in LINK.finditer(paragraph):
            yield rows[paragraph.count("\n", 0, match.start())][0], match[1]


@lru_cache(maxsize=None)
def anchors(path):
    names = set()
    for _, tag, line in blocks(path.read_text(encoding="utf-8")):
        if tag is not None:
            continue
        names.update(ANCHOR.findall(line))
        heading = re.match(r"^#{1,6}\s+(.+)", line)
        if heading:
            title = LINK.sub(lambda m: m[0][1:m[0].index("]")], heading[1]).strip()
            base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            name = base
            index = 0
            while name in names:
                index += 1
                name = f"{base}-{index}"
            names.add(name)
    return names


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
    elif fragment not in anchors(target):
        raise ValueError("Chybí kotva")


def example_command(line):
    """Nikdy nespousti uzivatelsky shell. Povoleny je jen vycet mistnich prikazu nad priklady."""
    if model := re.fullmatch(r"lake exe dpfo (dppo|dph) (examples/\1\.json)", line):
        return [DPFO, *model.groups()]
    if line == "python3 -B tools/payment_calendar.py examples/dppo.json --dppo":
        return [sys.executable, *line.split()[1:]]
    if re.fullmatch(r"\./cz-tax dph examples/scenare/[\w-]+\.md( --formy)?( --json)?", line):
        return [ROOT / "cz-tax", *shlex.split(line)[1:]]
    if re.fullmatch(r"\./cz-tax katalog(?: [A-Za-z][A-Za-z0-9_]*(?: [A-Za-z][A-Za-z0-9_.]*)?)?( --json)?", line):
        return [ROOT / "cz-tax", *shlex.split(line)[1:]]
    if re.fullmatch(r"\./cz-tax init (--list|--sablona [a-z]+ --rok [0-9]{4})( --json)?", line):
        return [ROOT / "cz-tax", *shlex.split(line)[1:]]
    if re.fullmatch(r"\./cz-tax (pending|check|compile|show|diff|run|years|report|epo guide|kontrakty) "
                    r"(examples/scenare/[\w-]+|doc/(halere|vystup)"
                    r"|examples/denik/(vyhled|2025/skutecnost|2026/plan))\.md"
                    r'( --ready| --varianta "[\w -]+")?'
                    r"( --ucel (dan|dan-celkem|odvody|tok|doplatek|duchodove|zdravotni))?( --strict)?( --json)?"
                    r"( --(detail|no-color|no-progress|plain|vety))?", line):
        return [ROOT / "cz-tax", *shlex.split(line)[1:]]
    if line in {
            "./cz-tax vyklady examples/scenare/kontrakty.md --ucel dan --obe-korekce --strict",
            "./cz-tax vyklady examples/scenare/kontrakty.md --ucel dan --vety",
            "./cz-tax vyklady examples/scenare/prirazeni.md --ucel dan --strict",
            "./cz-tax diff examples/scenare/premie.md --vyklady --ucel dan --obe-korekce --strict",
            "./cz-tax report examples/scenare/premie.md --vyklady --ucel dan --html",
            "./cz-tax vyklady examples/scenare/vyklady.md --ucel dan --strict --obe-korekce",
            "./cz-tax vyklady examples/scenare/zapocet.md --ucel dan --strict --obe-korekce",
            './cz-tax vyklady examples/scenare/vyplata.md --pruzkum "Výplata" --obe-korekce --strict',
            "./cz-tax report examples/scenare/vyklady.md --vyklady --ucel dan --obe-korekce --html",
            "./cz-tax diff examples/scenare/dite.md --subjekt rodina --ucel dan --strict",
            './cz-tax run examples/scenare/uroky.md --pruzkum "Rozdělení v rodině" --json',
            './cz-tax diff examples/scenare/spolecnik.md --varianta "Vyšší mzda od července" --subjekt atelier',
            './cz-tax diff examples/scenare/spolecnik.md --varianta "Navíc živnost, skutečné výdaje" --subjekt jan --ucel tok --strict',
            "./cz-tax diff examples/scenare/rodinna-firma.md --subjekt rodina --ucel vyplaty --strict",
            "./cz-tax diff examples/scenare/fond.md --subjekt hana --ucel vyplaty --detail",
            "./cz-tax diff examples/scenare/holding.md --subjekt hana --ucel vyplaty",
            "./cz-tax run examples/scenare/holding.md --subjekt most --subjekt atelier --subjekt dilna --ucel vyplaty",
            './cz-tax run examples/scenare/holding.md --varianta "Včetně účetnictví Mostu" --subjekt most --ucel dppo --strict',
            "./cz-tax run examples/scenare/fond-a-holding.md --subjekt studium --subjekt hana --ucel vyplaty"}:
        return [ROOT / "cz-tax", *shlex.split(line)[1:]]
    if re.fullmatch(r"python3 -B tools/(sensitivity|goal_seek|income_profile)\.py "
                    r"examples/scenare/[\w-]+\.md(?: --[a-z-]+ [\w.]+)*", line):
        return [sys.executable, *line.split()[1:]]
    raise ValueError(f"Nepovolený příkaz v ukázce {line!r}")


class DocumentationTests(TerminalCase):
    def execute(self, args, stdin=None):
        result = subprocess.run(args, cwd=ROOT, input=stdin, text=True, encoding="utf-8",
                                capture_output=True, timeout=90)
        self.assertEqual(result.returncode, 0, f"{args}\n{result.stderr}\n{result.stdout[:400]}")
        return result.stdout

    def scenario(self, text, command="check", *args):
        # Vzdy soukroma kopie. Neni treba zapisovat do adresare ukazek.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scenar.md"
            path.write_text(text, encoding="utf-8")
            return self.execute([ROOT / "cz-tax", command, path, *args])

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
                else:
                    continue
                for snippet in snippets:
                    if not snippet.startswith("./cz-tax "):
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

    def test_template_index(self):
        page = (ROOT / "doc/podklady.md").read_text(encoding="utf-8")
        documented = set(re.findall(r"\(\.\./examples/sablony/(\w+)\.md\)", page))
        self.assertEqual(documented, set(TEMPLATES))
        self.assertEqual({p.stem for p in (ROOT / "examples/sablony").glob("*.md")}, set(TEMPLATES))

    def test_command_reference(self):
        self.assertEqual(command_reference.PAGE.read_text(encoding="utf-8"), command_reference.render(),
                         "Spusťte just cli-reference a zkontrolujte rozdíly v doc/prikazy.md.")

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

    def test_adr_index(self):
        folder = ROOT / "adrs"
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
            heading = re.match(rf"# ADR {number} – (.+)\n\nDatum: {date} · Status: ", text)
            self.assertIsNotNone(heading, path.name)
            expected.append(f"| {number} | {date} | [{heading[1]}]({path.name}) |")
        self.assertEqual([line for line in index.splitlines() if re.match(r"\| [0-9]", line)], expected)

    def test_example_versions(self):
        headers = {f"verze {version}" for version in SUPPORTED_VERSIONS}
        for _, path in scenario_documents():
            text = path.read_text(encoding="utf-8")
            lines = (line.split("#", 1)[0].strip() for _, lang, body in blocks(text)
                     if lang == "dane" for line in body.splitlines())
            first = next(filter(bool, lines), None)
            if first:
                self.assertIn(first, headers, str(path))

    def test_tools_index(self):
        folder = ROOT / "tools"
        self.check_index(folder, (p for p in folder.iterdir() if p.suffix in {".py", ".lean", ".js", ".css", ".html"}))

    def test_suite_index(self):
        folder = ROOT / "tests"
        self.check_index(folder, folder.rglob("*.py"))

    def test_e2e_index(self):
        self.assertEqual((E2E / "README.md").read_text(encoding="utf-8"), render(), "Spusťte just e2e-index")

    def test_cztax_index(self):
        folder = ROOT / "CzTax"
        self.check_index(folder, folder.rglob("*.lean"))

    def json_example(self, command, body):
        data = json.loads(body)
        if command == "dobropis":
            evidence = json.loads((ROOT / "examples/dph.json").read_text(encoding="utf-8"))
            evidence["opravy"] = [data]
            credit, = json.loads(self.execute([DPFO, "dph", "-"], json.dumps(evidence)))["opravy"]
            self.assertEqual((credit["zaklad"], credit["dan"]), (-1000, -210))
            self.assertEqual(credit["obdobiDodavatele"]["do"], "2026-05-31")
            self.assertEqual(credit["obdobiOdberatele"]["do"], "2026-04-30")
        elif command == "dph" and "plneni" in data:
            self.assertIn("2026-09-11", self.execute([DPFO, command, "-"], body))
        elif command in (None, "sro", "terminy", "dph", "dppo", "propojene"):
            json.loads(self.execute([DPFO, command or "--data", "-"], body))
        else:
            self.assertIn(command, {"estimate", "years", "share_lots", "household", "legal_form", "flat_regime"})
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "vstup.json"
                path.write_text(body, encoding="utf-8")
                self.execute([sys.executable, "-B", ROOT / "tools" / f"{command}.py", path])

    def command_example(self, line, check, text):
        output = self.execute(example_command(line))
        if line == "./cz-tax check examples/scenare/spolecnik.md --json":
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

    def test_examples(self):
        checked = set()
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
                                self.command_example(line, command, text)
                                checked.add(command or line)
                    elif lang == "json":
                        self.json_example(command, body)
                    elif lang in ("markdown", "dane"):
                        self.scenario(body if lang == "markdown" else f"```dane\n{body}\n```")
                    elif lang == "lean":
                        output = self.execute(["lake", "env", "lean", "--stdin"], body)
                        if path == ROOT / "CzLaw/README.md":
                            self.assertIn("783", output.splitlines())
                    else:
                        self.fail(f"Za značkou overit chybí podporovaný blok")
                    checked.add(lang)
                pending = None
            self.assertIsNone(pending, str(path))
        self.assertTrue({"bash", "json", "dane", "markdown", "lean", "cil", "skok"} <= checked)

    def test_readme_sample_matches_scenario(self):
        """Ukazka zmeny i vysledek v README pochazeji z publikovaneho scenare."""
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        scenario = ROOT / "examples/scenare/osvc.md"
        self.assertIn(readme.split("```dane\n", 1)[1].split("```", 1)[0], scenario.read_text(encoding="utf-8"))
        sample = readme.split("<!-- vysledek: osvc -->\n```text\n", 1)[1].split("```", 1)[0]
        output, _ = self.tty("diff", scenario, "--no-color")
        self.assertEqual(output.split("\n\n")[1] + "\n", sample)
        self.assertIn("+31 896", sample)

    def test_quick_start(self):
        text = (ROOT / "doc/rychly-start.md").read_text(encoding="utf-8")
        extra = text.split("<!-- pridat: examples/scenare/osvc.md -->\n````markdown\n")[1].split("````")[0]
        expected = text.split("<!-- vysledek: zakazka -->\n```text\n")[1].split("```")[0]
        base = (ROOT / "examples/scenare/osvc.md").read_text(encoding="utf-8")
        path = self.root / "plan.md"
        path.write_text(base + "\n" + extra, encoding="utf-8")
        result, _ = self.tty("diff", path, "--no-color")
        self.assertEqual(result.split("\n\n")[1] + "\n", expected)
        self.assertIn("+130 294", expected)

    def test_gift_settlement(self):
        page = (ROOT / "doc/tahak.md").read_text(encoding="utf-8")
        example, = [body for _, lang, body in blocks(page) if lang == "markdown"]
        options = ("--ucel", "doplatek", "--strict", "--json")
        variants = json.loads(self.scenario(example, "run", *options))["varianty"]
        before, after = (v["platby"]["doplatekDane"] for v in variants)
        change, = json.loads(self.scenario(example, "diff", *options))
        delta = change["rozdily"][0]["doplatekDane"]
        self.assertLess(after, before)
        self.assertLess(before, 0)
        self.assertEqual(delta, after - before)
        self.assertIn(f"Bez daru vychází přeplatek **{money(-before)}**", page)
        self.assertIn(f"s darem **{money(-after)}**", page)
        self.assertIn(f"změna salda o **−{money(-delta)}**", page)

    def test_article_results(self):
        def annual(page):
            data = self.execute([ROOT / "cz-tax", "run", f"doc/{page}.md", "--json"])
            return json.loads(data)["varianty"]

        a, b = annual("vystup")
        self.assertEqual([v["castky"]["danPoBonusu"] for v in (a, b)], [59160, 59160])
        self.assertEqual([v["platby"]["doplatekDane"] for v in (a, b)], [None, -840])
        corrected, = annual("halere")
        self.assertEqual(corrected["korekce"][0]["id"], "formular.vydaje-7")
        clean = (ROOT / "doc/halere.md").read_text(encoding="utf-8").replace(
            "rok 2025\n", 'rok 2025\nkorekce = "zadne"\n')
        original, = json.loads(self.scenario(clean, "run", "--json"))["varianty"]
        self.assertEqual([v["castky"]["duchodove"] for v in (original, corrected)], [0, 17948])

    def test_linked_tables(self):
        def scenarios(name):
            output = self.execute([ROOT / "cz-tax", "show", f"examples/scenare/{name}.md", "--json"])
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
        for row in scenarios("spolecnik")[:5]:
            jan = row["osoby"]["jan"]
            others = sum(company["ostatnimHrube"] for company in row["firmy"].values())
            verify(family, row["nazev"], jan["vyplaty"], others, jan["tokPoOdvodech"])
        payments = (ROOT / "doc/fond-a-holding.md").read_text(encoding="utf-8")
        for row in scenarios("holding")[:2]:
            hana = row["osoby"]["hana"]
            verify(payments, row["nazev"], hana["hrubePodily"], hana["srazka"], hana["vyplaty"],
                   row["firmy"]["most"]["nerozdeleno"])
        for transfer in scenarios("fond")[0]["prevody"]:
            verify(payments, {"zari": "Září", "listopad": "Listopad"}[transfer["id"]],
                   *(transfer[k] for k in ("zeZisku", "zMajetku", "srazka", "ciste")))

    def test_payroll_table(self):
        article = (ROOT / "doc/rozvoj.md").read_text(encoding="utf-8")
        output = self.execute([ROOT / "cz-tax", "run", "examples/scenare/prace.md", "--json"])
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

    def test_vat_table(self):
        article = (ROOT / "doc/dph.md").read_text(encoding="utf-8")
        output = self.execute([ROOT / "cz-tax", "dph", "examples/scenare/dph.md", "--json"])
        first, second = json.loads(output)["varianty"]
        for label, variant in (("Zachovám koncovou cenu", first), ("Zachovám cenu bez daně", second)):
            cash = variant["penize"]
            june = variant["priznani"][0]
            values = cash["fakturace"], june["vystup"], june["odpocet"], cash["odvedeno"], cash["tok"]
            self.assertIn(f"| {label} | " + " | ".join(map(amount, values)) + " |", article)

    def test_company_settlement(self):
        company = json.loads(self.execute([DPFO, "dppo", "examples/dppo.json"]))
        settlement = company["vyuctovani"]
        self.assertEqual(settlement["lhuta"]["den"], "2027-08-02")
        for page in ("dppo", "rozvoj"):
            article = (ROOT / f"doc/{page}.md").read_text(encoding="utf-8")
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
        self.assertEqual(example_command('./cz-tax pending examples/denik/2026/plan.md --varianta "Čekám na dar"')[-1],
                         "Čekám na dar")
        for command in ("rm -rf .", "./cz-tax run /tmp/test.md", "./cz-tax run examples/scenare/a.md; id",
                        "./cz-tax dph ../vlastni.md --formy", "lake exe dpfo dppo ../vlastni.json",
                        './cz-tax pending examples/denik/2026/plan.md --varianta "$(id)"',
                        "python3 -B tools/goal_seek.py ../vlastni.md --cil 100",
                        "python3 -B tools/other.py examples/scenare/osvc.md"):
            with self.assertRaises(ValueError):
                example_command(command)
        self.assertEqual(list(blocks("````markdown\n```dane\n```\n````")),
                         [(1, "markdown", "```dane\n```")])
        with self.assertRaises(ValueError):
            list(blocks("~~~dane\nrok 2026"))


if __name__ == "__main__":
    unittest.main()
