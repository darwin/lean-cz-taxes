#!/usr/bin/env python3
"""Shoda zapisu scenaru, primeho JSON, rozbaleni a puvodu udaju."""

from copy import deepcopy
from decimal import Decimal
import json
import subprocess
import sys
import unittest

from fixtures import ROOT
from fixtures.names import (CSV_INPUT, CZECH, FUTURES, MARKDOWN, OLD, STATEMENT, SURVEY, ambiguous_inputs,
                            collisions, linked_april, preferred_inputs, spellings)
from fixtures.scenario import EXAMPLES, ScenarioCase
from model_cli import MODEL_BIN, money_json, read_input, run_model
from scenario_names import input_names
from scenario_reader import ScenarioError
from scenarios import compile_document
import snapshots
import years


class NameTests(ScenarioCase):
    def test_example_json(self):
        for path in (ROOT / "examples").glob("*.json"):
            with self.subTest(path=path):
                raw = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
                self.assertEqual(input_names(input_names(raw), czech=True), raw)
                for entry in raw if isinstance(raw, list) else [raw]:
                    self.assertNotEqual(entry.get("krokMzdy"), "auto")

    def test_example_spelling(self):
        old = 'rok 2026\nvarianta broker\n  '
        for field in ("broker.zaklad = obecny", "investicniVypis.kontrakty.put.nastroj = put",
                      'volbaVykladu.seskupeni = "derivatives.grouping.joint"', "osobni.deti = [false, true]",
                      "osobni.deti: ne true", "osobni.deti = [2xfalse]"):
            with self.subTest(field=field), self.assertRaises(AssertionError), preferred_inputs(self):
                compile_document(self.write(old + field), pending=True)
        (self.root / "broker.csv").write_text(FUTURES, encoding="utf-8")
        with self.assertRaises(AssertionError), preferred_inputs(self):
            compile_document(self.write(old + 'investicniVypis.kontrakty = csv broker.csv'), pending=True)
        with preferred_inputs(self):
            compile_document(self.write(old + 'osobni.deti = [{"poradi":1,"ztpp":false}] zdroj "true"'), pending=True)
            compile_document(self.write(SURVEY.replace("broker:", "investicniVypis:")
                                         .replace("broker.broker.", "broker.investicniVypis.")), pending=True)

    def test_existing_input(self):
        path = self.write(MARKDOWN)
        self.assertEqual(self.cli("preloz", path), money_json(OLD) + "\n")
        rows = run_model(OLD)["varianty"]
        self.assertEqual([r["castky"]["danPoBonusu"] for r in rows], [59163, 59160])
        self.assertEqual(rows[0]["broker"]["soucty"][0],
                         {"prijemKc": 50000, "danKc": 7500, "stat": "A", "udalosti": ["call"]})
        self.assertNotIn("broker", rows[1])

    def test_existing_csv(self):
        (self.root / "broker.csv").write_text(FUTURES, encoding="utf-8")
        path = self.write(CSV_INPUT)
        data = json.loads(self.cli("preloz", path))
        row, = run_model(data)["varianty"]
        self.assertEqual(row["pouziteVyklady"][0]["id"], "derivatives.contracts.mechanism")
        position, = json.loads(self.cli("kontrakty", path, "--json"))["varianty"]
        self.assertEqual(position["celkem"], -40000)
        origin = position["puvod"]["broker.kontrakty.den.nastroj"]
        self.assertEqual((origin["soubor"], origin["radek"], origin["sloupec"]), ("broker.csv", 3, 3))

    def test_dictionary(self):
        for raw, expected in spellings():
            context = {}
            if "udaje" in raw[0]:
                people = {key: {"druh": "osoba"} for key in raw[0]["udaje"]}
                context = dict(druh="propojeny", subjekty=people)
            source = dict(varianty=deepcopy(raw), **context)
            internal = input_names(source)
            self.assertEqual(source["varianty"], raw)
            self.assertEqual(internal["varianty"], expected)
            self.assertEqual(input_names(internal), internal)
            self.assertEqual(input_names(internal, czech=True), source)
        # Zadne z novych jmen neni globalne vyhrazeny klic nebo hodnota.
        untouched = {"varianty": [dict(tokZVypisu="podleVypisu", nazev="call", krokMzdy="automaticky",
                                      volbaVykladu=dict(seskupeni="podlePlneni", kontrakty="spolecne"),
                                      broker=dict(udalosti={"put": dict(nastroj="kupniOpce")}))]}
        self.assertEqual(input_names(untouched), untouched)
        data = linked_april()
        data["subjekty"]["broker"]["druh"] = "firma"
        self.assertEqual(input_names(data), data)

    def test_collisions(self):
        for data, key in collisions():
            with self.assertRaises(ValueError) as error:
                input_names(data)
            self.assertIn(f"$.varianty[1].{key}", str(error.exception))
            self.assertIn("označují totéž", str(error.exception))
        for data, key, old in ambiguous_inputs():
            with self.assertRaises(ValueError) as error:
                input_names(data)
            self.assertIn(f"$.varianty[3].{key}", str(error.exception))
            self.assertIn(f'"{old}": null', str(error.exception))
            data["varianty"][-1]["zaklad"] = "B"
            self.assertEqual(input_names(input_names(data)), input_names(data))
        self.assertEqual(input_names({"rok": 2026, "varianty": [CZECH["varianty"][0], OLD["varianty"][1]]}), OLD)

    def test_markdown_and_paths(self):
        for code in (MARKDOWN.replace("broker", "investicniVypis"),
                     MARKDOWN.replace("odeber broker", "odeber investicniVypis"),
                     MARKDOWN.replace("broker:", "investicniVypis:")):
            path = self.write(code)
            self.assertEqual(self.cli("preloz", path), money_json(OLD) + "\n")
        ledgers = ("broker", "investicniVypis")
        for a, b in (ledgers, ledgers[::-1]):
            self.write(f'{a}.zaklad = obecny', "zdroj.md")
            start = "rok 2026\nvarianta A\npouzij zdroj.md\n"
            code = start + f"{b}.metodaKurzu = jednotny\nvarianta B z A\nodeber {b}.zaklad"
            doc = compile_document(self.write(code))
            self.assertEqual(doc.data["varianty"][1]["broker"], {"zaklad": None})
            self.assertEqual(set(doc.sections[1].sources), {"broker.metodaKurzu"})
            for field in (f"{b}.zaklad = obecny", b + " = {}"):
                with self.assertRaises(ScenarioError) as issue:
                    compile_document(self.write(start + field))
                for text in ("Kolize", "zdroj.md:4", "plán.md:7", "investicniVypis"):
                    self.assertIn(text, str(issue.exception))
        code = 'rok 2026\nvarianta A\ninvesticniVypis.metodaKurzu = neznamy'
        err, = json.loads(self.cli("over", self.write(code), "--json", error=True))["chyby"]
        self.assertEqual(err["pole"], "$.varianty[0].broker.metodaKurzu")
        self.assertEqual(err["zadano"], "investicniVypis.metodaKurzu")
        self.assertEqual((err["radek"], err["sloupec"]), (6, 1))

    def test_inline_objects(self):
        amount = "0.00000000000000000001"
        entry = '{"call":{"nastroj":"kupniOpce","kontrakt":"future","pravidla":"futures","castka":' + amount + '}}'
        group = "investicniVypis"
        contract = dict(nastroj="call", kontrakt="future", pravidla="futures", castka=Decimal(amount))
        for line in (group + '.kontrakty = ' + entry, group + ' = {"kontrakty":' + entry + '}'):
            doc = compile_document(self.write('rok 2026\nvarianta A\n' + line +
                                              '\nvolbaVykladu = {"kontrakty":"podlePlneni"}'))
            row, = doc.data["varianty"]
            self.assertEqual(row["broker"]["kontrakty"]["call"], contract)
            self.assertEqual(row["volbaVykladu"]["kontrakty"], "derivatives.contracts.mechanism")
        start = 'rok 2026\nosoba investicniVypis "Katka"\nvarianta A\ninvesticniVypis = '
        doc = compile_document(self.write(start + '{"investicniVypis":{"zaklad":"obecny"},"tokZVypisu":"podleVypisu"}'))
        self.assertEqual(doc.data["varianty"][0]["udaje"]["investicniVypis"],
                         dict(broker=dict(zaklad="obecny"), tokBrokera="podleVypisu"))
        with self.assertRaisesRegex(ScenarioError, "označují totéž"):
            compile_document(self.write(start + '{"investicniVypis":{},"broker":{}}'))

    def check_model_paths(self, path, group, suffixes, *, owner=""):
        issues = json.loads(self.cli("over", path, "--json", error=True))["chyby"]
        text = self.cli("over", path, error=True)
        prefix = "$.varianty[0]." + ("udaje." + owner if owner else "")
        self.assertEqual([e["pole"] for e in issues], [prefix + "broker." + s for s in suffixes])
        for issue, suffix in zip(issues, suffixes):
            written = owner + group + "." + suffix
            if group == "broker":
                self.assertNotIn("zadano", issue)
            else:
                self.assertEqual(issue["zadano"], written)
                self.assertIn(written, issue["zprava"])
            start = written.rfind(".") + 1
            self.assertIn(written + "\n" + " " * start + "^" * (len(written) - start), text)
        return issues

    def test_missing_model_fields(self):
        simple = "rok 2026\nvarianta A\nzamestnani = 600000\n"
        example = (EXAMPLES / "srazky.md").read_text(encoding="utf-8").split("```alenka\n")[1]
        for table in ("rekapitulace/dividendy.csv", "srazky/pohyby.csv", "srazky/mezisoucty.csv"):
            (self.root / table).parent.mkdir(exist_ok=True)
            (self.root / table).write_bytes((EXAMPLES / table).read_bytes())
        missing = ("posouzeni.srazkaNahrady", "posouzeni.srazkaUroku", "posouzeni.urok")
        ledger = MARKDOWN.replace("      kurz = 25\n", "")
        for group in ("broker", "investicniVypis"):
            with self.subTest(group=group):
                path = self.write(simple + group + ".metodaKurzu = jednotny")
                issue, = self.check_model_paths(path, group, ["udalosti"])
                self.assertEqual(issue["radek"], 7)
                code = example.split("    investicniVypis.posouzeni.srazkaNahrady")[0].replace("investicniVypis", group)
                issues = self.check_model_paths(self.write(code), group, missing)
                self.assertEqual({e["radek"] for e in issues}, {3 + len(code.splitlines())})
                self.check_model_paths(self.write(ledger.replace("broker", group)), group, ["udalosti.call.kurz"])
        code = ledger.split('varianta "Bez')[0].replace("broker", "investicniVypis")
        code = code.replace("varianta Duben", 'osoba broker "Jana"') + "varianta Duben"
        self.check_model_paths(self.write(code), "investicniVypis", ["udalosti.call.kurz"], owner="broker.")

    def test_subject_diagnostics(self):
        owner = "investicniVypis"
        intro = f'rok 2026\nosoba {owner} "Katka"\nvarianta A\n{owner} = '
        for group in ("broker", "investicniVypis"):
            raw = {group: dict(metodaKurzu="chyba"), "tokZVypisu": "podleVypisu"}
            code = intro + money_json(raw)
            path = self.write(code)
            error, = json.loads(self.cli("over", path, "--json", error=True))["chyby"]
            self.assertEqual(error["pole"], f"$.varianty[0].udaje.{owner}.broker.metodaKurzu")
            self.assertEqual(error.get("zadano"), None if group == "broker" else f"{owner}.{group}.metodaKurzu")
            code = f'rok 2026\nfirma a "Firma A"\nvarianta A\na.{group}.metodaKurzu = jednotny\nvarianta B z A'
            path = self.write(code)
            error, = json.loads(self.cli("over", path, "--varianta", "B", "--json", error=True))["chyby"]
            self.assertIn("neznámý klíč", error["zprava"])
            self.assertEqual(error["radek"], 7)
            self.assertEqual(error.get("zadano"), None if group == "broker" else "a." + group)

    def test_missing_csv_column(self):
        rows = [line.split(";") for line in FUTURES.splitlines()]
        column = rows[0].index("kurz")
        table = self.root / "broker.csv"
        table.write_text("\n".join(";".join(row[:column] + row[column + 1:]) for row in rows), encoding="utf-8")
        for group in ("broker", "investicniVypis"):
            code = CSV_INPUT.replace("broker.", group + ".").replace(group + ".csv", "broker.csv")
            path = self.write(code)
            issue, = self.check_model_paths(path, group, ["kontrakty.den.kurz"])
            self.assertEqual((issue["soubor"], issue["radek"], issue["sloupec"]), ("broker.csv", 3, 1))
            for command in ("kontrakty", "vyklady"):
                with self.subTest(group=group, command=command):
                    err, = json.loads(self.cli(command, path, "--striktni", "--json", error=True))["chyby"]
                    for key in ("soubor", "radek", "sloupec", "pole", "zadano"):
                        self.assertEqual(err.get(key), issue.get(key))
                    self.assertIn("future", err["zprava"])
        data = json.loads(compile_document(path).export(True))
        for raw in (data, input_names(data)):
            for command, query in (("--data", raw), ("--views", dict(vstup=raw))):
                with self.subTest(command=command), self.assertRaises(ValueError) as error:
                    run_model(query, command)
                self.assertIn("$.varianty[0].investicniVypis.kontrakty.den.kurz", str(error.exception))

    def test_fee_and_sale_spelling(self):
        source = self.root / "broker-csv.md"
        text = (EXAMPLES / source.name).read_text(encoding="utf-8")
        (self.root / "broker").mkdir()
        for name in ("prodeje.csv", "poplatky.csv", "dividendy.csv"):
            table = (EXAMPLES / "broker" / name).read_text(encoding="utf-8")
            (self.root / "broker" / name).write_text(table.replace("leto;vystup;2026", "leto;vystup;2027"), encoding="utf-8")
        for sale, fees in (("investicniVypis", "broker"), ("broker", "investicniVypis")):
            code = text.replace("investicniVypis.udalosti", sale + ".udalosti")
            code = code.replace("investicniVypis.poplatky", fees + ".poplatky")
            source.write_text(code, encoding="utf-8")
            issue, = json.loads(self.cli("over", source, "--json", error=True))["chyby"]
            suffix = ".udalosti.leto.poplatky.vystup.den"
            self.assertEqual(issue["pole"], "$.varianty[2].broker" + suffix)
            self.assertEqual(issue.get("zadano"), fees + suffix if fees != "broker" else None)

    def test_contract_error_across_years(self):
        source = self.root / "premie.md"
        source.write_bytes((EXAMPLES / source.name).read_bytes())
        (self.root / "kontrakty").mkdir()
        for name in ("premie.csv", "odkup.csv"):
            text = (EXAMPLES / "kontrakty" / name).read_text(encoding="utf-8")
            (self.root / "kontrakty" / name).write_text(text.replace(";USD;20;1;", ";USD;;1;"), encoding="utf-8")
        # Chybu z ledna muzeme odhalit uz v prosinci pri kontrole cele pozice.
        written = "investicniVypis.kontrakty.zavreni.kurz"
        for command in ("over", "kontrakty", "vyklady", "roky"):
            with self.subTest(command=command):
                issue, = json.loads(self.cli(command, source, "--striktni", "--json", error=True))["chyby"]
                self.assertEqual((issue["soubor"], issue["radek"], issue["sloupec"]), ("kontrakty/odkup.csv", 2, 13))
                self.assertEqual(issue["zadano"], written)
                if command in ("kontrakty", "vyklady"):
                    self.assertEqual(issue["pole"], "roky[1].broker.kontrakty.zavreni.kurz")
        data = json.loads(compile_document(source).export(True))
        with self.assertRaises(ValueError) as error:
            years.compute(years.read_years(data))
        self.assertIn("$.roky[1].zmeny." + written, str(error.exception))
        with self.assertRaises(ValueError) as error:
            snapshots.create(data, {}, views=True, strict=True)
        self.assertIn("$.roky[1].zmeny." + written, str(error.exception))

    def test_multiple_year_errors_in_json(self):
        source = self.root / "roky.json"
        example = compile_document(EXAMPLES / "premie.md")
        for nested in (True, False):
            with self.subTest(event=nested):
                data = input_names(example.data, czech=True)
                statement = data["roky"][1]["zmeny"]["investicniVypis"]
                fields = statement["kontrakty"]["zavreni"] if nested else statement
                fields.update(preklepA=1, preklepB=2)
                source.write_text(money_json(data), encoding="utf-8")
                result = self.cli("snimek", "vytvor", source, "--vyklady", "--striktni", "--json", error=True)
                issue, = json.loads(result)["chyby"]
                lines = issue["zprava"].splitlines()
                self.assertEqual(len(lines), 2)
                for line, name in zip(lines, ("preklepA", "preklepB")):
                    suffix = (".kontrakty.zavreni." if nested else ".") + name
                    self.assertIn("roky[1].broker" + suffix + ":", line)
                    self.assertIn("(cesta $.roky[1].zmeny.investicniVypis" + suffix + ")", line)

    def test_csv_and_inheritance(self):
        table = self.root / "broker.csv"
        table.write_text(FUTURES, encoding="utf-8")
        old = compile_document(self.write(CSV_INPUT))
        code = CSV_INPUT.replace("broker.", "investicniVypis.").replace("investicniVypis.csv", "broker.csv")
        code = code.replace('"derivatives.contracts.mechanism"', 'podlePlneni')
        table.write_text(FUTURES.replace(";future;future;", ";future;futures;"), encoding="utf-8")
        new = compile_document(self.write(code))
        self.assertEqual(new.data, old.data)
        self.assertEqual(new.notes(), old.notes())
        key = "broker.kontrakty.den.nastroj"
        changes = "\nvarianta Úprava z Kontrola\ninvesticniVypis.kontrakty.den.castka = 61000"
        doc = compile_document(self.write(CSV_INPUT + changes))
        self.assertEqual(doc.notes()[1][key]["sloupec"], 3)
        self.assertEqual(doc.notes()[1]["broker.kontrakty.den.castka"]["soubor"], "plán.md")
        expanded = run_model({"varianty": doc.data["varianty"]}, "rozbal")
        self.assertEqual(expanded[1]["broker"]["kontrakty"]["den"]["castka"], 61000)
        with self.assertRaisesRegex(ScenarioError, "broker.csv:2"):
            compile_document(self.write(code + "\nbroker.kontrakty = csv broker.csv"))
        table.write_text(FUTURES.replace(";future;future;", ";future;~futures;", 1)
                         .replace(";future;future;", ";future;?;", 1), encoding="utf-8")
        doc = compile_document(self.write(code), pending=True)
        self.assertEqual(doc.notes()[0][key]["stav"], "chybi")
        self.assertEqual(doc.notes()[0][key.replace(".den.", ".start.")]["stav"], "odhad")
        self.assertEqual(doc.data["varianty"][0]["broker"]["kontrakty"]["start"]["nastroj"], "future")
        table.write_text(FUTURES.replace(";future;future;", ";future;spatne;", 1), encoding="utf-8")
        issue, = json.loads(self.cli("over", self.write(code), "--json", error=True))["chyby"]
        self.assertEqual((issue["soubor"], issue["radek"], issue["sloupec"]), ("broker.csv", 2, 3))
        self.assertEqual(issue["zadano"], "investicniVypis.kontrakty.start.nastroj")

    def test_survey(self):
        code = SURVEY.replace("broker:", "investicniVypis:").replace("broker.broker.", "broker.investicniVypis.")
        data = compile_document(self.write(code), survey="Test").data
        self.assertEqual(data, input_names(linked_april()))
        self.assertEqual(input_names(data, czech=True), linked_april())
        with self.assertRaisesRegex(ScenarioError, "Kolize"):
            compile_document(self.write(code + "\n  broker.broker.zaklad = [obecny]"))

    def test_cross_year_contracts(self):
        data = compile_document(EXAMPLES / "premie.md").data
        first, next_year = data["roky"]
        first["varianta"]["broker"]["dalsiZbytkove"]["prijmy"] = 55000
        next_year["zmeny"]["broker"]["metodaKurzu"] = "jednotny"
        mixed = input_names(data, czech=True)
        mixed["roky"][0]["varianta"]["volbaVykladu"] = first["varianta"]["volbaVykladu"]
        rows = years.read_years(mixed)
        self.assertEqual(rows, years.read_years(data))
        self.assertEqual([r["vysledek"]["castky"]["danPoBonusu"] for r in years.compute(rows)], [79410, 59160])
        start, end = mixed["roky"][0]["varianta"], mixed["roky"][1]["zmeny"]
        end["volbaVykladu"]["kontrakty"] = "spolecnyDruh"
        with self.assertRaisesRegex(ValueError, "rozdílné volby"):
            years.read_years(mixed)
        end["volbaVykladu"]["kontrakty"] = "podlePlneni"
        start["investicniVypis"]["kontrakty"].update(end.pop("investicniVypis")["kontrakty"])
        with self.assertRaisesRegex(ValueError, "doložte výpis i za tento rok"):
            years.read_years(mixed)

    def test_paths_in_tools(self):
        source = self.root / "vstup.json"
        source.write_text(money_json(dict(CZECH, varianty=CZECH["varianty"][:1])), encoding="utf-8")

        def tool(name, *args, error=False):
            res = subprocess.run([sys.executable, "-BEs", ROOT / "tools" / (name + ".py"), source, *args],
                                 text=True, capture_output=True)
            self.assertEqual(res.returncode, int(error), res.stderr)
            return res.stderr if error else json.loads(res.stdout)

        amount = ".udalosti.call.castka"
        old, new = "broker" + amount, "investicniVypis" + amount
        limits = ["--od", "2000", "--do", "2001"]
        for name, options in (("sensitivity", []), ("goal_seek", [*limits, "--cil", "59163", "--castka", "danPoBonusu"]),
                              ("income_profile", limits)):
            self.assertEqual(tool(name, "--pole", old, *options), tool(name, "--pole", new, *options))
        flag = ".udalosti.call.prostyZapocet"
        self.assertEqual(tool("sensitivity", "--podminka", "broker" + flag, error=True),
                         tool("sensitivity", "--podminka", "investicniVypis" + flag, error=True))
        self.assertIn("musí být různé", tool("sensitivity", "--presun", old, new, error=True))
        data = compile_document(EXAMPLES / "premie.md").data
        data["roky"][0]["varianta"]["broker"]["dalsiZbytkove"]["prijmy"] = 55000
        source.write_text(money_json(input_names(data, czech=True)), encoding="utf-8")
        for name in ("broker", "investicniVypis"):
            result = tool("years", "--presun", name + ".dalsiZbytkove.prijmy", "100", "--json")
            self.assertEqual(result["presun"]["pole"], "broker.dalsiZbytkove.prijmy")

    def test_plan_inputs(self):
        import estimate
        import household
        import share_lots
        person = CZECH["varianty"][0]
        expected = OLD["varianty"][0]
        self.assertEqual(household.read_household(dict(osoby=[person, dict(nazev="B")]))["osoby"][0], expected)
        lot = dict(nabyti="2025-01-01", porizovaciCena=10000, trzniCena=21000)
        plan = share_lots.read_plan(dict(denProdeje="2026-04-15", varianta=person, nakupy=[lot]))
        self.assertEqual(plan["varianta"], expected)
        wages = dict(pravidlaRoku=2025, prumernaMzda=50000, minimalniMzda=30000)
        self.assertEqual(estimate.backtest(dict(CZECH, odhad=wages)), estimate.backtest(dict(OLD, odhad=wages)))
        broken = dict(person, investicniVypis=dict(metodaKurzu="chyba"))
        _, options, _ = household.assess(household.read_household(dict(osoby=[dict(nazev="B"), broken])))
        self.assertIn("$.osoby[1].investicniVypis.metodaKurzu", options[0]["chyba"])
        plan = share_lots.read_plan(dict(denProdeje="2026-04-15", varianta=broken, nakupy=[lot]))
        with self.assertRaises(ValueError) as error:
            share_lots.plan_sales(plan)
        self.assertIn("$.varianta.investicniVypis.metodaKurzu", str(error.exception))

    def test_json_error_paths(self):
        source = self.root / "vstup.json"
        invalid = deepcopy(CZECH)
        row = invalid["varianty"][0]
        del row["investicniVypis"]["udalosti"]["call"]["kurz"]
        internal = "$.varianty[0].broker.udalosti.call.kurz"
        written = "investicniVypis.udalosti.call.kurz"
        annual = "$.varianty[0]." + written
        series = [
            (dict(roky=[dict(rok=2026, varianta=row), dict(rok=2027, zmeny={})]), "$.roky[0].varianta."),
            (dict(roky=[dict(rok=2025, varianta=dict(zamestnani=600000)), dict(rok=2026, zmeny=row)]), "$.roky[1].zmeny.")]
        for data, original, tool, args in [(invalid, annual, "sensitivity", ["--pole", "zamestnani"])] + [
                (years_input, prefix + written, "years", []) for years_input, prefix in series]:
            with self.subTest(path=original):
                source.write_text(money_json(data), encoding="utf-8")
                result = subprocess.run([sys.executable, "-BEs", ROOT / "tools" / (tool + ".py"), source, *args],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 1)
                for text in (result.stderr, self.cli("snimek", "vytvor", source, "--json", error=True)):
                    self.assertIn(internal, text)
                    self.assertIn(original, text)
        linked = linked_april()
        del linked["pruzkumy"], linked["pruzkum"]
        linked["varianty"][0]["udaje"]["broker"]["investicniVypis"] = row["investicniVypis"]
        with self.assertRaises(ValueError) as error:
            snapshots.create(linked, {})
        self.assertIn("$.varianty[0].udaje.broker." + written, str(error.exception))

    def test_json_error_context(self):
        unknown = dict(preklepA=1, preklepB=2)
        data = dict(rok=2026, varianty=[dict(investicniVypis=unknown), dict(broker=unknown)])
        self.assertNotIn("investicniVypis", money_json(input_names(data)))
        for raw in (data, input_names(data)):
            with self.assertRaises(ValueError) as error:
                run_model(raw)
            for name in unknown:
                self.assertIn("$.varianty[0].investicniVypis." + name, str(error.exception))
                self.assertIn("$.varianty[1].broker." + name, str(error.exception))
            self.assertNotIn("$.varianty[1].investicniVypis", str(error.exception))
        with self.assertRaises(ValueError) as error:
            run_model(dict(rok=2026, investicniVypis=unknown), "kontrakty")
        for name in unknown:
            self.assertIn("$.investicniVypis." + name, str(error.exception))
        data = dict(roky=[dict(rok=2026, varianta=CZECH["varianty"][0]),
                          dict(rok=2027, zmeny=dict(broker=dict(metodaKurzu="chyba")))])
        with self.assertRaises(ValueError) as error:
            years.compute(years.read_years(data))
        self.assertIn("$.varianty[0].broker.metodaKurzu", str(error.exception))
        self.assertNotIn("investicniVypis", str(error.exception))

    def test_snapshots(self):
        markdown = self.write(MARKDOWN.replace("broker", "investicniVypis"))
        raw = self.root / "duben.json"
        raw.write_text(money_json(CZECH), encoding="utf-8")
        digests = []
        for path in (markdown, raw):
            data, files, doc = snapshots.read_input(path)
            saved = snapshots.create(data, files, notes=doc.notes() if doc else None)
            self.assertEqual(saved["vstup"], OLD)
            self.assertEqual(saved["otiskVstupu"], snapshots.digest(OLD))
            digests.append(files[path.name])
            if doc:
                self.assertIn("broker.udalosti.call.castka", saved["udaje"][0])
            self.assertTrue(snapshots.compare(snapshots.load_bytes(money_json(saved).encode()))["shodaVysledku"])
        self.assertNotEqual(*digests)
        for source in (markdown, raw):
            if source == raw:
                raw.write_text(money_json(saved), encoding="utf-8")
            series = self.write(f'roky\nrok 2026\nprevezmi "{source.name}" variantu Duben', "řada.md")
            self.assertEqual(compile_document(series).data["roky"][0]["varianta"]["broker"],
                             OLD["varianty"][0]["broker"])

    def test_snapshot_replay(self):
        for linked in (False, True):
            data = compile_document(EXAMPLES / "investor.md").data if linked else deepcopy(OLD)
            base = data["varianty"][0]
            row = dict(nazev="Další", zaklad=base["nazev"])
            data["varianty"] = [base, row]
            if linked:
                row["udaje"] = {"eva": {}}
            old = snapshots.create(data, {})
            # V puvodnim snimku zustal klic, ktery model drive zahodil pri slouceni.
            if linked:
                row["udaje"]["eva"]["tokZVypisu"] = None
            else:
                row["investicniVypis"] = None
            with self.assertRaisesRegex(ValueError, "Pro odebrání"):
                snapshots.create(data, {})
            old["vstup"] = data
            with self.assertRaisesRegex(ValueError, "Otisk"):
                snapshots.load_bytes(money_json(old).encode())
            old["otiskVstupu"] = snapshots.digest(data)
            del old["otisk"]
            old["otisk"] = snapshots.digest(old)
            raw = money_json(old).encode()
            replay = snapshots.compare(snapshots.load_bytes(raw))
            self.assertTrue(replay["shodaVstupu"] and replay["shodaVysledku"])
            (self.root / "minule.json").write_bytes(raw)
            series = self.write("roky\nrok 2026\nprevezmi minule.json variantu Další")
            taken = compile_document(series).data["roky"][0]["varianta"]
            if linked:
                self.assertEqual(taken["udaje"]["eva"]["tokBrokera"], "podleVypisu")
            else:
                self.assertEqual(taken["broker"], base["broker"])

    def test_repeated_key(self):
        # Ruzne vstupni body mely ruzna pravidla uz pred pridanim dalsich jmen.
        raw = '{"rok":2026,"varianty":[{"nazev":"A","zamestnani":1,"zamestnani":600000}]}'
        path = self.root / "vstup.json"
        path.write_text(raw, encoding="utf-8")
        self.assertEqual(read_input(path)["varianty"][0]["zamestnani"], 600000)
        with self.assertRaisesRegex(ValueError, "Opakovaný klíč"):
            snapshots.read_input(path)
        res = subprocess.run([MODEL_BIN, "--data", "-"], text=True, input=raw, capture_output=True)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("duplicate object key", res.stderr)



class ModelNameTests(ScenarioCase):
    def test_multiple_ambiguous_removals(self):
        names = ["tokBrokera", "broker"]
        details = {name: dict(tokBrokera="podleVypisu", broker=STATEMENT) for name in names}
        changes = {name: dict(tokZVypisu=None, investicniVypis=None) for name in names}
        data = dict(druh="propojeny", subjekty={name: dict(druh="osoba") for name in names},
                    varianty=[dict(nazev="A", udaje=details), dict(nazev="B", zaklad="A", udaje=changes)])
        with self.assertRaises(ValueError) as first:
            input_names(data)
        with self.assertRaises(ValueError) as second:
            run_model(dict(varianty=data["varianty"]), "rozbal")
        self.assertIn("$.varianty[1].udaje.broker.investicniVypis", str(first.exception))
        self.assertEqual(str(first.exception), str(second.exception).removeprefix("chyba: "))

    def test_expansion(self):
        for raw, expected in spellings():
            self.assertEqual(run_model(dict(varianty=raw), "rozbal"), run_model(dict(varianty=expected), "rozbal"))
        for data, key in collisions():
            with self.assertRaises(ValueError) as error:
                run_model(dict(varianty=data["varianty"]), "rozbal")
            self.assertIn(f"$.varianty[1].{key}", str(error.exception))
            self.assertIn("označují totéž", str(error.exception))
        for data, key, old in ambiguous_inputs():
            for cmd in ("rozbal", "propojene" if "druh" in data else "--data"):
                with self.assertRaises(ValueError) as error:
                    run_model(dict(varianty=data["varianty"]) if cmd == "rozbal" else data, cmd)
                self.assertIn(f"$.varianty[3].{key}", str(error.exception))
                self.assertIn(f'"{old}": null', str(error.exception))
            data["varianty"][-1]["zaklad"] = "B"
            raw = dict(varianty=data["varianty"])
            canonical = dict(varianty=input_names(data)["varianty"])
            self.assertEqual(run_model(raw, "rozbal"), run_model(canonical, "rozbal"))

    def test_direct_input(self):
        source = self.root / "duben.json"
        source.write_text(money_json(CZECH), encoding="utf-8")
        for cmd in ("--data", "--bundle", "--epo", "--json", "broker"):
            with self.subTest(cmd=cmd):
                before = run_model(OLD, cmd)
                self.assertEqual(run_model(CZECH, cmd), before)
                actual = subprocess.run([MODEL_BIN, cmd, source], capture_output=True, text=True)
                self.assertEqual(actual.returncode, 0, actual.stderr)
                self.assertEqual(json.loads(actual.stdout), before)
        mixed = deepcopy(CZECH)
        mixed["varianty"].insert(1, dict(nazev="Oprava", zaklad="Duben", broker=dict(udalosti={"call": dict(srazka=200)})))
        mixed["varianty"][-1]["zaklad"] = "Oprava"
        self.assertEqual(run_model(mixed), run_model(input_names(mixed)))
        self.assertEqual(run_model(mixed)["varianty"][-1]["castky"]["danPoBonusu"], 59160)

    def test_bad_keys(self):
        incomplete = dict(zamestnani=600000, volbaVykladu=dict(kontrakty="podlePlneni"))
        with self.assertRaisesRegex(ValueError, r"volbaVykladu\.kontrakty: chybí investicniVypis\.kontrakty"):
            run_model(dict(rok=2026, varianty=[incomplete]))
        row = dict(CZECH["varianty"][0], osvc={"zivnsot": 2000}, osobni={"detii": []})
        with self.assertRaises(ValueError) as error:
            run_model({"rok": 2026, "varianty": [row]})
        message = str(error.exception)
        self.assertEqual(message.count("neznámý klíč"), 2)
        for word in ("osvc.zivnsot", "`zivnost`", "osobni.detii", "`deti`"):
            self.assertIn(word, message)
        invalid = deepcopy(CZECH)
        invalid["varianty"][0]["investicniVypis"]["metodaKurzu"] = "chyba"
        with self.assertRaises(ValueError) as error:
            run_model(invalid)
        self.assertIn("$.varianty[0].broker.metodaKurzu", str(error.exception))
        self.assertIn("$.varianty[0].investicniVypis.metodaKurzu", str(error.exception))
        for wrong in ("tokZVypisu", "tokBrokera", "investicnVypis", "brokre"):
            with self.assertRaises(ValueError) as error:
                run_model({"rok": 2026, "varianty": [{wrong: {}}]})
            self.assertIn("$.varianty[0]." + wrong, str(error.exception))
            if not wrong.startswith("tok"):
                self.assertIn("`investicniVypis`", str(error.exception))
        data = linked_april()
        del data["pruzkumy"], data["pruzkum"]
        data["varianty"][0]["udaje"]["broker"]["tokZVypis"] = "podleVypisu"
        with self.assertRaisesRegex(ValueError, "tokZVypisu"):
            run_model(data, "propojene")
        data["subjekty"]["broker"]["druh"] = "firma"
        with self.assertRaisesRegex(ValueError, "investicniVypis: neznámý klíč"):
            run_model(data, "propojene")

    def test_ledger_and_views(self):
        data = compile_document(EXAMPLES / "hotovost.md").data
        czech = input_names(data, czech=True)
        for cmd in ("--data", "broker"):
            self.assertEqual(run_model(czech, cmd), run_model(data, cmd))
        new = czech["varianty"][0]["investicniVypis"]
        old = data["varianty"][0]["broker"]
        self.assertEqual(run_model(dict(rok=2026, investicniVypis=new), "kontrakty"),
                         run_model(dict(rok=2026, broker=old), "kontrakty"))
        with self.assertRaisesRegex(ValueError, "označují totéž"):
            run_model(dict(rok=2026, broker=old, investicniVypis=None), "kontrakty")
        for name in ("vyklady", "kontrakty", "prirazeni", "vyplata"):
            plan = compile_document(EXAMPLES / (name + ".md"), views=True).data
            expected = run_model(dict(vstup=plan, obeKorekce=True), "--views")
            self.assertEqual(run_model(dict(vstup=input_names(plan, czech=True), obeKorekce=True), "--views"), expected)

    def test_names_and_survey(self):
        from linked import survey_groups
        source = linked_april()
        result = run_model(source, "propojene")
        self.assertEqual(result, run_model(input_names(source), "propojene"))
        path = "broker.broker.zaklad"
        self.assertEqual(result["pruzkumy"][0]["seskupitPodle"], [path])
        self.assertEqual([x["hodnota"] for x in survey_groups(result)], [59163, 59160])
        source["pruzkumy"][0]["volby"].append(dict(pole=path, hodnoty=["obecny"]))
        with self.assertRaisesRegex(ValueError, "překrývající"):
            run_model(source, "propojene")
        ids = ["broker", "investicniVypis", "tokBrokera", "tokZVypisu"]
        registry = {name: dict(druh="osoba", nazev=f"Osoba {i}") for i, name in enumerate(ids)}
        details = {name: dict(zamestnani=600000) for name in ids}
        events = {name: STATEMENT["udalosti"]["call"] for name in ids}
        details["broker"]["investicniVypis"] = dict(STATEMENT, udalosti=events)
        data = dict(rok=2026, druh="propojeny", subjekty=registry, varianty=[dict(nazev="Test", udaje=details)])
        result = run_model(data, "propojene")
        self.assertEqual(result, run_model(input_names(data), "propojene"))
        self.assertEqual(set(result["varianty"][0]["osoby"]), set(ids))
        self.assertEqual(set(result["subjekty"]), set(ids))

    def test_payout(self):
        plan = compile_document(EXAMPLES / "vyplata.md", survey="Výplata").data
        original = run_model(plan, "propojene")
        variant = plan["varianty"][1]
        person = variant["udaje"].setdefault("ja", {})
        person.update(investicniVypis=dict(zaklad="obecny"), volbaVykladu=dict(seskupeni="oddelene"),
                      tokZVypisu="podleVypisu")
        self.assertEqual(run_model(plan, "propojene"), original)
        person["volbaVykladu"]["seskupeni"] = "spolecne"
        with self.assertRaisesRegex(ValueError, "mění soukromé investice"):
            run_model(plan, "propojene")

    def test_salary_step(self):
        case = dict(rok=2026, zisk=365000, hledatMzdu=True)
        old, new = (dict(case, krokMzdy=name) for name in ("auto", "automaticky"))
        expected = run_model(old, "sro")
        self.assertEqual(run_model(new, "sro"), expected)
        self.assertEqual(run_model([old, new], "sro"), [expected, expected])
        self.assertEqual(run_model(dict(case, krokMzdy=2), "sro")["hledani"]["krok"], 2)
        for wrong in (0, "samo"):
            with self.assertRaisesRegex(ValueError, "krokMzdy"):
                run_model(dict(case, krokMzdy=wrong), "sro")


class ExportTests(ScenarioCase):
    def test_display_and_origins(self):
        (self.root / "broker.csv").write_text(FUTURES, encoding="utf-8")
        path = self.write(CSV_INPUT)
        text = self.cli("ukaz", path)
        self.assertIn('investicniVypis.kontrakty.den.nastroj = "futures"  (broker.csv:3:3)', text)
        self.assertIn('investicniVypis.kontrakty.den.kontrakt = "future"', text)
        self.assertIn("investicniVypis.uplnyPocatek = ano", text)
        self.assertIn('volbaVykladu.kontrakty = "podlePlneni"', text)
        row, = json.loads(self.cli("ukaz", path, "--json"))["varianty"]
        self.assertEqual(row["puvod"]["broker.kontrakty.den.nastroj"]["radek"], 3)
        self.assertEqual(row["vstup"]["broker"]["kontrakty"]["den"]["nastroj"], "future")
        self.assertEqual(row["vstup"]["volbaVykladu"]["kontrakty"], "derivatives.contracts.mechanism")
        report = self.cli("zprava", path)
        self.assertIn("volbaVykladu.kontrakty = podlePlneni", report)
        self.assertIn("derivatives.contracts.mechanism", report)
        self.assertIn("investicniVypis.kontrakty.den.nastroj", self.cli("zprava", path, "--html"))

    def test_questions_and_changes(self):
        path = self.write(MARKDOWN)
        key = "investicniVypis.udalosti.call.castka"
        old = "broker.udalosti.call.castka"
        self.assertIn(key + ": 2 000 → —", self.cli("porovnej", path))
        change, = json.loads(self.cli("porovnej", path, "--json"))
        self.assertIn(dict(pole=old, pred=2000, po=None), change["zmeny"])
        self.assertIn("investicniVypis.zustatky", self.cli("over", path))
        path = self.write(MARKDOWN.replace("2 000", "?").replace("broker", "investicniVypis"))
        self.assertIn(key, self.cli("otazky", path))
        item, = json.loads(self.cli("otazky", path, "--json"))["oddily"][0]["chybi"]
        self.assertEqual(item["pole"], old)
        issue, = json.loads(self.cli("over", path, "--json", error=True))["chyby"]
        self.assertEqual((issue["pole"], issue["zadano"]), (old, key))
        self.assertIn(key, self.cli("over", path, error=True))

    def test_linked_display(self):
        path = self.write(SURVEY)
        text = self.cli("ukaz", path, "--pruzkum", "Test")
        self.assertIn("broker.investicniVypis.zaklad = obecny", text)
        self.assertIn("broker.investicniVypis.udalosti.call.castka = 2000", text)
        self.assertNotIn("broker.broker.", text)
        self.assertIn("broker.investicniVypis.zaklad", self.cli("zprava", path, "--pruzkum", "Test", "--html"))
        shown = self.cli("ukaz", EXAMPLES / "investor.md")
        self.assertIn("eva.tokZVypisu = podleVypisu", shown)
        self.assertIn("eva.investicniVypis.udalosti.duben.castka = 2000  (broker/dividendy.csv:2:6)", shown)
        row = json.loads(self.cli("ukaz", EXAMPLES / "investor.md", "--json"))["varianty"][0]
        self.assertIn("eva.tokBrokera", row["odvozeno"]["osoby.eva.tokBrokera"])

    def test_catalog(self):
        source = self.cli("katalog", "osoba", "broker.kontrakty.broker.nastroj")
        self.assertEqual(source, self.cli("katalog", "osoba", "investicniVypis.kontrakty.broker.nastroj"))
        self.assertTrue(source.startswith("osoba investicniVypis.kontrakty.broker.nastroj"))
        for key in ("kupniOpce", "prodejniOpce", "futures", '"call"', '"put"', '"future"'):
            self.assertIn(key, source)
        self.assertIn("vyžaduje investicniVypis", self.cli("katalog", "osoba", "tokZVypisu"))
        self.assertIn("výchozí ne", self.cli("katalog", "varianta", "broker.overitHotovost"))
        self.assertIn("povinné při ctvrtletne = ano", self.cli("katalog", "evidence", "dph.minulyObrat"))
        self.assertIn("povinné při potvrzenaNula = ne", self.cli("katalog", "osoba", "dph.zahrnuto"))
        amount = "investicniVypis.udalosti.broker.castka"
        self.assertIn("castkaZVypisu", self.cli("katalog", "varianta", amount))
        field = json.loads(self.cli("katalog", "varianta", amount, "--json"))
        self.assertEqual(field["definice"]["typ"], "castkaBrokera")
        self.assertEqual(field["doporucenaCesta"], amount)
        self.assertEqual(field["nazvoslovi"]["pole"]["broker"]["nazev"], "investicniVypis")

    def test_annual_export(self):
        path = self.write(MARKDOWN)
        self.assertEqual(self.cli("preloz", path, "--ceske-nazvy"), money_json(CZECH) + "\n")
        self.assertEqual(self.cli("preloz", path), money_json(OLD) + "\n")
        self.assertEqual(json.loads(self.cli("preloz", path, "--varianta", "Bez výpisu", "--ceske-nazvy")),
                         {"rok": 2026, "varianty": [dict(nazev="Bez výpisu", zamestnani=600000)]})
        path = self.write(MARKDOWN.replace("2 000", "?").replace("odeber broker", "odeber investicniVypis"))
        self.assertEqual(self.cli("preloz", path, "--pripravene", "--ceske-nazvy"),
                         self.cli("preloz", path, "--varianta", "Bez výpisu"))
        decimal = "2000.00000000000000000001"
        path = self.write(MARKDOWN.replace("2 000", decimal + "\n      castkaKc = 50000"))
        output = self.cli("preloz", path, "--ceske-nazvy")
        self.assertIn(decimal, output)
        loaded = json.loads(output, parse_float=Decimal)
        self.assertEqual(input_names(loaded), json.loads(self.cli("preloz", path), parse_float=Decimal))

    def test_export_roundtrip(self):
        for name in ("hotovost", "investor", "vyplata", "premie", "roky-holdingu", "osvc", "dph-csv", "vyklady"):
            path = EXAMPLES / (name + ".md")
            with self.subTest(name=name):
                normal = self.cli("preloz", path)
                preferred = self.cli("preloz", path, "--ceske-nazvy")
                raw = json.loads(preferred, parse_float=Decimal)
                self.assertEqual(money_json(input_names(raw)) + "\n", normal)
                if name in ("osvc", "dph-csv", "roky-holdingu"):
                    self.assertEqual(preferred, normal)
                elif name == "premie":
                    self.assertIn("investicniVypis", raw["roky"][1]["zmeny"])
                    self.assertIn("podlePlneni", preferred)
                elif name == "investor":
                    self.assertEqual(raw["varianty"][0]["udaje"]["eva"]["tokZVypisu"], "podleVypisu")
                elif name == "hotovost":
                    self.assertIn('"nastroj":"futures"', preferred)
                elif name == "vyklady":
                    self.assertIn('"spolecne"', preferred)
                else:
                    self.assertIn('"oddelene"', preferred)

    def test_survey_export(self):
        path = self.write(SURVEY)
        self.assertEqual(json.loads(self.cli("preloz", path, "--pruzkum", "Test", "--ceske-nazvy")), linked_april())


if __name__ == "__main__":
    unittest.main()
