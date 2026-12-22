#!/usr/bin/env python3
"""Shoda zapisu scenaru, primeho JSON, rozbaleni a puvodu udaju."""

from copy import deepcopy
from decimal import Decimal
import json
import subprocess
import sys
import unittest

from fixtures import ROOT
from fixtures.names import (CSV_INPUT, CZECH, FUTURES, MARKDOWN, OLD, ambiguous_inputs, collisions, linked_april,
                            spellings)
from fixtures.scenario import EXAMPLES, ScenarioCase
from model_cli import MODEL_BIN, money_json, read_input, run_model
from scenario_names import input_names
from scenario_reader import ScenarioError
from scenarios import compile_document
import snapshots
import years


class NameTests(ScenarioCase):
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
        start = MARKDOWN.split('varianta "Bez')[0].replace('varianta Duben', 'osoba broker "Katka"')
        code = start.replace("broker:", "investicniVypis:") + """varianta Duben
prozkoumej Test z Duben
  subjekt = broker
  cil = nejnizsiDan
  broker.investicniVypis.zaklad = [obecny, samostatny]
  seskupitPodle = [broker.broker.zaklad]"""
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


if __name__ == "__main__":
    unittest.main()
