#!/usr/bin/env python3
"""Smlouva mezi scenarem, puvodnim JSON, vypoctem a odpovedmi pro agenta."""

from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

from fixtures import ROOT
from fixtures.scenario import EXAMPLES, UNSIGNED_DPP, ScenarioCase, spaced

from doctor import model_paths
from model_cli import model_output, read_scenarios, run_model
from review import annual, annual_sections
from scenario_fields import displayed_changes
from scenario_names import load_catalog
from scenarios import ScenarioError, compile_document

class ScenarioTests(ScenarioCase):
    def test_summary(self):
        path = EXAMPLES / "osvc.md"
        summary = self.cli("spocitej", path, "--json", "--souhrn", "--striktni")
        full = self.cli("spocitej", path, "--json", "--striktni")
        self.assertLess(len(summary) * 10, len(full))
        result = json.loads(summary)
        self.assertEqual(result["schema"], "cz-tax.summary/1")
        self.assertEqual(result["kontrola"], json.loads(full)["kontrola"])
        a, b, c = result["vysledky"]
        self.assertEqual((a["zakladDane"], b["rozdil"], b["zmenenaPole"]), (600000, 31896, ["osvc.vydaje"]))
        self.assertTrue(c["podminky"])
        self.assertNotIn("pravidla", result)
        unknown = ROOT / "doc/vystup.md"
        limited = json.loads(self.cli("spocitej", unknown, "--ucel", "doplatek", "--json", "--souhrn"))
        first, second = limited["vysledky"]
        self.assertIsNone(first["doplatky"]["doplatekDane"])
        self.assertIsNone(second["rozdil"])
        self.assertIsNone(second["castky"]["odvody"])
        self.assertEqual(second["doplatky"]["doplatekDane"], -840)
        self.assertFalse(limited["kontrola"]["uplne"])
        strict = self.cli("spocitej", unknown, "--ucel", "doplatek", "--json", "--souhrn", "--striktni", error=True)
        self.assertEqual(json.loads(strict)["chyby"][0]["id"], "dan.zalohy")
        for flags in [[], ["--json", "--vety"], ["--json", "--detail"]]:
            proc = subprocess.run([ROOT / "alenka", "spocitej", path, "--souhrn", *flags], capture_output=True)
            self.assertEqual(proc.returncode, 2)
            self.assertIn(b"--souhrn", proc.stderr)

    def test_handover(self):
        path = self.write('''rok 2026
varianta Plán
    zamestnani = 600000 potvrzeno 2026-01-03
    odpocty.dary = 15000 zdroj Spolek potvrzeno 2026-03-04
    platbyDane.srazeneZalohy = 0 potvrzeno 4.3.2026
    odpocty.uroky = ?
varianta Odhad z Plán
    odpocty.uroky = ~20000''')
        normal = json.loads(self.cli("otazky", path, "--json"))
        self.assertNotIn("posledniPotvrzeni", normal["oddily"][0])
        a, b = json.loads(self.cli("otazky", path, "--predani", "--json"))["oddily"]
        self.assertEqual(a["posledniPotvrzeni"], b["posledniPotvrzeni"])
        self.assertEqual([x["potvrzeno"] for x in a["posledniPotvrzeni"]], ["2026-03-04"] * 2)
        self.assertEqual(a["posledniPotvrzeni"][0]["zdroj"], "Spolek")
        self.assertTrue(a["chybi"] and b["odhady"])
        text = self.cli("otazky", path, "--predani")
        self.assertEqual(text.count("odpocty.dary"), 1)
        self.assertNotIn("Bez označených", text)
        self.assertNotIn("600000", text)

    def test_help_and_usage(self):
        for command in ["over", "porovnej", "ukaz", "spocitej", "roky", "preloz", "zprava"]:
            help_text = self.cli(command, "--help")
            self.assertEqual(help_text.count("Použití:"), 1)
            self.assertIn(f"./alenka {command} examples/scenare/", help_text)
            self.assertIn("--koren", help_text)
            self.assertIn("--root", help_text)
            self.assertIn("--html" if command == "zprava" else "--json", help_text)
        self.assertIn("doc/rychly-start.md", self.cli("-h"))
        for args in [["preklep"], ["spocitej"], ["porovnej", "soubor.md", "--koren"]]:
            p = subprocess.run([ROOT / "alenka", *args], cwd=self.root, capture_output=True, text=True)
            self.assertEqual((p.returncode, p.stdout), (2, ""))
            self.assertIn("chyba:", p.stderr)
            self.assertNotIn("Traceback", p.stderr)

    def test_tools_help(self):
        for name in ["sensitivity", "reserves", "goal_seek", "income_profile", "payment_calendar", "report",
                     "years", "estimate", "flat_regime", "share_lots", "household", "legal_form"]:
            with self.subTest(tool=name):
                tool = [sys.executable, "-B", ROOT / "tools" / f"{name}.py"]
                help_text = subprocess.check_output([*tool, "--help"], cwd=self.root, text=True)
                self.assertIn("Použití:", help_text)
                self.assertIn("doc/", help_text)
                options = ["--pole", "zamestnani", "--do", "100"] if name in ("goal_seek", "income_profile") else []
                if name == "goal_seek":
                    options.extend(["--cil", "10"])
                p = subprocess.run([*tool, "chybi.json", *options], cwd=self.root, capture_output=True, text=True)
                self.assertEqual(p.returncode, 1)
                self.assertIn("chybi.json", p.stderr)
                self.assertNotIn("Traceback", p.stderr)

    def test_tools_unsupported_input(self):
        """Samostatny nastroj poradi spravny prikaz nebo pole. Vnitrni klice a opakovane radky nevypise."""
        for name, source, options, message in [
                ("sensitivity", "osvc.md", ["--pole", "osvc.neni"], "varianta nemá pole osvc.neni"),
                ("sensitivity", "roky.md", ["--pole", "osvc.zivnost"], "./alenka roky"),
                ("sensitivity", "vyplata.md", ["--pole", "ja.zamestnani"], "./alenka spocitej"),
                ("report", "roky.md", [], "./alenka roky"), ("report", "dph.md", [], "./alenka dph"),
                ("goal_seek", "osvc.md", ["--pole", "osvc.neni", "--cil", "10", "--do", "3000"],
                 "$.varianty[0].osvc.neni: neznámý klíč"),
                ("years", "roky.md", ["--presun", "osvc.neni", "100"], "není co přesunout")]:
            with self.subTest(tool=name, source=source):
                p = subprocess.run([sys.executable, "-B", ROOT / "tools" / f"{name}.py", EXAMPLES / source, *options],
                                   capture_output=True, text=True)
                self.assertEqual((p.returncode, p.stdout), (1, ""))
                self.assertIn(message, p.stderr)
                self.assertEqual(p.stderr.count("\n"), 1)

    def test_bad_amount(self):
        for name, option, bad in [("goal_seek", "--cil", "x"), ("sensitivity", "--krok", "NaN"),
                                  ("sensitivity", "--castka-presunu", "inf")]:
            with self.subTest(option=option):
                p = subprocess.run([sys.executable, "-B", ROOT / "tools" / f"{name}.py", EXAMPLES / "osvc.md",
                                    "--pole", "osvc.zivnost", option, bad], capture_output=True, text=True)
                self.assertEqual((p.returncode, p.stdout), (2, ""))
                self.assertIn(f"{option}: zadejte částku", p.stderr)
                self.assertNotIn("Traceback", p.stderr)

    def test_incomplete_business_never_wins(self):
        path = self.root / "plan.md"
        text = (EXAMPLES / "osvc.md").read_text(encoding="utf-8")
        path.write_text(text + '\n```alenka\nvarianta "Bez měsíců" z "Výdajový paušál"\n    odeber pojistne\n```\n',
                        encoding="utf-8")
        scope = json.loads(self.cli("over", path, "--json"))["kontrola"]
        self.assertEqual(scope["ucel"], "tok")
        self.assertEqual([x["uplne"] for x in scope["polozky"]], [True, True, True, False])
        self.assertEqual({n["id"] for n in scope["upozorneni"] if n["druh"] != "predpoklad"},
                         {"osvc.zdravotni", "osvc.duchodove"})
        self.assertEqual({n["id"] for n in scope["upozorneni"] if n["druh"] == "predpoklad"},
                         {"pausalni.mesicu", "pausalni.pasmo", "pausalni.uhrada"})
        self.assertEqual(scope, json.loads(self.cli("spocitej", path, "--json"))["kontrola"])
        for command in [("over",), ("spocitej",), ("porovnej",), ("ukaz",), ("preloz",), ("snimek", "vytvor")]:
            error = json.loads(self.cli(*command, path, "--striktni", "--json", error=True))
            self.assertFalse(error["ok"])
            self.assertEqual(error["kontrola"], scope)
            self.assertEqual(error["chyby"][0]["soubor"], path.name)
            self.assertEqual(error["chyby"][0]["radek"], text.count("\n") + 3)
        self.assertIn("důchodové", self.cli("zprava", path, "--striktni", error=True))
        self.assertIn("V pořádku", self.cli("over", path, "--ucel", "dan", "--striktni"))
        last = json.loads(self.cli("porovnej", path, "--json"))[-1]
        self.assertFalse(last["srovnatelne"])
        self.assertEqual(last["rozdily"], [])
        self.assertNotIn("136 860", self.cli("porovnej", path))
        for flags in ([], ["--html"]):
            report = spaced(self.cli("zprava", path, *flags))
            self.assertIn("Mimo pořadí", report)
            self.assertIn("Bez měsíců", report)
            self.assertIn("První pásmo: zbude 390 072 Kč", report)
            # Stejna castka je mezivysledek pred pojistnym u uplne varianty.
            self.assertEqual(report.count("440 840"), 1 if flags else 0)
            if flags:
                self.assertIn("Zbude po roční DPFO před pojistným</th><td>440 840 Kč", report)
            self.assertNotIn("136 860", report)

    def test_unstated_declaration(self):
        """Mzda bez pole prohlaseni pocita s podpisem. Vystup to rekne u kazdeho ucelu, na ktery ma podpis vliv."""
        month = "    mzdyPoMesicich:\n        - mesic = 1\n          hrubaMzda = 80000\n          doplatekZdravotniho = zadny\n"
        path = self.write("rok 2026\nvarianta Neuvedeno\n" + month + "".join(
            f"varianta {name}\n{month}          prohlaseni = {value}\n" for name, value in (("Podepsano", "ano"), ("Nepodepsano", "ne"))))
        for purpose, expected in (("dan", ["Neuvedeno"]), ("odvody", ["Neuvedeno"]), ("doplatek", ["Neuvedeno"]), ("zdravotni", [])):
            control = json.loads(self.cli("over", path, "--ucel", purpose, "--json"))["kontrola"]
            self.assertEqual([n["nazev"] for n in control["upozorneni"] if n["id"] == "mzda.prohlaseni"], expected, purpose)
        plain = json.loads(self.cli("spocitej", path, "--ucel", "dan", "--json"))["varianty"]
        returns = [v["radky"]["podat priznani § 38g"] for v in plain]
        self.assertEqual(returns[0], returns[1])
        self.assertNotEqual(returns[0], returns[2])

    def test_scope_by_purpose(self):
        path = self.write('rok 2026\nvarianta "A"\nzamestnani = 600000\n'
                          'varianta "B" z "A"\nplatbyDane.srazeneZalohy = 60000')
        self.assertIn("daň po bonusu, rozdíl 0 Kč", self.cli("porovnej", path, "--ucel", "dan", "--striktni"))
        self.assertIn("mzdyPoMesicich", self.cli("over", path, "--ucel", "odvody", "--striktni", error=True))
        self.assertIn("tok.prijato", self.cli("over", path, "--ucel", "tok", "--striktni", error=True))
        check = json.loads(self.cli("over", path, "--ucel", "doplatek", "--json"))["kontrola"]
        self.assertEqual([v["hodnota"] for v in check["polozky"]], [None, -840])
        self.assertEqual([n["id"] for n in check["upozorneni"]], ["dan.zalohy"])
        self.assertIn("doplatek daně -840 Kč", self.cli("zprava", path, "--ucel", "doplatek"))
        # Mzda pres rocni maximum vycerpa zaklad i pro podnikani, bez potvrzenych zakladu to z rocni mzdy nepozname.
        side = "osvc.zivnost = 1000000\npojistne.duchodoveVedlejsiMesicu = 12\npojistne.zdravotniMinimumMesicu = 0\n"
        # Hlavni cinnost plati aspon z minima 205 668 Kc, drobna vedlejsi neplati nic.
        small = side.replace("1000000", "100000")
        main = small.replace("Vedlejsi", "Hlavni")
        for wage, business, warned in ((2130417, side, True), (2130416, side, False),
                                       (2400000, side + "pojistne.zakladyZeZamestnani = 2350416\n", False),
                                       (2144749, main, True), (2144748, main, False), (2400000, small, False)):
            for lead, options in (('varianta "A"\n', ()), ("osoba ja Jan\nvarianta A\n", ("--subjekt", "ja"))):
                fields = f"zamestnani = {wage}\n{business}"
                if options:
                    fields = "".join("ja." + line + "\n" for line in fields.splitlines())
                path = self.write("rok 2026\n" + lead + fields)
                control = json.loads(self.cli("over", path, *options, "--ucel", "duchodove", "--json"))["kontrola"]
                self.assertEqual("osvc.maximum" in [n["id"] for n in control["upozorneni"]], warned)
                self.assertEqual((control["uplne"], control["srovnatelne"]), (not warned, not warned))
        path = self.write('rok 2025\nvarianta "A"\nosvc.zivnost = 10000\n'
                          'pojistne.zdravotniMinimumMesicu = 0\npojistne.duchodoveVedlejsiMesicu = 12')
        self.assertIn("V pořádku", self.cli("over", path, "--striktni"))
        path = self.write('rok 2026\nvarianta "Na dohodu"\n'
                          'dpp = [{"platce":1,"mesic":1,"odmeny":[15000],"prohlaseni":false}]')
        self.assertIn("z DPP", self.cli("over", path, "--striktni", error=True))

    def test_same_annual_wage(self):
        """Rozdil bez pojistneho zamestnance smime ukazat, jen kdyz vyjde stejne jako uplny vypocet po mesicich."""
        business = dict(osvc=dict(zivnost=680000, vydaje="skutecne", skutecneVydaje=500000),
                        pojistne=dict(zdravotniMinimumMesicu=0, duchodoveVedlejsiMesicu=12))
        invoice = dict(osvc=dict(skutecneVydaje=600000))
        advances = dict(osvc=business["osvc"], pojistne=dict(zdravotniMinimumMesicu=12, duchodoveHlavniMesicu=12))
        main = dict(osvc=dict(zivnost=100000, vydaje="pausal"), pojistne=dict(zdravotniMinimumMesicu=0, duchodoveHlavniMesicu=12))
        covered = dict(zdravotni=[dict(mesic=m, osvcMinimum=True) for m in range(1, 13)])
        pension = dict(pojistne=dict(starobniDuchodMesicu=12))
        retiree = dict(osvc=business["osvc"], pojistne=business["pojistne"] | pension["pojistne"])
        discount = dict(slevyPojistneho=[dict(druh="starobniDuchodce", platce=1, od="2026-01-01", zadost="2026-01-01")])

        def pair(base, change):
            result = run_model(dict(rok=2026, varianty=[dict(base, nazev="A"), dict(change, nazev="B", zaklad="A")]))
            control = annual(result, "odvody")
            return result["varianty"][1]["rozdilProtiZakladu"]["odvody"], control, annual_sections(result, control)[1]

        def jobs(wage):
            return [dict(platce=1, vztah=1, mesic=m, druh="pomer", castka=wage, sjednano=wage, prohlaseni=True)
                    for m in range(1, 13)]

        for wage, base, change, work, full_change, same in [
                (50000, business, invoice, {}, invoice, True),
                (50000, {}, business, {}, business, True),
                (50000, {}, retiree, discount, retiree, True),
                (10000, business, invoice, {}, invoice, True),
                # Minimum zacne misto zamestnance platit podnikani.
                (10000, {}, advances, {}, dict(advances, prace=covered), False),
                # Mzda nechava pod rocnim maximem mene, nez kolik cini minimum podnikatele.
                (190000, {}, main, {}, main, False),
                (50000, business, pension, {}, dict(pension, prace=discount), False),
                (50000, business, dict(zamestnani=660000), {}, dict(prace=dict(vztahy=jobs(55000))), False)]:
            with self.subTest(wage=wage, change=change):
                exact, control, _ = pair(dict(base, prace=dict(osoba=1, vztahy=jobs(wage), **work)), full_change)
                self.assertTrue(control["srovnatelne"])
                delta, control, section = pair(dict(base, zamestnani=12 * wage), change)
                self.assertFalse(control["uplne"] or control["srovnatelne"])
                self.assertEqual((section.comparable, section.partial, delta == exact), (same, same, same))

        salary = dict(zamestnani=600000, pojistne=dict(zakladyZeZamestnani=600000))
        for change in (dict(osvc=business["osvc"]), dict(pojistne=dict(zakladyZeZamestnani=400000))):
            with self.subTest(change=change):
                self.assertFalse(pair(salary, change)[2].comparable)

    def test_annual_wage_comparison(self):
        plan = """rok 2026
varianta "Zaměstnání"
    zamestnani = 600 000 Kč
varianta "Živnost" z "Zaměstnání"
    osvc.zivnost = 680 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 500 000 Kč
    pojistne.zdravotniMinimumMesicu = 0
    pojistne.duchodoveVedlejsiMesicu = 12
varianta "S fakturou" z "Živnost"
    osvc.skutecneVydaje += 100 000 Kč"""
        path = self.write(plan)
        pairs = json.loads(self.cli("porovnej", path, "--ucel", "odvody", "--striktni", "--json"))
        self.assertEqual([(p["srovnatelne"], p["rozdily"][0]["odvody"]) for p in pairs], [(True, 68058), (True, -50658)])
        for change in pairs:
            condition, = change["upozorneni"]
            self.assertEqual([condition[k] for k in ("id", "druh", "nazev")], ["mzda.rozdil", "predpoklad", change["nazev"]])
        # Samotne castky zustavaji neuplne.
        summary = json.loads(self.cli("spocitej", path, "--json", "--souhrn"))
        self.assertEqual([(v["castky"]["odvody"], v.get("rozdil")) for v in summary["vysledky"]],
                         [(None, None), (None, 68058), (None, -50658)])
        self.assertFalse(summary["kontrola"]["srovnatelne"])
        for command in ("over", "spocitej", "zprava"):
            self.assertIn("mzdyPoMesicich", self.cli(command, path, "--ucel", "odvody", "--striktni", error=True))

        flow = "tok.prijato = 1 280 000 Kč\n    tok.zaplaceno = 500 000 Kč"
        cash = self.write(plan.replace("osvc.vydaje = skutecne", "osvc.vydaje = skutecne\n    " + flow))
        last = json.loads(self.cli("porovnej", cash, "--ucel", "tok", "--json"))[-1]
        self.assertEqual((last["srovnatelne"], last["rozdily"][0]["tokPoOdvodech"]), (True, 50658))

        path = self.write(plan + '\nvarianta "Vyšší mzda" z "Živnost"\n    zamestnani += 60 000 Kč')
        *known, last = json.loads(self.cli("porovnej", path, "--json"))
        self.assertEqual(known, pairs)
        self.assertEqual((last["srovnatelne"], last["rozdily"]), (False, []))
        self.assertEqual({n["id"] for n in last["upozorneni"]}, {"mzda.pojistne"})
        self.assertIn("660 000\n  Nelze porovnat odvody ani to, kolik zbude.\n", self.cli("porovnej", path))
        blocked = {e["nazev"] for e in json.loads(self.cli("porovnej", path, "--striktni", "--json", error=True))["chyby"]}
        self.assertEqual(blocked, {"Živnost", "Vyšší mzda"})

    def test_annual_changes(self):
        def check(purpose, base, change, expected):
            with self.subTest(purpose=purpose, change=change):
                variants = [dict(nazev="A", **base), dict(nazev="B", zaklad="A", **change)]
                result = run_model(dict(rok=2026, varianty=variants))
                control = annual(result, purpose)
                self.assertTrue(control["uplne"])
                self.assertEqual([row["hodnota"] for row in control["polozky"]], expected)

        def wages(second_half):
            monthly = [dict(mesic=m, hrubaMzda=50000 if m <= 6 else second_half) for m in range(1, 13)]
            return dict(mzdyPoMesicich=monthly, tok=dict(prijato=6 * (50000 + second_half), zaplaceno=0))

        check("tok", wages(50000), wages(55000), [471240, 493260])
        check("tok", dict(osvc=dict(zivnost=1200000, vydaje="pausal"), tok=dict(prijato=1200000, zaplaceno=350000),
                          pojistne=dict(zdravotniMinimumMesicu=12, duchodoveHlavniMesicu=12)),
              dict(osvc=dict(zivnost=1300000), tok=dict(prijato=1300000, zaplaceno=360000)), [692088, 769664])
        check("doplatek", dict(zamestnani=600000, platbyDane=dict(srazeneZalohy=62000)),
              dict(odpocty=dict(dary=20000)), [-2840, -5840])
        check("dan", dict(zamestnani=640000, ostatni=dict(cpPrijmy=100000, cpNaklady=50000)),
              dict(ostatni=dict(cpPrijmy=100001)), [65160, 72660])
        check("dan", dict(najem=dict(prijmy=360000, vydaje="pausal")),
              dict(najem=dict(vydaje="skutecne", skutecneVydaje=120000)), [6960, 5160])
        credit = dict(stat="A", zaklad="obecny", prijem=100000, dan=15000, sazbaSmlouvy=15)
        check("dan", dict(zamestnani=600000, kapital=dict(ostatni=100000), zapocetZahranicniDane=[credit]),
              dict(zapocetZahranicniDane=[dict(credit, dan=10000)]), [59160, 64160])

    def test_years_review_and_assumptions(self):
        path = self.write('roky\nrok 2026\nzamestnani = 600000\nrok 2027 z 2026\n'
                          'platbyDane.srazeneZalohy = 0')
        error = json.loads(self.cli("roky", path, "--ucel", "doplatek", "--striktni", "--json", error=True))
        self.assertEqual([issue["rok"] for issue in error["chyby"]], [2026])
        self.assertTrue(json.loads(self.cli("roky", path, "--ucel", "dan", "--striktni", "--json"))["kontrola"]["uplne"])
        path = self.write('rok 2028\nodhad.rustPrumerneMzdy = 3\nodhad.rustMinimalniMzdy = 4\n'
                          'varianta "Odhad"\nosvc.zivnost = 279339')
        scope = json.loads(self.cli("over", path, "--ucel", "dan", "--striktni", "--json"))["kontrola"]
        self.assertEqual({n["id"] for n in scope["upozorneni"]}, {"rok.odhad", "korekce.neoverena"})

    def test_estimated_year_without_estimated_fields(self):
        path = self.write("""rok 2028
odhad.pravidlaRoku = 2027
odhad.rustPrumerneMzdy = 5
odhad.rustMinimalniMzdy = 3
varianta Plán
    osvc.zivnost = 900000
    osvc.vydaje = pausal
    pojistne.duchodoveHlavniMesicu = 12
    pojistne.zdravotniMinimumMesicu = 12
varianta Nabídka z Plán
    osvc.zivnost = 950000""")
        pending = json.loads(self.cli("otazky", path, "--json"))["oddily"]
        self.assertEqual([item["odhady"] for item in pending], [[], []])
        control = json.loads(self.cli("spocitej", path, "--ucel", "odvody", "--striktni", "--json"))["kontrola"]
        self.assertIn("rok.odhad", [n["id"] for n in control["upozorneni"]])
        self.assertEqual([item["hodnota"] for item in control["polozky"]], [133632, 136632])

    def test_outside_tax_and_selected_premium(self):
        path = self.write(f'rok 2026\nvarianta "Mimo"\n{UNSIGNED_DPP}\n'
                          'varianta "Uvnitř" z "Mimo"\nzahrnoutSrazkuDpp = true')
        self.assertIn("dan.mimo", self.cli("over", path, "--ucel", "dan"))
        self.assertIn("-1 500 Kč", self.cli("porovnej", path, "--ucel", "dan-celkem", "--striktni"))
        self.assertIn("daň včetně částek mimo přiznání 1 500 Kč", self.cli("spocitej", path, "--ucel", "dan-celkem"))
        path = self.write('rok 2025\nvarianta "Nad"\nosvc.zivnost = 279339\n'
                          'pojistne.duchodoveVedlejsiMesicu = 12\nvarianta "Pod" z "Nad"\nosvc.zivnost = 279338')
        self.assertIn("zdravotní", self.cli("over", path, "--ucel", "zdravotni", "--striktni", error=True))
        pair, = json.loads(self.cli("porovnej", path, "--ucel", "duchodove", "--striktni", "--json"))
        self.assertEqual(pair["rozdily"][0]["ucast"], {"pred": "ano", "po": "ne"})
        self.assertEqual(pair["rozdily"][0]["duchodove"], -17948)

    def test_interrupted_snapshot(self):
        from snapshots import save
        path = self.root / "snimek.json"

        def interrupt(*args, **kwargs):
            stream = open(*args, **kwargs)
            stream.write("{")
            stream.write = Mock(side_effect=KeyboardInterrupt)
            return stream

        with patch("private_files.open", interrupt, create=True), self.assertRaises(KeyboardInterrupt):
            save(path, {"rok": 2026})
        self.assertFalse(path.exists())
        save(path, {"rok": 2026})
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"rok": 2026})

    def test_snapshot_replay_without_sources(self):
        paths = {path.relative_to(ROOT).as_posix() for path in model_paths()}
        self.assertTrue({"doc/gramatika/katalog-v1.json", "model/lean-toolchain", "model/lakefile.toml",
                         "model/lake-manifest.json", "model/Main.lean", "model/CzLaw.lean",
                         "model/CzTax/Variants.lean", "tools/matrix_report.css", "tools/matrix_report.js",
                         "tools/linked_report.html", "tools/alenka.svg"} <= paths)
        self.assertFalse(any(path.startswith("model/.lake/") for path in paths))
        main = self.write('rok 2026\npouzij "zdroje/cena.md"\nvarianta "Prodej"\nzamestnani = 600000')
        child = self.write('ostatni.cpPrijmy = 100 000,01 Kč\nostatni.cpNaklady = 50000', "zdroje/cena.md")
        saved = self.root / "snímek.json"
        status = json.loads(self.cli("snimek", "vytvor", main, "--vystup", saved,
                                     "--ucel", "dan", "--striktni", "--json"))
        raw = saved.read_bytes()
        doc = json.loads(raw, parse_float=Decimal)
        self.assertEqual(status["otisk"], doc["otisk"])
        self.assertEqual(doc["vstup"]["varianty"][0]["ostatni"]["cpPrijmy"], Decimal("100000.01"))
        self.assertEqual(doc["podklady"]["zdroje/cena.md"], hashlib.sha256(child.read_bytes()).hexdigest())
        self.assertEqual(saved.stat().st_mode & 0o077, 0)
        self.assertNotIn(str(self.root), raw.decode("utf-8"))
        self.assertTrue(doc["predpisy"])
        self.assertEqual(len(doc["model"]["program"]), 64)
        self.assertIn("už existuje", self.cli("snimek", "vytvor", main, "--vystup", saved, error=True))
        self.assertEqual(raw, saved.read_bytes())
        main.unlink()
        child.unlink()
        replay = json.loads(self.cli("snimek", "porovnej", saved, "--json"))
        self.assertTrue(replay["prepocet"] and replay["shodaVysledku"])
        self.assertEqual(replay["vysledky"], [])
        self.assertIsNone(replay["podklady"])
        saved.write_bytes(raw.replace(b"100000.01", b"100000.02", 1))
        self.assertIn("Otisk", self.cli("snimek", "porovnej", saved, error=True))

    def test_outside_files(self):
        """Chyba souboru z prikazove radky nesmi ukazovat na scenar ani odhalit vnitrni vyjimku."""
        main = self.write("rok 2026\nvarianta A\n    zamestnani = 600 000")
        saved = self.root / "a.json"
        self.cli("snimek", "vytvor", main, "--vystup", saved)
        broken, xml = self.root / "vada.json", self.root / "vada.xml"
        broken.write_text('{"rok": }', encoding="utf-8")
        xml.write_text("<Pisemnost>", encoding="utf-8")
        for args, message in [
                (["snimek", "porovnej", saved, "chybi.json"], "Nelze přečíst chybi.json. Soubor neexistuje."),
                (["snimek", "vytvor", "chybi.json"], "Nelze přečíst chybi.json. Soubor neexistuje."),
                (["snimek", "vytvor", main, "--vystup", "x/a.json"], "Nelze uložit x/a.json. Složka neexistuje."),
                (["zprava", main, "--vystup", "x/a.md"], "Nelze uložit x/a.md. Složka neexistuje."),
                (["epo", "export", main, "--formular", "DPFDP7", "--vystup", "x/a.xml"],
                 "Nelze uložit x/a.xml. Složka neexistuje."),
                (["zprava", main, "--vystup", "a.json"], "Cíl a.json už existuje. Zvolte jiný název souboru.")]:
            with self.subTest(args=args[:2], message=message):
                self.assertEqual(self.cli(*args, error=True), message + "\n")
        for args, name in [(["snimek", "porovnej", saved, broken], "vada.json"), (["snimek", "vytvor", broken], "vada.json"),
                           (["epo", "navod", broken, "--formular", "DPFDP7"], "vada.json"),
                           (["epo", "over", main, xml], "vada.xml")]:
            with self.subTest(args=args[:2], name=name):
                issue, = json.loads(self.cli(*args, "--json", error=True))["chyby"]
                self.assertEqual(issue["soubor"], name)
                self.assertNotIn("Expecting", issue["zprava"])
        issue, = json.loads(self.cli("snimek", "porovnej", "chybi.json", "--json", error=True))["chyby"]
        self.assertEqual(issue, {"druh": "soubor", "zprava": "Nelze přečíst chybi.json. Soubor neexistuje."})

    def test_missing_model(self):
        """Kazdy prikaz poradi totez, i kdyz model vola az hluboko ve svem vypoctu."""
        from contextlib import redirect_stderr, redirect_stdout
        from io import StringIO
        import scenario_cli
        main = self.write("rok 2026\nvarianta A\n    zamestnani = 600 000")
        linked = EXAMPLES / "vyplata.md"
        for args in (["over", main], ["spocitej", main], ["kontrakty", EXAMPLES / "kontrakty.md"], ["vyklady", main],
                     ["dph", EXAMPLES / "dph.md"], ["spocitej", linked], ["snimek", "vytvor", main],
                     ["epo", "navod", main, "--formular", "DPFDP7"]):
            with self.subTest(args=args[0]), patch("model_cli.MODEL_BIN", self.root / "chybi"), \
                    patch("sys.argv", ["alenka", *map(str, args), "--json"]), redirect_stdout(StringIO()), \
                    redirect_stderr(StringIO()) as stderr, self.assertRaises(SystemExit) as stop:
                scenario_cli.main()
            self.assertEqual(stop.exception.code, 1)
            issue, = json.loads(stderr.getvalue())["chyby"]
            self.assertEqual(issue["druh"], "sestaveni")
            self.assertIn("./alenka sestav", issue["zprava"])

    def test_snapshot_report_assets(self):
        from snapshots import compare, load, version
        path = self.root / "snimek.json"
        self.cli("snimek", "vytvor", EXAMPLES / "osvc.md", "--vystup", path)
        old = load(path)
        # Novou sablonu zkusime mimo projekt, vypocet a otisk programu zustanou stejne.
        tools = self.root / "tools"
        tools.mkdir()
        (self.root / "alenka").touch()
        with patch("doctor.ROOT", self.root), patch("snapshot_format.ROOT", self.root), \
                patch("doctor.source_paths", return_value=[]), patch("doctor.repository", return_value=(None, None)):
            (self.root / "sources").mkdir()
            (self.root / "sources/manifest.json").touch()
            previous = version()
            for suffix in ("css", "html", "js"):
                (tools / f"new.{suffix}").write_text("test")
                current = version()
                diff = compare(dict(old, model=previous), dict(old, model=current))
                self.assertEqual([change["pole"] for change in diff["model"]], ["kod"])
                self.assertTrue(diff["shodaVysledku"])
                self.assertEqual(diff["vysledky"], [])
                previous = current

    def test_compare_inputs_laws_and_results(self):
        from snapshots import compare, load
        main = self.write('rok 2026\nvarianta "Mzda"\nzamestnani = 600000')
        a, b, c = [self.root / name for name in ("a.json", "b.json", "c.json")]
        self.cli("snimek", "vytvor", main, "--vystup", a)
        main.write_text(main.read_text(encoding="utf-8") + "\nJiná poznámka.\n", encoding="utf-8")
        self.cli("snimek", "vytvor", main, "--vystup", b)
        diff = json.loads(self.cli("snimek", "porovnej", a, b, "--json"))
        self.assertTrue(diff["shodaVstupu"] and diff["shodaVysledku"])
        self.assertEqual(diff["podklady"][0]["pole"], main.name)
        main.write_text(main.read_text(encoding="utf-8").replace("600000", "700000"), encoding="utf-8")
        self.cli("snimek", "vytvor", main, "--vystup", c)
        diff = json.loads(self.cli("snimek", "porovnej", a, c, "--json"))
        self.assertEqual(diff["vstupy"], [{"pole": "varianty[0].zamestnani", "pred": 600000, "po": 700000}])
        self.assertIn({"pole": "danPoBonusu", "pred": 59160, "po": 74160}, diff["vysledky"][0]["castky"])
        brief = json.loads(self.cli("snimek", "porovnej", a, c, "--json", "--souhrn"))
        self.assertEqual(brief["schema"], "cz-tax.snapshot-summary/1")
        self.assertFalse(brief["prepocet"] or brief["shodaVstupu"] or brief["shodaVysledku"])
        self.assertEqual(brief["poctyZmen"]["vstupy"], 1)
        self.assertEqual(brief["castkyAPlatby"][0]["castky"], diff["vysledky"][0]["castky"])
        for side, path in [("pred", a), ("po", c)]:
            self.assertEqual(brief[side]["kontrola"], load(path)["vysledek"]["kontrola"])
        self.assertIn("danPoBonusu", self.cli("snimek", "porovnej", a, c))
        self.assertEqual(diff["kontrola"], [])
        # Simulace zmeny verze a citace nad totoznym zadanim.
        other = load(b)
        other["model"]["revize"] = "odlisna"
        other["predpisy"][next(iter(other["predpisy"]))] = "odlisny"
        rules = other["vysledek"]["doklady"][0]["pravidla"]
        next(iter(rules.values()))[0]["text"] = "odlišná citace"
        diff = compare(load(a), other)
        self.assertTrue(diff["model"] and diff["predpisy"] and diff["pravidla"])
        self.assertTrue(diff["shodaVstupu"])
        self.assertFalse(diff["shodaVysledku"])
        self.assertEqual(diff["vysledky"], [])
        # Stary snimek bez cisla vydani. Zmena citace nema predstirat zmenu dane.
        original = load(a)
        del original["model"]["verzeAlenky"]
        brief = compare(original, other, summary=True)
        self.assertIsNone(brief["pred"]["verzeAlenky"])
        self.assertTrue(brief["shodaVstupu"])
        self.assertFalse(brief["shodaVysledku"])
        self.assertEqual(brief["poctyZmen"]["pravidla"], len(diff["pravidla"]))
        self.assertNotIn("pravidla", brief)
        self.assertEqual(brief["castkyAPlatby"], [])

    def test_snapshot_series_and_json(self):
        from snapshots import compare, explanation, load
        source = self.root / "vstup.json"
        source.write_text(self.cli("preloz", EXAMPLES / "roky.md"), encoding="utf-8")
        saved = self.root / "roky.json"
        self.cli("snimek", "vytvor", source, "--vystup", saved, "--ucel", "dan", "--striktni")
        result = json.loads(saved.read_bytes())["vysledek"]
        self.assertEqual([d["rok"] for d in result["doklady"]], [2025, 2026, 2027])
        self.assertEqual(result["roky"][2]["prenosy"][0]["hodnota"], 30000)
        self.assertIn("dokladů se shoduje", self.cli("snimek", "porovnej", saved))
        self.assertIn("formát snímku", self.cli("snimek", "porovnej", source, error=True))
        old, new = load(saved), load(saved)
        used = old["vysledek"]["roky"][1].pop("ztraty")
        diff = compare(old, new)
        self.assertEqual(diff["vysledky"], [])
        self.assertEqual(diff["prehled"], [{"pole": "2026.ztraty", "po": used}])
        self.assertIn("Přehled let / 2026.ztraty", explanation(diff))
        old["vysledek"]["roky"][1]["ztraty"] = used
        new["vysledek"]["doklady"][0]["novyUdaj"] = 0
        self.assertEqual(compare(old, new)["podrobnosti"], [{"pole": "doklady[0].novyUdaj", "po": 0}])

    def test_snapshot_invalid_year(self):
        source, target = self.root / "vstup.json", self.root / "snimek.json"
        for entry, message in [({"rok": 2026, "zmeny": []}, "zmeny musí být objekt"),
                               ({"rok": 2026, "varianta": []}, "varianta musí být objekt"),
                               ({"rok": True, "varianta": {}}, "rok musí být celé číslo")]:
            with self.subTest(entry=entry):
                source.write_text(json.dumps({"roky": [{"rok": 2025, "varianta": {}}, entry]}), encoding="utf-8")
                error = json.loads(self.cli("snimek", "vytvor", source, "--vystup", target, "--json", error=True))
                self.assertIn(f"roky[1].{message}", error["chyby"][0]["zprava"])
                self.assertFalse(target.exists())
        source.write_text(json.dumps({"rok": 2026, "varianty": [{"zamestnani": 600000}]}), encoding="utf-8")
        error = json.loads(self.cli("snimek", "vytvor", source, "--vystup", target, "--striktni", "--json", error=True))
        self.assertEqual(error["chyby"][0]["id"], "mzda.pojistne")
        self.assertFalse(error["kontrola"]["srovnatelne"])
        self.assertFalse(target.exists())

    def test_templates(self):
        """Kazda sablona vyzada skutecne udaje a po jejich doplneni projde modelem."""
        samples = {"zamestnani": 600000, "osvc.zivnost": 300000, "osvc.skutecneVydaje": 100000,
                   "tok.prijato": 300000, "tok.zaplaceno": 100000, "osobni.deti": [False, False],
                   "pojistne.zdravotniMinimumMesicu": 12, "pojistne.duchodoveHlavniMesicu": 12,
                   "pojistne.duchodoveVedlejsiMesicu": 12, "odpocty.uroky": 48000,
                   "najem.prijmy": 300000, "najem.skutecneVydaje": 130000,
                   "ostatni.cpPrijmy": 150000, "ostatni.cpNaklady": 80000,
                   "nemovitosti.uzemi.obec.koeficientObce": 2.5, "nemovitosti.uzemi.obec.mistniKoeficient": 1,
                   "nemovitosti.jednotky.byt.podlahovaPlocha": 80, "nemovitosti.jednotky.byt.podilNaPozemku": True,
                   "dph.prodeje.sluzba.cena": 12000, "dph.prodeje.sluzba.sDani": True,
                   "dph.prodeje.sluzba.sazba": 21, "dph.prodeje.sluzba.zarazeni": "Servis počítače",
                   "dph.prodeje.sluzba.puvod": "Faktura A",
                   "odpocty.urokyMesicu": 12, "platbyDane.srazeneZalohy": 60000,
                   "rodina.deti.dite.rodice": ["a", "b"], "rodina.deti.dite.poradi": 1,
                   "a.zamestnani": 600000, "b.zamestnani": 144000, "ja.prohlaseniU": "prvni"}
        samples.update({"povinnePojistne": 202800, "a.povinnePojistne": 202800, "b.povinnePojistne": 48672})
        for firm in ["prvni", "druha"]:
            for key, value in {"mzda.ja": 30000, "vysledekPredMzdou": 900000, "ucast.ja.podilNaZisku": 50,
                               "starsiZisk": 300000, "vyplataZisku": 100000}.items():
                samples[firm + "." + key] = value
        paths = sorted((ROOT / "examples/sablony").glob("*.md"))
        catalogue = json.loads(self.cli("zaloz", "--seznam", "--json"))["sablony"]
        choices = {item["sablona"]: item["roky"] for item in catalogue}
        self.assertEqual(set(choices), {p.stem for p in paths})
        self.assertEqual(choices["roky"], [2020, 2021, 2022, 2023, 2024, 2025, 2026])
        self.assertEqual(choices["zamestnani"], [2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027])
        self.assertEqual(choices["nemovitosti"], [2025, 2026, 2027])
        for name in ("najem", "investor", "dph"):
            self.assertEqual(choices[name], choices["zamestnani"])
        self.assertIn("2025", self.cli("zaloz", "--sablona", "nemovitosti", "--rok", "2024", error=True))
        for path, year in ((p, y) for p in paths for y in choices[p.stem]):
            with self.subTest(template=path.name, year=year):
                args = ["zaloz", "--sablona", path.stem, "--rok", str(year)]
                filled = self.root / str(year) / path.name
                saved = json.loads(self.cli(*args, "--vystup", filled, "--json"))
                self.assertEqual(saved["soubor"], str(filled))
                text = filled.read_text(encoding="utf-8")
                self.assertIn("```alenka\nverze 1\n", text)
                if year == 2026:
                    self.assertEqual(self.cli(*args), text)
                    self.assertEqual(text, path.read_text(encoding="utf-8"))
                if path.stem == "domacnost":
                    self.assertIn("Za rok 2020", text)
                    self.assertIn("od roku 2021", text)
                    self.assertIn("odpocty.urokyStareMesicu", text)
                if path.stem == "roky":
                    self.assertIn(f"rok {year + 1} z {year}\n", text)
                lines = text.splitlines()
                pending = json.loads(self.cli("otazky", filled, "--predani", "--json"))["oddily"]
                self.assertEqual(pending[0]["rok"], year)
                self.assertTrue(all(entry["chybi"] for entry in pending))
                failure = json.loads(self.cli("over", filled, "--json", error=True))
                self.assertEqual(failure["dalsiPrikaz"], "otazky")
                issues = failure["chyby"]
                self.assertEqual(len(issues), sum("= ?" in line for line in lines))
                fields = {i["pole"] for i in issues}
                premiums = {f.replace("zamestnani", "povinnePojistne") for f in fields if f.endswith("zamestnani")}
                self.assertEqual({f for f in fields if f.endswith("povinnePojistne")}, premiums if year == 2020 else set())
                dates = {"dph.platceOd": f"01.01.{year}", "dph.prodeje.sluzba.datum": f"10.06.{year}"}
                for issue in issues:
                    self.assertEqual(issue["druh"], "chybi")
                    i = issue["radek"] - 1
                    field = issue["pole"]
                    value = dates[field] if field in dates else json.dumps(samples[field], ensure_ascii=False)
                    lines[i] = lines[i].replace("?", value, 1)
                filled.write_text("\n".join(lines), encoding="utf-8")
                self.check_template_result(path.stem, year, filled)

    def check_template_result(self, name, year, filled):
        """Srovname kontrolu se skutecnym vypoctem, kazdy pro otazku z dane sablony."""
        purposes = {"osvc": "tok", "zamestnani": "doplatek", "vedlejsi": "dan", "domacnost": "dan",
                    "roky": "odvody", "manzele": "dan", "spolecnik": "tok", "najem": "dan", "investor": "doplatek"}
        subjects = {"manzele": "rodina", "spolecnik": "ja"}
        ledgers = {"dph", "nemovitosti"}
        selection = [] if name in ledgers else ["--ucel", purposes[name]]
        if name in subjects:
            selection += ["--subjekt", subjects[name]]
        outcome = json.loads(self.cli("over", filled, *selection, "--striktni", "--json"))
        self.assertTrue(outcome["ok"])
        control = outcome["kontrola"]
        self.assertTrue(control["uplne"] and control["srovnatelne"])
        self.assertTrue(all(r["hodnota"] is not None for r in control["polozky"]))
        command = name if name in ledgers or name == "roky" else "spocitej"
        self.assertEqual(outcome["dalsiPrikaz"], command)
        if name in ledgers:
            items = json.loads(self.cli(command, filled, "--json"))["varianty"]
            values = [r["penize"]["inkaso"] if name == "dph" else r["celkem"] for r in items]
            self.assertEqual(values, [r["hodnota"] for r in control["polozky"]])
        else:
            flags = ["--souhrn"] if command == "spocitej" else []
            result = json.loads(self.cli(command, filled, *selection, *flags, "--striktni", "--json"))
            self.assertEqual(result["kontrola"], control)
        if name == "najem":
            self.assertTrue(json.loads(self.cli("porovnej", filled, *selection, "--striktni", "--json")))
        if name == "vedlejsi":
            for purpose in ("duchodove", "zdravotni"):
                part = self.cli("spocitej", filled, "--ucel", purpose, "--striktni", "--json", "--souhrn")
                self.assertEqual(json.loads(part)["kontrola"]["ucel"], purpose)
        if name == "roky":
            self.assertEqual(outcome["roky"], [year, year + 1])
        else:
            self.assertEqual(outcome["rok"], year)

    def test_init(self):
        args = ["zaloz", "--sablona", "osvc", "--rok", "2027", "--json"]
        preview = json.loads(self.cli(*args))
        self.assertIn("rok 2027", preview["markdown"])
        self.assertEqual(list(self.root.iterdir()), [])
        relative = Path("moje údaje") / "scénář.md"
        target = self.root / relative
        created = json.loads(self.cli(*args, "--vystup", relative))
        self.assertEqual(created, {"ok": True, "rok": 2027, "sablona": "osvc", "soubor": str(relative)})
        self.assertEqual(target.read_text(encoding="utf-8"), preview["markdown"])
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)
        target.write_text("Původní plán", encoding="utf-8")
        link = self.root / "odkaz.md"
        link.symlink_to(target)
        missing = self.root / "chybí.md"
        broken = self.root / "jiný.md"
        broken.symlink_to(missing)
        for path in (relative, link, broken):
            failure = json.loads(self.cli(*args, path, error=True))
            self.assertFalse(failure["ok"])
            self.assertIn("už existuje", failure["chyby"][0]["zprava"])
        self.assertEqual(target.read_text(encoding="utf-8"), "Původní plán")
        self.assertTrue(link.is_symlink() and broken.is_symlink())
        self.assertFalse(missing.exists())

    def test_init_errors(self):
        for args in [[], ["--sablona", "osvc"], ["--rok", "2026"], ["--seznam"],
                     ["--sablona", "roky", "--rok", "2027"], ["--sablona", "zamestnani", "--rok", "x"]]:
            error = json.loads(self.cli("zaloz", "nový.md", *args, "--json", error=True))
            self.assertFalse(error["ok"])
            self.assertEqual(error["chyby"][0]["druh"], "init")
        self.assertIn("zaloz --seznam", self.cli("zaloz", error=True))
        for args, hint in [(["--sablona", "../cizí"], "--sablona"), (["a.md", "--vystup", "b.md"], "zároveň")]:
            result = subprocess.run([ROOT / "alenka", "zaloz", *args, "--json"], cwd=self.root,
                                    capture_output=True, text=True)
            self.assertEqual((result.returncode, result.stdout), (2, ""))
            issue = json.loads(result.stderr)["chyby"][0]
            self.assertEqual(issue["druh"], "prikaz")
            self.assertIn(hint, issue["zprava"])
        self.assertEqual(list(self.root.iterdir()), [])

    def test_published_variants(self):
        path = EXAMPLES / "varianty.md"
        data = json.loads(self.cli("preloz", path))
        self.assertEqual(data["varianty"][1], {"nazev": "OSVC skutecne", "zaklad": "OSVC pausal",
                                               "osvc": {"vydaje": "skutecne"}})
        self.assertIsNone(data["varianty"][2]["pojistne"])
        expanded = run_model(data)["vstup"]
        expected = json.loads((ROOT / "examples/varianty.json").read_text(encoding="utf-8"))
        self.assertEqual(expanded["varianty"], expected["varianty"])
        self.assertEqual(model_output(expanded), (ROOT / "examples/varianty.txt").read_text(encoding="utf-8"))
        self.assertEqual(read_scenarios(path)[1], expected["varianty"])

    def test_model_requests(self):
        """Preklad overuje vstup v modelu. Souhrn v obou druzich planu vystaci bez citaci a vet."""
        from contextlib import redirect_stdout
        from io import StringIO
        from scenario_cli import main

        for header, simple, detailed in [("", "--data", "--bundle"), ("osoba jan Jan\n", "propojene", "--linked-bundle")]:
            for command, expected in [
                    (["otazky"], []), (["preloz"], [simple]), (["spocitej", "--json", "--souhrn"], [simple]),
                    (["spocitej", "--json"], [detailed]), (["spocitej", "--vety"], [detailed])]:
                wage = "?" if command == ["otazky"] else "120000"
                path = self.write(f"rok 2026\n{header}varianta A\nzamestnani = {wage}")
                with self.subTest(header=header, command=command), patch("sys.argv", ["alenka", *command, str(path)]), \
                        patch("model_cli.model_output", wraps=model_output) as model, redirect_stdout(StringIO()):
                    main()
                    self.assertEqual([call.args[1] for call in model.call_args_list if len(call.args) > 1], expected)

    def test_receipt_reuse(self):
        from model_cli import build_receipt, with_quotes
        data = compile_document(EXAMPLES / "osvc.md").data
        expected = run_model(data, "--json", parse_float=Decimal)
        raw = run_model(data, parse_float=Decimal)
        with patch("subprocess.run", wraps=subprocess.run) as runs:
            computed, quotes = with_quotes(data)
            self.assertEqual(build_receipt(computed, quotes), expected)
        self.assertEqual(runs.call_count, 1)
        self.assertEqual(computed, raw)
        self.assertNotIn("vstup", expected)

    def test_shared_boundary_search(self):
        """Spolecna davka nesmi zmenit vysledek proti hledani kazde hranice zvlast."""
        from model_cli import expand_scenarios, single_person_batch, with_quotes
        from reserves import reserves
        computed, _ = with_quotes(compile_document(EXAMPLES / "osvc.md").data)
        options, scenarios = expand_scenarios(computed["vstup"], computed)
        person = computed["varianty"][0]

        def search(boundaries):
            return reserves(options, scenarios[0], assessed=[dict(person, hranice=boundaries)])[0]["hranice"]

        with patch("scan.single_person_batch", wraps=single_person_batch) as runs:
            together = search(person["hranice"])
            shared = runs.call_count
            runs.reset_mock()
            self.assertEqual(together, [search([boundary])[0] for boundary in person["hranice"]])
            self.assertLess(shared, runs.call_count)

    def test_business(self):
        path = EXAMPLES / "osvc.md"
        doc = compile_document(path)
        assumptions, table = self.cli("spocitej", path).split("\n\n", 1)
        self.assertIn("pausalni.pasmo", assumptions)
        self.assertIn("pausalni.uhrada", assumptions)
        self.assertEqual(table, model_output(doc.data))
        receipt = json.loads(self.cli("spocitej", path, "--json"))
        for notice in receipt["kontrola"]["upozorneni"]:
            self.assertIn(notice["zprava"], assumptions)
        self.assertTrue(receipt["pravidla"])
        self.assertEqual([x["castky"]["tokPoOdvodech"] for x in receipt["varianty"]], [303980, 335876, 390072])
        changes = json.loads(self.cli("porovnej", path, "--json"))
        self.assertEqual(changes[0]["zmeny"], [{"pole": "osvc.vydaje", "pred": "pausal", "po": "skutecne"}])
        self.assertEqual(changes[0]["rozdily"][0]["tokPoOdvodech"], 31896)
        self.assertEqual(changes[1]["rozdily"][0]["odvody"], -86092)
        self.assertIn("390 072", self.cli("zprava", path))

    def test_family(self):
        path = EXAMPLES / "domacnost.md"
        a, b = json.loads(self.cli("ukaz", path, "--json"))["varianty"]
        self.assertEqual(a["puvod"]["odpocty.uroky"]["soubor"], "spolecne/hypoteka.md")
        self.assertEqual(a["puvod"]["odpocty.uroky"], b["puvod"]["odpocty.uroky"])
        self.assertNotEqual(a["puvod"]["ostatni.cpPrijmy"], b["puvod"]["ostatni.cpPrijmy"])
        first, second = json.loads(self.cli("spocitej", path, "--json"))["varianty"]
        self.assertEqual([r["castky"]["danPoBonusu"] for r in (first, second)], [14436, 21936])
        self.assertEqual(second["rozdilProtiZakladu"], {"odvody": 7500, "tokPoOdvodech": None})
        difference = self.cli("porovnej", path)
        self.assertIn("100 000 → 100 001", difference)
        self.assertIn("  rozdíl odvodů 7 500 Kč, nelze porovnat, kolik zbude\n", difference)

    def test_direct_base_selection(self):
        """Porovnani prida jen primy zaklad. Po rozbaleni starsiho predka zustane u obou variant puvod odhadu."""
        doc = self.compiled("""rok 2026
varianta A
    zamestnani = ~600000 zdroj Smlouva
varianta B z A
    odpocty.dary = 1000
varianta C z B
    odpocty.dary += 500""", names=["C"], parents=True)
        self.assertEqual(doc.data["varianty"], [
            dict(nazev="B", zamestnani=600000, odpocty=dict(dary=1000)),
            dict(nazev="C", zaklad="B", odpocty=dict(dary=1500))])
        self.assertEqual(doc.detached, {"B": "A"})
        self.assertEqual([notes["zamestnani"] for notes in doc.notes()], [dict(stav="odhad", zdroj="Smlouva")] * 2)

    def test_difference_after_joint_variant(self):
        """Obe osoby patri jednomu oddilu. Upozorneni pro ne se nesmeji priradit dalsi variante."""
        path = self.write("""rok 2026
varianta A
    osvc.zivnost = 500000
varianta B z A
    spoluprace = {"podilProcent":30,"mesicu":12,"manzel":{}}
varianta C z A
    osvc.zivnost = 600000""")
        joint, single = json.loads(self.cli("porovnej", path, "--ucel", "dan", "--json"))
        self.assertEqual([note["index"] for note in joint["upozorneni"]], [1, 2])
        self.assertEqual(joint["rozdily"], [])
        self.assertEqual(single["upozorneni"], [])
        self.assertEqual([row["nazev"] for row in single["rozdily"]], ["C"])

    def test_summary_partner_name(self):
        """Rozdil a zmeny vstupu patri k odvozene variante i pri shode jmen obou dvojic."""
        path = self.write("""verze 1
rok 2026
varianta "A (manzel)"
    zamestnani = 500000
varianta A
    osvc.zivnost = 500000
    spoluprace = {"podilProcent":30,"mesicu":12,"manzel":{}}
varianta "B (manzel)" z "A (manzel)"
    zamestnani = 900000
varianta B z A
    spoluprace.podilProcent = 20""")
        args = path, "--ucel", "dan", "--json"
        first, second = json.loads(self.cli("porovnej", *args))
        rows = json.loads(self.cli("spocitej", *args, "--souhrn"))["vysledky"]
        self.assertEqual([r["nazev"] for r in rows], ["A (manzel)", "A", "A (manzel)", "B (manzel)", "B", "B (manzel)"])
        self.assertEqual(rows[3]["rozdil"], first["rozdily"][0]["danPoBonusu"])
        self.assertEqual(rows[3]["zmenenaPole"], ["zamestnani"])
        self.assertEqual(second["rozdily"], [])
        self.assertEqual(rows[4]["zmenenaPole"], ["spoluprace.podilProcent"])
        self.assertIsNone(rows[5]["rozdil"])
        self.assertNotIn("zmenenaPole", rows[5])

    def test_list_differences(self):
        """Ze seznamu vypiseme zmenena pole a cele radky, ktere pribyly nebo zmizely. V JSON zustavaji cele seznamy."""
        path = EXAMPLES / "rizikova-prace.md"
        self.assertIn("  prace.vztahy[1].rizikoveSmeny[0].pocet: 3 → 2\n", self.cli("porovnej", path))
        change, = json.loads(self.cli("porovnej", path, "--json"))[-1]["zmeny"]
        self.assertEqual((change["pole"], len(change["pred"]), len(change["po"])), ("prace.vztahy", 3, 3))
        difference = self.cli("porovnej", EXAMPLES / "dph-stavba.md", "--detail")
        self.assertIn("  dum.dph.nakupy.oprava.ucel  plny → bezNaroku\n", difference)
        self.assertIn("  stavby.dph.prodeje.oprava.platby.uhrada.castka  200000 → 242000\n", difference)
        april, may, june = ({"mesic": month, "castka": 100, "platce": 1} for month in (4, 5, 6))
        raised, named = may | {"castka": 200}, ({"v": ["a", "b"]}, {"v": ["b", "c"]})
        for after, names, expected in [
                ([april, raised], ({}, {}), [("v[1].castka", 100, 200)]),
                ([april, raised], (named[0], {}), [("v[1].castka", 100, 200)]),
                ([raised, june], ({}, {}), [("v[0]", april, None), ("v[0].castka", 100, 200), ("v[1]", None, june)]),
                ([may, april], ({}, {}), [("v[0]", None, may), ("v[1]", may, None)]),
                ([raised, june], named, [("v.a", april, None), ("v.b.castka", 100, 200), ("v.c", None, june)]),
                ([dict(raised, id="b"), dict(june, id="c")], named,
                 [("v.a", april, None), ("v.b.castka", 100, 200), ("v.c", None, june)]),
                ([5, 6], ({}, {}), [("v", [april, may], [5, 6])]),
                ([april, may], ({}, {}), [])]:
            with self.subTest(after=after, names=names):
                found = displayed_changes([{"pole": "v", "pred": [april, may], "po": after}], names=names)
                self.assertEqual([(c["pole"], c["pred"], c["po"]) for c in found], expected)

    def test_2020_interest(self):
        path = self.write("""roky
rok 2020
    zamestnani = 600000
    povinnePojistne = 202800
    odpocty.uroky = 200000
    odpocty.urokyMesicu = 10
rok 2021 z 2020
    odpocty.uroky = 50000""")
        document = compile_document(path)
        self.assertEqual(document.sections[1].sources["odpocty.urokyStare"], document.sections[0].sources["odpocty.uroky"])
        data = json.loads(self.cli("roky", path, "--json"))["roky"][1]["vstup"]
        self.assertNotIn("povinnePojistne", data)
        self.assertEqual(data["odpocty"], dict(urokyStare=200000, urokyStareMesicu=10, uroky=50000))

    def test_yearly_fields(self):
        """Dalsi rok zdedi vse krome poli vyjmenovanych v katalogu a prosincoveho prispevku na sporeni."""
        def year(source, value, **changes):
            return run_model({"roky": [dict(rok=source, varianta=value), dict(rok=source + 1, zmeny=changes)]}, "rozbal")[1]

        own = {"osvc": {"zivnost": 500000}, "pojistne": {"duchodoveHlavniMesicu": 12}, "ostatni": {"cpPrijmy": 1},
               "prace": {"osoba": 1, "prispevekNaSporeni": [{"platce": 1}, {"platce": 2}]}}
        full = json.loads(json.dumps(own))
        full["prace"]["prispevekNaSporeni"][1]["zaProsinec"] = 900
        for path in load_catalog()["neprenasiSe"]:
            *parents, key = path.split(".")
            target = full
            for parent in parents:
                target = target.setdefault(parent, {})
            target[key] = 1
        self.assertEqual(year(2026, full), dict(own, kapital={}, pausalniRezim={}))
        self.assertEqual(year(2026, full, osvc={"zivnost": 1}, ostatni=None, tok={"prijato": 5})["osvc"], {"zivnost": 1})
        changed = year(2026, full, ostatni=None, tok={"prijato": 5})
        self.assertNotIn("ostatni", changed)
        self.assertEqual(changed["tok"], {"prijato": 5})
        for loans, expected in (({"uroky": 5, "urokyMesicu": 3}, {"urokyStare": 5, "urokyStareMesicu": 3}),
                                ({"uroky": 0, "urokyStare": 7}, {"urokyStare": 7}), ({"uroky": 0}, {"urokyStare": 0}),
                                ({"uroky": "?", "urokyStare": 7}, {"urokyStare": "?"})):
            self.assertEqual(year(2020, {"odpocty": loans}), {"odpocty": expected})
            self.assertEqual(year(2021, {"odpocty": loans}), {"odpocty": loans})

    def test_earlier_transfers(self):
        years = json.loads(self.cli("roky", EXAMPLES / "roky-historie.md", "--json"))["roky"]
        self.assertEqual([y["rok"] for y in years], list(range(2020, 2028)))
        by_year = {y["rok"]: y for y in years}
        self.assertEqual(by_year[2021]["vstup"]["pojistne"]["duchodoveZalohy"]["dosavadniZaloha"], 2544)
        self.assertEqual(by_year[2023]["ztraty"], [{"rok": 2022, "uplatneno": 50000, "proDalsiRok": 30000}])
        self.assertEqual(by_year[2024]["ztraty"], [{"rok": 2022, "uplatneno": 30000, "proDalsiRok": 0}])
        self.assertEqual(by_year[2023]["vstup"]["pojistne"]["duchodoveZalohy"]["dosavadniZaloha"], 2841)
        for y in years:
            one, = run_model({"rok": y["rok"], "korekce": "zadne", "varianty": [y["vstup"]]})["varianty"]
            self.assertEqual(one["castky"], y["castky"])

    def test_years_from_2023(self):
        years = json.loads(self.cli("roky", EXAMPLES / "roky-2023.md", "--json"))["roky"]
        self.assertEqual([y["rok"] for y in years], list(range(2023, 2028)))
        self.assertEqual([y["ztraty"] for y in years], [
            [], [{"rok": 2023, "uplatneno": 50000, "proDalsiRok": 30000}],
            [{"rok": 2023, "uplatneno": 30000, "proDalsiRok": 0}], [], []])
        second = years[1]["vstup"]["pojistne"]
        self.assertEqual(second["duchodoveZalohy"]["dosavadniZaloha"], 2944)
        self.assertEqual(second["zdravotniZalohy"]["prehled"]["vymerovaciZaklad"], 241944)
        for y in years:
            one, = run_model({"rok": y["rok"], "korekce": "zadne", "varianty": [y["vstup"]]})["varianty"]
            self.assertEqual(one["castky"], y["castky"])
        self.assertEqual(years[2]["vstup"]["pojistne"]["duchodoveZalohy"]["dosavadniZaloha"], 3852)

    def test_years_from_2024(self):
        path = EXAMPLES / "roky-2024.md"
        years = json.loads(self.cli("roky", path, "--json"))["roky"]
        self.assertEqual([y["rok"] for y in years], [2024, 2025, 2026, 2027])
        self.assertEqual([y["ztraty"] for y in years], [
            [], [{"rok": 2024, "uplatneno": 50000, "proDalsiRok": 30000}],
            [{"rok": 2024, "uplatneno": 30000, "proDalsiRok": 0}], []])
        second = years[1]["vstup"]["pojistne"]
        for key, base, expected, last in (("zdravotniZalohy", "vymerovaciZaklad", 263802, 2968),
                                           ("duchodoveZalohy", "danovyZaklad", 0, 3852)):
            self.assertEqual(second[key], {"dosavadniZaloha": last,
                                           "prehled": {"mesic": 4, base: expected, "mesicuVykonu": 12}})
        for y in years:
            one, = run_model({"rok": y["rok"], "korekce": "zadne", "varianty": [y["vstup"]]})["varianty"]
            self.assertEqual(one["castky"], y["castky"])
        variant = self.write("""roky
rok 2024
    osvc.zivnost = 500 000
    pojistne.duchodoveHlavniMesicu = 12
    pojistne.duchodoveZalohy.dosavadniZaloha = 3 852
rok 2025 z 2024
    mesicPrehledu = 4
    pojistne.duchodoveZalohy.dosavadniZaloha = 5 000""")
        _, following = json.loads(self.cli("roky", variant, "--json"))["roky"]
        self.assertEqual(following["vstup"]["pojistne"]["duchodoveZalohy"]["dosavadniZaloha"], 5000)

    def test_years(self):
        path = EXAMPLES / "roky.md"
        data = json.loads(self.cli("preloz", path))
        self.assertEqual(data["roky"][1], {"rok": 2026, "zmeny": {"osvc": {"zivnost": 250000}}})
        result = json.loads(self.cli("roky", path, "--json"))
        self.assertEqual([y["castky"]["danPoBonusu"] for y in result["roky"]], [59160, 59160, 69660])
        self.assertEqual([(t["puvod"], t["hodnota"]) for y in result["roky"] for t in y["prenosy"]],
                         [(2025, 80000), (2025, 30000)])
        self.assertEqual([r["ztraty"] for r in result["roky"]],
                         [[], [{"rok": 2025, "uplatneno": 50000, "proDalsiRok": 30000}],
                          [{"rok": 2025, "uplatneno": 30000, "proDalsiRok": 0}]])
        self.assertTrue(result["roky"][1]["poznamky"])
        self.assertIsNone(result["soucet"]["tokPoOdvodech"])
        for entry in result["roky"]:
            one = run_model({"rok": entry["rok"], "varianty": [entry["vstup"]]})["varianty"][0]
            self.assertEqual(one["castky"], entry["castky"])
        self.assertIn("roky", self.cli("spocitej", path, error=True))
        self.assertIn("spocitej", self.cli("roky", EXAMPLES / "domacnost.md", error=True))

    def test_deferred_advances(self):
        """Rucne zadana nula se tyka jen daneho roku. Pozdejsi splatnosti si ponechaji puvodni rok."""
        for term, months in ((3, [3]), (6, [3, 6])):
            path = self.write(f"""roky
rok 2025
    osvc.zivnost = 4 200 000
rok 2026
    lhutaPriznani = {term}
    platbyDane.srazeneZalohy = 0
    platbyDane.ostatniDanoveZalohy = 0
rok 2027
    zamestnani = 0
    platbyDane.srazeneZalohy = 0""")
            _, second, third = json.loads(self.cli("roky", path, "--json"))["roky"]
            self.assertEqual(second["vstup"]["platbyDane"]["ostatniDanoveZalohy"], 0)
            self.assertEqual(second["prenosy"], [])
            self.assertIn("zadány ručně", second["poznamky"][0])
            self.assertEqual([(t["puvod"], t["zdroj"]) for t in third["prenosy"]],
                             [(2025, f"zaloha § 38a splatna v mesici {m}") for m in months])
            self.assertEqual(third["vstup"]["platbyDane"]["ostatniDanoveZalohy"],
                             sum(t["hodnota"] for t in third["prenosy"]))

    def test_annual_fields_and_estimates(self):
        path = self.write("""roky
korekce = "zadne"
rok 2026
    zamestnani = 600 000
    platbyDane.srazeneZalohy = 60 000
rok 2027 z 2026
    lhutaPriznani = 4
rok 2028
    odhad.rustPrumerneMzdy = 5
    odhad.rustMinimalniMzdy = 3
    zamestnani = 650 000""")
        a, b, c = json.loads(self.cli("ukaz", path, "--json"))["roky"]
        self.assertEqual(a["puvod"]["zamestnani"], b["puvod"]["zamestnani"])
        self.assertNotEqual(c["puvod"]["zamestnani"], b["puvod"]["zamestnani"])
        self.assertNotIn("platbyDane", b["vstup"])
        self.assertNotIn("platbyDane.srazeneZalohy", b["puvod"])
        self.assertEqual(json.loads(self.cli("roky", path, "--json"))["roky"][2]["odhad"]["pravidlaRoku"], 2027)
        for code in ["rok 2025 z 2024", "rok 2025\nrok 2027", 'rok 2025\nvarianta "x"',
                     "rok 2025\nrok 2026 z 2023", "rok 2025\nrok 2026 z 2025\nodeber platbyDane"]:
            with self.subTest(code=code), self.assertRaises(ScenarioError):
                compile_document(self.write("roky\n" + code))

    def test_decimal_and_fences(self):
        path = self.root / "vstup.md"
        text = '''\ufeffVysvětlení. Toto není vstup.
````markdown
```alenka
odpocty.dary = ?
```
````
~~~alenka
rok 2026
korekce = "zadne"
varianta "Test #1"  # poznámka
    ostatni.cpPrijmy = 100\u202f000,01 Kč
    ostatni.cpNaklady = 100 000.00
~~~
# Další blok
```alenka
    osobni.deti = [
        {"poradi": 1, "ztpp": false}, # komentář
        true
    ]
```
'''
        path.write_text(text, encoding="utf-8")
        raw = self.cli("preloz", path)
        self.assertEqual(raw, self.cli("preloz", path))
        data = json.loads(raw, parse_float=Decimal)
        self.assertEqual(data["varianty"][0]["ostatni"]["cpPrijmy"], Decimal("100000.01"))
        self.assertEqual(data["varianty"][0]["nazev"], "Test #1")
        self.assertEqual(data["korekce"], "zadne")
        self.assertNotIn("poznámka", raw)
        self.assertIn("100 000,01", self.cli("ukaz", path))

    def test_legacy_blocks(self):
        path = self.root / "plán.md"
        data = self.root / "mzda.md"

        def translate(first, second):
            text = (f"```{first}\nverze 1\nrok 2026\nvarianta A\n```\n\n## Příjmy\n\n"
                    f"~~~{second}\npouzij mzda.md\n~~~\n")
            path.write_text(text, encoding="utf-8")
            data.write_text(f"```{first}\nzamestnani = 600000\n```\n", encoding="utf-8")
            result = self.cli("preloz", path)
            self.assertEqual(path.read_text(encoding="utf-8"), text)
            return result

        expected = translate("alenka", "alenka")
        self.assertEqual(json.loads(expected)["varianty"][0]["zamestnani"], 600000)
        for tags in [(first, second) for first in ("alenka", "berne", "dane") for second in ("alenka", "berne", "dane")]:
            with self.subTest(tags=tags):
                self.assertEqual(translate(*tags), expected)

    def test_block_diagnostics(self):
        path = self.root / "plán.md"
        for tag in ("alenka", "berne", "dane"):
            for suffix, message in [(" navíc\n```", f"Za značkou {tag}"), ("\nrok 2026", f"Blok {tag} nemá")]:
                with self.subTest(tag=tag, suffix=suffix):
                    path.write_text(f"# Plán\n\n```{tag}{suffix}\n", encoding="utf-8")
                    with self.assertRaisesRegex(ScenarioError, f"plán.md:3:1: {message}"):
                        compile_document(path)
        path.write_text("```alenka-model\nrok 2026\n```\n", encoding="utf-8")
        with self.assertRaisesRegex(ScenarioError, r"Chybí blok alenka\.$"):
            compile_document(path)
        # Blok, ktery by se jinak bez upozorneni vynechal. Ukazka v delsi ohradce zustava cizi.
        valid = "```alenka\nrok 2026\nvarianta A\n    zamestnani = 600000\n```\n\n"
        for tag in ("Alenka", "ALENKA", "alenka,", "{alenka}", "{.alenka}", "Berne", "{berne}", "Dane"):
            path.write_text(valid + f"```{tag}\nvarianta B z A\n```\n", encoding="utf-8")
            with self.subTest(tag=tag), self.assertRaisesRegex(ScenarioError, "plán.md:7:1: .*označte přesně alenka"):
                compile_document(path)
        path.write_text(valid + "- Změna\n\n    ```alenka\n    varianta B z A\n    ```\n", encoding="utf-8")
        with self.assertRaisesRegex(ScenarioError, "plán.md:9:1: .*nejvýše třemi mezerami"):
            compile_document(path)
        path.write_text(valid + "~~~~markdown\n```Alenka\n    ```alenka\n~~~~\n", encoding="utf-8")
        self.assertEqual(len(compile_document(path).sections), 1)

    def test_header_diagnostics(self):
        for header, message in [
                ("varianta „A“", "rovných uvozovek"), ("varianta 'A'", "rovných uvozovek"),
                ('varianta "A":', "smí následovat jen z"), ("varianta A, B", "Nejasný název"),
                ("osoba já Já", "ID 'já' musí začínat písmenem"), ("firma 1a Jan", "ID '1a' musí začínat písmenem"),
                ("osoba jan", "Uveďte ID a název")]:
            with self.subTest(header=header), self.assertRaisesRegex(ScenarioError, "plán.md:5:1: .*" + message):
                compile_document(self.write(f"rok 2026\n{header}\n    zamestnani = 600000"))
        path = self.write("rok 2026\nvarianta A\n    zamestnani = 600000")
        self.assertIn("Zadání žádný průzkum neobsahuje", self.cli("spocitej", path, "--pruzkum", "X", error=True))

    def test_question_marks_are_not_zero(self):
        self.write("  odpocty.uroky = ?", "sdilene/uver.md")
        path = self.write('rok 2026\npouzij "sdilene/uver.md"\nvarianta "A"\nzamestnani = ?')
        issues = json.loads(self.cli("over", path, "--json", error=True))["chyby"]
        self.assertEqual([i["druh"] for i in issues], ["chybi", "chybi"])
        self.assertEqual([(i["pole"], i["soubor"], i["radek"], i["sloupec"]) for i in issues],
                         [("odpocty.uroky", "sdilene/uver.md", 4, 3), ("zamestnani", "plán.md", 7, 1)])
        self.cli("preloz", path, error=True)
        self.cli("spocitej", path, error=True)

    def test_foreign_credit_amounts(self):
        path = self.write('''rok 2026
varianta "A"
  zapocetZahranicniDane:
    - stat = A
      prijem = 10000
      dan = 1000,40
      sazbaSmlouvy = 15 %''')
        issue, = json.loads(self.cli("over", path, "--json", error=True))["chyby"]
        self.assertEqual((issue["pole"], issue["radek"]), ("$.varianty[0].zapocetZahranicniDane[0].dan", 9))
        self.assertIn("doc/vstup/prijmy.md#částky-po-přepočtu-měny", issue["zprava"])

    def test_model_diagnostics(self):
        self.write("  pojistne.zdravotniMinimumMesicu = 13", "sdilene/poj.md")
        path = self.write('rok 2026\npouzij "sdilene/poj.md"\nvarianta "A"')
        issue, = json.loads(self.cli("over", path, "--json", error=True))["chyby"]
        self.assertEqual((issue["soubor"], issue["radek"], issue["druh"]), ("sdilene/poj.md", 4, "model"))
        self.assertIn("zdravotniMinimumMesicu", issue["pole"])
        self.write("osvc.preklep = 1", "sdilene/poj.md")
        self.assertIn("osvc.preklep", self.cli("preloz", path, error=True))
        path = self.write("roky\nrok 2025\nrok 2026 z 2025\n  osvc.zivnost = -1")
        self.assertIn("plán.md:7:3", self.cli("roky", path, error=True))
        path = self.write("roky\nrok 2025\nosvc = 1\nrok 2026 z 2025")
        self.assertIn("plán.md:6:1", self.cli("roky", path, error=True))
        path = self.write("roky\nrok 2025\nosvc.zivnost = 1 200 000\nrok 2026 z 2025\nplatbyDane = 7")
        self.assertIn("plán.md:8:1", self.cli("roky", path, error=True))
        path = self.write("roky\nrok 2025\nrok 2026 z 2025\nmesicPrehledu = true")
        self.assertIn("plán.md:7:1", self.cli("roky", path, error=True))
        # Chyba bez cesty k poli patri k roku, ve kterem vznikla.
        for code, line in [('rok 2028\nvarianta "A"\nzamestnani = 1', 4),
                           ("roky\nrok 2027\nzamestnani = 1\nrok 2028 z 2027", 7)]:
            issue, = json.loads(self.cli("over", self.write(code), "--json", error=True))["chyby"]
            self.assertEqual((issue["radek"], issue["sloupec"], issue["druh"]), (line, 1, "model"))
            self.assertRegex(issue["zprava"], "nepodporované období 2028 .*doplňte odhad.prumernaMzda")
        self.assertIn("plán.md:4:1: nepodporované období 2019 pro roční DPFO\n",
                      self.cli("spocitej", self.write('rok 2019\nvarianta "A"\nzamestnani = 1'), error=True))

    def test_unknown_investment_keys(self):
        path = self.write('rok 2026\nvarianta "A"\n  ostatni.futures = 500000\n  ostatni.cpPrijm = 200000\n'
                          'varianta "B"\n  kapital.fond = 10')
        issues = json.loads(self.cli("over", path, "--json", error=True))["chyby"]
        self.assertEqual({(e["pole"], e["radek"]) for e in issues},
                         {("$.varianty[0].ostatni.futures", 6), ("$.varianty[0].ostatni.cpPrijm", 7),
                          ("$.varianty[1].kapital.fond", 9)})
        path = self.write("roky\nrok 2025\nrok 2026 z 2025\n  ostatni.futures = 500000\n  kapital.fond = 10")
        issues = json.loads(self.cli("roky", path, "--json", error=True))["chyby"]
        self.assertEqual({e["radek"] for e in issues}, {7, 8})
        self.assertTrue(all(e["zprava"].startswith("rok 2026: ") for e in issues))

    def test_scenario_version(self):
        annual = 'rok 2026\nvarianta "A"\nzamestnani = 120000'
        legacy = self.write(annual, "stary.md")
        path = self.write('# Komentář\n\n  verze 1 # Pro celý soubor\n```\nText\n```alenka\n' + annual)
        self.assertEqual(self.cli("preloz", path), self.cli("preloz", legacy))
        self.assertEqual(compile_document(path).site.line, 10)
        for file in (path, legacy):
            for command in ("otazky", "ukaz", "over"):
                self.assertEqual(json.loads(self.cli(command, file, "--json"))["verzeScenare"], 1)
        self.assertIn("Verze scénáře 1", self.cli("ukaz", path))
        self.assertNotIn("verzeScenare", compile_document(path).data)
        self.assertEqual(self.cli("spocitej", path, "--json"), self.cli("spocitej", legacy, "--json"))

    def test_invalid_scenario_version(self):
        annual = 'rok 2026\nvarianta "A"'
        for header in ("verze", "verze 0", "verze 01", "verze -1", "verze 1.0", "verze 1 2",
                       "verze = 1", "verze 1\nverze 1", "verze 1\n```\n```alenka\nverze 1"):
            with self.subTest(header=header), self.assertRaises(ScenarioError):
                compile_document(self.write(header + "\n" + annual))
        for code in ("verze 1", annual + "\nverze 1", 'verze 1\n' + annual + "\n```\n```alenka\nverze 1"):
            with self.subTest(code=code), self.assertRaises(ScenarioError):
                compile_document(self.write(code))
        path = self.write('  verze 2\n' + annual)
        issue, = json.loads(self.cli("otazky", path, "--json", error=True))["chyby"]
        self.assertEqual((issue["druh"], issue["radek"], issue["sloupec"]), ("verze", 4, 3))
        self.assertIn("Nepodporovaná verze scénáře 2", issue["zprava"])

    def test_versions_across_files(self):
        timeline = self.write('verze 1\nroky\nrok 2025\nprevezmi "rok.md" variantu "A"\nrok 2026 z 2025')
        year = 'rok 2025\nvarianta "A"\npouzij "a.md"'
        self.write(year, "rok.md")
        self.write('verze 1\npouzij "b.md"', "a.md")
        self.write("zamestnani = 300000", "b.md")
        doc = compile_document(timeline)
        self.assertEqual(doc.data["roky"][0]["varianta"]["zamestnani"], 300000)
        self.assertEqual(doc.version, 1)
        self.write("verze 2\nzamestnani = 300000", "b.md")
        issue, = json.loads(self.cli("otazky", timeline, "--json", error=True))["chyby"]
        self.assertEqual((issue["druh"], issue["soubor"], issue["radek"]), ("verze", "b.md", 4))
        for part in ("a.md:5", "verzi 2", "verzi 1", "migrací"):
            self.assertIn(part, issue["zprava"])
        self.write("verze 2\n" + year, "rok.md")
        # Konflikt musi zustat chybou, i az ctecka rozpozna obe verze.
        with patch("scenario_reader.SUPPORTED_VERSIONS", (1, 2)):
            with self.assertRaisesRegex(ScenarioError, "rok.md:4:1.*plán.md:7"):
                compile_document(timeline)
            self.write('verze 2\nroky\nrok 2025\nprevezmi "rok.md" variantu "A"\nrok 2026 z 2025')
            with self.assertRaisesRegex(ScenarioError, "a.md:4:1.*rok.md:7"):
                compile_document(timeline)
            self.write('pouzij "b.md"', "a.md")
            with self.assertRaisesRegex(ScenarioError, "verzi 1 .*bez uvedené verze"):
                compile_document(timeline)
            self.write('verze 2\npouzij "b.md"', "a.md")
            self.assertEqual(compile_document(timeline).version, 2)

    def test_version_conflict_before_selection(self):
        path = self.write('verze 1\nrok 2026\nvarianta "A"\nzamestnani = 120000\n'
                          'varianta "B"\npouzij "podklad.md"')
        child = self.write("verze 2\nzamestnani = ?", "podklad.md")
        original = child.read_bytes()
        for args in [("over", path, "--pripravene"), ("preloz", path, "--varianta", "A"),
                     ("snimek", "vytvor", path, "--pripravene")]:
            with self.subTest(command=args[0]):
                error = self.cli(*args, error=True)
                self.assertIn("podklad.md:4:1", error)
                self.assertIn("plán.md:9", error)
                self.assertEqual(child.read_bytes(), original)

    def test_scoped_includes(self):
        path = self.write('rok 2026\nvarianta "A"\npouzij "../spolecne/a.md"', "2026/rok.md")
        self.write('pouzij "b.md"', "spolecne/a.md")
        self.write("odpocty.dary = 1000", "spolecne/b.md")
        self.cli("preloz", path, error=True)
        data = json.loads(self.cli("preloz", path, "--koren", self.root))
        self.assertEqual(data["varianty"][0]["odpocty"]["dary"], 1000)
        self.write('pouzij "a.md"', "spolecne/b.md")
        self.assertIn("Cyklus", self.cli("preloz", path, "--koren", self.root, error=True))
        (path.parent / "odkaz.md").symlink_to(self.root / "spolecne/a.md")
        for target in ["odkaz.md", "/mimo.md", "https://example.org/a.md", "chybi.md", "data.json"]:
            with self.subTest(target=target), self.assertRaises(ScenarioError):
                compile_document(self.write(f'rok 2026\nvarianta "A"\npouzij "{target}"', "2026/rok.md"))

    def test_included_subject_ends_with_file(self):
        self.write("osoba jan Jan\n    zamestnani = 120000", "osoba.md")
        self.write("pouzij osoba.md", "lide.md")
        with self.assertRaisesRegex(ScenarioError, "plán.md:6:1: .*Společné údaje patří pod hlavičku subjektu"):
            self.compiled("rok 2026\npouzij lide.md\nodpocty.dary = 1000\nvarianta A")

    def test_ambiguous_or_damaged_input(self):
        base = 'rok 2026\nvarianta "A"\n'
        self.write('varianta "B"', "other.md")
        for code in ['varianta "A"', 'varianta "B" z "C"', "odeber osvc", "zamestnani = null",
                     "zamestnani = 1 50", "zamestnani = 1+2", "zamestnani = NaN", "zamestnani = 1e50000",
                     "osvc.zivnost = 1\nosvc.zivnost = 2", 'osvc = {"zivnost": 1, "zivnost": 2}',
                     "osvc = {}\nosvc.zivnost = 1", 'pouzij "other.md"', 'varianta "B" z "A"\nodeber preklep',
                     'osobni.deti = [false', "rok 2027", 'zaklad = "A"']:
            with self.subTest(code=code), self.assertRaises(ScenarioError):
                compile_document(self.write(base + code))
        for text in ["Pouze próza", "```alenka\nrok 2026", "```alenka\n```"]:
            path = self.root / "vadny.md"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(ScenarioError):
                compile_document(path)

    def test_list_replaced_and_removed(self):
        path = self.write('''rok 2026
varianta "A"
    osobni.deti = [false, true]
    odpocty.dary = 1 000
varianta "B" z "A"
    osobni.deti = [false]
    odeber odpocty.dary
varianta "C" z "B"
    odpocty.dary = 0''')
        a, b, c = json.loads(self.cli("ukaz", path, "--json"))["varianty"]
        self.assertEqual(b["vstup"]["osobni"]["deti"], [False])
        self.assertNotIn("odpocty.dary", b["puvod"])
        self.assertEqual(c["vstup"]["odpocty"]["dary"], 0)
        self.assertNotEqual(a["puvod"]["odpocty.dary"], c["puvod"]["odpocty.dary"])


class HandwrittenTests(ScenarioCase):
    def plan(self, body, **options):
        return compile_document(self.write("verze 1\nrok 2026\nvarianta Základ\n" + body), **options)

    def test_scalars(self):
        for text in ["15.03.2026", "15.3.2026", "15. 3. 2026", "2026-03-15", '"2026-03-15"']:
            with self.subTest(date=text):
                self.assertEqual(self.plan("datum = " + text).data["varianty"][0]["datum"], "2026-03-15")
        for text in ["12500", "12 500", "12_500", "12 500 Kč", "12\u00a0500", "12\u202f500"]:
            with self.subTest(amount=text):
                self.assertEqual(self.plan("cena = " + text).data["varianty"][0]["cena"], 12500)
        data, = self.plan('''datum = 29.2.2024
puvod = Objednávka A
zarazeni = Servis počítače
vydaje = pausal
castka = -12 500,50 Kč
cena = 12500.50
sazba = 21%
podilNaZisku = 21 %
hlas = ano
dalsi = ne
text = "ano"
cislo = "1.3.2026"
nazevDokladu = "Objednávka #1 zdroj potvrzeno" # komentář''').data["varianty"]
        self.assertEqual(data, dict(nazev="Základ", datum="2024-02-29", puvod="Objednávka A",
                                    zarazeni="Servis počítače", vydaje="pausal", castka=Decimal("-12500.50"),
                                    cena=Decimal("12500.50"), sazba=21, podilNaZisku=21, hlas=True, dalsi=False,
                                    text="ano", cislo="1.3.2026", nazevDokladu="Objednávka #1 zdroj potvrzeno"))

    def test_lists(self):
        for text in ['= ["jan", "eva", "klara"]', "= [jan, eva, klara]", "= [jan eva klara]",
                     ": jan eva klara", ": jan, eva, klara", "= [\njan eva # rodiče\nklara\n]"]:
            with self.subTest(text=text):
                self.assertEqual(self.plan("clenove" + text).data["varianty"][0]["clenove"], ["jan", "eva", "klara"])
        doc = self.plan('''spravci: petra
mesice: 1..3 5 7..12
mzda.jan: 6x60000 6x90000
mzda.eva: 60 000; 90 000
castky: 100,50; 200,25
hodnota = 1,2
polozky = [1,2]
dalsi = []
dny: 1.1.2026 15.3.2026
priznaky: ano ne false true
nazvy: "Jan Novák" "ABC, s.r.o." "A; B" "zdroj"
volby = [60000 [60000 90000] 120000]
mesic = [0 {"od":15, "castka":18000} 10x36001]
ceny = [12 000 Kč, 1_000, 6x8000]''')
        row, = doc.data["varianty"]
        self.assertEqual(row["spravci"], ["petra"])
        self.assertEqual(row["mesice"], [1, 2, 3, 5, 7, 8, 9, 10, 11, 12])
        self.assertEqual(row["mzda"], dict(jan=[60000] * 6 + [90000] * 6, eva=[60000, 90000]))
        self.assertEqual(row["castky"], [Decimal("100.50"), Decimal("200.25")])
        self.assertEqual((row["hodnota"], row["polozky"], row["dalsi"]), (Decimal("1.2"), [1, 2], []))
        self.assertEqual(row["dny"], ["2026-01-01", "2026-03-15"])
        self.assertEqual(row["priznaky"], [True, False, False, True])
        self.assertEqual(row["nazvy"], ["Jan Novák", "ABC, s.r.o.", "A; B", "zdroj"])
        self.assertEqual(row["volby"], [60000, [60000, 90000], 120000])
        self.assertEqual(row["mesic"], [0, {"od": 15, "castka": 18000}] + [36001] * 10)
        self.assertEqual(row["ceny"], [12000, 1000] + [8000] * 6)

    def test_metadata(self):
        doc = self.plan('''zamestnani = 600 000 zdroj Zaměstnavatel potvrzeno 15. 2. 2027
odpocty.uroky = ~36 000 zdroj Banka
odpocty.dary = ? zdroj "Doklad #3"
mesice: 1..6 zdroj Výkaz práce potvrzeno 2026-07-01''', pending=True)
        self.assertEqual(doc.notes(), [{"zamestnani": dict(stav="znamy", zdroj="Zaměstnavatel", potvrzeno="2027-02-15"),
                                        "odpocty.uroky": dict(stav="odhad", zdroj="Banka"),
                                        "odpocty.dary": dict(stav="chybi", zdroj="Doklad #3"),
                                        "mesice": dict(stav="znamy", zdroj="Výkaz práce", potvrzeno="2026-07-01")}])
        self.assertEqual(doc.data["varianty"][0]["odpocty"], {"uroky": 36000, "dary": "?"})

    def test_names_and_references(self):
        self.write("verze 1\ndary = 100 zdroj Spolek", "sdilene/dary.md")
        self.write('''rok 2026
osoba jan Jan Novák
    odpocty:
        pouzij sdilene/dary.md
varianta Základ
    zamestnani = 600 000
varianta "Příjem z práce" z Základ
    zamestnani = 720 000
varianta Vyšší mzda z "Příjem z práce"
    zamestnani = 840 000
prozkoumej Různé mzdy z Vyšší mzda
    zamestnani: 840 000; 900 000
    subjekt = jan
    cil = nejnizsiDan''', "rok.md")
        data = compile_document(self.root / "rok.md").data
        self.assertEqual(data["subjekty"]["jan"]["nazev"], "Jan Novák")
        self.assertEqual(data["varianty"][-1]["zaklad"], "Příjem z práce")
        self.assertEqual(data["pruzkumy"], [dict(nazev="Různé mzdy", zaklad="Vyšší mzda", subjekt="jan",
                                                cil="nejnizsiDan", volby=[dict(pole="jan.zamestnani",
                                                                              hodnoty=[840000, 900000])])])
        yearly = compile_document(self.write("roky\nrok 2026\nprevezmi rok.md variantu Vyšší mzda"))
        self.assertEqual(yearly.data["roky"][0]["varianta"]["udaje"]["jan"], dict(zamestnani=840000, odpocty={"dary": 100}))
        self.assertEqual(yearly.notes()[0]["jan.odpocty.dary"]["zdroj"], "Spolek")

    def test_malformed(self):
        for bad in ["= 29.2.2026", "= 2026-13-01", "= 31.4.2026", "= 1.1.26", "= 12_34", "= 1 00 Kč",
                    "= 10 000 %", "= 21%", "= 2x100", "= 1..12", "= ~?", '= 1 zdroj ""', "= 1 zdroj", "= zdroj Banka",
                    "= ? potvrzeno 1.1.2026", "= ~1 potvrzeno 1.1.2026", "= 1 potvrzeno 31.2.2026",
                    "= 1 zdroj A zdroj B", "= 1 potvrzeno 2.2.2026 zdroj A", '= "neukončeno',
                    "= [1,,2]", "= [1,]", "= [1, null]", "= [ne true, ano]", '= [{"x":1,"x":2}]',
                    ": 1;;2", ": 1..13", ": 4..1", ": 0..1", ": 0x1", ": 10001x1", ": 10000x1 2",
                    ": 2x3x4", ": 2x[1,2]", ": 1..", ": 60 000 90 000", ": 6x60 500", ": 1 000", ": 1 + 2"]:
            with self.subTest(bad=bad), self.assertRaises(ScenarioError):
                self.plan("cena" + bad)
        for bad in ["varianta A z B z C", "varianta A z", "dph.prodeje = csv moje data.csv",
                    "pouzij moje data.md", "odeber pole", "- id = a", "x:\n  - id = a\n    id = b",
                    "x:\n  - id = a\n  id = b", "x:\n  - id = a\n     castka = 1", "x:\n  - odeber id"]:
            with self.subTest(bad=bad), self.assertRaises(ScenarioError):
                self.plan(bad)

    def test_nested_objects(self):
        body = '''dph.prodeje:
    - id = servis
      druh = sluzba
      datum = 10.6.2026
      cena = 5000
      sDani = ne
      sazba = 21%
      zarazeni = Servis počítače
      puvod = Objednávka A
      platby:
        - datum = 12.6.2026
          castka = ~2000 zdroj Odhad
        - datum = 14.6.2026
          castka = ? zdroj Objednávka
varianta Kopie z Základ
varianta Bez prodeje z Základ
    dph.prodeje = []'''
        doc = self.plan(body, pending=True)
        a, b, c = doc.pending()
        self.assertEqual(a["chybi"], b["chybi"])
        self.assertEqual(a["chybi"][0]["pole"], "dph.prodeje[0].platby[1].castka")
        self.assertEqual(a["chybi"][0]["radek"], 20)
        self.assertEqual(a["odhady"][0]["pole"], "dph.prodeje[0].platby[0].castka")
        self.assertEqual((c["chybi"], c["odhady"]), ([], []))
        with self.assertRaises(ScenarioError):
            self.plan(body)
        self.assertEqual(self.plan(body, ready=True).data["varianty"], [{"nazev": "Bez prodeje", "dph": {"prodeje": []}}])
        self.plan(body.replace("? zdroj", "500,0011 zdroj"))
        problem, = json.loads(self.cli("over", self.root / "plán.md", "--json", error=True))["chyby"]
        self.assertEqual((problem["radek"], problem["sloupec"]), (20, 11))
        self.assertEqual(problem["pole"], "$.varianty[0].dph.prodeje[0].platby[1].castka")

    def test_positions_in_object_list(self):
        body = '''dpp:
    - platce = 1
      mesic = 1
      odmeny: 3000 10000
      prohlaseni = ano
    - platce = 1
      mesic = 2
      odmeny: ~3000 10000 zdroj Dohody
      prohlaseni = ano'''
        doc = self.plan(body)
        key = "dpp[1].odmeny"
        issue, = doc.model_error(ValueError(f"$.varianty[0].{key}[1]: chyba")).issues
        self.assertEqual((issue["radek"], issue["sloupec"]), (14, 7))
        with self.assertRaises(ScenarioError) as error:
            self.plan(body + "\n      mesic = 3")
        self.assertEqual(error.exception.issues[0]["pole"], "dpp[1].mesic")
        self.plan(body)
        self.cli("snimek", "vytvor", self.root / "plán.md", "--vystup", self.root / "dohody.json")
        series = self.write("roky\nrok 2025\nzamestnani = 250000\nrok 2026\nprevezmi dohody.json variantu Základ")
        output = self.cli("ukaz", series)
        self.assertIn(f"{key} = [3000,10000]  (dohody.json:1:1, odhad, Dohody)", output)

    def test_example_and_snapshot(self):
        path = EXAMPLES / "rucne.md"
        self.cli("over", path)
        a, b, c = json.loads(self.cli("preloz", path))["varianty"]
        self.assertEqual(a["udaje"]["atelier"]["dppo"]["polozky"],
                         [dict(id="jaro", duvod="reprezentace", castka=10000),
                          dict(id="podzim", duvod="reprezentace", castka=5000)])
        self.assertEqual(b["udaje"]["atelier"]["mzda"]["jan"], [60000] * 6 + [90000] * 6)
        self.assertEqual(c["udaje"]["rodina"]["deti"]["klara"]["uplatnuje"], "eva")
        key = "atelier.dppo.polozky[1].castka"
        origins = json.loads(self.cli("ukaz", path, "--json"))["puvod"]
        self.assertEqual(origins["Základ"][key]["zdroj"], "Podzimní setkání")
        self.assertEqual(origins["Základ"][key], origins["Vyšší mzda"][key])
        self.assertIn(key, self.cli("ukaz", path))
        snapshot = self.root / "snimek.json"
        self.cli("snimek", "vytvor", path, "--vystup", snapshot)
        series = compile_document(self.write("roky\nrok 2026\nprevezmi snimek.json variantu Základ"))
        self.assertEqual(series.notes()[0][key]["zdroj"], "Podzimní setkání")

    def test_csv_cells(self):
        path = self.root / "prodeje.csv"
        header = "id;druh;datum;cena;sDani;sazba;zarazeni;puvod\n"
        path.write_text(header + "a;sluzba;1. 3. 2026;12_500,50 Kč;ano;21%;01.02.2026;ne\n"
                        + "b;sluzba;2.3.2026;1200;ne;21;;", encoding="utf-8")
        a, b = self.plan("dph.prodeje = csv prodeje.csv").data["varianty"][0]["dph"]["prodeje"]
        self.assertEqual(a, dict(id="a", druh="sluzba", datum="2026-03-01", cena=Decimal("12500.50"),
                                 sDani=True, sazba=21, zarazeni="01.02.2026", puvod="ne"))
        self.assertIs(b["sDani"], False)


class EvidenceTests(ScenarioCase):
    def csv(self, text, name="data.csv"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        return path

    def test_field_named_volba(self):
        """Volba s rovnitkem je pole evidence, bez nej patri do pruzkumu."""
        doc = self.compiled("rok 2026\nvarianta A\ndph:\n    volba = 1. 3. 2026")
        self.assertEqual(doc.data["varianty"][0]["dph"], {"volba": "2026-03-01"})
        with self.assertRaisesRegex(ScenarioError, "kdyby a volba patří přímo pod hlavičku průzkumu"):
            self.compiled("rok 2026\nvarianta A\nvolba A")

    def test_scoped_groups(self):
        self.write('verze 1\npodilNaKapitalu = 30 %\npodilNaZisku = 40 %', "podil.md")
        path = self.write('''rok 2026
osoba jan "Jan"
osoba eva "Eva"
firma atelier "Ateliér"
    ucast.jan:  # Soucasti podilu
        pouzij "podil.md"
    mzda:
        jan = 60 000 Kč
        eva = 35 000 Kč
    vyplataZisku = 0

varianta "A"
varianta "B" z "A"
    atelier:
        mzda:
            odeber eva
            jan = [
                100, 200
            ]
        starsiZisk = ~200 Kč zdroj "Plán #2"
```

```alenka
    atelier.vyplataZisku = 200 Kč''')
        doc = compile_document(path)
        a, b = [v["udaje"]["atelier"] for v in doc.data["varianty"]]
        self.assertEqual(a["ucast"]["jan"], {"podilNaKapitalu": 30, "podilNaZisku": 40})
        self.assertEqual(a["mzda"], {"jan": 60000, "eva": 35000})
        self.assertEqual(b["mzda"], {"jan": [100, 200], "eva": None})
        self.assertEqual(b["vyplataZisku"], 200)
        self.assertEqual(doc.notes()[1]["atelier.starsiZisk"], {"stav": "odhad", "zdroj": "Plán #2"})
        self.assertEqual(doc.sections[1].sources["atelier.ucast.jan.podilNaZisku"].file, "podil.md")

    def test_group_errors(self):
        for body in ("a:", "a:\nb = 1", "a:\n  b:\n  c = 1", "a:\n  b = 1\n   c = 2",
                     'a:\n  varianta "B"', "a.b = 1\na:\n  b = 2", "a:\n  b = 1\na = 4"):
            with self.subTest(body=body), self.assertRaises(ScenarioError):
                compile_document(self.write('rok 2026\nvarianta "A"\n' + body))
        with self.assertRaises(ScenarioError) as error:
            compile_document(self.write('rok 2026\nvarianta "A"\nosvc:\n    zivnost = !'))
        issue, = error.exception.issues
        self.assertEqual((issue["pole"], issue["sloupec"]), ("osvc.zivnost", 15))

    def test_manual_csv_and_json(self):
        manual, csv = [EXAMPLES / name for name in ("dph.md", "dph-csv.md")]
        self.assertEqual(self.cli("dph", manual, "--formy", "--json"), self.cli("dph", csv, "--formy", "--json"))
        data = json.loads(self.cli("preloz", csv))
        self.assertEqual(data, compile_document(manual).data)
        a, b = data["varianty"]
        self.assertEqual(b["zaklad"], a["nazev"])
        self.assertNotIn("nakupy", b["dph"])
        for variant, price in [(a, 10100), (b, 12641)]:
            sale, = variant["dph"]["prodeje"]
            self.assertEqual(sale["id"], "servis")
            self.assertEqual(sale["platby"], [{"datum": "2026-05-20", "castka": 2000, "urcite": True},
                                              {"datum": "2026-06-18", "castka": price}])
            self.assertNotIn("id", variant["dph"]["vyporadani"][0])
        base = self.write('rok 2026\nvarianta "A"\ndph = ' + json.dumps(a["dph"]) +
                          '\nvarianta "B" z "A"\ndph.prodeje = []')
        expanded = run_model({"varianty": compile_document(base).data["varianty"]}, "rozbal")
        self.assertEqual(expanded[0]["dph"], a["dph"])
        self.assertEqual(expanded[1]["dph"]["prodeje"], [])
        shown = json.loads(self.cli("ukaz", csv, "--json", "--varianta", b["nazev"]))["varianty"][0]
        self.assertEqual(shown["vstup"]["dph"]["nakupy"], a["dph"]["nakupy"])
        key = "dph.prodeje.servis.platby.doplatek."
        self.assertEqual(shown["jmenaRadku"]["dph.prodeje.servis.platby"], ["zaloha", "doplatek"])
        self.assertEqual(shown["puvod"][key + "castka"]["soubor"], csv.name)
        self.assertEqual(shown["puvod"][key + "datum"]["soubor"], "dph/platby.csv")
        self.assertIn(key + "castka", self.cli("ukaz", csv))

    def test_foreign_purchases_from_csv(self):
        """Zahranicni sluzba z CSV da totez co rucni zapis a neznamy dodavatel zustane videt v kontrole i ve vypisu."""
        table = self.root / "nakupy.csv"
        table.write_text("id;dodavatel;plneni;datum;zaklad;sazba;ucel;zaplaceno;urcite;dan\n"
                         "licence;registrovanyVEu;sluzbaPodleOdberatele;12.05.2026;10000;21 %;plny;01.05.2026;ano;\n"
                         "nejasny;;;12.05.2026;500;21;plny;;;0\n")
        source = self.write("rok 2026\nvarianta A\n    dph.nakupy = csv nakupy.csv")
        result, = json.loads(self.cli("dph", source, "--json"))["varianty"]
        self.assertEqual([(p["id"], p["dan"], [e["datum"] for e in p.get("udalosti", [])]) for p in result["nakupy"]],
                         [("licence", 2100, ["2026-05-01"]), ("nejasny", 0, [])])
        text = self.cli("dph", source)
        for part in ("Obrat 0 Kč, plátcovství nevzniká", "Identifikovaná osoba od 2026-05-01, přihláška do 2026-05-18",
                     "ř. 5  licence", "Nákup nejasny · "):
            self.assertIn(part, text)
        self.assertIn("použijte příkaz dph.", self.cli("roky", source, error=True))
        review = self.cli("over", source)
        self.assertIn("dph.nakupy.nejasny.dodavatel", review)
        self.assertNotIn("dph.nakupy.licence.dodavatel", review)

    def test_control_statement(self):
        """Cislo dokladu je text i bez uvozovek. Vypis hlaseni ukaze lhutu i pole, ktera je treba doplnit."""
        (self.root / "nakupy.csv").write_text("id;datum;doruceno;zaklad;dan;sazba;ucel;dic;cisloDokladu\n"
                                              "stroj;10.05.2026;12.05.2026;10000;2100;21;plny;CZ87654321;0042\n")
        (self.root / "uplatneni.csv").write_text("id;nakup;obdobi;castka\nu;stroj;31.05.2026;2100\n")
        sold = """
    dph.prodeje.{0}:
        druh = sluzba
        datum = {1}.05.2026
        cena = 20 000 Kč
        sDani = ano
        sazba = 21 %
        zarazeni = Servis
        puvod = Objednávka
"""
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n    dph.ctvrtletne = ano\n    dph.pokracovani = ano\n"
                            "    dph.minulyObrat = 900 000 Kč\n    dph.nakupy = csv nakupy.csv\n    dph.uplatneni = csv uplatneni.csv" +
                            sold.format("oprava", 11) + "        cisloDokladu = 0002026001\n        dic = CZ12345678" +
                            sold.format("servis", 12) + '        cisloDokladu = "2026/7"')
        result, = json.loads(self.cli("dph", source, "--json"))["varianty"]
        report, = result["kontrolniHlaseni"]
        self.assertEqual([r["cisloDokladu"] for r in report["casti"]["A4"] + report["casti"]["B2"]], ["0002026001", "2026/7", "0042"])
        text = " ".join(self.cli("dph", source).split())
        for part in ("Kontrolní hlášení 2026-04-01 až 2026-06-30 A.4 řádků 2 B.2 řádků 1 lhůta 2026-07-27",
                     "doplňte dph.prodeje.servis.dic", "doplňte pravnickaOsoba"):
            self.assertIn(part, text)
        self.assertNotIn("dph.prodeje.oprava", text)
        self.assertIn("dph.pravnickaOsoba", self.cli("over", source))

    def test_reverse_charge_from_csv(self):
        """Podklady pro preneseni jdou zapsat do CSV a vypis u kazdeho dokladu uvede, kdo dan priznava a proc."""
        (self.root / "prodeje.csv").write_text(
            "id;druh;datum;cena;sDani;sazba;zarazeni;puvod;dic;cisloDokladu;preneseni;odberatelPlatce;ekonomickaCinnost;dohodaPreneseni;zdanenyZaklad\n"
            "fasada;dilo;12.05.2026;80000;ne;21;Oprava;Smlouva;CZ12345678;1;stavebniPrace;ano;ano;;\n"
            "mobily;zbozi;13.05.2026;60000;ne;21;Telefony;Objednávka;CZ12345678;2;mobilniTelefony;ano;ano;;40000\n"
            "tablety;zbozi;14.05.2026;60000;ne;21;Tablety;Objednávka;CZ12345678;3;prenosnePocitace;ano;ano;ano;\n")
        (self.root / "nakupy.csv").write_text(
            "id;datum;zaklad;sazba;ucel;dic;cisloDokladu;preneseni;dodavatelPlatce;ekonomickaCinnost\n"
            "leseni;12.05.2026;10000;21;bezNaroku;CZ87654321;4;stavebniPrace;ano;ano\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n    dph.pravnickaOsoba = ano\n"
                            "    dph.prodeje = csv prodeje.csv\n    dph.nakupy = csv nakupy.csv")
        result, = json.loads(self.cli("dph", source, "--json"))["varianty"]
        self.assertEqual([x["preneseni"]["pouzito"] for x in result["prodeje"] + result["nakupy"]], [True, False, True, True])
        text = " ".join(self.cli("dph", source).split())
        for part in ("Prodej fasada · Daň přiznává odběratel (§ 92e odst. 1)", "Prodej mobily · Vybrané zboží nepřesahuje 100 000 Kč",
                     "Nákup leseni · Daň přiznává odběratel", "ř. 25 fasada preneseni hodnota 80 000 Kč", "A.1 řádků 2", "B.1 řádků 1"):
            self.assertIn(part, text)

    def test_partial_deduction_from_csv(self):
        """Podily z CSV prijmou znak procenta. Vypis uvede kraceny odpocet, opravu odhadu i rocni vyporadani."""
        (self.root / "prodeje.csv").write_text(
            "id;druh;datum;cena;sDani;sazba;rezim;zarazeni;puvod\n"
            "kancelar;sluzba;31.12.2026;300000;ne;21;;Nájem;Smlouva\nbyt;sluzba;31.12.2026;700000;ne;;osvobozenoObrat;Nájem;Smlouva\n")
        (self.root / "nakupy.csv").write_text(
            "id;datum;doruceno;zaklad;dan;sazba;ucel;pomer;skutecnyPomer;majetek;rokPouziti;koeficientUplatneni\n"
            "strecha;01.12.2026;01.12.2026;100000;21000;21;kraceny;;;;;\n"
            "auto;01.12.2026;01.12.2026;50000;10500;21;plny;80 %;60;;;\n"
            "vytah;01.12.2025;01.12.2025;200000;42000;21;kraceny;;;ano;2026;20 %\n")
        (self.root / "uplatneni.csv").write_text("id;nakup;obdobi;castka;ctvrtletne\nu1;strecha;31.12.2026;21000;\n"
                                                 "u2;auto;31.12.2026;8400;\nu3;vytah;31.12.2025;42000;ne\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n    dph.pravnickaOsoba = ano\n"
                            "    dph.zalohovyKoeficient = 40 %\n    dph.prodeje = csv prodeje.csv\n"
                            "    dph.nakupy = csv nakupy.csv\n    dph.uplatneni = csv uplatneni.csv")
        result, = json.loads(self.cli("dph", source, "--json"))["varianty"]
        # Strecha 21 000 krat rozdil 30 a 40 %, vytah 42 000 krat rozdil 30 a 20 %.
        self.assertEqual(result["kraceni"], dict(zalohovyKoeficient=40, vyporadaciKoeficient=30, sNarokem=300000, bezNaroku=700000,
                                                 vyporadani=-2100 + 4200))
        text = " ".join(self.cli("dph", source).split())
        for part in ("Vypořádací koeficient 30 % s nárokem 300 000 Kč bez nároku 700 000 Kč zálohový 40 %",
                     "ř. 40 strecha odpocet základ 100 000 Kč DPH 21 000 Kč krácený odpočet", "ř. 45 auto opravaPomeru",
                     "ř. 50 byt vyuctovani hodnota 700 000 Kč", "ř. 52 krácený odpočet 8 400 Kč z 21 000 Kč, koeficient 40 %",
                     "ř. 53 roční vypořádání 2 100 Kč, koeficient 30 %"):
            self.assertIn(part, text)

    def test_registration_from_csv(self):
        """Sloupce nakupu pred registraci. Vypis uvede odpocet, zbyvajici roky i duvod, proc narok nevznikl."""
        (self.root / "nakupy.csv").write_text(
            "id;datum;doruceno;zaklad;dan;sazba;ucel;majetek;zbyvaKRegistraci;uvedenoDoUzivani;nemovitost\n"
            "zbozi;10.12.2025;10.12.2025;100 000,00;21 000,00;21;plny;;50 000,00;;\n"
            "stare;10.12.2024;10.12.2024;1000;210;21;plny;;1000;;\n"
            "dilna;10.03.2024;10.03.2024;200000;42000;21;plny;ano;200000;01.10.2025;ano\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 01.03.2026\n    dph.nakupy = csv nakupy.csv")
        text = " ".join(self.cli("dph", source).split())
        for part in ("Nákup zbozi · odpočet při registraci 2026-03-01 10 500 Kč Nákup",
                     "Nákup stare · odpočet při registraci 2026-03-01 0 Kč. Nákup je starší než 12 měsíců Nákup",
                     "Nákup dilna · odpočet při registraci 2026-03-01 37 800 Kč, zbývá 9 z 10 let",
                     "ř. 45 dilna registrace"):
            self.assertIn(part, text)

    def test_car_from_csv(self):
        """Limit u automobilu a jeho technickeho zhodnoceni ze sloupcu CSV."""
        (self.root / "nakupy.csv").write_text(
            "id;datum;doruceno;zaklad;dan;sazba;ucel;majetek;vybranyAutomobil;drivejsiDanAutomobilu;uvedenoDoUzivani\n"
            "auto;01.10.2026;01.10.2026;3000000;630000;21;plny;ano;ano;;\n"
            "zhodnoceni;01.11.2026;01.11.2026;100000;21000;21;plny;ano;ano;409500,00;\n"
            "druhe;01.12.2026;01.12.2026;3000000;630000;21;plny;ano;ano;;02.01.2027\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n    dph.nakupy = csv nakupy.csv")
        result, = json.loads(self.cli("dph", source, "--json"))["varianty"]
        self.assertEqual({x["id"]: x["narok"] for x in result["nakupy"]}, dict(auto=420000, zhodnoceni=10500, druhe=630000))

    def test_asset_changes_from_csv(self):
        """Historie pouziti a prodej majetku z CSV. Vypis uvede upravu u nakupu i na radku 60."""
        (self.root / "nakupy.csv").write_text(
            "id;datum;doruceno;zaklad;dan;sazba;ucel;majetek;nemovitost;hodnotaOpravy;vyrazeno;duvodVyrazeni\n"
            "stroj;10.03.2025;10.03.2025;100000;21000;21;plny;ano;;;;\n"
            "auto;10.03.2025;10.03.2025;200000;42000;21;plny;ano;;;15.05.2026;prodejBezNaroku\n"
            "strecha;10.03.2025;10.03.2025;300000;63000;21;plny;;;300 000,00;15.05.2026;prodejBezNaroku\n"
            "zbozi;10.03.2025;10.03.2025;100000;21000;21;plny;;;;;\n")
        (self.root / "uplatneni.csv").write_text(
            "id;nakup;obdobi;castka;ctvrtletne\nu1;stroj;31.03.2025;21000;ne\nu2;auto;31.03.2025;42000;ne\nu3;strecha;31.03.2025;63000;ne\nu4;zbozi;31.03.2025;21000;ne\n")
        (self.root / "vyuziti.csv").write_text("id;nakup;od;ucel;pomer;zaklad\nv1;stroj;01.07.2026;plny;50 %;\nv2;zbozi;01.02.2026;bezNaroku;;40 000,00\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n    dph.nakupy = csv nakupy.csv\n"
                            "    dph.uplatneni = csv uplatneni.csv\n    dph.vyuziti = csv vyuziti.csv")
        text = " ".join(self.cli("dph", source).split())
        for part in ("Nákup stroj · úprava odpočtu za rok -1 050 Kč, zbývá 4 z 5 let",
                     "Nákup zbozi · vyrovnání odpočtu 2026-02-01 -8 400 Kč",
                     "Nákup auto · úprava odpočtu za všechny zbývající roky -33 600 Kč, zbývá 4 z 5 let",
                     "ř. 60 úprava odpočtu z majetku -90 300 Kč (auto -33 600 Kč, strecha -56 700 Kč)",
                     "ř. 60 úprava odpočtu z majetku -1 050 Kč (stroj -1 050 Kč)"):
            self.assertIn(part, text)

    def test_closing_from_csv(self):
        """Stav nakupu ke dni zruseni registrace z CSV a jeho souhrn ve vypisu."""
        (self.root / "nakupy.csv").write_text(
            "id;datum;doruceno;zaklad;dan;sazba;ucel;zbyvaKeZruseni;vUzivani;dluhKeZruseni\n"
            "drevo;10.02.2026;10.02.2026;100000;21000;21;plny;40 000,00;;\n"
            "bruska;10.03.2026;10.03.2026;20000;4200;21;plny;20000;ano;\n"
            "lak;10.04.2026;10.04.2026;10000;2100;21;plny;;;12 100,00\n"
            "najem;10.04.2026;10.04.2026;10000;2100;21;plny;;;\n")
        (self.root / "uplatneni.csv").write_text(
            "id;nakup;obdobi;castka\nu1;drevo;28.02.2026;21000\nu2;bruska;31.03.2026;4200\nu3;lak;30.04.2026;2100\nu4;najem;30.04.2026;2100\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n    dph.platceDo = 24.05.2026\n"
                            "    dph.nakupy = csv nakupy.csv\n    dph.uplatneni = csv uplatneni.csv")
        text = " ".join(self.cli("dph", source).split())
        for part in ("plátcovství od 2023-01-01 do 2026-05-24", "snížení odpočtu z majetku 11 550 Kč z neuhrazených nákupů 2 100 Kč",
                     "Nákup drevo · zásoby, odpočet 8 400 Kč, snížení 8 400 Kč", "Nákup lak · neuhrazený nákup, odpočet 2 100 Kč, snížení 2 100 Kč",
                     "Nákup bruska · drobný majetek, odpočet 4 200 Kč, snížení 3 150 Kč, 9 z 12 měsíců",
                     "Bez údaje zbyvaKeZruseni, bereme jako spotřebované: najem"):
            self.assertIn(part, text)

    def test_consumer_sales_from_csv(self):
        """Prodej do EU, kurz i platby OSS z tabulek. Chybejici kurz a dan mimo OSS ohlasi overeni i vypis."""
        (self.root / "prodeje.csv").write_text(
            "id;druh;odberatel;kam;stat;zahranicniSazba;datum;cena;sDani\n"
            "brno;zbozi;spotrebitel;jinyStatEU;PL;23 %;10.03.2026;6 027,00;ano\nlinz;zbozi;spotrebitel;jinyStatEU;AT;20;10.05.2026;2 940,00;ano\n")
        (self.root / "kurzy.csv").write_text("id;obdobi;kurz;denKurzu\nq1;31.03.2026;24,5;31.03.2026\n")
        (self.root / "platby.csv").write_text("id;obdobi;datum;odvod;vratka\nq1;31.03.2026;28.04.2026;1127;\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 01.01.2024\n    dph.zdaneniVEuOd = 01.01.2026\n"
                            "    dph.ossOd = 01.01.2026\n    dph.prodeje = csv prodeje.csv\n    dph.kurzyOss = csv kurzy.csv\n"
                            "    dph.vyporadaniOss = csv platby.csv")
        first, second = json.loads(self.cli("dph", source, "--json"))["varianty"][0]["oss"]["priznani"][:2]
        self.assertEqual((first["kUhrade"], first["odvedeno"], second["kUhrade"]), (46, 1127, None))
        shown = self.cli("dph", source)
        for text in ("k úhradě 46 EUR  lhůta 2026-04-30  zaplaceno 1 127 Kč", "PL  zboží 23 %  základ 200 EUR  daň 46 EUR", "chybí kurz",
                     "doplňte dph.kurzyOss, CZK za euro ve čtvrtletí od 2026-04-01"):
            self.assertIn(text, shown.replace("\u00a0", " "))
        notices = json.loads(self.cli("over", source, "--json"))["kontrola"]["upozorneni"]
        self.assertEqual([(n["id"], n["pole"]) for n in notices], [("dph.kurzyOss", "dph.kurzyOss")])
        source.write_text(source.read_text().replace("    dph.ossOd = 01.01.2026\n", "").replace("    dph.kurzyOss = csv kurzy.csv\n", "")
                          .replace("    dph.vyporadaniOss = csv platby.csv", ""))
        self.assertIn("Mimo OSS  AT  zboží 20 %  základ 2 450 CZK  daň 490 CZK patří přímo tomuto státu, přihláška do OSS do 2026-04-10",
                      self.cli("dph", source).replace("\u00a0", " "))
        notices = json.loads(self.cli("over", source, "--json"))["kontrola"]["upozorneni"]
        self.assertEqual([n["id"] for n in notices], ["dph.mimoOss"])
        self.assertIn("do AT, PL.", notices[0]["zprava"])

    def test_overdue_from_csv(self):
        """Splatnost a dilci uhrady nakupu z CSV, vraceni odpoctu ve vypisu a pripominka v kontrole."""
        (self.root / "nakupy.csv").write_text(
            "id;datum;doruceno;zaklad;dan;sazba;ucel;splatnost\n"
            "papir;10.01.2026;10.01.2026;100000;21000;21;plny;31.01.2026\n"
            "barvy;10.01.2026;10.01.2026;10000;2100;21;plny;\n")
        (self.root / "platby.csv").write_text("id;nakup;datum;castka\np1;papir;20.07.2026;60 500,00\np2;papir;10.11.2026;60 500,00\n")
        (self.root / "uplatneni.csv").write_text("id;nakup;obdobi;castka\nu1;papir;31.01.2026;21000\nu2;barvy;31.01.2026;2100\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n"
                            "    dph.nakupy = csv nakupy.csv\n    dph.platby = csv platby.csv\n    dph.uplatneni = csv uplatneni.csv")
        text = " ".join(self.cli("dph", source).split())
        for part in ("Nákup papir · 2026-07-31 snížení odpočtu kvůli nezaplacené ceně 10 500 Kč",
                     "Nákup papir · 2026-11-10 zvýšení odpočtu po zaplacení 10 500 Kč, nejpozději do 2028-12-31",
                     "Bez údajů zaplaceno a splatnost nepoznáme, zda se odpočet vrací: barvy",
                     "ř. 34 oprava odpočtu z nezaplacených nákupů 10 500 Kč"):
            self.assertIn(part, text)
        checked = json.loads(self.cli("dph", source, "--json"))
        self.assertEqual(checked["varianty"][0]["neuhrazeneNakupy"]["bezSplatnosti"], ["barvy"])

    def test_unpaid_sales_from_csv(self):
        """Splatnost prodeju z CSV, oprava dane z Markdownu, radek 33 ve vypisu a jedina pripominka prekazek."""
        (self.root / "prodeje.csv").write_text(
            "id;druh;datum;zarazeni;puvod;cena;sDani;sazba;dic;bezDic;cisloDokladu;splatnost;dluznik\n"
            "web;sluzba;10.01.2026;Služba;Smlouva;100000;ne;21;CZ12345678;;F1;24.01.2026;\n"
            "logo;sluzba;10.02.2026;Služba;Smlouva;8000;ne;21;;ano;F2;24.02.2026;zakaznik\n"
            "tisk;sluzba;10.03.2026;Služba;Smlouva;5000;ne;21;CZ12345678;;F3;24.03.2026;\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n    dph.prodeje = csv prodeje.csv\n"
                            "    dph.prodeje.web.nedobytnost.konkurs:\n        duvod = insolvence\n        datum = 20.04.2026\n        doruceno = 06.05.2026\n"
                            "    dph.prodeje.web.nahrady.pojistovna:\n        datum = 12.10.2026\n        castka = 24 200 Kč\n"
                            "    dph.prodeje.logo.nedobytnost.upominky:\n        duvod = vyzvy\n        datum = 05.10.2026\n        bezDokladu = ano\n"
                            "    dph.prodeje.logo.rizeni.spor:\n        od = 01.03.2026\n        do = 01.04.2026\n")
        self.assertIn("posledního období roku", self.cli("dph", source, error=True))
        source.write_text(source.read_text().replace("datum = 05.10.2026", "datum = 05.12.2026"))
        text = " ".join(self.cli("dph", source).split())
        for part in ("Prodej web · 2026-05-06 snížení daně z nezaplacené ceny 21 000 Kč Prodej web · 2026-10-12 zvýšení daně po přijaté náhradě "
                     "4 200 Kč, opravný doklad do 2026-11-11", "Prodej logo · 2026-12-05 snížení daně z nezaplacené ceny 1 680 Kč",
                     "Prodej tisk · nezaplaceno 6 050 Kč, daň lze po dvou písemných výzvách opravit od 2026-12-01",
                     "ř. 33 oprava daně z nezaplacených prodejů 21 000 Kč", "doplňte dph.prodeje.web.nahrady.cisloDokladu"):
            self.assertIn(part, text)
        self.assertEqual(text.count("Opravu daně počítáme bez překážek"), 1)
        notices = json.loads(self.cli("over", source, "--json"))["kontrola"]["upozorneni"]
        self.assertEqual([x["pole"] for x in notices if x["id"] == "dph.nedobytnost"], ["dph.prodeje.web.nedobytnost"])

    def test_supplier_correction_from_csv(self):
        """Nakup z CSV, oprava dodavatele z Markdownu a zvyseni, ktere ceka na opravny doklad."""
        (self.root / "nakupy.csv").write_text("id;datum;doruceno;zaklad;dan;sazba;ucel;dic;cisloDokladu;splatnost\n"
                                              "drevo;10.01.2026;10.01.2026;100000;21000;21;plny;CZ12345678;F1;31.01.2026\n")
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n    dph.nakupy = csv nakupy.csv\n"
                            "    dph.nakupy.drevo.uplatneni.leden:\n        obdobi = 31.01.2026\n        castka = 21 000 Kč\n"
                            "    dph.nakupy.drevo.nedobytnost.konkurs:\n        datum = 20.04.2026\n        zjisteno = 04.05.2026\n"
                            "    dph.nakupy.drevo.platby.spravce:\n        datum = 15.09.2026\n        castka = 60 500 Kč\n")
        text = " ".join(self.cli("dph", source).split())
        for part in ("Nákup drevo · 2026-05-04 snížení odpočtu podle opravy dodavatele 21 000 Kč",
                     "Nákup drevo · až přijde opravný doklad od dodavatele, odpočet se zvýší o 10 500 Kč",
                     "ř. 34 oprava odpočtu z nezaplacených nákupů 21 000 Kč"):
            self.assertIn(part, text)
        paid = "    dph.nakupy.drevo.platby.spravce:\n"
        source.write_text(source.read_text().replace(
            paid, "    dph.nakupy.drevo.nedobytnost.vyplata:\n        datum = 15.09.2026\n        doruceno = 02.10.2026\n" + paid))
        self.assertIn("Nákup drevo · 2026-10-02 zvýšení odpočtu podle opravy dodavatele 10 500 Kč, nejpozději do 2028-12-31",
                      " ".join(self.cli("dph", source).split()))

    def test_exports_from_csv(self):
        """Jedna tabulka plateb slouzi prodejum i nakupum. Hlaseni a radek 21 jsou ve vypisu."""
        def table(name, text):
            (self.root / name).write_text(text)
        table("prodeje.csv", "id;druh;datum;odberatel;dic;plneni;misto;cena;mena;kurz;denKurzu\n"
                             "studie;sluzba;12.05.2026;registrovanyVEu;DE123456789;sluzbaPodleOdberatele;;2000;EUR;25;12.05.2026\n"
                             "oprava;sluzba;20.05.2026;tuzemsky;;nemovitost;jinyStatEU;30000;;;\n")
        table("nakupy.csv", "id;dodavatel;plneni;datum;zaklad;sazba;ucel\n"
                            "hosting;registrovanyVEu;sluzbaPodleOdberatele;12.05.2026;1000;21;plny\n")
        payments = "id;prodej;nakup;datum;castka;castkaKc;urcite\np1;studie;;01.06.2026;2000;49800;\np2;;hosting;01.05.2026;400;;ano\n"
        table("platby.csv", payments)
        source = self.write("rok 2026\nvarianta A\n    dph.platceOd = 2023-01-01\n    dph.prodeje = csv prodeje.csv\n"
                            "    dph.nakupy = csv nakupy.csv\n    dph.platby = csv platby.csv")
        result, = json.loads(self.cli("dph", source, "--json"))["varianty"]
        self.assertEqual([p["prijato"] for p in result["prodeje"]], [49800, 0])
        self.assertEqual([(e["datum"], e["zaklad"]) for e in result["nakupy"][0]["udalosti"]], [("2026-05-01", 400), ("2026-05-12", 600)])
        self.assertEqual(result["souhrnnaHlaseni"][0]["radky"][0]["hodnota"], 50000)
        text = " ".join(self.cli("dph", source).split())
        for part in ("Souhrnné hlášení 2026-05-01 až 2026-05-31 DE123456789 kód 3 počet 1 hodnota 50 000 Kč lhůta 2026-06-25",
                     "ř. 21 studie vyuctovani hodnota 50 000 Kč", "ř. 26 oprava vyuctovani hodnota 30 000 Kč", "Prodej oprava · "):
            self.assertIn(part, text)
        self.assertIn("dph.prodeje.oprava.misto", self.cli("over", source))
        for broken, message in ((payments.replace("p1;studie;;", "p1;studie;hosting;"), "jen jeden ze sloupců"),
                                (payments.replace("p1;studie;;", "p1;;;"), "Vyplňte jeden ze sloupců prodej, nakup"),
                                ("id;datum;castka\np1;01.06.2026;1\n", "prodej nebo nakup")):
            table("platby.csv", broken)
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                compile_document(source)
        # Rocni casti se zapisuji pojmenovanymi radky v Markdownu.
        long = self.write("""rok 2027
varianta A
    dph.nakupy.sprava:
        dodavatel = registrovanyVEu
        plneni = sluzbaPodleOdberatele
        zahajeni = 1.6.2025
        datum = 31.3.2027
        zaklad = 30000
        sazba = 21
        ucel = plny
        rocniCasti:
            prvni:
                rok = 2026
                zaklad = 15000""", "dlouha.md")
        ledger, = json.loads(self.cli("dph", long, "--json"))["varianty"]
        self.assertEqual([e["druh"] for e in ledger["nakupy"][0]["udalosti"]], ["konecRoku", "samovymereni"])

    def test_ambiguous_thousands(self):
        """Tecka ani carka pred tremi cislicemi nesmi tise zmensit castku tisickrat."""
        head = "rok 2026\nvarianta A\n    "
        for line in ("zamestnani = 600.000 Kč", "zamestnani = 600,000", "osvc.zivnost = ~12.500", "dpp: 45.500 46.500"):
            with self.subTest(line=line), self.assertRaisesRegex(ScenarioError, "Tisíce oddělte mezerou"):
                compile_document(self.write(head + line))
        for line in ("mzdyPoMesicich: 45,500 Kč", "mzdyPoMesicich: 6x45,500"):
            with self.subTest(line=line), self.assertRaisesRegex(ScenarioError, "Nejasná čárka v částce"):
                compile_document(self.write(head + line))
        doc = compile_document(self.write(head + "dph.prodeje.a.kurz = 25,125\n    dph.prodeje.a.cena = 0,125\n"
                                          "    dph.prodeje.a.sleva = 1,1250\n    mzdyPoMesicich: 45, 500, 600"))
        variant, = doc.data["varianty"]
        self.assertEqual([variant["dph"]["prodeje"][0][k] for k in ("kurz", "cena", "sleva")],
                         [Decimal("25.125"), Decimal("0.125"), Decimal("1.1250")])
        self.assertEqual(variant["mzdyPoMesicich"], [45, 500, 600])
        table = self.root / "prodeje.csv"
        for price in ("12.100", "12,100 Kč"):
            table.write_text(f"id;cena;kurz\na;{price};25.125\n", encoding="utf-8")
            with self.subTest(price=price), self.assertRaisesRegex(ScenarioError, "prodeje.csv:2:2: .*Tisíce oddělte mezerou"):
                compile_document(self.write(head + "dph.prodeje = csv prodeje.csv"))

    def test_crowns_need_crown_currency(self):
        """Kc u castky v mene dokladu odmitneme i po zdedeni, v CSV, u platby a u opravy."""
        event = """rok 2026
varianta A
    investicniVypis.udalosti.d:
        mena = EUR
        castka = 1 000
        castkaKc = 25 000 Kč
        kurz = 25 Kč"""
        sale = """rok 2026
varianta A
    dph.prodeje.p:
        mena = EUR
        cena = 2000
        platby.z.castka = 500
        platby.z.castkaKc = 12 500 Kč
    dph.opravy.o:
        puvodni = p
        zaklad = 100"""
        crowns = event.replace("EUR", "CZK").replace("1 000", "1 000 Kč")
        for body in (event, sale, crowns):
            compile_document(self.write(body))
        for body, line in ((event.replace("1 000", "1 000 Kč"), 8), (sale.replace("2000", "2000 Kč"), 8),
                           (sale.replace("500\n", "500 Kč\n", 1), 9), (sale.replace("= 100", "= 100 Kč"), 13),
                           (event + "\nvarianta B z A\n    investicniVypis.udalosti.d.castka = 900 Kč", 12),
                           (crowns + "\nvarianta B z A\n    investicniVypis.udalosti.d.mena = EUR", 8)):
            with self.subTest(body=body), self.assertRaisesRegex(ScenarioError, "v měně EUR. Zadejte ji bez Kč") as error:
                compile_document(self.write(body))
            self.assertEqual(error.exception.issues[0]["radek"], line)
        table = self.root / "dividendy.csv"
        table.write_text("id;mena;castka;srazka\nd;EUR;1000;150 Kč\n", encoding="utf-8")
        with self.assertRaisesRegex(ScenarioError, "v měně EUR") as error:
            compile_document(self.write("rok 2026\nvarianta A\n    investicniVypis.udalosti = csv dividendy.csv"))
        issue, = error.exception.issues
        self.assertEqual((issue["soubor"], issue["radek"], issue["sloupec"]), ("dividendy.csv", 2, 4))

    def test_order_changes_and_removals(self):
        path = self.write('''rok 2026
varianta "A"
    dph.prodeje.z.sleva = 0
    dph.prodeje.a.cena = 3
    dph.prodeje.z.cena = 1
    dph.prodeje.z.platby.z.castka = 1
    dph.prodeje.z.platby.a.castka = 2
    dph.opravy.z.spravnaSazba = 12 %
varianta "B" z "A"
    odeber dph.prodeje.z.sleva
    dph.prodeje.z.cena = 5
    dph.prodeje.z.platby.z.castka = 4
    dph.prodeje.b.cena = 6
varianta "C" z "B"
    odeber dph.prodeje.a
    odeber dph.prodeje.z.platby.z
    odeber dph.opravy.z
varianta "D" z "C"
    odeber dph.prodeje.z.platby''')
        a, b, c, d = [v["dph"] for v in compile_document(path).data["varianty"]]
        self.assertEqual(a["opravy"], [{"id": "z", "spravnaSazba": 12}])
        self.assertEqual([r["id"] for r in b["prodeje"]], ["z", "a", "b"])
        self.assertEqual(b["prodeje"][0]["platby"], [{"castka": 4}, {"castka": 2}])
        self.assertEqual(c["opravy"], [])
        self.assertEqual(c["prodeje"], [{"id": "z", "cena": 5, "platby": [{"castka": 2}]}, {"id": "b", "cena": 6}])
        self.assertNotIn("platby", d["prodeje"][0])

    def test_cells_selection_and_snapshots(self):
        main = self.write('''rok 2026
varianta "Čekám"
    dph:
        pouzij "kniha/doklady.md"
varianta "Odhad" z "Čekám"
    dph.prodeje.servis.cena = ~100,01 Kč zdroj "Objednávka"''')
        child = self.write('verze 1\nprodeje = csv "data.csv"', "kniha/doklady.md")
        csv = self.csv('\ufeffid,druh,datum,cena,sDani,sazba,zarazeni,puvod,vedlejsi,sleva\r\n'
                       'servis,sluzba,2026-06-10,?,true,21 %,"Díl, ""A""",123,"0,25",\r\n', "kniha/data.csv")
        a, b = json.loads(self.cli("otazky", main, "--json"))["oddily"]
        issue, = a["chybi"]
        self.assertEqual((issue["soubor"], issue["radek"], issue["sloupec"]), ("kniha/data.csv", 2, 4))
        self.assertEqual(issue["pole"], "dph.prodeje.servis.cena")
        self.assertEqual(b["odhady"][0]["zdroj"], "Objednávka")
        self.assertIn("kniha/data.csv:2:4", self.cli("dph", main, error=True))
        self.assertIn("odhad", self.cli("over", main, "--pripravene"))
        data = json.loads(self.cli("preloz", main, "--pripravene"), parse_float=Decimal)
        sale, = data["varianty"][0]["dph"]["prodeje"]
        self.assertEqual((sale["cena"], sale["vedlejsi"]), (Decimal("100.01"), Decimal("0.25")))
        self.assertEqual((sale["zarazeni"], sale["puvod"]), ('Díl, "A"', "123"))
        self.assertNotIn("sleva", sale)
        saved = self.root / "vysledek.json"
        self.cli("snimek", "vytvor", main, "--pripravene", "--vystup", saved)
        result = json.loads(saved.read_text(), parse_float=Decimal)
        self.assertEqual(result["podklady"]["kniha/data.csv"], hashlib.sha256(csv.read_bytes()).hexdigest())
        self.assertEqual(result["vstup"], data)
        self.assertEqual(result["udaje"][0][issue["pole"]]["stav"], "odhad")
        for path in (main, child, csv):
            path.unlink()
        replay = json.loads(self.cli("snimek", "porovnej", saved, "--json"))
        self.assertTrue(replay["shodaVysledku"] and replay["shodaVstupu"])
        with self.assertRaisesRegex(ScenarioError, "propojeného plánu"):
            compile_document(self.write('roky\nrok 2026\nprevezmi "vysledek.json" variantu "Odhad"'))

    def test_bad_tables(self):
        main = self.write('rok 2026\nvarianta "A"\ndph.prodeje = csv "data.csv"')
        for table, position in [
            ("", (1, 1)), ("id;cena\n", (1, 1)), ("cena\n10", (1, 1)), ("id;;cena", (1, 2)),
            ("id;cena;cena", (1, 3)), ("id;castka", (1, 2)), ("id;cena\n;x", (2, 1)),
            ("id;cena\nbad.id;2", (2, 1)), ("id;cena\nx;", (2, 1)), ("id;cena\nx", (2, 2)),
            ("id;cena\nx;2;3", (2, 3)), ('id;cena\nx;"12', (2, 1)), ("id;cena\nx;1\nx;2", (3, 1)),
            ("id;cena\nx;neveřejné", (2, 2)), ("id;sDani\nx;možná", (2, 2)),
            ("id;datum\nx;2026-02-31", (2, 2)), ("id;datum\nx;31.2.2026", (2, 2)),
            ('id;puvod;cena\nx;"A\nB";10\ny;C;neveřejné', (4, 3))]:
            with self.subTest(table=table):
                self.csv(table)
                with self.assertRaises(ScenarioError) as error:
                    compile_document(main)
                issue, = error.exception.issues
                self.assertEqual(issue["soubor"], "data.csv")
                self.assertEqual((issue["radek"], issue["sloupec"]), position)
                self.assertNotIn("neveřejné", str(error.exception))
        self.csv("").write_bytes(b"id;cena\nx;\xff")
        with self.assertRaisesRegex(ScenarioError, "CSV UTF-8"):
            compile_document(main)
        for encoding in ("cp1250", "utf-16"):
            main.write_bytes('rok 2026\nvarianta "Příjem"'.encode(encoding))
            with self.subTest(encoding=encoding), self.assertRaisesRegex(ScenarioError, "znovu s kódováním UTF-8"):
                compile_document(main)
        self.csv("prodej;id;castka\nchybi;a;1")
        with self.assertRaisesRegex(ScenarioError, "data.csv:2:1.*chybí doklad"):
            compile_document(self.write('rok 2026\nvarianta "A"\ndph.platby = csv "data.csv"', "platby.md"))
        self.csv("id;druh;datum;cena\nservis;sluzba;2026-03-01;")
        main = self.write('rok 2026\nvarianta "A"\ndph.prodeje = csv "data.csv"\nvarianta "B" z "A"')
        for variant in ("A", "B"):
            issue, = json.loads(self.cli("over", main, "--varianta", variant, "--json", error=True))["chyby"]
            self.assertEqual((issue["soubor"], issue["radek"], issue["sloupec"]), ("data.csv", 2, 4))

    def test_credit_note_on_paid_sale(self):
        self.copy_csv("0017")
        path = self.write("""rok 2026
varianta Služba
    dph.platceOd = 1.1.2025
    dph.prodeje = csv prodeje.csv
    dph.platby = csv platby.csv
varianta Sleva z Služba
    dph.opravy.dobropis:
        puvodni = web
        duvod = sleva
        zaklad = 2000
        datum = 30.4.2026
        zjisteno = 30.4.2026
        vystaveno = 4.5.2026
        usili = 4.5.2026
        doruceno = 5.5.2026
        zaplaceno = 11.5.2026
        protistranaCtvrtletne = ne""")
        before, after = json.loads(self.cli("dph", path, "--json"))["varianty"]
        self.assertEqual([v["penize"]["inkaso"] for v in (before, after)], [24200, 21780])
        self.assertEqual(before["priznani"][2], after["priznani"][2])
        self.assertEqual(after["priznani"][2]["vlastniDan"], 4200)
        self.assertEqual(after["priznani"][4]["nadmernyOdpocet"], 420)
        note, = after["opravy"]
        self.assertEqual((note["obdobiOdberatele"]["do"], note["obdobiDodavatele"]["do"], note["celkem"]),
                         ("2026-04-30", "2026-05-31", -2420))
        shown = json.loads(self.cli("ukaz", path, "--json"))["varianty"]
        self.assertEqual(shown[0]["vstup"]["dph"]["prodeje"], shown[1]["vstup"]["dph"]["prodeje"])
        self.assertEqual(shown[1]["vstup"]["dph"]["opravy"][0]["zaplaceno"], "2026-05-11")

    def test_correction_and_transfer(self):
        baseline = json.loads((ROOT / "examples/dph.json").read_text())
        self.csv("id;puvodni;duvod;zaklad;datum;vystaveno;usili;zjisteno;doruceno;zaplaceno\n"
                 "sleva;servis;sleva;1000;2026-04-30;2026-05-01;2026-05-01;2026-04-30;2026-05-04;2026-05-11")
        self.csv("id,obdobi,datum,odvod,vratka\nunor,2026-02-28,2026-03-25,1260.00,", "prevody.csv")
        main = self.write('rok 2026\nvarianta "A"\ndph.platceOd = "2026-02-15"\n'
                          'dph.prodeje = ' + json.dumps(baseline["prodeje"]) +
                          '\ndph.nakupy = ' + json.dumps(baseline["nakupy"]) +
                          '\ndph.opravy = csv "data.csv"\ndph.vyporadani = csv "prevody.csv"')
        data = json.loads(self.cli("preloz", main))["varianty"][0]["dph"]
        self.assertEqual(data["vyporadani"], baseline["vyporadani"])
        self.assertEqual(data["opravy"][0]["id"], "sleva")
        self.assertEqual(data["opravy"][0]["puvodni"], "servis")

    def test_goods_columns(self):
        """Zbozi pres hranice jde zapsat i v tabulce: pohyb zbozi, castky z celniho rozhodnuti, dolozeni a den vystupu z EU."""
        self.csv("id;plneni;dodavatel;odkud;datum;zaklad;celniHodnota;clo;vedlejsi;spotrebniDan;sazba;ucel\n"
                 "dovoz;zbozi;ostatniNeusazeny;tretiZeme;14.04.2026;40 000,00;42 000,00;2 000,00;1 000,00;0;21;plny")
        self.csv("id;druh;odberatel;dic;kam;prepravaDolozena;vyvezeno;datum;vystaveno;cena\n"
                 "stul;zbozi;registrovanyVEu;ATU12345678;jinyStatEU;ano;;12.05.2026;14.05.2026;60000\n"
                 "zidle;zbozi;mimoEu;;tretiZeme;;03.06.2026;01.06.2026;;30000", "prodeje.csv")
        main = self.write('rok 2026\nvarianta "A"\ndph.platceOd = "2025-01-01"\ndph.nakupy = csv "data.csv"\ndph.prodeje = csv "prodeje.csv"')
        result, = json.loads(self.cli("dph", main, "--json"))["varianty"]
        self.assertEqual((result["nakupy"][0]["dovoz"]["zaklad"], result["nakupy"][0]["dan"]), (45000, 9450))
        self.assertEqual([(p["rezim"], p["priznano"]) for p in result["prodeje"]], [("dodaniDoEu", "2026-05-14"), ("vyvoz", "2026-06-03")])

    def test_compare_vat_rates(self):
        main = self.write('rok 2026\nvarianta "A"\ndph.platceOd = "2025-01-01"\ndph.prodeje = csv "data.csv"')
        table = "id;druh;datum;cena;sDani;zarazeni;puvod;sazba\ns;sluzba;2026-03-01;1000;false;Servis;Dílna;"
        a, b = self.root / "a.json", self.root / "b.json"
        for rate, path in [("21", a), ("12", b)]:
            self.csv(table + rate)
            self.cli("snimek", "vytvor", main, "--vystup", path)
        diff = json.loads(self.cli("snimek", "porovnej", a, b, "--json"))
        row, = diff["vysledky"]
        self.assertIn({"pole": "prodeje[0].sazba", "pred": 21, "po": 12}, row["radky"])
        self.assertIn({"pole": "penize.fakturace", "pred": 1210, "po": 1120}, row["castky"])
        self.assertEqual(diff["podklady"][0]["pole"], "data.csv")
        self.assertNotIn("-9 Kč", self.cli("snimek", "porovnej", a, b))

    def test_collisions_and_paths(self):
        self.csv("id;cena\nx;10")
        for code in ('osvc = csv "data.csv"', 'dph.ostatni = csv "data.csv"',
                     'dph.prodeje = csv "data.csv"\ndph.prodeje.x.cena = 15',
                     'dph.prodeje = []\ndph.prodeje = csv "data.csv"',
                     'dph.prodeje.x.id = "y"', 'dph.prodeje.x.id.y = 1', 'dph.nakupy.x = 2',
                     'dph.prodeje = []\nvarianta "B" z "A"\ndph.prodeje.x.cena = 15',
                     'dph.prodeje.x.platby = []\nvarianta "B" z "A"\ndph.prodeje.x.platby.a.castka = 1'):
            with self.subTest(code=code), self.assertRaises(ScenarioError):
                compile_document(self.write('rok 2026\nvarianta "A"\n' + code))
        folder = self.root / "rok"
        folder.mkdir()
        (folder / "odkaz.csv").symlink_to(self.root / "data.csv")
        for target in ("soubor.md", "chybi.csv", "https://example.org/data.csv", "odkaz.csv",
                       str(self.root / "data.csv"), "../data.csv"):
            path = self.write(f'rok 2026\nvarianta "A"\ndph.prodeje = csv "{target}"', "rok/plan.md")
            with self.subTest(target=target), self.assertRaises(ScenarioError):
                compile_document(path)
        doc = compile_document(path, self.root)
        self.assertEqual(doc.sections[0].sources["dph.prodeje.x.cena"].file, "data.csv")

    def test_csv_child_order_and_diagnostics(self):
        self.csv("prodej;id;datum;castka\n"
                 "a;platba;2026-03-05;500\nz;platba;2026-03-05;500\nz;dalsi;06.03.2026;500,0011")
        self.csv("id;druh;datum;cena;sDani;sazba;zarazeni;puvod\n"
                 "z;sluzba;2026-03-01;1000;true;21;Servis;Dílna\n"
                 "a;sluzba;2026-03-01;500;true;21;Servis;Dílna", "prodeje.csv")
        ledger = 'dph.platby = csv "data.csv"\ndph.prodeje = csv "prodeje.csv"'
        for head, prefix in [('varianta "A"\n', ''), ('firma f "Firma"\ndph.zahrnuto = true\n', 'udaje.f.')]:
            path = self.write("rok 2026\n" + head + ledger + ('\nvarianta "A"' if prefix else ''))
            first = compile_document(path).data["varianty"][0]
            sales = (first["udaje"]["f"] if prefix else first)["dph"]["prodeje"]
            self.assertEqual([sale["id"] for sale in sales], ["z", "a"])
            issue, = json.loads(self.cli("dph", path, "--json", error=True))["chyby"]
            self.assertEqual((issue["soubor"], issue["radek"], issue["sloupec"]), ("data.csv", 4, 4))
            self.assertEqual(issue["pole"], f"$.varianty[0].{prefix}dph.prodeje.z.platby.dalsi.castka")

    def test_linked_sources_in_years(self):
        path = self.write('''rok 2026
firma f "Firma"
    starsiZisk = 0
    vyplataZisku = 0
    vysledekPredMzdou = 0
    dph.zahrnuto = true
    dph.nakupy = csv "data.csv"
varianta "A"''')
        header = "id;datum;zaklad;dan;sazba;ucel\n"
        row = "nakup;2026-03-05;~500;?;21;plny"
        csv = self.csv(header + row)
        series = self.write(f'roky\nrok 2026\nprevezmi "{path.name}" variantu "A"', "roky.md")
        year, = json.loads(self.cli("otazky", series, "--json"))["oddily"]
        self.assertEqual(year["chybi"][0]["pole"], "f.dph.nakupy.nakup.dan")
        self.assertEqual(year["odhady"][0]["soubor"], csv.name)
        self.assertIn("data.csv:2:4", self.cli("roky", series, error=True))
        self.csv(header + row.replace("?", "105"))
        self.assertIn("f.dph.nakupy.nakup.zaklad", self.cli("ukaz", path))
        snapshot = self.root / "firma.json"
        self.cli("snimek", "vytvor", path, "--vystup", snapshot)
        csv.unlink()
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", snapshot, "--json"))["shodaVysledku"])
        annual = self.write('roky\nrok 2026\nprevezmi "firma.json" variantu "A"')
        self.assertEqual(next(compile_document(annual).pending())["odhady"][0]["pole"], "f.dph.nakupy.nakup.zaklad")


if __name__ == "__main__":
    unittest.main()
