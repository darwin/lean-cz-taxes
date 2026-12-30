#!/usr/bin/env python3
"""Rozpracovane varianty, zdroje udaju a prevzeti uzavreneho roku."""

from decimal import Decimal
import json
import shutil
import subprocess
import sys
import unittest

from fixtures import ROOT
from fixtures.scenario import ScenarioCase

from scenarios import ScenarioError, compile_document


class PlanningCase(ScenarioCase):
    def standalone(self, tool, *args):
        return subprocess.check_output([sys.executable, "-BEs", ROOT / "tools" / tool, *args],
                                       cwd=self.root, text=True, encoding="utf-8", timeout=90)

    def result(self, *args, error=False):
        return json.loads(self.cli(*args, "--json", error=error), parse_float=Decimal)


class PlanningTests(PlanningCase):
    def test_evidence_and_confirmation(self):
        self.write('odpocty.dary = ~10 000 Kč zdroj "Plán #1"  # poznámka', "zdroje/dary.md")
        path = self.write('''rok 2026
pouzij "zdroje/dary.md"
varianta "Plán"
    zamestnani = 600000
varianta "Oprava" z "Plán"
    odpocty.dary = 10000 zdroj "Spolek" potvrzeno 2027-01-30
varianta "Bez" z "Plán"
    odeber odpocty.dary''')
        plan, final, none = self.result("otazky", path)["oddily"]
        note, = plan["odhady"]
        self.assertEqual((note["stav"], note["zdroj"], note["soubor"]), ("odhad", "Plán #1", "zdroje/dary.md"))
        self.assertEqual(final["odhady"] + none["odhady"], [])
        a, b, c = self.result("ukaz", path)["varianty"]
        self.assertEqual(a["puvod"]["odpocty.dary"]["stav"], "odhad")
        self.assertEqual(b["puvod"]["odpocty.dary"]["potvrzeno"], "2027-01-30")
        self.assertNotIn("odpocty.dary", c["puvod"])
        self.assertIn("Spolek, potvrzeno 2027-01-30", self.cli("ukaz", path))
        flags = ("--ucel", "dan", "--striktni")
        control = self.result("over", path, *flags)["kontrola"]
        self.assertEqual([n["id"] for n in control["upozorneni"]], ["vstup.odhad"])
        self.assertEqual(control, self.result("spocitej", path, *flags)["kontrola"])
        report = self.cli("zprava", path, *flags)
        self.assertIn("vstup.odhad", report)
        self.assertEqual(self.standalone("report.py", path, *flags), report)
        strict = ("--ucel", "odvody", "--striktni")
        self.assertEqual(self.result("snimek", "vytvor", path, *strict, error=True),
                         self.result("over", path, *strict, error=True))
        raw = self.cli("preloz", path)
        self.assertNotIn("zdroj", raw)
        self.assertNotIn("potvrzeno", raw)
        self.assertEqual(json.loads(raw)["varianty"][0]["odpocty"]["dary"], 10000)

    def test_estimated_interest_in_shared_file(self):
        shared = self.write("osobni.deti = [ne ne]\nodpocty.uroky = ~36000\nodpocty.urokyMesicu = 12", "rodina.md")
        path = self.write("""rok 2026
pouzij rodina.md
varianta Odhad
    zamestnani = 700000
varianta Potvrzení z Odhad
    odpocty.uroky = 45000 zdroj "Banka"
""")
        before, after = self.result("otazky", path)["oddily"]
        self.assertEqual([(x["pole"], x["soubor"]) for x in before["odhady"]], [("odpocty.uroky", shared.name)])
        self.assertEqual(after["odhady"], [])
        plan, final = compile_document(path).sections
        self.assertEqual([v.sources["odpocty.uroky"].file for v in (plan, final)], [shared.name, path.name])
        result = self.result("spocitej", path, "--striktni", "--ucel", "dan")
        self.assertEqual([x["hodnota"] for x in result["kontrola"]["polozky"]], [31236, 29886])
        # Popis v proze ani jmeno varianty nenahradi oznaceni odhadu u castky.
        shared.write_text("Odhad úroků\n" + shared.read_text().replace("~36000", "36000"))
        self.assertEqual(self.result("otazky", path)["oddily"][0]["odhady"], [])

    def test_ready_and_named(self):
        path = self.write('''rok 2026
varianta "Neznámá"
    zamestnani = ?
    odpocty.dary = ~10 000 Kč
varianta "Také čeká" z "Neznámá"
    odeber odpocty.dary
varianta "S potvrzením" z "Neznámá"
    zamestnani = 600 000 zdroj "Potvrzení"
varianta "Další" z "S potvrzením"
    zamestnani = 610000
varianta "Jiná"
    zamestnani = 650000''')
        self.assertEqual(len(self.result("over", path, error=True)["chyby"]), 1)
        self.assertEqual(self.result("spocitej", path, "--varianta", "Také čeká", error=True)["chyby"][0]["pole"],
                         "zamestnani")
        self.assertIn("není", self.cli("spocitej", path, "--varianta", "X", error=True))
        selected = self.result("preloz", path, "--pripravene")["varianty"]
        self.assertEqual(selected[0], {"nazev": "S potvrzením", "zamestnani": 600000, "odpocty": {"dary": 10000}})
        self.assertEqual(selected[1]["zaklad"], "S potvrzením")
        self.assertEqual(len(selected), 3)
        check = self.result("over", path, "--pripravene", "--ucel", "dan", "--striktni")
        self.assertEqual([v["nazev"] for v in check["kontrola"]["vynechane"]], ["Neznámá", "Také čeká"])
        single, = self.result("spocitej", path, "--varianta", "Další")["varianty"]
        self.assertEqual(single["nazev"], "Další")
        pair, = self.result("porovnej", path, "--varianta", "Další", "--ucel", "dan")
        self.assertEqual(pair["rozdily"][0]["danPoBonusu"], 1500)
        self.assertEqual(len(self.result("ukaz", path, "--varianta", "Další", "--varianta", "Jiná")["varianty"]), 2)
        self.assertIn("vynecháno", self.cli("zprava", path, "--pripravene", "--ucel", "dan"))
        path = self.write('rok 2026\nvarianta "X"\nzamestnani = ?')
        self.assertIn("otazky", self.cli("spocitej", path, "--pripravene", error=True))

    def test_pending_series(self):
        path = self.write('''roky
rok 2025
    zamestnani = ~600 000
    platbyDane.srazeneZalohy = ?
rok 2026 z 2025
    odpocty.dary = ? zdroj "Spolek"''')
        first, second = self.result("otazky", path)["oddily"]
        self.assertEqual(first["odhady"], second["odhady"])
        self.assertEqual([n["pole"] for n in second["chybi"]], ["odpocty.dary"])
        self.assertEqual(len(self.result("roky", path, error=True)["chyby"]), 2)
        self.assertIn("souvislá", self.cli("over", path, "--pripravene", error=True))

    def test_invalid_notes(self):
        for value in ['~?', '? potvrzeno 2027-02-01', '~1 potvrzeno 2026-03-01',
                      '1 potvrzeno 2026-02-29', '1 zdroj ""', '1 zdroj "X" zdroj "Y"', '1 zdroj "X\\nY"']:
            with self.subTest(value=value), self.assertRaises(ScenarioError):
                compile_document(self.write('rok 2026\nvarianta "A"\nzamestnani = ' + value))
        path = self.write('rok 2026\nvarianta "A"\nosvc.vydaje = "text potvrzeno 2026-02-01"')
        self.assertEqual(compile_document(path).data["varianty"][0]["osvc"]["vydaje"], "text potvrzeno 2026-02-01")

    def test_snapshot_notes(self):
        source = self.write('rok 2026\nvarianta "Plán"\nzamestnani = ~600000 zdroj "Rozpočet"\n'
                            'varianta "Bez údajů"\nzamestnani = ?')
        a, b = self.root / "plan.json", self.root / "potvrzeno.json"
        flags = ("--varianta", "Plán", "--ucel", "dan", "--striktni")
        self.cli("snimek", "vytvor", source, *flags, "--vystup", a)
        self.assertEqual(json.loads(a.read_bytes())["udaje"][0]["zamestnani"]["zdroj"], "Rozpočet")
        source.write_text(source.read_text(encoding="utf-8").replace('~600000 zdroj "Rozpočet"',
                          '600000 zdroj "Výplatní pásky" potvrzeno 2027-01-10'), encoding="utf-8")
        self.cli("snimek", "vytvor", source, *flags, "--vystup", b)
        source.unlink()
        self.assertTrue(self.result("snimek", "porovnej", a)["shodaVysledku"])
        changes = self.result("snimek", "porovnej", a, b)
        self.assertTrue(changes["shodaVstupu"])
        self.assertEqual(changes["vysledky"], [])
        self.assertEqual(changes["udaje"][0]["po"]["potvrzeno"], "2027-01-10")


class ImportTests(PlanningCase):
    def test_select_annual_and_inherit(self):
        self.write('zamestnani = 600000 zdroj "Firma" potvrzeno 2026-01-08', "2025/mzda.md")
        self.write('''rok 2025
pouzij "mzda.md"
varianta "Čekám"
    odpocty.dary = ?
varianta "Bez daru" z "Čekám"
    odeber odpocty.dary
    platbyDane.srazeneZalohy = 60000
    ostatni.cpPrijmy = 100 000,01 Kč
    ostatni.cpNaklady = 50000''', "2025/prvni.md")
        path = self.write('roky\nrok 2025\nprevezmi "2025/prvni.md" variantu "Bez daru"\n'
                          'rok 2026 z 2025\nodeber ostatni\nzamestnani = ~620000')
        data = self.result("preloz", path)
        first = data["roky"][0]["varianta"]
        self.assertEqual(first["ostatni"]["cpPrijmy"], Decimal("100000.01"))
        self.assertNotIn("nazev", first)
        self.assertNotIn("zaklad", first)
        self.assertNotIn("dary", first.get("odpocty", {}))
        a, b = self.result("ukaz", path)["roky"]
        self.assertEqual(a["prevzato"], {"soubor": "2025/prvni.md", "varianta": "Bez daru", "typ": "scenar"})
        self.assertEqual(a["puvod"]["zamestnani"]["soubor"], "2025/mzda.md")
        self.assertEqual(a["puvod"]["zamestnani"]["potvrzeno"], "2026-01-08")
        self.assertNotIn("platbyDane", b["vstup"])
        self.assertNotIn("ostatni", b["vstup"])
        pending = self.result("otazky", path)["oddily"]
        self.assertEqual(pending[1]["odhady"][0]["pole"], "zamestnani")
        self.assertIn("Převzato – scénář 2025/prvni.md", self.cli("roky", path))
        path = self.write('roky\nrok 2025\nprevezmi "2025/prvni.md" variantu "Čekám"\nrok 2026 z 2025')
        self.assertEqual(self.result("otazky", path)["oddily"][0]["chybi"][0]["pole"], "odpocty.dary")
        issue, = self.result("roky", path, error=True)["chyby"]
        self.assertEqual(issue["soubor"], "2025/prvni.md")

    def test_frozen_inputs(self):
        annual = self.write('rok 2026\nvarianta "Základ"\nzamestnani = 600000\n'
                            'varianta "Plán" z "Základ"\nodpocty.dary = ~10 000 zdroj "Rozpočet"', "plan.md")
        frozen = self.root / "rok.json"
        self.cli("snimek", "vytvor", annual, "--ucel", "dan", "--vystup", frozen)
        code = 'roky\nrok 2026\nprevezmi "rok.json" variantu "Plán"\nrok 2027 z 2026\nodeber odpocty.dary'
        path = self.write(code)
        annual.unlink()
        a, b = self.result("ukaz", path)["roky"]
        self.assertEqual(a["vstup"]["zamestnani"], 600000)
        self.assertEqual(a["prevzato"]["typ"], "snimek")
        self.assertEqual(a["puvod"]["odpocty.dary"]["zdroj"], "Rozpočet")
        self.assertEqual(a["puvod"]["odpocty.dary"]["soubor"], "rok.json")
        self.assertNotIn("odpocty.dary", b["puvod"])
        result = self.result("roky", path, "--ucel", "dan", "--striktni")
        self.assertEqual([x["hodnota"] for x in result["kontrola"]["polozky"]], [57660, 59160])
        self.assertEqual([n["id"] for n in result["kontrola"]["upozorneni"]], ["vstup.odhad"])
        frozen.write_bytes(frozen.read_bytes().replace(b"600000", b"600001", 1))
        self.assertIn("Otisk", self.cli("over", path, error=True))

    def test_estimate_and_corrections(self):
        annual = self.write('rok 2028\nkorekce = "zadne"\n'
                            'odhad = ~{"rustPrumerneMzdy":3,"rustMinimalniMzdy":4} zdroj "Prognóza"\n'
                            'varianta "B"\nzamestnani = 600000', "b.md")
        code = 'roky\nrok 2027\nzamestnani = 600000\nrok 2028\nprevezmi "b.md" variantu "B"'
        self.assertIn("korekcí", self.cli("roky", self.write(code), error=True))
        code = code.replace("roky\n", 'roky\nkorekce = "zadne"\n')
        self.cli("snimek", "vytvor", annual, "--vystup", self.root / "b.json")
        for source in ("b.md", "b.json"):
            path = self.write(code.replace("b.md", source))
            self.assertEqual(self.result("roky", path)["roky"][1]["odhad"]["pravidlaRoku"], 2027)
            notes = self.result("otazky", path)["oddily"][1]["odhady"]
            self.assertEqual({n["pole"] for n in notes}, {"odhad.rustPrumerneMzdy", "odhad.rustMinimalniMzdy"})
            self.assertEqual({(n["soubor"], n["zdroj"]) for n in notes}, {(source, "Prognóza")})

    def test_scope_and_conflicts(self):
        self.write('rok 2025\nvarianta "A"\nzamestnani = 600000', "a.md")
        entry = 'prevezmi "a.md" variantu "A"'
        code = f'roky\nrok 2025\n{entry}\nrok 2026 z 2025'
        self.write(entry, "odkaz.md")
        self.write(code, "rada.md")
        for invalid in [code.replace("a.md", "rada.md"), code.replace('"A"', '"B"'),
                        code.replace("2026", "2027").replace("2025", "2026"),
                        code.replace(entry, 'pouzij "odkaz.md"'), code.replace(entry, entry + "\n" + entry),
                        code.replace(entry, entry + "\nzamestnani = 10"), code.replace(entry, "odpocty.dary = 0\n" + entry),
                        code + "\n" + entry, 'rok 2025\nvarianta "B"\n' + entry]:
            with self.subTest(code=invalid), self.assertRaises(ScenarioError):
                compile_document(self.write(invalid))
        path = self.write(code.replace("a.md", "../a.md"), "scenar/roky.md")
        self.assertIn("kořene", self.cli("over", path, error=True))
        self.assertEqual(self.result("over", path, "--koren", self.root)["roky"], [2025, 2026])
        (path.parent / "a.md").symlink_to(self.root / "a.md")
        for target in ["a.md", "https://example.org/a.md", str(self.root / "a.md"), "neco.txt"]:
            with self.subTest(target=target), self.assertRaises(ScenarioError):
                compile_document(self.write(code.replace("a.md", target), "scenar/roky.md"))


def crowns(n):
    return f"{n:,} Kč".replace(",", " ")


class DiaryTests(PlanningCase):
    def setUp(self):
        super().setUp()
        shutil.copytree(ROOT / "examples/denik", self.root, dirs_exist_ok=True)
        self.text = (self.root / "README.md").read_text(encoding="utf-8")
        self.plan = self.root / "2026/plan.md"
        self.timeline = self.root / "vyhled.md"

    def test_visits(self):
        flags = ("--ucel", "odvody", "--striktni")
        parts = self.plan.read_text(encoding="utf-8").split("\n## ")
        self.assertEqual(len(parts), 6)
        previous = []
        for i in range(1, len(parts)):
            self.plan.write_text("\n## ".join(parts[:i + 1]), encoding="utf-8")
            check = self.result("over", self.plan, "--pripravene", *flags)["kontrola"]
            self.assertEqual(check["polozky"][:len(previous)], previous)
            self.assertEqual(len(check.get("vynechane", [])), int(i >= 4))
            previous = check["polozky"]
        self.assertEqual([x["hodnota"] for x in previous], [152512, 171148, 163546, 158244])
        pending = self.result("otazky", self.plan)["oddily"]
        self.assertEqual([(len(x["chybi"]), len(x["odhady"])) for x in pending],
                         [(0, 2), (0, 2), (0, 2), (1, 2), (0, 0)])
        differences = self.result("porovnej", self.plan, "--pripravene", *flags)
        changes = [pair["rozdily"][0]["odvody"] for pair in differences]
        self.assertEqual(changes, [18636, -7602, -5302])
        self.assertEqual(sum(changes), 5732)
        self.assertIn(crowns(sum(changes)), self.text)
        for item, delta in zip(previous, [None, *changes]):
            amount = "—" if delta is None else ("+" if delta > 0 else "−") + crowns(abs(delta))
            self.assertIn(f"| {item['nazev']} | {crowns(item['hodnota'])} | {amount} |", self.text)
        for path, name, due in [(self.root / "2025/skutecnost.md", "Finální", 5160), (self.plan, "Skutečnost", 5583)]:
            control = self.result("over", path, "--varianta", name, "--ucel", "doplatek", "--striktni")["kontrola"]
            self.assertEqual(control["polozky"][0]["hodnota"], due)
            self.assertIn(crowns(due), self.text)

    def test_live_and_frozen(self):
        flags = ("--ucel", "odvody", "--striktni")
        live = self.result("roky", self.timeline, *flags)
        self.assertEqual(live["soucet"]["odvody"], 473082)
        self.assertEqual(json.loads(self.standalone("years.py", self.timeline, *flags, "--json")), live)
        for year in live["roky"]:
            amounts = [crowns(year["castky"][k]) for k in ("danPoBonusu", "zdravotni", "duchodove", "odvody")]
            self.assertIn(f"| {year['rok']} | " + " | ".join(amounts) + " |", self.text)
        _, closed, future = live["roky"]
        self.assertEqual(closed["vstup"]["platbyDane"]["ostatniDanoveZalohy"], 28200)
        self.assertFalse(closed["prenosy"])
        self.assertEqual([row["hodnota"] for row in future["prenosy"]], [13600, 13600])
        self.assertNotIn("dary", future["vstup"]["odpocty"])
        self.assertEqual(future["vstup"]["osobni"]["deti"], [False])
        self.assertEqual([(n["rok"], n["pole"]) for n in live["kontrola"]["upozorneni"]],
                         [(2027, "osobni.deti"), (2027, "odpocty.uroky"), (2027, "osvc.zivnost")])
        history, frozen = self.root / "vyhled.json", self.plan.with_name("uzavreno.json")
        self.cli("snimek", "vytvor", self.timeline, *flags, "--vystup", history)
        self.assertEqual(set(json.loads(history.read_bytes())["podklady"]),
                         {"vyhled.md", "2025/skutecnost.md", "2026/plan.md", "2026/uver.md"})
        self.cli("snimek", "vytvor", self.plan, "--varianta", "Skutečnost", *flags, "--vystup", frozen)
        self.plan.write_text(self.plan.read_text(encoding="utf-8").replace("1 320 000", "1 420 000"), encoding="utf-8")
        self.assertNotEqual(self.result("roky", self.timeline, *flags)["soucet"], live["soucet"])
        self.timeline.write_text(self.timeline.read_text(encoding="utf-8").replace("2026/plan.md", "2026/uzavreno.json"),
                                 encoding="utf-8")
        self.plan.unlink()
        self.plan.with_name("uver.md").unlink()
        after = self.result("roky", self.timeline, *flags)
        self.assertEqual(after["soucet"], live["soucet"])
        self.assertEqual(after["roky"][1]["prevzato"]["typ"], "snimek")
        self.assertEqual(after["roky"][1]["vstup"], closed["vstup"])
        self.assertTrue(self.result("snimek", "porovnej", history)["shodaVysledku"])
        self.timeline.write_text('```alenka\nroky\nrok 2025\nprevezmi "vyhled.json" variantu "Finální"\nrok 2026\n```\n',
                                 encoding="utf-8")
        self.assertIn("pouze roční", self.cli("over", self.timeline, error=True))


if __name__ == "__main__":
    unittest.main()
