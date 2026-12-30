#!/usr/bin/env python3
"""Regrese vstupu, sloupcu, mezivysledku a navratovych kodu verejnych prikazu."""

from decimal import Decimal
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata
import unittest

# V izolovanem rezimu Pythonu pridame jen adresar nastroju projektu.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import legal_form
from model_cli import MODEL_BIN, ROOT, amount, money_json, table_lines, variant_table
from source_batch import act_versions, manifest

EXAMPLES = ROOT / "examples"
LAW_SHOW = [sys.executable, "-I", ROOT / "tools/law_show.py",
            ROOT / "sources/esbirka/sb-1992-586/2026-08-01.jsonl"]
EXAMPLE_TRADE = {"osvc": {"zivnost": 1500000, "vydaje": "pausal"},
                 "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}}


def invoke(*args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8")


def display_width(text):
    """Sirka textu v terminalu podle databaze Unicode: znacky a formatovaci znaky 0, siroke znaky 2."""
    return sum(0 if unicodedata.category(c) in ("Mn", "Me", "Cf") else
               2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.input = Path(directory.name) / "vstup.json"

    def calculate(self, data):
        return self.calculate_text(json.dumps(data))

    def calculate_data(self, data):
        self.input.write_text(json.dumps(data), encoding="utf-8")
        result = invoke(MODEL_BIN, "--data", self.input)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def calculate_text(self, text, encoding="utf-8"):
        self.input.write_text(text, encoding=encoding)
        return invoke(MODEL_BIN, self.input)

    def table(self, *variants, year=None, mode=None):
        data = {"varianty": variants}
        if mode is not None:
            data["korekce"] = mode
        if year is not None:
            data["rok"] = year
        return self.rows(self.calculate(data), len(variants))

    def rows(self, result, columns):
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = {}
        for line in table_lines(result.stdout):
            label, *cells = (cell.strip() for cell in line.split(" | "))
            self.assertEqual(len(cells), columns, line)
            self.assertNotIn(label, rows)
            rows[label] = cells
        return rows

    def assert_error(self, result, status, message):
        self.assertEqual(result.returncode, status)
        self.assertEqual(result.stdout, "")
        self.assertIn(message, result.stderr)

    def test_published_example(self):
        result = invoke(MODEL_BIN, EXAMPLES / "varianty.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (EXAMPLES / "varianty.txt").read_text(encoding="utf-8"))

    def test_expand_named(self):
        def expand(*variants):
            self.input.write_text(json.dumps({"varianty": variants}), encoding="utf-8")
            return invoke(MODEL_BIN, "rozbal", self.input)

        base = {"nazev": "A", "odpocty": {"dary": "?", "uroky": 32000}, "osobni": {"deti": [False]}}
        patch = {"nazev": "B", "zaklad": "A", "odpocty": {"dary": 5000}, "osobni": None}
        last = {"nazev": "C", "zaklad": "B", "odpocty": {"uroky": None}}
        result = json.loads(expand(base, patch, last).stdout)
        self.assertEqual(result, [base, {"nazev": "B", "odpocty": {"dary": 5000, "uroky": 32000}},
                                  {"nazev": "C", "odpocty": {"dary": 5000}}])
        self.assert_error(expand(patch), 1, "zaklad")
        self.assert_error(expand(base, base), 1, "nazev")
        self.assert_error(expand({}), 1, "nazev")

    def test_variant_from_base(self):
        """Varianta zapsana jako zmena proti zakladu da stejne radky jako varianta zapsana cela."""
        def patch(base, target):
            changes = {key: None for key in base.keys() - target.keys()}
            for key, value in target.items():
                if key not in base or base[key] != value:
                    nested = isinstance(base.get(key), dict) and isinstance(value, dict)
                    changes[key] = patch(base[key], value) if nested else value
            return changes
        source = json.loads((EXAMPLES / "varianty.json").read_text(encoding="utf-8"))
        first, *others = source["varianty"]
        inherited = {k: v for k, v in first.items() if k != "nazev"}
        derived = [first] + [dict(patch(inherited, v), zaklad=first["nazev"]) for v in others]
        result = self.calculate(dict(source, varianty=derived))
        self.assertEqual(result.returncode, 0, result.stderr)
        published = (EXAMPLES / "varianty.txt").read_text(encoding="utf-8").splitlines()
        lines = result.stdout.splitlines()
        self.assertEqual([line.rstrip() for line in lines[:len(published)]], [line.rstrip() for line in published])
        extra = self.rows(result, len(derived))
        self.assertEqual(extra["zaklad varianty"][:2], ["-", first["nazev"]])
        self.assertEqual(extra["rozdil odvodu proti zakladu"][1], "-31 896")
        self.assertEqual(extra["rozdil toku proti zakladu"][1], "31 896")
        short = {"varianty": [first, {"zaklad": "OSVC pausal", "osvc": {"vydaje": "skutecne"}},
                              {"nazev": "bez toku", "zaklad": "varianta 2", "tok": None}]}
        self.input.write_text(json.dumps(short), encoding="utf-8")
        data = json.loads(subprocess.check_output([MODEL_BIN, "--data", self.input], text=True, encoding="utf-8"))
        second, third = data["varianty"][1:]
        self.assertEqual((second["nazev"], second["zaklad"]), ("varianta 2", "OSVC pausal"))
        self.assertEqual(second["rozdilProtiZakladu"], {"odvody": -31896, "tokPoOdvodech": 31896})
        self.assertEqual(third["rozdilProtiZakladu"], {"odvody": 0, "tokPoOdvodech": None})
        self.assertEqual(data["vstup"]["varianty"][1]["osvc"],
                         {"zivnost": 1500000, "vydaje": "skutecne", "skutecneVydaje": 1000000})
        self.assertNotIn("tok", data["vstup"]["varianty"][2])
        res = invoke(sys.executable, ROOT / "tools/sensitivity.py", self.input, "--varianta", "2", "--pole", "osvc.zivnost")
        self.assertEqual(res.returncode, 0, res.stderr)
        for variants, message in (
                ([{"zaklad": "chybi"}], "$.varianty[0].zaklad: dřívější varianta chybi neexistuje"),
                ([{"zaklad": "pozdejsi"}, {"nazev": "pozdejsi"}], "$.varianty[0].zaklad: dřívější varianta pozdejsi neexistuje"),
                ([{"nazev": "a"}, {"zaklad": 1}], "$.varianty[1].zaklad musí být název dřívější varianty"),
                ([{"nazev": "a"}, {"nazev": "a"}, {"zaklad": "a"}], "$.varianty[2].zaklad: název a má více dřívějších variant"),
                ([{"nazev": "a"}, {"zaklad": "a", "osvc": {"neznamy": 1}}], "$.varianty[1].osvc.neznamy: neznámý klíč")):
            self.assert_error(self.calculate({"varianty": variants}), 1, message)

    def test_receipt_examples_and_evidence(self):
        result = invoke(MODEL_BIN, "--json", EXAMPLES / "varianty.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        receipt = json.loads(result.stdout)
        self.assertEqual(receipt["rok"], 2026)
        cases = receipt["varianty"]
        self.assertEqual([v["castky"]["tokPoOdvodech"] for v in cases[:3]], [303980, 335876, 390072])
        self.assertIn("flat-expenses.precision", cases[0]["vyklady"])
        self.assertIn("actual-expenses.eligible", cases[1]["vyklady"])
        self.assertIn("flat-tax.rounding", cases[2]["vyklady"])
        self.assertNotIn("ordinary.credits", cases[2]["vyklady"])
        self.assertIn("failed-flat.secondary", cases[-1]["vyklady"])
        for case in cases:
            self.assertTrue(all(receipt["vyklady"][k]["text"] for k in case["vyklady"]))
            self.assertTrue(all(receipt["pravidla"][k] for k in case["deklarace"]))
        self.assertEqual(cases[0]["radky"]["dan poplatnika § 16ab"], 59160)
        self.assertNotIn("CzLaw.Zdp.Dpfo.compute", cases[2]["deklarace"])
        for year in (2025, 2026):
            profiles = [{"zamestnani": 600000, "osobni": {"deti": [{"poradi": 2}], "manzelSDitetemDo3": True}},
                        {"osvc": {"zivnost": 1600000}, "pausalniRezim": {"pasmo": 1, "oznamenePasmo": 2}},
                        {"osvc": {"jine": 1900000}, "pausalniRezim": {"pasmo": 3}},
                        {"pojistne": {"duchodoveVedlejsiMesicu": 12, "duchodoveRozhodneMesicu": 12, "duchodoveVedlejsiVykonMesicu": 12}}]
            self.input.write_text(json.dumps({"rok": year, "varianty": profiles}))
            result = invoke(MODEL_BIN, "--json", self.input)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertIn("CzLaw.Zdp.Dpfo.tax16Halere", data["pravidla"])
            citations = data["pravidla"]["CzLaw.Zdp.Dpfo.tax16"]
            self.assertTrue(any(f"/{year}-" in q["eli"] and "§ 16" in q["ustanoveni"]
                                and q["druh"] == "rule" for q in citations))
            family, first_and_second, third, secondary = data["varianty"]
            self.assertIn("CzLaw.Zdp.Dpfo.creditSpouse", family["deklarace"])
            self.assertIn("CzLaw.Zdp.Dpfo.childSecond", family["deklarace"])
            self.assertNotIn("CzLaw.Zdp.Dpfo.childFirst", family["deklarace"])
            self.assertNotIn("ordinary.separate", family["vyklady"])
            for name in ("firstBandTaxAdvance", "secondBandTaxAdvance", "firstBandFlatRateLimit"):
                self.assertIn("CzLaw.Zdp.PausalniRezim." + name, first_and_second["deklarace"])
            self.assertIn("CzLaw.SocialniPojistne.Osvc.thirdBandMonthlyBase", third["deklarace"])
            self.assertNotIn("CzLaw.ZdravotniPojistne.Osvc.secondBandBase", third["deklarace"])
            self.assertFalse(any(k.startswith("pension-counts.") for k in secondary["vyklady"]))
            amendments = {q["zneni"] for q in data["pravidla"]["CzLaw.SocialniPojistne.Osvc.monthlyMinimumBase"]}
            self.assertEqual("sb-2026-90_2026-07-01" in amendments, year == 2026)

    def test_sensitivity_cliffs_and_classification(self):
        def report(args, path=EXAMPLES / "varianty.json"):
            res = invoke(sys.executable, ROOT / "tools/sensitivity.py", path, *args)
            self.assertEqual(res.returncode, 0, res.stderr)
            return json.loads(res.stdout)["varianty"][0]
        shares = report(["--varianta", "7", "--pole", "ostatni.cpPrijmy"])["hranice"][0]
        self.assertEqual((shares["pred"], shares["po"]), (100000, 100001))
        self.assertEqual(shares["vysledky"][0]["rozdil"]["tokPoOdvodech"], -7499)
        self.input.write_text(json.dumps({"varianty": [{"zamestnani": 600000, "ostatni": {
            "cpPrijmy": 100000, "cpNaklady": 50000, "cpUhrn": 100000.50}, "tok": {"prijato": 700000, "zaplaceno": 0}}]}))
        integer = report(["--pole", "ostatni.cpPrijmy"], self.input)["hranice"][0]
        cents = report(["--pole", "ostatni.cpPrijmy", "--krok", "0.01"], self.input)["hranice"][0]
        self.assertEqual((integer["pred"], integer["po"]), (99999, 100000))
        self.assertEqual((cents["pred"], cents["po"], cents["vysledky"][0]["rozdil"]["tokPoOdvodech"]),
                         (99999.5, 99999.51, -7484.99))
        crypto = dict(zamestnani=600000, ostatni=dict(kryptoPrijmy=100000, kryptoNaklady=50000))
        for year, limits, extra in [(2024, [], 0), (2025, [(100000, 100001)], 7500)]:
            self.input.write_text(json.dumps(dict(rok=year, varianty=[crypto])))
            row = report(["--pole", "ostatni.kryptoPrijmy"], self.input)
            self.assertEqual([(h["pred"], h["po"]) for h in row["hranice"]], limits)
            self.assertEqual(row["zmeny"][1]["vysledky"][0]["rozdil"]["danPoBonusu"], extra)
        social = report(["--varianta", "5", "--pole", "osvc.zivnost"])["hranice"][0]
        self.assertEqual((social["pred"]-100000, social["po"]-100000), (117520, 117521))
        self.assertEqual(social["vysledky"][0]["rozdil"]["duchodove"], 18877)
        self.input.write_text(json.dumps({"varianty": [{"zamestnani": 600000, "kapital": {"ostatni": 50000},
            "ostatni": {"akcie": [{"nabyti": "2023-02-28", "prevod": "2026-03-01", "trzba": 150000, "porizovaciCena": 50000}]},
            "osobni": {"manzelSDitetemDo3": True}}]}))
        opts = ["--pole", "ostatni.akcie[0].prevod", "--presun", "kapital.ostatni", "ostatni.prilezitostne",
                "--podminka", "osobni.manzelSDitetemDo3"]
        case = report(opts, self.input)
        self.assertEqual((case["hranice"][0]["pred"], case["hranice"][0]["po"]), ("2026-02-28", "2026-03-01"))
        self.assertEqual(case["hranice"][0]["vysledky"][0]["rozdil"]["danPoBonusu"], -15000)
        self.assertEqual(case["zmeny"][-1]["vysledky"][0]["rozdil"]["danPoBonusu"], -7500)

    def test_sensitivity_securities_provisions_match_receipt(self):
        for year in range(2020, 2028):
            sale = {"nabyti": f"{year-3}-04-12", "prevod": f"{year}-04-12", "trzba": 150000, "porizovaciCena": 50000}
            variants = [{"kapital": {"ostatni": 600000}, "ostatni": other} for other in
                        ({"cpPrijmy": 100000, "cpNaklady": 50000}, {"akcie": [sale]})]
            self.input.write_text(json.dumps({"rok": year, "varianty": variants}), encoding="utf-8")
            rules = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input]))["pravidla"]
            amounts, dates = json.loads(self.tool("sensitivity.py", self.input))["varianty"]
            for row, name in [(amounts, "securitiesExemptLimit"), (dates, "ShareSale.longHeld")]:
                with self.subTest(year=year, rule=name):
                    boundary, = row["hranice"]
                    self.assertEqual(boundary["deklarace"], "CzLaw.Zdp.Dpfo." + name)
                    provisions = [q["ustanoveni"] + ")" for q in rules[boundary["deklarace"]]
                                  if q["druh"] == "rule" and q["zneni"].startswith("sb-1992-586_")]
                    self.assertIn(boundary["ustanoveni"], provisions)

    def test_company_higher_rate(self):
        for year in range(2020, 2028):
            for months in (1, 7, 12):
                request = {"rok": year, "zisk": 3500000, "mesicu": months, "hledatMzdu": True, "krokMzdy": 50000}
                self.input.write_text(json.dumps(request))
                points = json.loads(invoke(MODEL_BIN, "sro", self.input).stdout)["hledani"]["body"]
                wage, = (b["mesicniMzda"] for b in points if b["bod"] == "vyssi sazba dane")
                if year == 2026 and months == 12:
                    self.assertEqual(wage, 146909)
                self.input.write_text(json.dumps({"rok": year, "varianty": [
                    {"zamestnani": w * months} for w in (wage - 1, wage)]}))
                people = json.loads(invoke(MODEL_BIN, "--data", self.input).stdout)["varianty"]
                self.assertEqual([b["splneno"] for person in people for b in person["hranice"]
                                  if b["id"] == "vyssiSazba"], [True, False])
                self.input.write_text(json.dumps(dict(request, zisk=1000000)))
                points = json.loads(invoke(MODEL_BIN, "sro", self.input).stdout)["hledani"]["body"]
                self.assertNotIn("vyssi sazba dane", [b["bod"] for b in points])

    def test_company_wage_and_dividends(self):
        def company(**fields):
            self.input.write_text(json.dumps(fields))
            res = invoke(MODEL_BIN, "sro", self.input)
            self.assertEqual(res.returncode, 0, res.stderr)
            return json.loads(res.stdout)
        for profit, base, tax, net in [(999999, 999000, 209790, 671678), (1000000, 1000000, 210000, 671500)]:
            result = company(rok=2025, zisk=profit, mesicniMzda=0)["dividenda"]
            self.assertEqual((result["corporateBase"], result["corporateTax"], result["net"]), (base, tax, net))
        self.assertEqual(company(rok=2025, vyplacenyPodil=6.99), {"rok": 2025, "zakladSrazky": 6, "srazka": 0})
        self.assertEqual(company(rok=2025, vyplacenyPodil=7)["srazka"], 1)
        case = company(zisk=1000000, mesicniMzda=50000)
        self.assertEqual(case["dividenda"]["net"], 671500)
        wage = case["mzdaAZbylaDividenda"]
        self.assertEqual((wage["profitAfterWages"], wage["corporateTax"], wage["dividend"], wage["withholding"]),
                         (197200, 41370, 155830, 23374))
        self.assertEqual((wage["personalTaxAfterBonus"], wage["net"], case["rozdilCisteho"]), (59160, 603696, -67804))
        for year in (2025, 2026):
            case = company(rok=year, zisk=3000000)
            wage = case["mzdaAZbylaDividenda"]
            self.assertLess(wage["profitAfterWages"], 24)
            cap = (46557 if year == 2025 else 48967) * 48
            self.assertLessEqual(wage["payroll"]["employeeSocial"], (cap * 71 + 999) // 1000 + 11)
        # Hledani mzdy: bez deti vyhrava sama dividenda, mzda s rostouci castkou cistou castku snizuje.
        search = company(zisk=1000000, hledatMzdu=True, krokMzdy=100)["hledani"]
        self.assertEqual((search["od"], search["do"], search["nejlepsi"], search["samaDividenda"]),
                         (22400, 62281, "dividenda", 671500))
        self.assertEqual([(b["bod"], b["mesicniMzda"], b["cistaCastka"]) for b in search["body"]],
                         [("minimalni mzda", 22400, 658178), ("nejvyssi mzda z rozpoctu", 62281, 579431)])
        # Bez jineho pokryti plati spolecnik v mesicich bez mzdy pojistne OBZP 3 024 Kc.
        case = company(zisk=1000000, mesicniMzda=22400, zdravotniPojisteniJinak=False, hledatMzdu=True, krokMzdy=100)
        self.assertEqual((case["obzp"], case["cistePoObzp"], case["rozdilCisteho"]),
                         ({"dividenda": 36288, "mzdaAZbylaDividenda": 0},
                          {"dividenda": 635212, "mzdaAZbylaDividenda": 658178}, 22966))
        self.assertEqual((case["hledani"]["nejlepsi"], case["hledani"]["mesicniMzda"]), ("mzda", 22400))
        case = company(zisk=1000000, mesicu=6, mesicniMzda=22400, zdravotniPojisteniJinak=False)
        self.assertEqual(case["obzp"], {"dividenda": 36288, "mzdaAZbylaDividenda": 18144})
        self.assertNotIn("obzp", company(zisk=1000000, mesicniMzda=22400, zdravotniPojisteniJinak=True))
        # Zvyhodneni na deti se vyplati jako bonus uz pri minimalni mzde, vyssi mzda ho jen spotrebuje na dan.
        search = company(zisk=1000000, osobni={"deti": [False, False]}, hledatMzdu=True, krokMzdy=100)["hledani"]
        self.assertEqual((search["nejlepsi"], search["mesicniMzda"], search["cistaCastka"]), ("mzda", 22400, 695702))
        # Optimum lezi na zubu zaokrouhleni, krok 100 Kc ho mine.
        exact = company(zisk=1000000, osobni={"deti": [False, False]}, hledatMzdu=True)["hledani"]
        self.assertEqual((exact["nejlepsi"], exact["mesicniMzda"], exact["cistaCastka"]), ("mzda", 22422, 695795))
        self.assertEqual([(b["bod"], b["mesicniMzda"]) for b in search["body"]][1], ("dan prevysi slevy a zvyhodneni", 37984))
        points = [b["bod"] for b in company(zisk=40000000, hledatMzdu=True, krokMzdy=1000)["hledani"]["body"]]
        self.assertEqual(points, ["minimalni mzda", "vyssi sazba dane", "maximalni vymerovaci zaklad", "nejvyssi mzda z rozpoctu"])
        # Uplny pruchod po korune neni horsi nez jednotlive vypocty po 100 Kc.
        exact = company(zisk=500000, hledatMzdu=True)["hledani"]
        coarse = max(company(zisk=500000, mesicniMzda=wage)["mzdaAZbylaDividenda"]["net"]
                     for wage in range(exact["od"], exact["do"] + 1, 100))
        self.assertEqual(exact["krok"], 1)
        self.assertGreaterEqual(exact["cistaCastka"], coarse)
        self.assertLess(exact["cistaCastka"] - coarse, 250)
        self.assertEqual(company(zisk=500000, mesicniMzda=exact["mesicniMzda"])["mzdaAZbylaDividenda"]["net"], exact["cistaCastka"])
        for fields, message in ((dict(zisk=40000000, hledatMzdu=True), "průchod by přesáhl 500 000 mezd"),
                                (dict(zisk=1000000, hledatMzdu=True, krokMzdy=0), "$.krokMzdy musí být kladný")):
            self.input.write_text(json.dumps(fields))
            self.assert_error(invoke(MODEL_BIN, "sro", self.input), 1, message)
        rows = self.table({"samostatnyZaklad": {"zahranicniDividendy": 100099}},
                          {"zamestnani": 134400, "osobni": {"deti": [False]},
                           "samostatnyZaklad": {"zahranicniDividendy": 100000}},
                          {"osvc": {"zivnost": 800000}, "pausalniRezim": {"pasmo": 1},
                           "samostatnyZaklad": {"zahranicniDividendy": 50001}})
        self.assertEqual(rows["dan ze samostatneho zakladu § 16a"], ["15 000", "15 000", "7 500"])
        self.assertEqual(rows["dan poplatnika § 16ab"][:2], ["15 000", "0"])
        self.assertEqual(rows["rocni narok na bonus"][1], "204")
        self.assertIn("ano", rows["podat priznani § 38g"][0])
        self.assertIn("ne", rows["pausalni: dan rovna pausalni § 7a/1"][2])

    def test_searched_boundary_matches_theorem(self):
        for year, cut in ((2021, 547000), (2022, 601750), (2023, 613750), (2024, 649750), (2025, 677000), (2026, 684250), (2027, 692500)):
            out = invoke(sys.executable, ROOT / "tools/find_boundary.py", "--rok", str(year))
            self.assertEqual(out.returncode, 0, out.stderr)
            case = json.loads(out.stdout)
            self.assertEqual((case["pred"]["trzby"], case["od"]["trzby"], case["do"]), (cut-1, cut, 1000000 if year < 2023 else 1500000))
            self.assertLessEqual(case["pred"]["uspora"], 0)
            self.assertGreater(case["od"]["uspora"], 0)
            self.assertTrue(case["veta"].endswith(".trade_flat_cheaper_iff"))
            self.assertIn("flat-expenses.precision", case["vyklady"])
            self.assertIn("flat-tax.rounding", case["vyklady"])

    def tool(self, name, *args):
        res = invoke(sys.executable, ROOT / "tools" / name, *args)
        self.assertEqual(res.returncode, 0, res.stderr)
        return res.stdout

    def test_derived_tools_reject_estimated_parameters(self):
        """Zpetny odhad ve vyhlasenem roce se nesmi zmenit na vyhlasene parametry."""
        for year in (2026, 2028):
            data = {"rok": year, "odhad": {"pravidlaRoku": 2025, "prumernaMzda": 50000, "minimalniMzda": 30000},
                    "varianty": [{"zamestnani": 100000, "osobni": {"deti": [False]}}]}
            self.input.write_text(json.dumps(data))
            result = json.loads(subprocess.check_output([MODEL_BIN, "--data", self.input]))
            limits = {r["id"]: r["mez"] for r in result["varianty"][0]["hranice"]}
            self.assertEqual((limits["prijemProBonus"], limits["vyssiSazba"]), (180000, 1800000))
            scan = ("--pole", "zamestnani", "--do", "200000")
            for tool, args in (("report", ()), ("reserves", ()), ("payment_calendar", ()),
                               ("sensitivity", scan[:2]), ("goal_seek", (*scan, "--cil", "100")),
                               ("income_profile", scan)):
                with self.subTest(tool=tool, year=year):
                    self.assert_error(invoke(sys.executable, ROOT / "tools" / (tool + ".py"), self.input, *args),
                                      1, "nepodporuje odhad parametrů roku")

    def test_reserves_to_statutory_boundaries(self):
        def reserves(path, variant):
            rows = json.loads(self.tool("reserves.py", path, "--varianta", str(variant), "--json"))["varianty"][0]["hranice"]
            return {row["id"]: row for row in rows}
        example = EXAMPLES / "varianty.json"
        shares = reserves(example, 7)["cennePapiry"]
        self.assertEqual((shares["rezerva"], shares["pred"], shares["po"], shares["zmenaPole"]), (0, 100000, 100001, 1))
        self.assertEqual((shares["rozdil"]["odvody"], shares["rozdil"]["tokPoOdvodech"]), (7500, -7499))
        self.assertEqual(shares["deklarace"], "CzLaw.Zdp.Dpfo.securitiesExemptLimit")
        secondary = reserves(example, 5)["rozhodnaCastka"]
        self.assertEqual((secondary["druh"], secondary["rezerva"], secondary["splneno"]), ("prah", -1, False))
        self.assertEqual((secondary["pred"], secondary["po"], secondary["rozdil"]["duchodove"]), (217520, 217521, 18877))
        bonus = reserves(example, 9)["prijemProBonus"]
        self.assertEqual((bonus["mez"], bonus["rezerva"], bonus["rozdil"]["odvody"]), (134400, -1, -37524))
        # Bonus pod 100 Kc zanikne. Stejny skok dokazuje one_kid_drops, bez srazene zalohy pribude jeste dan nad 200 Kc.
        self.input.write_text(json.dumps({"korekce": "zadne", "varianty": [
            {"zamestnani": 300000, "osobni": {"deti": [False]}, "tok": {"prijato": 300000, "zaplaceno": 0}}]}))
        bonus = reserves(self.input, 1)["minimalniBonus"]
        self.assertEqual((bonus["druh"], bonus["hodnota"], bonus["mez"], bonus["splneno"]), ("mez", 14160, 15104, True))
        self.assertEqual((bonus["pred"], bonus["po"], bonus["rozdil"]["tokPoOdvodech"]), (306299, 306300, -113))
        drops = json.loads(self.tool("income_profile.py", self.input, "--pole", "zamestnani", "--od", "300000", "--do", "310000",
                                     "--krok", "5000"))["varianty"][0]["poklesyToku"]
        self.assertEqual([(d["po"], d["tokPoOdvodech"], [h["id"] for h in d["hranice"]]) for d in drops], [
            (306300, -113, ["minimalniBonus"]), (308300, -200, ["nepredepsanaDan"])])
        self.input.write_text(json.dumps({"varianty": [
            {"osvc": {"zivnost": 1500000}, "pausalniRezim": {"pasmo": 2, "oznamenePasmo": 1},
             "tok": {"prijato": 1500000, "zaplaceno": 0}},
            {"zamestnani": 600000, "odpocty": {"dary": 500, "sporeni": 60000, "uroky": 100000},
             "osobni": {"manzelSDitetemDo3": True, "prijemManzela": 68000}}]}), encoding="utf-8")
        band = reserves(self.input, 1)
        self.assertEqual((band["pasmo1"]["rezerva"], band["pasmo1"]["rozdil"]["odvody"]), (0, 91008))
        self.assertEqual(band["pasmo1"]["deklarace"], "CzLaw.Zdp.PausalniRezim.firstBandFlatRateLimit")
        self.assertEqual((band["pasmo2"]["mez"], band["obratDph"]["rezerva"]), (2000000, 500000))
        employee = reserves(self.input, 2)
        self.assertEqual({k: (v["druh"], v["mez"], v["rezerva"]) for k, v in employee.items() if k != "vyssiSazba"}, {
            "nepredepsanaDan": ("mez", 200, -11920), "daryMinimum": ("prah", 1000, -500), "daryStrop": ("strop", 180000, 179500),
            "sporeni": ("strop", 48000, -12000), "uroky": ("strop", 150000, 50000), "prijemManzela": ("mez", 68000, 0)})
        self.assertEqual((employee["daryMinimum"]["po"], employee["daryMinimum"]["rozdil"]["odvody"]), (1000, -150))
        self.assertEqual(employee["prijemManzela"]["rozdil"]["odvody"], 24840)
        self.assertIn("| § 4 odst. 1 písm. t) | mez  | 100 000 |", self.tool("reserves.py", example, "--varianta", "7"))

    def test_boundaries_of_cooperating_spouses(self):
        """Obrat pro DPH patri podnikateli cely, spoluprace deli jen prijmy pro dan."""
        spouse = {"osvc": {"zivnost": 100000}}
        plan = {"osvc": {"zivnost": 2100000}, "spoluprace": {"podilProcent": 40, "mesicu": 12, "manzel": spouse}}
        self.input.write_text(json.dumps({"rok": 2026, "varianty": [plan]}), encoding="utf-8")
        both = json.loads(invoke(MODEL_BIN, "--data", self.input).stdout)["varianty"]
        turnover = [b for person in both for b in person["hranice"] if b["id"] == "obratDph"]
        self.assertEqual([(b["hodnota"], b["splneno"]) for b in turnover], [(2100000, False), (100000, True)])
        del spouse["osvc"]
        self.input.write_text(json.dumps({"rok": 2026, "varianty": [plan]}), encoding="utf-8")
        both = json.loads(invoke(MODEL_BIN, "--data", self.input).stdout)["varianty"]
        self.assertEqual([any(b["id"] == "obratDph" for b in person["hranice"]) for person in both], [True, False])

    def test_boundaries_of_small_tax(self):
        """§ 38b: u samostatneho zakladu staci nizky uhrn prijmu, vybrana srazka obe meze vyradi."""
        def rows(year, **fields):
            data = {"rok": year, "varianty": [dict(fields)]}
            case, = json.loads(self.calculate_data(data))["varianty"]
            return {b["id"]: (b["hodnota"], b["mez"], b["splneno"]) for b in case["hranice"] if b["id"].startswith("nepredepsana")}
        for year, income, limit, met in ((2026, 50000, 50000, True), (2026, 50001, 50000, False),
                                         (2022, 15000, 15000, True), (2022, 50000, 15000, False)):
            with self.subTest(year=year, income=income):
                found = rows(year, samostatnyZaklad={"zahranicniDividendy": income})
                self.assertEqual(found["nepredepsanaDanPrijmy"], (income, limit, met))
                self.assertFalse(found["nepredepsanaDan"][2])
        self.assertEqual(list(rows(2026, zamestnani=600000)), ["nepredepsanaDan"])
        self.assertEqual(rows(2026, zamestnani=600000, vybranoSrazkou=True), {})

    def test_assessment_errors_name_entered_field(self):
        """Chyba rocniho vypoctu ukaze pole a variantu ze zadani, i kdyz spoluprace prida sloupec."""
        chosen = {"osvc": {"zivnost": 500000}, "pojistne": {"duchodoveHlavniMesicu": 12, "duchodovyUrcenyZaklad": 1}}
        couple = {"osvc": {"zivnost": 500000}, "spoluprace": {"podilProcent": 30, "mesicu": 12, "manzel": {}}}
        credit = {"stat": "US", "prijem": 1, "dan": 1, "sazbaSmlouvy": 15, "zaklad": "obecny"}
        flat = {"osvc": {"zivnost": 800000}, "pausalniRezim": {"pasmo": 1}, "zapocetZahranicniDane": [credit]}
        spouse = dict(couple, spoluprace=dict(couple["spoluprace"], manzel=chosen))
        for variants, place in (
                ([couple, chosen], "$.varianty[1].pojistne.duchodovyUrcenyZaklad vyžaduje"),
                ([spouse], "$.varianty[0].spoluprace.manzel.pojistne.duchodovyUrcenyZaklad vyžaduje"),
                ([couple, flat], "$.varianty[1].zapocetZahranicniDane je určen pro běžný režim")):
            with self.subTest(place=place):
                self.assert_error(self.calculate({"varianty": variants}), 1, "chyba: " + place)

    def test_reserves_cents(self):
        def scenario(total, separate):
            sales = {"cpPrijmy": 80000 if separate else float(total), "cpNaklady": 50000}
            if separate:
                sales["cpUhrn"] = float(total)
            return {"ostatni": sales, "zamestnani": 600000}

        cases = [(Decimal(value), separate) for separate in (False, True)
                 for value in ("99999.99", "100000", "100000.01")]
        variants = [scenario(total, separate) for total, separate in cases]
        self.input.write_text(json.dumps({"varianty": variants}), encoding="utf-8")
        rows = json.loads(self.tool("reserves.py", self.input, "--json"), parse_float=Decimal)["varianty"]
        self.assertIn("Změna pole o -0,01 Kč", self.tool("report.py", self.input))
        for (total, separate), variant, row in zip(cases, variants, rows):
            b, = (h for h in row["hranice"] if h["id"] == "cennePapiry")
            change = b["zmenaPole"]
            self.assertEqual(change, Decimal("0.02") if total < 100000 else 1 if total == 100000 else Decimal("-0.01"))
            for key in ("cpPrijmy", "cpUhrn") if separate else ("cpPrijmy",):
                sales = variant["ostatni"]
                sales[key] = float(Decimal(str(sales[key])) + change)
        self.input.write_text(json.dumps({"varianty": variants}), encoding="utf-8")
        changed = json.loads(invoke(MODEL_BIN, "--data", self.input).stdout)["varianty"]
        for (total, _), v in zip(cases, changed):
            b, = (h for h in v["hranice"] if h["id"] == "cennePapiry")
            self.assertEqual(b["splneno"], total > 100000)

    def test_reserves_fixed_pension_base(self):
        insurance = {"duchodoveHlavniMesicu": 12, "duchodovyUrcenyZaklad": 230000}
        data = {"varianty": [{"osvc": {"zivnost": 1000000}, "pojistne": insurance}]}
        self.input.write_text(json.dumps(data), encoding="utf-8")
        rows = json.loads(self.tool("reserves.py", self.input, "--json"))["varianty"][0]["hranice"]
        by_id = {h["id"]: h for h in rows}
        self.assertIn("rozdil", by_id["nepredepsanaDan"])
        self.assertIn("duchodovyUrcenyZaklad", by_id["vyssiSazba"]["omezeni"])
        self.assertNotIn("rozdil", by_id["vyssiSazba"])
        self.assertIn("obratDph – Hranice je mimo", self.tool("reserves.py", self.input))
        for flags in ([], ["--html"]):
            report = self.tool("report.py", self.input, *flags).replace("\u00a0", " ")
            self.assertIn("důchodové pojistné 67 160 Kč", report)
            self.assertIn("maximalniZaklad", report)
            self.assertIn("Hranice je mimo", report)
        insurance["duchodovyUrcenyZaklad"] = 219999
        self.input.write_text(json.dumps(data), encoding="utf-8")
        for tool in ("report", "reserves"):
            self.assert_error(invoke(sys.executable, ROOT / f"tools/{tool}.py", self.input), 1,
                              "duchodovyUrcenyZaklad vyžaduje účast")

    def test_goal_seek(self):
        trade = {"osvc": {"zivnost": 0, "vydaje": "pausal"}, "tok": {"prijato": 0, "zaplaceno": 0},
                 "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}}
        flat = {"osvc": {"zivnost": 0}, "pausalniRezim": {"pasmo": 1}}
        self.input.write_text(json.dumps({"varianty": [trade, flat]}), encoding="utf-8")
        found = json.loads(self.tool("goal_seek.py", self.input, "--pole", "osvc.zivnost", "--cil", "600000", "--do", "1500000", "--krok", "10000"))
        first, = found["intervaly"]
        self.assertEqual((first["pred"], first["od"]), ({"pole": 711569, "castka": 599999}, {"pole": 711570, "castka": 600000}))
        self.assertEqual(first["do"]["pole"], 1500000)
        charges = json.loads(self.tool("goal_seek.py", self.input, "--pole", "osvc.zivnost", "--castka", "odvody",
                                       "--cil", "111570", "--nejvyse", "--do", "1500000", "--krok", "10000"))
        # Do dalsiho schodu dane po 250 Kc trzeb se odvody nemeni.
        self.assertEqual(charges["intervaly"][-1]["do"], {"pole": 711748, "castka": 111570})
        saving = json.loads(self.tool("goal_seek.py", self.input, "--pole", "osvc.zivnost", "--castka", "odvody",
                                      "--proti", "2", "--cil", "1", "--do", "1500000", "--krok", "10000"))
        self.assertEqual([i["od"]["pole"] for i in saving["intervaly"]], [684249])
        shares = ["goal_seek.py", EXAMPLES / "varianty.json", "--varianta", "7", "--pole", "ostatni.cpPrijmy", "--do", "300000", "--krok", "10000"]
        separate = json.loads(self.tool(*shares, "--cil", "640840"))["intervaly"]
        self.assertEqual([(i["od"]["pole"], i["do"]["pole"]) for i in separate][0], (100000, 100000))
        self.assertEqual(len(separate), 2)
        self.assertEqual(separate[0]["za"], {"pole": 100001, "castka": 633341})
        self.assertGreater(separate[1]["od"]["pole"], 108000)
        self.assertEqual(json.loads(self.tool(*shares, "--cil", "9999999"))["intervaly"], [])

    def test_short_interval_between_band_limits(self):
        flat = {"osvc": {"jine": 250001, "remeslo": 749200}, "pausalniRezim": {"pasmo": 1}}
        self.input.write_text(json.dumps({"varianty": [flat]}), encoding="utf-8")
        for start in (749200, 749990):
            args = [self.input, "--pole", "osvc.remeslo", "--od", str(start), "--do", "750200"]
            for extra in ([], ["--nejvyse"]):
                seek = ["goal_seek.py", *args, "--castka", "odvody", "--cil", "110000", *extra]
                sampled = json.loads(self.tool(*seek))
                exact = json.loads(self.tool(*seek, "--krok", "1"))
                self.assertEqual((sampled["pruchod"], exact["pruchod"]), ("priblizny", "uplny"))
                self.assertEqual(sampled["intervaly"], exact["intervaly"])
                intervals = [(v["od"]["pole"], v["do"]["pole"]) for v in sampled["intervaly"]]
                self.assertEqual(intervals, [(start, 749999), (750003, 750200)] if extra else [(750000, 750002)])
                if not extra:
                    self.assertEqual(sampled["intervaly"][0]["pred"], {"pole": 749999, "castka": 109928})
                    self.assertEqual(sampled["intervaly"][0]["za"], {"pole": 750003, "castka": 109928})
            profile = json.loads(self.tool("income_profile.py", *args))
            self.assertEqual(profile["pruchod"], "priblizny")
            jumps = profile["varianty"][0]["skoky"]
            self.assertEqual([(j["pred"], j["po"], j["odvody"]) for j in jumps],
                             [(749999, 750000, 3952), (750002, 750003, -3952)])
            self.assertEqual([next(h["mez"] for h in j["hranice"] if h["id"] == "pasmo1")
                              for j in jumps], [1000000, 2000000])

    def test_income_profile(self):
        def profile(*args):
            return json.loads(self.tool("income_profile.py", *args, "--krok", "10000"))
        example = EXAMPLES / "varianty.json"
        drop, = profile(example, "--varianta", "7", "--pole", "ostatni.cpPrijmy", "--do", "300000")["varianty"][0]["poklesyToku"]
        self.assertEqual((drop["pred"], drop["po"], drop["tokPoOdvodech"]), (100000, 100001, -7499))
        self.assertEqual(drop["hranice"][0]["deklarace"], "CzLaw.Zdp.Dpfo.securitiesExemptLimit")
        drop, = profile(example, "--varianta", "5", "--pole", "osvc.zivnost", "--od", "100000", "--do", "400000")["varianty"][0]["poklesyToku"]
        self.assertEqual((drop["pred"], drop["po"], drop["odvody"]), (217520, 217521, 18877))
        self.assertEqual(drop["hranice"][0]["id"], "rozhodnaCastka")
        trade = {"nazev": "bezne", "osvc": {"zivnost": 0, "vydaje": "pausal"}, "tok": {"prijato": 0, "zaplaceno": 0},
                 "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}}
        flat = {"nazev": "pasmo", "osvc": {"zivnost": 0}, "pausalniRezim": {"pasmo": 2, "oznamenePasmo": 1},
                "tok": {"prijato": 0, "zaplaceno": 0}}
        employee = {"nazev": "zamestnanec", "zamestnani": 0, "tok": {"prijato": 0, "zaplaceno": 0}}
        self.input.write_text(json.dumps({"varianty": [trade, flat, employee]}), encoding="utf-8")
        both = profile(self.input, "--varianta", "1", "--varianta", "2", "--pole", "osvc.zivnost", "--do", "1600000")
        self.assertEqual(both["pruseciky"][0], {"pred": 684248, "od": 684249, "drazsi": "bezne", "levnejsi": "pasmo"})
        drop, = both["varianty"][1]["poklesyToku"]
        self.assertEqual((drop["pred"], drop["po"], drop["odvody"]), (1500000, 1500001, 91008))
        self.assertEqual([h["id"] for h in both["varianty"][0]["skoky"][0]["hranice"]], ["nepredepsanaDan"])
        wage = profile(self.input, "--varianta", "3", "--pole", "zamestnani", "--do", "3000000")["varianty"][0]
        # Zamestnanec plati v rocnim modelu jen dan: sazba useku nevyboci z pasma 0 az 23 %.
        rates = [part["sazba"] for part in wage["useky"] if not part["skok"]]
        self.assertEqual((rates[0], rates[-1], min(rates), max(rates)), (0.0, 23.0, 0.0, 23.0))
        self.assertIn(15.0, rates)
        table = self.tool("income_profile.py", self.input, "--varianta", "3", "--pole", "zamestnani", "--do", "3000000", "--csv")
        self.assertEqual(table.splitlines()[0], "varianta,od,do,odvodyOd,odvodyDo,tokOd,tokDo,skok,sazba")
        self.assertIn("zamestnanec,206999,207000,0,210,206999,206790,ano,", table)

    def test_legal_form_comparison(self):
        """Stejne podnikani jako OSVC a jako s.r.o.: radky se shodnou s rocnimi variantami a s prikazem sro."""
        def compare(*args, **fields):
            self.input.write_text(json.dumps(fields), encoding="utf-8")
            return json.loads(self.tool("legal_form.py", self.input, "--json", *args))
        trade = dict(rok=2026, prijmy=1500000, vydaje=1000000, cinnost="zivnost")
        result = compare("--hranice-do", "4000000", "--krok", "500000", **trade)
        rows = {r["forma"]: r for r in result["formy"]}
        self.assertEqual([rows[name]["cistaCastka"] for name in (
            "OSVČ výdajový paušál", "OSVČ skutečné výdaje", "OSVČ paušální režim, 1. pásmo",
            "s.r.o. samá dividenda", "s.r.o. minimální mzda")], [303980, 335876, 390072, 335750, 322428])
        self.assertEqual((result["nejlepsi"], result["ziskSro"]), ("OSVČ paušální režim, 1. pásmo", 500000))
        self.assertGreaterEqual(rows["s.r.o. nejvýhodnější mzda"]["cistaCastka"], 322428)
        # Vychozi hodnota tvrdi, ze za spolecnika plati pojisteni stat. Srovnani to musi rict.
        self.assertIn(legal_form.COVERED, result["predpoklady"])
        self.assertNotIn(legal_form.TRADE, result["predpoklady"])
        self.input.write_text(json.dumps({"zisk": 500000, "mesicniMzda": 22400}))
        company = json.loads(subprocess.check_output([MODEL_BIN, "sro", self.input], text=True))
        self.assertEqual((company["dividenda"]["net"], company["mzdaAZbylaDividenda"]["net"]), (335750, 322428))
        # Nad dva miliony prijmu pausalni rezim konci a kolem zisku dvou milionu zacne vyhravat s.r.o.
        change, = result["hranice"]["zmeny"]
        self.assertEqual((change["vyhravaPo"], change["prijmyPo"] - change["prijmyPred"]), ("s.r.o.", 1))
        self.assertTrue(3030000 <= change["prijmyPo"] <= 3036000, change)
        self.assertEqual(change["vyhravaPred"], "shoda" if change["pred"]["sro"] == change["pred"]["osvc"] else "OSVČ")
        self.assertLessEqual(change["pred"]["sro"], change["pred"]["osvc"])
        self.assertEqual((change["krokMzdyPred"], change["krokMzdyPo"]), (1, 1))
        self.assertEqual(change["po"]["sro"] - change["po"]["osvc"], change["rozdilPo"])
        self.assertTrue(0 < change["rozdilPo"] < 700, change)
        # Stranu OSVC potvrdi rocni varianta se stejnymi prijmy.
        income = change["prijmyPo"]
        rows = self.table({"osvc": {"zivnost": income, "vydaje": "pausal"}, "tok": {"prijato": income, "zaplaceno": 1000000},
                           "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}})
        self.assertEqual(amount(rows["penezni tok po DPFO a pojistnem"][0]), change["po"]["osvc"])

        result = compare(prijmy=2185400, vydaje=1185400, zdravotniPojisteniJinak=False)
        self.assertTrue(result["presneMzdy"])
        # Ani druh cinnosti uzivatel nezadal.
        self.assertIn(legal_form.TRADE, result["predpoklady"])
        self.assertEqual(result["nejlepsi"], "s.r.o. nejvýhodnější mzda")
        winner, = (r for r in result["formy"] if r["forma"] == result["nejlepsi"])
        self.assertEqual((winner["mesicniMzda"], winner["cistaCastka"], winner["krokMzdy"]), (22422, 658271, 1))
        self.assertEqual(next(r["cistaCastka"] for r in result["formy"] if r["forma"] == "OSVČ výdajový paušál"), 658259)
        tie = compare(prijmy=2185400, vydaje=1185388, nakladySro=12, zdravotniPojisteniJinak=False)
        self.assertEqual(tie["nejlepsi"], "shoda")
        self.assertEqual(tie["nejlepsiFormy"], ["OSVČ výdajový paušál", "s.r.o. nejvýhodnější mzda"])
        result = compare(nakladySro=60000, zdravotniPojisteniJinak=False, **trade)
        rows = {r["forma"]: r["cistaCastka"] for r in result["formy"]}
        self.assertEqual((result["ziskSro"], rows["s.r.o. samá dividenda"], rows["OSVČ skutečné výdaje"]),
                         (440000, 295460 - 36288, 335876))
        self.assertIn(legal_form.UNCOVERED, result["predpoklady"])
        self.assertNotIn(legal_form.COVERED, result["predpoklady"])
        result = compare(prijmy=300000, vydaje=400000, osobni={"deti": [False]})
        self.assertFalse([r for r in result["formy"] if r["forma"].startswith("s.r.o.")])
        self.assertNotIn(legal_form.COVERED, result["predpoklady"])
        text = self.tool("legal_form.py", self.input)
        self.assertIn("Předpoklady srovnání:", text)
        self.assertIn("zadržený zisk", text)
        self.assertIn("Firma by skončila ve ztrátě", text)
        for fields, message in ((dict(trade, cinnost="obchod"), "cinnost musí být jedna z"),
                                (dict(trade, zisk=1), "neznámé klíče: zisk"),
                                (dict(rok=2026, prijmy=-1, vydaje=0), "prijmy musí být nezáporné")):
            self.input.write_text(json.dumps(fields), encoding="utf-8")
            self.assert_error(invoke(sys.executable, ROOT / "tools/legal_form.py", self.input), 1, message)

    def test_legal_form_ranges(self):
        """Hranice dokazane vetou `legal_form_2026` vyjdou i z prikazu modelu a navod uvadi tytez castky."""
        ranges = [(1, 193209, "s.r.o."), (193217, 1350770, "OSVČ"), (1353100, 15424999, "s.r.o."), (15429964, 100000000, "OSVČ")]
        expected = {z: winner for lo, hi, winner in ranges for z in (lo, (lo + hi) // 2, hi)}
        # Koruny tesne za rozsahy uz podminku nesplnuji.
        expected.update({193210: "shoda", 193216: "shoda", 1350771: "shoda", 1353099: "OSVČ", 15425000: "OSVČ", 15429963: "shoda"})
        business = legal_form.read_business(dict(rok=2026, prijmy=0, vydaje=200000, zdravotniPojisteniJinak=False))
        for (profit, winner), rows in zip(expected.items(), legal_form.forms(business, [z + 200000 for z in expected], 200)):
            amounts = {r["forma"]: r["cistaCastka"] for r in rows}
            trader, company = amounts["OSVČ skutečné výdaje"], amounts["s.r.o. samá dividenda"]
            self.assertEqual("shoda" if trader == company else "OSVČ" if trader > company else "s.r.o.", winner, profit)
        guide = (ROOT / "doc/plany.md").read_text(encoding="utf-8").replace("do 193 209 Kč", "1 až 193 209 Kč")
        for lo, hi, winner in ranges:
            self.assertIn(f"| {lo:,} až {hi:,} Kč | {winner} |".replace(",", " "), guide)

    def test_cooperation_in_batches(self):
        """Manzel ma vlastni sloupec, dalsi varianta patri az do tretiho."""
        owner = {"nazev": "A", "osvc": {"zivnost": 279339},
                 "spoluprace": {"podilProcent": 50, "mesicu": 12, "manzel": {}}}
        solo = {"nazev": "B", "osvc": {"zivnost": 1000000}}
        batch = {"rok": 2025, "korekce": "zadne", "varianty": [owner, solo]}
        self.input.write_text(json.dumps(batch))
        result = json.loads(subprocess.check_output([MODEL_BIN, "--data", self.input]))
        self.assertEqual([(v["nazev"], v["radky"]["dilci zaklad § 7"]) for v in result["varianty"]],
                         [("A", "55 867,8"), ("A (manzel)", "55 867,8"), ("B", "400 000")])
        self.input.write_text(json.dumps(dict(batch, korekce="formulare")))
        columns = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input]))["varianty"]
        self.assertEqual([v["radky"]["dilci zaklad § 7"] for v in columns], [55868, 55868, 400000])
        self.assertEqual([[c["id"] for c in v["korekce"]] for v in columns],
                         [["formular.vydaje-7"], ["formular.vydaje-7"], []])
        shares = {"rok": 2026, "denProdeje": "2026-12-15", "trzba": 300000, "varianta": owner,
                  "nakupy": [{"nabyti": "2025-01-01", "porizovaciCena": 0, "trzniCena": 300000}]}
        years = {"roky": [{"rok": 2025, "varianta": owner}, {"rok": 2026, "varianta": solo}]}
        for name, data in (("share_lots", shares), ("years", years), ("payment_calendar", batch),
                           ("flat_regime", {"predchoziRok": solo, "odhad": owner})):
            self.input.write_text(json.dumps(data))
            res = invoke(sys.executable, ROOT / "tools" / (name + ".py"), self.input)
            self.assert_error(res, 1, "nepodporuje spolupráci")
        self.input.write_text(json.dumps(batch))
        calendar = json.loads(self.tool("payment_calendar.py", self.input, "--varianta", "2", "--json"))
        self.assertEqual(calendar["nazev"], "B")

    def test_share_lots_exact_cents(self):
        lots = [{"nabyti": "2025-01-01", "porizovaciCena": 15000, "trzniCena": price, "nazev": name}
                for name, price in zip("ABC", [43093.02, 35560.28, 21347.70])]
        def sell(items):
            self.input.write_text(json.dumps({"rok": 2026, "denProdeje": "2026-12-15", "trzba": 100001, "nakupy": items}))
            return json.loads(self.tool("share_lots.py", self.input, "--json"), parse_float=Decimal)
        for items in (lots, lots[::-1]):
            result = sell(items)
            for key in ("vseNajednou", "vyber", "presKonecRoku"):
                self.assertEqual(result[key]["trzba"], 100001)
            self.assertCountEqual(result["vyber"]["nakupy"], list("ABC"))
            split = result["presKonecRoku"]
            self.assertCountEqual(split["letos"] + split["pristiRok"], list("ABC"))
            self.assertIn("tržba 100 001 Kč", self.tool("share_lots.py", self.input))
        lots[-1]["trzniCena"] = 21347.69
        short = sell(lots)
        self.assertEqual(short["vseNajednou"]["trzba"], Decimal("100000.99"))
        self.assertIsNone(short["vyber"])
        self.assertIn("100 000,99 Kč", self.tool("share_lots.py", self.input))

    def test_share_lots_plan(self):
        """Drzene nakupy akcii: den osvobozeni, vyber s nejnizsi dani a rozdeleni prodeje pres konec roku."""
        def plan(**fields):
            self.input.write_text(json.dumps(fields), encoding="utf-8")
            return json.loads(self.tool("share_lots.py", self.input, "--json"))
        def lot(name, acquired, cost, price):
            return {"nazev": name, "nabyti": acquired, "porizovaciCena": cost, "trzniCena": price}
        wage = {"zamestnani": 600000}
        old = lot("stary", "2024-03-15", 100000, 300000)
        result = plan(rok=2026, denProdeje="2026-12-15", trzba=80000, varianta=wage,
                      nakupy=[lot("A", "2025-06-01", 50000, 80000), old])
        first, second = result["nakupy"]
        # § 4 odst. 1 pism. u): nakup z 15. 3. 2024 je osvobozen az od 16. 3. 2027.
        self.assertEqual((second["prvniDenOsvobozeni"], second["splnenoKeDniProdeje"], second["danPriSamostatnemProdeji"]),
                         ("2027-03-16", False, 30000))
        self.assertEqual((first["danPriSamostatnemProdeji"], result["rezervaRocnihoUhrnu"]), (0, 100000))
        self.assertEqual(result["vyber"], {"nakupy": ["A"], "trzba": 80000, "dan": 0})
        # Pres konec roku 2026 se nakup A proda az 2. 1. 2027, dan je v obou pripadech nulova.
        self.assertEqual((result["presKonecRoku"]["pristiRok"], result["presKonecRoku"]["usporaProtiVyberu"]), (["A"], 0))
        both = plan(rok=2026, denProdeje="2026-12-15", trzba=380000, varianta=wage, nakupy=[lot("A", "2025-06-01", 50000, 80000), old])
        self.assertEqual((both["vyber"]["dan"], both["presKonecRoku"]["letos"], both["presKonecRoku"]["dan"]), (34500, ["stary"], 30000))
        late = plan(rok=2027, denProdeje="2027-12-15", trzba=80000, varianta=wage, nakupy=[lot("A", "2026-06-01", 50000, 80000)])
        self.assertIn("nepodporované období 2028", late["presKonecRoku"]["chyba"])
        # V den vyroci jeste osvobozeni neplati, den po nem ano.
        for day, met, tax in (("2026-06-10", False, 30000), ("2026-06-11", True, 0)):
            row, = plan(rok=2026, denProdeje=day, varianta=wage, nakupy=[lot("L", "2023-06-10", 100000, 300000)])["nakupy"]
            self.assertEqual((row["prvniDenOsvobozeni"], row["splnenoKeDniProdeje"], row["danPriSamostatnemProdeji"]),
                             ("2026-06-11", met, tax))
        # Dva kratce drzene nakupy po 80 000 Kc: v jednom roce uhrn 160 000 Kc limit presahne, pres konec roku ne.
        pair = [lot("A", "2025-02-01", 50000, 80000), lot("B", "2025-03-01", 40000, 80000)]
        result = plan(rok=2025, denProdeje="2025-12-15", denDalsihoRoku="2026-01-05", trzba=160000, varianta=wage, nakupy=pair)
        self.assertEqual(result["vseNajednou"], {"trzba": 160000, "dan": 10500})
        self.assertEqual(result["vyber"], {"nakupy": ["A", "B"], "trzba": 160000, "dan": 10500})
        split = result["presKonecRoku"]
        self.assertEqual((split["dan"], split["usporaProtiVyberu"], sorted(split["letos"] + split["pristiRok"])), (0, 10500, ["A", "B"]))
        # Dan navrzeneho prodeje se shoduje s rocnim vypoctem nad ostatni.akcie.
        sold = [{"nabyti": l["nabyti"], "prevod": "2025-12-15", "trzba": l["trzniCena"], "porizovaciCena": l["porizovaciCena"]} for l in pair]
        rows = self.table(wage, dict(wage, ostatni={"akcie": sold}), year=2025)
        before, after = (int(x.replace(" ", "")) for x in rows["rocni dan minus narok na bonus"])
        self.assertEqual(after - before, 10500)
        # Drivejsi prodej tehoz roku ubira z rocniho uhrnu.
        earlier = dict(wage, ostatni={"akcie": [dict(sold[0], prevod="2025-05-05", trzba=70000)]})
        result = plan(rok=2025, denProdeje="2025-12-15", trzba=80000, varianta=earlier, nakupy=pair[1:])
        self.assertEqual((result["rezervaRocnihoUhrnu"], result["nakupy"][0]["prvniDenOsvobozeni"]), (30000, "2028-03-02"))
        self.assertEqual(result["vyber"]["dan"], 9000)
        self.assertIsNone(plan(rok=2026, denProdeje="2026-12-15", trzba=500000, varianta=wage, nakupy=[old])["vyber"])
        self.input.write_text(json.dumps({"rok": 2026, "denProdeje": "2027-01-05", "nakupy": [old]}), encoding="utf-8")
        res = invoke(sys.executable, ROOT / "tools" / "share_lots.py", self.input)
        self.assert_error(res, 1, "denProdeje patří do roku výpočtu")

    def years_result(self, *entries):
        self.input.write_text(json.dumps({"roky": entries}))
        return json.loads(self.tool("years.py", self.input, "--json"))["roky"]

    def test_years_obzp(self):
        coverage = {"trvalyPobyt": True, "zamestnani": [], "osvc": [], "stat": []}
        entries = self.years_result({"rok": 2025, "varianta": {"obzp": coverage}}, {"rok": 2026, "zmeny": {}})
        self.assertEqual([y["castky"]["obzp"] for y in entries], [33696, 36288])
        self.assertEqual(json.loads(self.tool("years.py", self.input, "--json"))["soucet"]["obzp"], 69984)
        self.assertIn("zdravotní OBZP", self.tool("years.py", self.input))

    def test_years_one_time_fields(self):
        for old, new in (("skutecne", "pausal"), ("pausal", "skutecne")):
            business = {"zivnost": 1000000, "vydaje": old, "skutecneVydaje": 600000}
            insurance = {"duchodoveHlavniMesicu": 12, "zahajeniOsvc": {"rok": 2025}}
            start = {"rok": 2025, "varianta": {"osvc": dict(business, prechod={"pohledavky": 200000}), "pojistne": insurance}}
            next_ = {"rok": 2026, "zmeny": {"osvc": {"vydaje": new}}}
            second = self.years_result(start, next_)[1]
            manual = self.years_result(start, {"rok": 2026, "varianta": {"osvc": dict(business, vydaje=new), "pojistne": insurance}})[1]
            self.assertEqual(second, manual)
            self.assertEqual(second["castky"]["danPoBonusu"], 29160)
            next_["zmeny"]["osvc"]["prechod"] = {"pohledavky": 100000}
            self.assertEqual(self.years_result(start, next_)[1]["castky"]["danPoBonusu"], 44160)
        flat = {"pasmo": 1, "oznamenePasmo": 2, "zaplaceneZalohy": {"dan": 1200, "duchodove": 0, "zdravotni": 0}}
        next_ = self.years_result({"rok": 2025, "varianta": {"osvc": {"zivnost": 1500001}, "pausalniRezim": flat}},
                                  {"rok": 2026, "zmeny": {}})[1]
        self.assertEqual(next_["vstup"]["pausalniRezim"], {"pasmo": 1})

    def test_years_single_events(self):
        """Prodej ani dar z jednoho roku se v dalsim roce nezdani znovu a skutecny tok patri jen svemu roku."""
        price = {"cena": 1000000, "nabyvaciCena": 400000}
        for group, field, event in (
                ("ostatni", "podily", dict(price, nabyti="2024-06-01", prevod="2025-06-01")),
                ("ostatni", "akcie", dict(nabyti="2024-06-01", prevod="2025-06-01", trzba=1000000, porizovaciCena=400000)),
                ("ostatni", "nemovitosti", dict(price, nabyti="2024-06-01", prodej="2025-06-01")),
                ("ostatni", "kryptoPrevody", dict(prevod="2025-06-01", prijmy=1000000, naklady=400000)),
                ("ostatni", "prijateDary", dict(darce=1, castka=600000)),
                ("kapital", "splaceni", dict(vyplaceno=1000000, nabyvaciCena=400000))):
            with self.subTest(field=field):
                start = {"rok": 2025, "varianta": {"zamestnani": 600000, group: {field: [event]}}}
                entries = self.years_result(start, {"rok": 2026, "zmeny": {}})
                self.assertEqual([y["castky"]["danPoBonusu"] for y in entries], [149160, 59160])
        flow = {"zamestnani": 600000, "tok": {"prijato": 600000, "zaplaceno": 0}}
        entries = self.years_result({"rok": 2025, "varianta": flow}, {"rok": 2026, "zmeny": {}})
        self.assertEqual([y["castky"]["tokPoOdvodech"] for y in entries], [540840, None])

    def test_years_flat_loss_balance(self):
        def loss(year, value, **extra):
            return dict(rok=year, zustatek=value, uplatnit=value, **extra)
        start = {"rok": 2025, "varianta": {"osvc": {"zivnost": 500000, "vydaje": "skutecne", "skutecneVydaje": 800000}}}
        flat = {"rok": 2026, "varianta": {"osvc": {"zivnost": 900000}, "pausalniRezim": {"pasmo": 1}}}
        end = {"rok": 2027, "varianta": {"osvc": {"zivnost": 1500000}}}
        carried = self.years_result(start, flat, end)[2]
        self.assertEqual(carried["vstup"]["drivejsiZtraty"], [loss(2025, 300000)])
        self.assertEqual(carried["castky"]["danPoBonusu"], 14160)
        manual = dict(end, varianta=dict(end["varianta"], drivejsiZtraty=[loss(2025, 300000)]))
        self.assertEqual(carried["castky"], self.years_result(start, flat, manual)[2]["castky"])
        flat["varianta"]["drivejsiZtraty"] = [loss(2021, 200), loss(2022, 300), loss(2023, 400, vzdani=True), loss(2024, 500)]
        self.assertEqual(self.years_result(start, flat, end)[2]["vstup"]["drivejsiZtraty"], [loss(2022, 300), loss(2024, 500)])
        flat["varianta"].update(drivejsiZtraty=[loss(2025, 800000)], osvc={"zivnost": 1600000})
        self.assertEqual(self.years_result(start, flat, end)[2]["vstup"]["drivejsiZtraty"], [loss(2025, 160000)])

    def test_years_activity_months(self):
        end = {"rok": 2026, "varianta": {"osvc": {"zivnost": 1500000}, "pojistne": {"duchodoveHlavniMesicu": 12}}}
        for insurance in ({"duchodoveHlavniMesicu": 11, "duchodoveHlavniVykonMesicu": 12},
                          {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6},
                          {"duchodoveVedlejsiMesicu": 12}):
            start = {"rok": 2025, "varianta": {"osvc": {"zivnost": 1500000}, "pojistne": insurance}}
            self.assertNotIn("duchodoveZalohy", self.years_result(start, end)[1]["vstup"]["pojistne"])
            variant = self.years_result(start, dict(end, mesicPrehledu=5))[1]["vstup"]
            self.assertEqual(variant["pojistne"]["duchodoveZalohy"]["prehled"]["mesicuVykonu"], 12)
            self.assertEqual(self.form_receipt(variant, rok=2026)["varianty"][0]["platby"]["duchodoveZalohy"][5], 8030)
        # Zdravotni prehled deli zaklad 200 000 Kc stejnymi mesici, 33 334 Kc × 13,5 % je 4 500 Kc.
        full = {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}
        half = {"zdravotniMinimumMesicu": 6, "duchodoveHlavniMesicu": 6}
        end = {"rok": 2026, "mesicPrehledu": 5, "varianta": {
            "osvc": {"zivnost": 1000000}, "pojistne": dict(full, zdravotniZalohy={"dosavadniZaloha": 3143})}}
        for insurance, months, advance in ((half, 6, 4500), (full, 12, 3306), ({"zdravotniMinimumMesicu": 6}, 12, 3306)):
            start = {"rok": 2025, "varianta": {"osvc": {"zivnost": 1000000}, "pojistne": insurance}}
            last = self.years_result(start, end)[1]
            self.assertEqual(last["vstup"]["pojistne"]["zdravotniZalohy"]["prehled"]["mesicuVykonu"], months)
            rows = self.form_receipt(last["vstup"], rok=2026)["varianty"][0]["platby"]["zdravotniZalohy"]
            self.assertEqual(rows[-1], advance)
            self.assertEqual(any("předpokládá činnost po celý rok 2025" in n for n in last["poznamky"]), insurance not in (half, full))

    def test_years_entering_flat_regime(self):
        start = {"rok": 2025, "varianta": {"osvc": {"zivnost": 1500000}}}
        change = {"pausalniRezim": {"pasmo": 1}}
        middle = {"rok": 2026, "zmeny": change}
        end = {"rok": 2027, "zmeny": {"pausalniRezim": None}}
        _, current, last = self.years_result(start, middle, end)
        self.assertNotIn("platbyDane", current["vstup"])
        self.assertTrue(any("§ 38a" in n for n in current["poznamky"]))
        self.assertNotIn("platbyDane", last["vstup"])
        # § 23 odst. 8: nezaplacene pohledavky zvysi zaklad roku pred vstupem. Zadane stavy uz nepripominame.
        def reminders(*entries):
            return [[y["rok"] for n in y["poznamky"] if "základ roku" in n] for y in self.years_result(*entries)]
        self.assertEqual(reminders(start, middle, end), [[], [2026], []])
        self.assertEqual(reminders(start, middle, {"rok": 2027, "zmeny": {}}), [[], [2026], []])
        known = {"rok": 2025, "varianta": {"osvc": {"zivnost": 1500000, "prechod": {"pohledavky": 0}}}}
        self.assertEqual(reminders(known, middle, end), [[], [], []])
        self.assertEqual(reminders({"rok": 2025, "varianta": {"zamestnani": 600000}},
                                   {"rok": 2026, "varianta": {"osvc": {"zivnost": 1500000}, **change}}), [[], []])
        self.assertEqual(current, self.years_result(start, {"rok": 2026, "varianta": {**start["varianta"], **change}})[1])
        paid = {"dan": 1200, "duchodove": 0, "zdravotni": 0, "ostatniDanoveZalohy": 1234}
        failed = {"rok": 2026, "varianta": {"osvc": {"zivnost": 1600000}, "pausalniRezim": {"pasmo": 1, "zaplaceneZalohy": paid}}}
        self.assertEqual(self.years_result(start, failed)[1]["vstup"], failed["varianta"])
        start["varianta"]["osvc"]["zivnost"] = 3000000
        middle = {"rok": 2026, "varianta": {"osvc": {"zivnost": 10000}}}
        last = self.years_result(start, middle, {"rok": 2027, "zmeny": change})[2]
        self.assertNotIn("platbyDane", last["vstup"])
        self.assertTrue(any("§ 38a" in n for n in last["poznamky"]))

    def test_years_carry_state(self):
        """Vicelety vypocet: ztrata, zalohy na dan a zaklady pro zalohy pojistneho prechazeji do dalsiho roku."""
        def years(*entries, args=()):
            self.input.write_text(json.dumps({"roky": list(entries)}), encoding="utf-8")
            return json.loads(self.tool("years.py", self.input, "--json", *args))
        def single(year, variant):
            self.input.write_text(json.dumps({"rok": year, "varianty": [variant]}), encoding="utf-8")
            return json.loads(subprocess.check_output([MODEL_BIN, "--data", self.input], text=True, encoding="utf-8"))["varianty"][0]
        loss = {"zamestnani": 600000, "osvc": {"zivnost": 400000, "vydaje": "skutecne", "skutecneVydaje": 480000}}
        result = years({"rok": 2025, "varianta": loss}, {"rok": 2026, "zmeny": {"osvc": {"zivnost": 530000}}})
        first, second = result["roky"]
        self.assertEqual(second["prenosy"], [{"pole": "drivejsiZtraty[0].zustatek", "hodnota": 80000, "puvod": 2025,
                                              "zdroj": "nevyuzita letosni ztrata"}])
        self.assertEqual(second["vstup"]["drivejsiZtraty"], [{"rok": 2025, "zustatek": 80000, "uplatnit": 80000}])
        # Rok vicelete rady se shodne se samostatnym vypoctem, do ktereho se prenesena ztrata zapise rucne.
        manual = single(2026, dict(loss, osvc=dict(loss["osvc"], zivnost=530000),
                                   drivejsiZtraty=[{"rok": 2025, "zustatek": 80000, "uplatnit": 80000}]))
        self.assertEqual((manual["radky"]["ztrata 2025: uplatneno"], manual["radky"]["ztrata 2025: pro dalsi rok"]), ("50 000", "30 000"))
        self.assertEqual(second["castky"]["odvody"], manual["castky"]["odvody"])
        self.assertEqual(result["soucet"]["odvody"], first["castky"]["odvody"] + second["castky"]["odvody"])
        business = {"osvc": {"zivnost": 1200000}, "pojistne": {
            "duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12,
            "duchodoveZalohy": {"dosavadniZaloha": 5000, "prehled": {"mesic": 4, "danovyZaklad": 400000, "mesicuVykonu": 12}},
            "zdravotniZalohy": {"dosavadniZaloha": 3000, "prehled": {"mesic": 4, "vymerovaciZaklad": 200000, "mesicuVykonu": 12}}}}
        change = {"osvc": {"zivnost": 1500000}}
        result = years({"rok": 2025, "varianta": business}, {"rok": 2026, "mesicPrehledu": 5, "zmeny": change})
        second = result["roky"][1]
        carried = {(c["pole"], c["hodnota"], c["puvod"]) for c in second["prenosy"]}
        self.assertEqual(carried, {
            ("platbyDane.ostatniDanoveZalohy", 16500, 2025),
            ("pojistne.duchodoveZalohy.prehled.danovyZaklad", 480000, 2025), ("pojistne.duchodoveZalohy.dosavadniZaloha", 5354, 2025),
            ("pojistne.zdravotniZalohy.prehled.vymerovaciZaklad", 279342, 2025), ("pojistne.zdravotniZalohy.dosavadniZaloha", 3143, 2025)})
        self.assertEqual(second["vstup"]["platbyDane"], {"srazeneZalohy": 0, "ostatniDanoveZalohy": 33000})
        manual = single(2026, second["vstup"])
        self.assertEqual(manual["castky"], second["castky"])
        self.assertEqual((manual["platby"]["doplatekDane"], manual["platby"]["duchodoveZalohy"][4:6]), (26160, [5720, 6424]))
        # Bez mesice podani prehledu se zalohy pojistneho neprenesou a vystup to rekne.
        second = years({"rok": 2025, "varianta": business}, {"rok": 2026, "zmeny": change})["roky"][1]
        self.assertNotIn("duchodoveZalohy", second["vstup"]["pojistne"])
        self.assertIn("pojistne.duchodoveZalohy nepřeneseny: chybí mesicPrehledu roku 2026", second["poznamky"])
        # U zamestnance bez zadanych plateb dane se zalohy neprenesou, srazene zalohy tool nezna.
        job = dict(mesic=1, platce=1, vztah=1, druh="pomer", sjednano=30000, castka=30000, prohlaseni=True)
        work = dict(osoba=1, vztahy=[job], potvrzeni=[{"platce": 1, "zaklad": 30000}], vraceno=0)
        for field, value in [("zamestnani", 300000), ("mzdyPoMesicich", [{"mesic": 1, "hrubaMzda": 30000}]),
                             ("dpp", [{"mesic": 1, "platce": 1, "odmeny": [30000]}]), ("prace", work)]:
            with self.subTest(field=field):
                second = years({"rok": 2025, "varianta": business},
                               {"rok": 2026, "varianta": {field: value}})["roky"][1]
                self.assertNotIn("platbyDane", second["vstup"])
                self.assertTrue(any("chybí platbyDane.srazeneZalohy" in note for note in second["poznamky"]))
        second = years({"rok": 2025, "varianta": {"osvc": business["osvc"], "prace": work}},
                       {"rok": 2026, "zmeny": {"platbyDane": {"srazeneZalohy": 0}}})["roky"][1]
        self.assertEqual(second["vstup"]["prace"], dict(osoba=1, vztahy=[job]))
        self.assertGreater(second["vstup"]["platbyDane"]["ostatniDanoveZalohy"], 0)
        moved = years({"rok": 2025, "varianta": business}, {"rok": 2026, "mesicPrehledu": 5, "zmeny": change},
                      args=("--presun", "osvc.zivnost", "100000"))["presun"]
        self.assertEqual([(r["rok"], r["rozdil"]) for r in moved["roky"]], [(2025, -12424), (2026, 15124)])
        self.assertEqual(moved["rozdilCelkem"], 2700)
        for entries, message in (([{"rok": 2025, "varianta": loss}, {"rok": 2027, "zmeny": {}}], "roky musí následovat bezprostředně po sobě"),
                                 ([{"rok": 2025, "zmeny": {}}, {"rok": 2026, "zmeny": {}}], "první rok musí obsahovat pole varianta"),
                                 ([{"rok": 2025, "varianta": loss}], "aspoň dvou letech"),
                                 ([{"rok": 2025, "varianta": loss}, {"rok": 2026, "zmeny": {"osvc": {"zivnost": -1}}}], "rok 2026:")):
            self.input.write_text(json.dumps({"roky": entries}), encoding="utf-8")
            self.assert_error(invoke(sys.executable, ROOT / "tools" / "years.py", self.input), 1, message)

    def test_payment_calendar_different_band(self):
        for chosen, notified, income in ((1, 2, 1500001), (2, 1, 900000), (2, 1, 1500001), (1, 2, 2000001)):
            case = {"osvc": {"zivnost": income}, "pausalniRezim": {"pasmo": chosen, "oznamenePasmo": notified}}
            self.input.write_text(json.dumps({"rok": 2026, "varianty": [case]}))
            plan = json.loads(self.tool("payment_calendar.py", self.input, "--json", "--lhuta", "6"))
            events = plan["udalosti"]
            self.assertEqual(len([e for e in events if e["udalost"].startswith("paušální záloha")]), 12)
            special = [e for e in events if "zaRok" in e]
            if income > 2000000 or chosen == 2 and income > 1500000:
                self.assertEqual(special, [])
                self.assertEqual(any(e["udalost"] == "daňové přiznání" for e in events), income > 2000000)
                continue
            notice, settlement = special
            self.assertEqual((notice["den"], notice["zaRok"]), ("2027-01-11", 2026))
            self.assertIn("§ 38ldb", notice["ustanoveni"])
            self.assertEqual((settlement["den"], settlement["zaRok"], settlement["castka"]), ("2027-04-01", 2026, None))
            self.assertEqual((settlement["zvolenePasmo"], settlement["vyslednePasmo"]), (chosen, notified))
            self.assertIn("Přesná částka není známa", settlement["poznamka"])
            self.assertIn("splatnost doplatku" if chosen == 1 else "vyměření po snížení", settlement["udalost"])
            text = self.tool("payment_calendar.py", self.input)
            self.assertIn("oznámení o jiné výši paušální daně za rok 2026", text)
            self.assertIn("pro rok 2027", text)

    def test_payment_calendar_tax_period(self):
        def schedule(year, business, term, following=None):
            self.input.write_text(json.dumps({"rok": year, "varianty": [business]}))
            extra = [] if following is None else ["--dalsi-lhuta", str(following)]
            plan = json.loads(self.tool("payment_calendar.py", self.input, "--json", "--lhuta", str(term), *extra))
            self.assertEqual(plan["dalsiLhutaPriznani"], following or term)
            return [(e["den"], e["castka"]) for e in plan["udalosti"] if e["udalost"].startswith("záloha na daň")]

        half, quarter = ({"osvc": {"zivnost": n}} for n in (1500000, 3000000))
        for term in (3, 4, 6):
            june = "2027-06-15" if term == 6 else "2026-06-15"
            self.assertEqual(schedule(2025, half, term), sorted([(june, 23700), ("2026-12-15", 23700)]))
            self.assertEqual([d for d, _ in schedule(2025, quarter, term)],
                             sorted([june, "2026-09-15", "2026-12-15", "2027-03-15"]))
        for first, second in ((3, 6), (6, 4)):
            old = schedule(2025, quarter, first, second)
            new = schedule(2026, half, second, first)
            self.assertEqual([d for d, _ in old if "-06-" in d],
                             ["2026-06-15", "2027-06-15"] if first == 3 else [])
            self.assertEqual([d for d, _ in new if "-06-" in d],
                             ["2027-06-15", "2028-06-15"] if first == 6 else [])
            results = self.years_result({"rok": 2025, "varianta": quarter, "lhutaPriznani": first},
                                        {"rok": 2026, "varianta": half, "lhutaPriznani": second},
                                        {"rok": 2027, "zmeny": {}, "lhutaPriznani": first})
            for entry in results[1:]:
                paid = sum(amount for d, amount in old + new if d.startswith(str(entry["rok"])))
                self.assertEqual(entry["vstup"]["platbyDane"]["ostatniDanoveZalohy"], paid)
            self.assertEqual({p["puvod"] for p in results[2]["prenosy"]}, {2025, 2026})

    def test_payment_calendar_report_exceptions(self):
        def plan(year, variant, *args):
            self.input.write_text(json.dumps({"rok": year, "varianty": [variant]}))
            return json.loads(self.tool("payment_calendar.py", self.input, "--json", *args))

        small = {"osvc": {"zivnost": 40000}, "pojistne": {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12}}
        for term in ("3", "4", "6"):
            events = plan(2025, small, "--lhuta", term)["udalosti"]
            self.assertEqual([e["den"] for e in events], ["2026-04-08", "2026-04-16", "2026-07-31", "2026-08-10"])
            self.assertIn("§ 23a", events[2]["ustanoveni"])
            self.assertEqual(events[3]["puvodniDen"], "2026-08-08")
        early = plan(2025, small, "--podani-prehledu-duchodove", "2026-07-01", "--podani-prehledu-zdravotni", "2026-04-01")
        self.assertEqual([e["den"] for e in early["udalosti"] if "rozhodnePodani" in e], ["2026-04-09", "2026-07-09"])
        unknown = plan(2025, dict(small, osvc={'zivnost': 10000}, zamestnani=600000))
        self.assertTrue(any("neurčil" in note for note in unknown["poznamky"]))
        self.assertIn("daňové přiznání", [e["udalost"] for e in unknown["udalosti"]])

        args = ["--lhuta", "4", "--podani-prehledu-duchodove", "2027-05-10", "--podani-prehledu-zdravotni", "2027-05-10"]
        regular = plan(2026, dict(small, osvc={"zivnost": 1500001}), *args)
        self.assertEqual([e["den"] for e in regular["udalosti"] if "rozhodnePodani" in e], ["2027-05-18"] * 2)
        for months in (6, 12):
            failed = {"osvc": {"zivnost": 1500001}, "pausalniRezim": {"pasmo": 1, "mesicu": months,
                      "zaplaceneZalohy": {"dan": 1200, "duchodove": 0, "zdravotni": 0}}}
            for dates in (args, args[:4], args[:2] + args[4:], args[:2]):
                result = plan(2026, failed, *dates)
                dues = [e for e in result["udalosti"] if "rozhodnePodani" in e]
                self.assertEqual([e["den"] for e in dues], ["2027-06-11"] * 2)
                self.assertTrue(all(e["rozhodnePodani"] == "2027-06-03" for e in dues))
                self.assertEqual(sum(e["podaniPrehledu"] == "2027-05-10" for e in dues), dates.count("2027-05-10"))
        # Za rok 2021 se drivejsi prehled pocital k poslednimu dni lhuty priznani, pozdejsi uz ke dni podani.
        early = ("--podani-prehledu-duchodove", "2022-03-10", "--podani-prehledu-zdravotni", "2022-04-15")
        dues = [e for e in plan(2021, failed, *early)["udalosti"] if "rozhodnePodani" in e]
        self.assertEqual([(e["rozhodnePodani"], e["den"]) for e in dues],
                         [("2022-04-01", "2022-04-11"), ("2022-04-15", "2022-04-25")])
        self.input.write_text(json.dumps({"rok": 2026, "varianty": [failed]}))
        self.assertIn("považuje za podaný 2027-06-03", self.tool("payment_calendar.py", self.input, *args))
        successful = plan(2026, {"osvc": {"zivnost": 900000}, "pausalniRezim": {"pasmo": 1}}, *args)
        self.assertFalse(any("přehled" in e["udalost"] for e in successful["udalosti"]))

    def test_payment_calendar(self):
        """Platebni kalendar: dny splatnosti s posunem na pracovni den a soucet plateb rovny rocnim castkam."""
        trade = {"nazev": "zivnost", "osvc": {"zivnost": 1200000}, "platbyDane": {"srazeneZalohy": 0, "ostatniDanoveZalohy": 33000},
                 "pojistne": {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12,
                              "duchodoveZalohy": {"dosavadniZaloha": 5354, "zaplaceno": 73568,
                                                  "prehled": {"mesic": 5, "danovyZaklad": 480000, "mesicuVykonu": 12}},
                              "zdravotniZalohy": {"dosavadniZaloha": 3143, "zaplaceno": 39672,
                                                  "prehled": {"mesic": 5, "vymerovaciZaklad": 279342, "mesicuVykonu": 12}}}}
        flat = {"nazev": "pausal", "osvc": {"zivnost": 900000}, "pausalniRezim": {"pasmo": 1}}
        self.input.write_text(json.dumps({"rok": 2026, "varianty": [trade, flat]}), encoding="utf-8")
        def plan(*args):
            return json.loads(self.tool("payment_calendar.py", self.input, "--json", *args))
        result = plan("--lhuta", "4")
        events = {e["udalost"]: e for e in result["udalosti"]}
        # Prvni kveten 2027 je sobota a svatek, lhuta konci v pondeli 3. kvetna a prehledy mesic po ni.
        self.assertEqual((events["daňové přiznání"]["den"], events["daňové přiznání"]["puvodniDen"]), ("2027-05-03", "2027-05-01"))
        self.assertEqual((events["doplatek daně"]["den"], events["doplatek daně"]["castka"]), ("2027-05-03", 8160))
        self.assertEqual({events[k]["den"] for k in events if k.startswith("přehled OSVČ")}, {"2027-06-03"})
        self.assertEqual((events["doplatek na důchodové pojistné"]["den"], events["doplatek na důchodové pojistné"]["castka"]),
                         ("2027-06-11", 3520))
        advances = [(e["den"], e["castka"]) for e in result["udalosti"] if e["udalost"].startswith("záloha na daň")]
        self.assertEqual(advances, [("2027-06-15", 16500), ("2027-12-15", 16500)])
        january = events["záloha na důchodové pojistné za 1. měsíc"]
        self.assertEqual((january["den"], january["puvodniDen"], january["castka"]), ("2026-02-02", "2026-01-31", 5720))
        self.assertEqual(events["záloha na zdravotní pojistné za 4. měsíc"]["den"], "2026-05-11")
        self.assertEqual(events["záloha na zdravotní pojistné za 12. měsíc"]["den"], "2027-01-08")
        self.assertEqual([e["den"] for e in result["udalosti"]], sorted(e["den"] for e in result["udalosti"]))
        self.assertEqual(result["oznameniPausalnihoRezimuDalsiRok"]["den"], "2027-01-11")
        # Soucet zaloh a doplatku dava rocni castky varianty.
        def total(prefix):
            return sum(e["castka"] for e in result["udalosti"] if e["udalost"].startswith(prefix))
        self.assertEqual(total("záloha na důchodové") + total("doplatek na důchodové"), 77088)
        self.assertEqual(total("záloha na zdravotní") + total("přeplatek na zdravotní"), 39664)
        self.assertEqual(33000 + total("doplatek daně"), 41160)
        self.assertTrue(all(e["deklarace"].startswith("CzLaw.") and "§" in e["ustanoveni"] for e in result["udalosti"]))
        # Pozdejsi lhuta priznani posouva i prehledy. Drivejsi podani prehledu posouva splatnost doplatku.
        basic = {e["udalost"]: e["den"] for e in plan()["udalosti"]}
        self.assertEqual((basic["daňové přiznání"], basic["přehled OSVČ (důchodové pojistné)"], basic["doplatek na důchodové pojistné"]),
                         ("2027-04-01", "2027-05-03", "2027-05-11"))
        early = plan("--lhuta", "4", "--podani-prehledu-duchodove", "2027-05-10")
        self.assertEqual(next(e["den"] for e in early["udalosti"] if e["udalost"] == "doplatek na důchodové pojistné"), "2027-05-18")
        regime = plan("--varianta", "2")
        self.assertEqual({e["udalost"].split(" za ")[0] for e in regime["udalosti"]}, {"paušální záloha"})
        self.assertEqual(sum(e["castka"] for e in regime["udalosti"]), 109944)
        self.assertEqual([(e["den"], e.get("puvodniDen")) for e in regime["udalosti"]][5], ("2026-06-22", "2026-06-20"))
        def dates(query):
            self.input.write_text(json.dumps(query), encoding="utf-8")
            return invoke(MODEL_BIN, "terminy", self.input)
        for months, end in [(3, "2021-04-01"), (4, "2021-05-03"), (6, "2021-07-01")]:
            term = json.loads(dates({"rok": 2020, "lhutaPriznani": months}).stdout)
            self.assertEqual(term["priznani"]["den"], end)
            self.assertEqual((term["prehledZdravotni"]["den"], term["doplatekZdravotni"]["den"]),
                             ("2021-08-02", "2021-08-10"))
            self.assertEqual(term["pausalniZalohy"], [])
            self.assertIsNone(term["oznameniPausalnihoRezimu"])
            self.assertIsNone(term["vyporadaniPausalniDane"])
        for months, end in [(3, "2022-04-01"), (4, "2022-05-02"), (6, "2022-07-01")]:
            term = json.loads(dates({"rok": 2021, "lhutaPriznani": months}).stdout)
            self.assertEqual(term["priznani"]["den"], end)
        for months, end in [(3, "2023-04-03"), (4, "2023-05-02"), (6, "2023-07-03")]:
            term = json.loads(dates({"rok": 2022, "lhutaPriznani": months}).stdout)
            self.assertEqual(term["priznani"]["den"], end)
            self.assertIsNone(term["oznameniJineVyse"])
        for months, end in [(3, "2024-04-02"), (4, "2024-05-02"), (6, "2024-07-01")]:
            term = json.loads(dates({"rok": 2023, "lhutaPriznani": months}).stdout)
            self.assertEqual(term["priznani"]["den"], end)
        direct = json.loads(dates({"rok": 2026, "lhutaPriznani": 6}).stdout)
        self.assertEqual((direct["priznani"]["den"], direct["prehledDuchodove"]["den"], direct["zalohyDane"][0]["den"]),
                         ("2027-07-01", "2027-08-02", "2028-03-15"))
        self.assert_error(dates({"rok": 2026, "lhutaPriznani": 5}), 1, "lhutaPriznani musí být 3, 4 nebo 6 měsíců")
        self.assert_error(dates({"rok": 2031}), 1, "nepodporované období 2031 pro lhůty")
        self.assert_error(dates({"rok": 2026, "podaniPrehleduDuchodove": "2027-06-30"}), 1, "nejpozději v poslední den lhůty")

    def test_flat_regime_income_and_coverage(self):
        trade = {"zivnost": 1500000}
        insurance = {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}
        def write(premiums, **previous):
            plan = {"predchoziRok": dict(osvc=trade, **previous), "odhad": {"osvc": trade, "pojistne": premiums}}
            self.input.write_text(json.dumps(plan))
        for capital, winner in [({"urokyPodnikatelskehoUctu": 0}, 1), ({"urokyPodnikatelskehoUctu": 1}, 2),
                                ({"ostatni": 1}, 1)]:
            row = self.table({"osvc": trade, "kapital": capital, "pausalniRezim": {"pasmo": 3}})
            write(insurance, kapital=capital)
            result = json.loads(self.tool("flat_regime.py", self.input, "--json"))
            self.assertEqual(result["pripustnaPasma"], [int(x) for x in row["pausalni: pripustna pasma § 2a/5"][0].split(", ")])
            self.assertEqual(result["volby"][0]["odvody"], 196020)
            self.assertEqual(result["nejlepsi"], "výdaje paušálem" if winner == 2 else "paušální režim, 1. pásmo")
            if winner == 2:
                self.assertEqual(result["volby"][1]["odvody"], 200936)
                self.assertNotIn("1. pásmo", str(result))
        self.input.write_text(json.dumps({"predchoziRok": {"osvc": trade}, "odhad": {"osvc": {"zivnost": 1500001}, "pojistne": insurance}}))
        self.assertIn("1. pásmo: 196 020 Kč (+0 Kč) · § 7a nesplněn (příjmy z podnikání nad hranicí pásma), zdaní se běžně",
                      self.tool("flat_regime.py", self.input))
        write(insurance, jine=1)
        self.assert_error(invoke(sys.executable, ROOT / "tools/flat_regime.py", self.input), 1, "predchoziRok")
        for partial, message in [({}, "zdravotniMinimumMesicu"), ({"duchodoveHlavniMesicu": 12}, "zdravotniMinimumMesicu"),
                                 ({"zdravotniMinimumMesicu": 12}, "duchodoveHlavniMesicu")]:
            write(partial)
            for args in ([], ["--json"]):
                self.assert_error(invoke(sys.executable, ROOT / "tools/flat_regime.py", self.input, *args), 1, message)
        trade["zivnost"] = 100000
        write({"zdravotniMinimumMesicu": 0, "duchodoveVedlejsiMesicu": 12})
        self.assertEqual(json.loads(self.tool("flat_regime.py", self.input, "--json"))["volby"][0]["odvody"], 2700)
        self.assertIn("2 700 Kč", self.tool("flat_regime.py", self.input))

    def test_flat_regime_decision(self):
        """Pausalni rezim na dalsi rok: pripustna pasma z prijmu predchoziho roku, poradi voleb, odstup a lhuta."""
        def decide(previous, estimate, actual=None, year=2026):
            plan = {"rok": year, "predchoziRok": {"osvc": previous}, "odhad": estimate}
            if actual is not None:
                plan["skutecneVydaje"] = actual
            self.input.write_text(json.dumps(plan), encoding="utf-8")
            return json.loads(self.tool("flat_regime.py", self.input, "--json"))
        insurance = {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12}
        family = {"osvc": {"zivnost": 1000000}, "osobni": {"deti": [False, False]}, "pojistne": insurance}
        # Pri zisku 446 343 Kc vyjdou bezne odvody stejne jako prvni pasmo, pri zisku 446 344 Kc je pasmo o korunu levnejsi.
        tie = {e["nazev"]: e for e in decide({"zivnost": 950000}, family, 553657)["volby"]}
        self.assertEqual((tie["skutečné výdaje"]["odvody"], tie["paušální režim, 1. pásmo"]["odvody"]), (109928, 109928))
        # Hranice lezi az za polovinou slibeneho rozsahu 2 000 000 Kc.
        distant = decide({"zivnost": 500000}, {"osvc": {"zivnost": 3000000}, "pojistne": insurance}, 3000000)["odstupy"][1]
        self.assertEqual((distant["dolu"]["odstup"], distant["dolu"]["potom"], distant["nahoru"]),
                         (1799999, "výdaje paušálem", None))
        result = decide({"zivnost": 950000}, family, 553656)
        options = {e["nazev"]: e for e in result["volby"]}
        self.assertEqual((options["skutečné výdaje"]["odvody"], options["paušální režim, 1. pásmo"]["odvody"]), (109929, 109928))
        self.assertEqual((result["pripustnaPasma"], result["nejlepsi"], options["výdaje paušálem"]["odvody"]),
                         ([1, 2, 3], "výdaje paušálem", 95540))
        self.assertEqual(options["paušální režim, 2. pásmo"]["rozdilProtiNejlepsi"], 200936 - 95540)
        income, expenses = result["odstupy"]
        self.assertEqual((income["pole"], income["nahoru"]["odstup"], income["nahoru"]["potom"]),
                         ("osvc.zivnost", 115858, "paušální režim, 1. pásmo"))
        self.assertEqual((expenses["pole"], expenses["dolu"], expenses["nahoru"]["odstup"], expenses["nahoru"]["potom"]),
                         ("skutecneVydaje", None, 46344, "skutečné výdaje"))
        # Odstup odpovida rocnimu vypoctu: na hranici pausal vydaju jeste nevyhrava nad pasmem o korunu dal.
        edge = income["nahoru"]["posledniSeStejnouVolbou"]
        def odvody(amount, **extra):
            self.input.write_text(json.dumps({"rok": 2026, "varianty": [dict(family, osvc={"zivnost": amount}, **extra)]}), encoding="utf-8")
            return json.loads(subprocess.check_output([MODEL_BIN, "--data", self.input], text=True, encoding="utf-8"))["varianty"][0]["castky"]["odvody"]
        band = odvody(edge, pausalniRezim={"pasmo": 1})
        self.assertLessEqual(odvody(edge), band)
        self.assertGreater(odvody(edge + 1), band)
        self.assertEqual((result["lhutaOznameni"]["den"], result["lhutaOznameni"]["puvodni"]), ("2026-01-12", "2026-01-10"))
        note, = result["poznamky"]
        self.assertIn("základ daně za rok 2025 o nezaplacené pohledávky (§ 23 odst. 8)", note)
        self.input.write_text(json.dumps({"rok": 2026, "predchoziRok": {"osvc": {"zivnost": 950000}}, "odhad": family}), encoding="utf-8")
        self.assertTrue(self.tool("flat_regime.py", self.input).endswith(note + "\n"))
        closed = decide({"zivnost": 2000001}, family)
        self.assertEqual((closed["pripustnaPasma"], closed["poznamky"]), ([], []))
        # Zivnost s prijmy konciciho roku 1 500 001 Kc prvni pasmo v nabidce nema.
        single = {"osvc": {"zivnost": 1400000}, "pojistne": insurance}
        result = decide({"zivnost": 1500001}, single)
        self.assertEqual((result["pripustnaPasma"], [e["nazev"] for e in result["volby"]]),
                         ([2, 3], ["výdaje paušálem", "paušální režim, 2. pásmo", "paušální režim, 3. pásmo"]))
        self.assertEqual(decide({"zivnost": 1500000}, single)["pripustnaPasma"], [1, 2, 3])
        # Odhad nad hranici pasma: § 7a nesplnen, pasmo se zdani bezne a volbou neni.
        over = decide({"zivnost": 900000}, {"osvc": {"zivnost": 1600000}, "pojistne": insurance})
        first = next(e for e in over["volby"] if e["nazev"] == "paušální režim, 1. pásmo")
        self.assertEqual((first["danRovnaPausalni"], over["nejlepsi"] != first["nazev"]), (False, True))
        self.assertIn("a", first["duvody"])
        self.input.write_text(json.dumps({"rok": 2026, "predchoziRok": {"osvc": {}}, "odhad": dict(single, pausalniRezim={"pasmo": 1})}), encoding="utf-8")
        self.assert_error(invoke(sys.executable, ROOT / "tools" / "flat_regime.py", self.input), 1, "odhad nesmí obsahovat pausalniRezim")

    def test_estimated_year(self):
        """Rok bez vyhlasenych parametru: pravidla zavedeneho obdobi, predpoklad mezd a oznaceni ve vsech vystupech."""
        trade = {"nazev": "zivnost", "osvc": {"zivnost": 1200000}, "osobni": {"deti": [False]},
                 "pojistne": {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12}}
        def model(query, command="--data"):
            self.input.write_text(json.dumps(query), encoding="utf-8")
            return invoke(MODEL_BIN, *([command] if command else []), self.input)
        # Nulovy rust: parametry i vysledek jsou stejne jako v poslednim vyhlasenem roce.
        # Odhad pro rok 2028 odvozuje rozhodny prijem dohody z prumerne mzdy: 51 663 / 4 = 12 915,75, dolu na 12 500 Kc.
        still = json.loads(model({"rok": 2028, "odhad": {"rustPrumerneMzdy": 0, "rustMinimalniMzdy": 0}, "varianty": [trade]}).stdout)
        enacted = json.loads(model({"rok": 2027, "varianty": [trade]}).stdout)
        self.assertEqual(still["odhad"], {"pravidlaRoku": 2027, "prumernaMzda": 51663, "minimalniMzda": 24900, "rozhodnyPrijemDohody": 12500})
        self.assertEqual((still["rok"], still["varianty"][0]["castky"], still["varianty"][0]["radky"]),
                         (2028, enacted["varianty"][0]["castky"], enacted["varianty"][0]["radky"]))
        # 2,4 × 48 900 × 1,0565 = 123 990,84 Kc. Ze zaokrouhlene mzdy by vyslo 123 992 Kc.
        side = {"osvc": {"zivnost": 400000, "vydaje": "skutecne", "skutecneVydaje": 276009}, "pojistne": {"duchodoveVedlejsiMesicu": 12}}
        for growth, amount, insured in ((0, "123 991", "ano"), (10, "136 392", "ne")):
            rows = json.loads(model({"rok": 2028, "odhad": {"rustPrumerneMzdy": growth, "rustMinimalniMzdy": 0},
                                     "varianty": [side]}).stdout)["varianty"][0]["radky"]
            self.assertEqual((rows["duchodove: rozhodna castka § 10"], rows["duchodove: ucast na pojisteni § 10"]), (amount, insured))
        self.assertIn("estimate", still["varianty"][0]["skupiny"])
        self.assertNotIn("odhad", enacted)
        # Rust se sklada po letech a zaokrouhluje nahoru: 48 967 × 1,05² = 53 986,12 Kc, 22 400 × 1,1² = 27 104 Kc.
        grown = json.loads(model({"rok": 2028, "odhad": {"pravidlaRoku": 2026, "rustPrumerneMzdy": 5, "rustMinimalniMzdy": 10},
                                  "varianty": [trade]}).stdout)
        self.assertEqual(grown["odhad"], {"pravidlaRoku": 2026, "prumernaMzda": 53987, "minimalniMzda": 27200, "rozhodnyPrijemDohody": 13000})
        # Minimalni vymerovaci zaklady i hranice sazby rostou s prumernou mzdou.
        self.assertGreater(grown["varianty"][0]["castky"]["zdravotni"], enacted["varianty"][0]["castky"]["zdravotni"])
        table = model({"rok": 2028, "odhad": {"pravidlaRoku": 2026, "prumernaMzda": 54000, "minimalniMzda": 27000}, "varianty": [trade]}, None).stdout
        self.assertIn("ODHAD: rok 2028 nemá vyhlášené parametry. Předpoklad: průměrná mzda 54000 Kč, minimální mzda 27000 Kč", table)
        self.assertIn("Daň z příjmů fyzických osob odhad roku 2028 podle pravidel období 2026", table)
        # Doklad cituje pravidla obdobi, ne vyhlasene hodnoty, ktere predpoklad nahradil.
        receipt = json.loads(model({"rok": 2026, "odhad": {"pravidlaRoku": 2025, "prumernaMzda": 48967, "minimalniMzda": 22400},
                                    "varianty": [trade]}, "--json").stdout)
        self.assertEqual(receipt["odhad"]["nahrazeneDeklarace"],
                         ["CzLaw.Zdp.Dpfo." + name for name in (
                             "AgreementYear.threshold", "Params.assessmentBase", "Params.conversionCoefficient", "Period.minimumWage",
                             "WageYear.assessmentBase", "WageYear.conversionCoefficient", "p2025")])
        self.assertTrue({"estimate.assumption", "estimate.growth", "estimate.minimum", "estimate.agreement", "estimate.scope"} <= set(receipt["vyklady"]))
        texts = [c["text"] for citations in receipt["pravidla"].values() for c in citations]
        self.assertFalse([t for t in texts if "20 800" in t or "43 682" in t])
        self.assertTrue(all(c["zneni"].split("_")[1] < "2026" for c in receipt["pravidla"]["CzLaw.Zdp.Dpfo.rateThreshold"]))
        bad = lambda estimate, year=2028: model({"rok": year, "odhad": estimate, "varianty": [trade]})
        self.assert_error(model({"rok": 2028, "varianty": [trade]}), 1, "nepodporované období 2028 pro roční DPFO")
        self.assert_error(bad({"prumernaMzda": 54000, "rustPrumerneMzdy": 5, "minimalniMzda": 27000}), 1,
                          "$.odhad vyžaduje právě jedno z polí prumernaMzda a rustPrumerneMzdy")
        self.assert_error(bad({"prumernaMzda": 54000}), 1, "$.odhad vyžaduje právě jedno z polí minimalniMzda a rustMinimalniMzdy")
        self.assert_error(bad({"pravidlaRoku": 2026, "prumernaMzda": 54000, "minimalniMzda": 27000}, 2026), 1,
                          "rok 2026 musí následovat nejvýše deset let po roce pravidel 2026")
        self.assert_error(bad({"rozhodnyPrijemDohody": 13000}, 2027), 1,
                          "rok 2027 musí následovat nejvýše deset let po roce pravidel 2027")
        self.assert_error(bad({"pravidlaRoku": 2019, "prumernaMzda": 54000, "minimalniMzda": 27000}), 1, "$.odhad.pravidlaRoku: nepodporované období 2019")
        self.assert_error(bad({"rustPrumerneMzdy": 5.123, "minimalniMzda": 27000}), 1, "přesnost nejvýše na setiny procenta")

    def test_estimated_2024_agreement(self):
        base = dict(pravidlaRoku=2024, prumernaMzda=46557, minimalniMzda=20800)
        for override in ({}, {"rozhodnyPrijemDohody": 13000}):
            threshold = override.get("rozhodnyPrijemDohody", 10000)
            jobs = [dict(dpp=[dict(platce=1, mesic=1, odmeny=[n])]) for n in (threshold, threshold + 1)]
            data = self.form_receipt(*jobs, rok=2025, odhad=dict(base, **override))
            self.assertEqual(data["odhad"]["rozhodnyPrijemDohody"], threshold)
            self.assertEqual([v["radky"]["dilci zaklad § 6"] for v in data["varianty"]], [0, threshold + 1])
            rules = data["pravidla"]
            self.assertNotIn("CzLaw.Zdp.Dpfo.AgreementYear.threshold", rules)
            rule, = rules["CzLaw.Zdp.Dpfo.agreementInsured"]
            self.assertEqual(rule["zneni"], "sb-2006-187_2024-01-01")
            self.assertIn("vyšší než", rule["text"])

    def test_estimate_backtest(self):
        """Zpetna zkouska: rok 2026 podle pravidel 2025 a skutecnych mezd se lisi jen ve zmenenych ustanovenich."""
        insurance = {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12}
        schedule = dict(insurance, duchodoveZalohy={"dosavadniZaloha": 5354, "zaplaceno": 73568,
                                                    "prehled": {"mesic": 5, "danovyZaklad": 480000, "mesicuVykonu": 12}})
        variants = [{"nazev": "zivnost", "osvc": {"zivnost": 1200000}, "osobni": {"deti": [False]}, "pojistne": insurance},
                    {"nazev": "najem", "najem": {"prijmy": 400000}, "zamestnani": 600000},
                    {"nazev": "zalohy", "osvc": {"zivnost": 1200000}, "pojistne": schedule},
                    {"nazev": "nad limit", "osvc": {"zivnost": 2100000}, "pausalniRezim": {"pasmo": 1}, "pojistne": insurance},
                    # Rozhodna castka 2,4 × 48 967 = 117 521 Kc jako vyhlasena, zaklad 115 000 Kc ucast nezaklada.
                    {"nazev": "vedlejsi", "osvc": {"zivnost": 300000, "vydaje": "skutecne", "skutecneVydaje": 185000}, "pojistne": {"duchodoveVedlejsiMesicu": 12}}]
        plan = {"rok": 2026, "odhad": {"pravidlaRoku": 2025, "prumernaMzda": 48967, "minimalniMzda": 22400}, "varianty": variants}
        self.input.write_text(json.dumps(plan), encoding="utf-8")
        result = json.loads(self.tool("estimate.py", self.input, "--json"))
        same, rent, advances, over, secondary = result["varianty"]
        self.assertEqual((result["odhad"]["prumernaMzda"], result["odhad"]["rozhodnyPrijemDohody"]), (48967, 12000))
        self.assertEqual((same["rozdilneRadky"], rent["rozdilneRadky"], secondary["rozdilneRadky"]), ([], [], []))
        self.assertEqual(same["odvody"], {"odhad": 142708, "vyhlaseno": 142708})
        # Zalohy do cervna 2026 se ridily prechodnym ustanovenim zakona c. 90/2026 Sb., ktere pravidla roku 2025 neznaji.
        self.assertEqual(advances["rozdilneRadky"][1], {"radek": "duchodove: zaloha 1", "odhad": 5354, "vyhlaseno": 5720})
        rules = {r["deklarace"]: r for r in advances["zmenenaUstanoveni"]}
        self.assertIn("čl. 2 bod 1 (sb-2026-90)", rules["CzLaw.SocialniPojistne.Osvc.advanceMinimumBase"]["vyhlaseno"])
        self.assertNotIn("CzLaw.Zdp.Dpfo.Params.assessmentBase", rules)
        self.assertEqual(over["rozdilneRadky"], [{"radek": "podat priznani § 38g", "odhad": "ano (prijmy nad limit)",
                                                  "vyhlaseno": "ano (nesplneni § 7a)"}])
        self.assertIn("§ 38g odst. 7 (sb-1992-586)", {r["deklarace"]: r for r in over["zmenenaUstanoveni"]}["CzLaw.Zdp.Dpfo.filingReason"]["vyhlaseno"])
        self.assertIn("- všechny řádky se shodují", self.tool("estimate.py", self.input))
        self.input.write_text(json.dumps(dict(plan, rok=2029)), encoding="utf-8")
        self.assert_error(invoke(sys.executable, ROOT / "tools" / "estimate.py", self.input), 1,
                          "zpětná zkouška vyžaduje rok s vyhlášenými parametry")
        # Viceletý vypocet prijme rok s predpokladem a oznaci ho.
        years = {"roky": [{"rok": 2026, "varianta": variants[0]},
                          {"rok": 2027, "zmeny": {}}, {"rok": 2028, "zmeny": {}, "odhad": {"rustPrumerneMzdy": 6, "rustMinimalniMzdy": 8}}]}
        self.input.write_text(json.dumps(years), encoding="utf-8")
        multi = json.loads(self.tool("years.py", self.input, "--json"))
        # 51 663 × 1,06 = 54 762,78 Kc, nahoru na 54 763 Kc.
        self.assertEqual((multi["roky"][2]["odhad"]["prumernaMzda"], "odhad" in multi["roky"][1]), (54763, False))
        self.assertIn("2028 odhad", self.tool("years.py", self.input))

    def test_household_split(self):
        """Rozdeleni deti, uroku a spoluprace mezi manzele: poradi podle odvodu domacnosti a shoda s rucni variantou."""
        def split(**fields):
            self.input.write_text(json.dumps(dict(rok=2026, **fields)), encoding="utf-8")
            return json.loads(self.tool("household.py", self.input, "--json"))
        employee = {"nazev": "zamestnanec", "zamestnani": 600000}
        landlord = {"nazev": "manzel", "najem": {"prijmy": 300000}}
        result = split(osoby=[employee, landlord], deti=[{}, {}])
        self.assertEqual([(r["deti"], r["odvody"], r["odstup"]) for r in result["rozdeleni"]], [
            (["zamestnanec", "zamestnanec"], 22296, 0), (["manzel", "zamestnanec"], 36840, 14544),
            (["zamestnanec", "manzel"], 43956, 21660), (["manzel", "manzel"], 59160, 36864)])
        self.assertEqual(result["rozdeleni"][0]["osoby"], [21636, 660])
        self.assertTrue(any("§ 35c odst. 9" in c for c in result["podminky"]))
        # Kazda castka se shodne s rucne zadanou dvojici variant, poradi deti plati za domacnost.
        rows = self.table(dict(employee, osobni={"deti": [{"poradi": 1}]}), dict(landlord, osobni={"deti": [{"poradi": 2}]}),
                          dict(employee, osobni={"deti": [False, False]}), landlord)
        tax = [amount(x) for x in rows["rocni dan minus narok na bonus"]]
        self.assertEqual((tax[0] + tax[1], tax[2] + tax[3]), (43956, 22296))

        result = split(osoby=[employee, landlord], uroky={"uroky": 150000})
        self.assertEqual([(r["uroky"], r["odvody"]) for r in result["rozdeleni"]],
                         [("zamestnanec", 37320), ("rovným dílem", 47910), ("manzel", 59160)])
        self.assertTrue(any("§ 15 odst. 4" in c for c in result["podminky"]))
        # Limit za domacnost urci model: z 200 000 Kc uroku lze uplatnit 150 000 Kc, kazdy tedy 75 000 Kc.
        capped = split(osoby=[employee, landlord], uroky={"uroky": 200000})
        self.assertEqual([r["odvody"] for r in capped["rozdeleni"]], [37320, 47910, 59160])

        premiums = {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}
        owner = {"nazev": "zivnostnik", "pojistne": premiums,
                 "osvc": {"zivnost": 2000000, "vydaje": "skutecne", "skutecneVydaje": 600000}}
        result = split(osoby=[owner, {"nazev": "manzel", "pojistne": premiums}], deti=[{}],
                       spoluprace={"vlastnik": 1, "mesicu": 12, "podily": [0, 30, 40]})
        best = result["rozdeleni"][0]
        self.assertEqual((best["podilSpoluprace"], best["odvody"], best["odstup"]), (30, 463770, 0))
        # Manzel bez podilu a bez vlastni cinnosti nepodnika, minimalni pojistne 39 664 + 60 056 Kc tedy neplati.
        self.assertEqual({r["odvody"] for r in result["rozdeleni"] if r["podilSpoluprace"] == 0}, {483296, 498500})
        self.assertEqual(result["upozorneni"], [])
        self.assertEqual({(r["podilSpoluprace"], r["chyba"]) for r in result["nepripustna"]},
                         {(40, "spoluprace: § 13/3: překročen roční limit")})
        # Se ziskem 400 000 Kc je spoluprace kvuli minimum druhe osoby drazsi, i kdyz dan klesne.
        small = {"nazev": "zivnostnik", "pojistne": premiums, "osvc": {"zivnost": 1000000}}
        shared = split(osoby=[small, {"nazev": "manzel", "pojistne": premiums}], spoluprace={"vlastnik": 1, "podily": [0, 50]})
        self.assertEqual([(r["podilSpoluprace"], r["odvody"]) for r in shared["rozdeleni"]], [(0, 133064), (50, 199440)])
        missing = split(osoby=[dict(small, pojistne={}), employee], deti=[False])
        self.assertEqual([(n["nazev"], n["pole"]) for n in missing["upozorneni"]], [
            ("zivnostnik", "pojistne.zdravotniMinimumMesicu"), ("zivnostnik", "pojistne"), ("zamestnanec", "zamestnani")])
        self.assertIn("V odvodech chybí:", self.tool("household.py", self.input))
        self.assertEqual(split(osoby=[employee, landlord], deti=[True, False])["rozdeleni"],
                         split(osoby=[employee, landlord], deti=[{"ztpp": True}, {}])["rozdeleni"])
        split(osoby=[owner, {"nazev": "manzel", "pojistne": premiums}], deti=[{}],
              spoluprace={"vlastnik": 1, "mesicu": 12, "podily": [0, 30, 40]})
        text = self.tool("household.py", self.input, "--nejvyse", "2")
        self.assertIn("1. děti: zivnostnik; spolupráce 30 %: 463 770 (odstup 0)", text)
        self.assertIn("… a dalších 2 rozdělení", text)
        self.assertIn("Nepřípustná rozdělení:", text)
        for fields, message in (
                (dict(osoby=[employee]), "osoby musí být seznam dvou variant"),
                (dict(osoby=[dict(employee, osobni={"deti": [False]}), landlord], deti=[{}]), "osoby[0].osobni.deti"),
                (dict(osoby=[dict(employee, odpocty={"uroky": 1}), landlord], uroky={"uroky": 1}), "osoby[0].odpocty"),
                (dict(osoby=[employee, landlord], spoluprace={"mesicu": 12}), "spoluprace vyžaduje vlastnik 1 nebo 2"),
                (dict(osoby=[employee, landlord], spoluprace=5), "spoluprace vyžaduje vlastnik 1 nebo 2"),
                (dict(osoby=[employee, landlord], spoluprace={"vlastnik": 1, "podily": 5}), "spoluprace.podily musí být seznam"),
                (dict(osoby=[employee, landlord], deti={}), "deti musí být seznam"),
                (dict(osoby=[dict(employee, osobni=5), landlord]), "osoby[0].osobni musí být objekt"),
                (dict(osoby=[employee, dict(landlord, mzda=1)], deti=[{}, {}]),
                 "žádné rozdělení není přípustné: $.osoby[1].mzda: neznámý klíč\n"),
                ([], "vstup musí být objekt"), (dict(roky=[]), "./alenka roky"),
                (dict(osoby=[employee, employee]), "osoby musí mít různé názvy")):
            self.input.write_text(json.dumps(fields), encoding="utf-8")
            self.assert_error(invoke(sys.executable, ROOT / "tools/household.py", self.input), 1, message)

    def test_report_from_receipt(self):
        """Zprava je sablona nad dokladem: kazde cislo v ni stoji v dokladu nebo v prepoctu hranic."""
        import report
        source = EXAMPLES / "varianty.json"
        receipt, limits, parts = report.build(source)
        text = report.markdown(receipt["rok"], parts)
        self.assertEqual(text, report.markdown(receipt["rok"], report.sections(receipt, limits)))
        flow = text.split("## Pořadí podle toho, kolik zbude", 1)[1].split("## ", 1)[0]
        ranked = [line.split(": ")[0].split(". ", 1)[1] for line in flow.strip().splitlines()]
        self.assertEqual([name for name in ranked if name.startswith("OSVC pausal") or name == "OSVC skutecne"],
                         ["OSVC pausalni dan", "OSVC skutecne", "OSVC pausal"])
        for cash in ("390 072", "335 876", "303 980"):
            self.assertIn(f"zbude {cash} Kč", flow)
        self.assertIn("- CP 100 001: mez `cennePapiry` 100 000 Kč podle § 4 odst. 1 písm. t), hodnota 100 001 Kč, rezerva -1 Kč. "
                      "Změna pole o -1 Kč překročí hranici. Mezi 100 000 Kč a 100 001 Kč v poli `ostatni.cpPrijmy` se odvody změní o 7 500 Kč a zbude o 7 499 Kč méně "
                      "(`CzLaw.Zdp.Dpfo.securitiesExemptLimit`)", text)
        self.assertIn("`CzLaw.Zdp.Dpfo.securitiesExemptLimit` (CP 100 000, CP 100 001): § 4 odst. 1 písm. t (sb-1992-586_2026-08-01)", text)
        self.assertIn("`flat-expenses.precision` (OSVC pausal", text)

        def numbers(value):
            return set(re.findall(r"\d+", re.sub(r"(?<=\d) (?=\d)", "", value)))
        evidence = numbers(money_json([receipt, limits]))
        body = re.sub(r"(?m)^\d+\. ", "", text)
        self.assertEqual(numbers(body) - evidence, set())
        self.assertIn("<li>OSVC pausalni dan: zbude 390 072 Kč, odvody 109 928 Kč</li>", report.html(receipt, parts).replace("\u00a0", " "))
        derived = {"varianty": [{"nazev": "a", "mzdyPoMesicich": [{"mesic": 1, "hrubaMzda": 600000}],
                                 "tok": {"prijato": 600000, "zaplaceno": 0}},
                                {"nazev": "b", "zaklad": "a", "odpocty": {"sporeni": 48000}}]}
        self.input.write_text(json.dumps(derived), encoding="utf-8")
        first = self.tool("report.py", self.input)
        self.assertIn("- b proti variantě a: odvody -7 200 Kč, zbude o 7 200 Kč více", first)
        self.assertEqual(first, self.tool("report.py", self.input))
        page = self.tool("report.py", self.input, "--html").replace("\u00a0", " ")
        self.assertIn("<li>b proti variantě a: odvody -7 200 Kč, zbude o 7 200 Kč více</li>", page)

    def test_proposal_impacts_and_unaffected_profiles(self):
        def proposal(*args):
            return invoke(sys.executable, ROOT / "tools/proposals.py", self.input, *args)
        profiles = [{"nazev": "minimum", "osvc": {"zivnost": 100000}, "pojistne": {"duchodoveHlavniMesicu": 12}},
                    {"nazev": "vyssi", "osvc": {"zivnost": 2000000}, "pojistne": {"duchodoveHlavniMesicu": 12}},
                    {"nazev": "mzda", "zamestnani": 600000}]
        self.input.write_text(json.dumps({"rok": 2026, "varianty": profiles}))
        result = proposal("--zpetne", "--tisk", "10/11")
        self.assertEqual(result.returncode, 0, result.stderr)
        only, = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual((only["nazev"], only["dopad"]["duchodove"]["rozdil"]), ("minimum", -8577))
        self.assertEqual(only["zmeny"][0]["ustanoveni"][0]["zakon"], "589/1992")
        self.assertEqual(proposal("--tisk", "10/11").stdout, "")
        self.input.write_text(json.dumps({"rok": 2025, "varianty": profiles}))
        self.assertEqual(proposal("--zpetne", "--tisk", "10/11").stdout, "")

        event = self.input.with_name("udalosti.json")
        event.write_text(json.dumps({"tisky": [{"obdobi": 10, "ct": 9999, "zakony": ["586/1992", "592/1992", "155/1995"],
                                               "posledni_zmena": "2025-01-01 10:00:00"}]}))
        draft = self.input.with_name("navrh.json")
        rules = [("586/1992", "par_35ba/odst_1/pism_a", "CzLaw.Zdp.Dpfo.creditTaxpayer", "30840", "30940"),
                 ("592/1992", "par_2/odst_1", "CzLaw.ZdravotniPojistne.Osvc.ratePct", "13.5", "14"),
                 ("155/1995", "par_10/odst_2", "CzLaw.SocialniPojistne.Osvc.decisiveMultiple", "2.4", "3")]
        payload = {"rok": 2025, "obdobi": 10, "tisk": 9999, "verze": "syntetická", "stav": "navrh",
                   "zdroj": "syntetický test", "overenoK": "2025-01-02 00:00:00", "zmeny": [
                       {"zakon": law, "ustanoveni": path, "uzel": "norma/"+path, "deklarace": name, "pred": old,
                        "po": new, "text": "Syntetická změna částky."} for law, path, name, old, new in rules]}
        draft.write_text(json.dumps(payload))
        self.input.write_text(json.dumps({"rok": 2025, "varianty": [profiles[-1],
            {"nazev": "vedlejsi", "osvc": {"zivnost": 120000, "vydaje": "skutecne", "skutecneVydaje": 0},
             "pojistne": {"zdravotniMinimumMesicu": 0, "duchodoveVedlejsiMesicu": 12}},
            {"nazev": "jedina vyplata", "mzdyPoMesicich": [{"mesic": 7, "hrubaMzda": 30000, "prohlaseni": True}]}]}))
        result = proposal("--udalosti", event, "--navrhy", draft)
        self.assertEqual(result.returncode, 0, result.stderr)
        wage, secondary, single_payday = map(json.loads, result.stdout.splitlines())
        self.assertEqual(wage["dopad"]["danPoBonusu"]["rozdil"], -100)
        self.assertEqual(secondary["dopad"]["zdravotni"]["rozdil"], 300)
        self.assertEqual(secondary["dopad"]["duchodove"]["po"], 0)
        self.assertEqual(len(secondary["zmeny"]), 2)
        # Sazba zdravotniho pojistneho se propise i do pojistneho z mezd.
        self.assertEqual(single_payday["dopad"], {
            "mzda[7].zaloha": {"pred": 1930, "po": 1922, "rozdil": -8},
            "mzda[7].zdravotniZamestnance": {"pred": 1350, "po": 1400, "rozdil": 50},
            "mzda[7].pojistneZamestnavatele": {"pred": 10140, "po": 10240, "rozdil": 100},
            "zdravotniZamestnance": {"pred": 1350, "po": 1400, "rozdil": 50},
            "odvody": {"pred": 3480, "po": 3530, "rozdil": 50}})
        result = proposal("--navrhy", draft, "--tisk", "10/9999", "--model-navrhu", MODEL_BIN)
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)
        payload["overenoK"] = "2024-12-01 00:00:00"
        draft.write_text(json.dumps(payload))
        result = proposal("--udalosti", event, "--navrhy", draft)
        self.assertEqual(result.stdout, "")
        self.assertIn("novější", result.stderr)

    def test_deductions_and_cash(self):
        rows = self.table(
            {"zamestnani": 1000000, "odpocty": {"dary": 300000}},
            {"zamestnani": 600000, "odpocty": {"urokyStare": 300000}},
            {"zamestnani": 600000, "odpocty": {"dary": 10000},
             "tok": {"prijato": 600000, "zaplaceno": 10000}})
        self.assertEqual(rows["nezdanitelne casti § 15"], ["300 000", "300 000", "10 000"])
        self.assertEqual(rows["predepsana dan § 38b"], ["74 160", "14 160", "57 660"])
        self.assertEqual(rows["penezni tok po rocni DPFO"], ["-", "-", "532 340"])

    def test_mixed_interest_months(self):
        loans = {"uroky": 75000, "urokyMesicu": 6, "urokyStare": 150000, "urokyStareMesicu": 6}
        rows = self.table(*({"zamestnani": 900000, "odpocty": dict(loans, urokyDomacnostMesicu=m)}
                            for m in (6, 12)))
        self.assertEqual(rows["nezdanitelne casti § 15"], ["150 000", "225 000"])
        short = dict(loans, urokyMesicu=3, urokyStareMesicu=4, urokyDomacnostMesicu=8)
        for invalid in (loans, dict(loans, urokyDomacnostMesicu=5), dict(loans, urokyDomacnostMesicu=13), short):
            with self.subTest(invalid=invalid):
                result = self.calculate({"varianty": [{"odpocty": invalid}]})
                self.assert_error(result, 1, "$.varianty[0].odpocty.urokyDomacnostMesicu")

    def test_single_loan_months(self):
        for interest, months in (("uroky", "urokyMesicu"), ("urokyStare", "urokyStareMesicu")):
            with self.subTest(interest=interest):
                loan = {interest: 75000, months: 6}
                rows = self.table(*({"zamestnani": 900000, "odpocty": d} for d in
                                    (loan, dict(loan, urokyDomacnostMesicu=6), {"urokyDomacnostMesicu": 0})))
                self.assertEqual(rows["nezdanitelne casti § 15"], ["75 000", "75 000", "0"])
                for d, key in ((dict(loan, urokyDomacnostMesicu=7), "urokyDomacnostMesicu"),
                               ({interest: 1, months: 0}, months)):
                    self.assert_error(self.calculate({"varianty": [{"odpocty": d}]}), 1, f"$.varianty[0].odpocty.{key}")

    def test_expense_modes(self):
        business = {"zivnost": 1000000, "skutecneVydaje": 700000}
        rows = self.table({"osvc": business}, {"osvc": dict(business, vydaje="skutecne")},
                          {"najem": {"prijmy": 100000, "vydaje": "skutecne", "skutecneVydaje": 40000}})
        self.assertEqual(rows["dilci zaklad § 7"], ["400 000", "300 000", "0"])
        self.assertEqual(rows["dilci zaklad § 9"], ["0", "0", "60 000"])

    def test_capital_income(self):
        capital = {"ostatni": 1000, "urokyPodnikatelskehoUctu": 2000,
                   "zapujcky": [{"uroky": 15000, "zaplaceneUroky": 30000},
                                {"uroky": 20000, "zaplaceneUroky": 5000}],
                   "splaceni": [{"vyplaceno": 60000, "nabyvaciCena": 55000},
                                {"vyplaceno": 50000, "nabyvaciCena": 59000}],
                   "zahranicniPlneni": [{"vyplaceno": 16000, "snizeni": 11000}]}
        rows = self.table({"zamestnani": 300000, "kapital": capital,
                           "osvc": {"vydaje": "skutecne", "skutecneVydaje": 29000}})
        self.assertEqual(rows["dilci zaklad § 8"], ["28 000"])
        self.assertEqual(rows["nevyuzita letosni ztrata"], ["1 000"])
        self.assertEqual(rows["zaklad dane § 5"], ["300 000"])

    def test_flat_capital_income(self):
        def variant(rent, **capital):
            return {"pausalniRezim": {"pasmo": 1}, "najem": {"prijmy": rent}, "kapital": capital}
        paid = [{"uroky": 25000, "zaplaceneUroky": 25000}]
        rows = self.table(variant(25000, zapujcky=paid, urokyPodnikatelskehoUctu=60000),
                          variant(25001, zapujcky=paid, urokyPodnikatelskehoUctu=60000),
                          dict(variant(0, urokyPodnikatelskehoUctu=1), osvc={"remeslo": 900000, "jine": 300000}))
        self.assertEqual(rows["pausalni: rozhodne prijmy § 2a/5"], ["60 000", "60 000", "1 200 001"])
        self.assertEqual(rows["pausalni: dan rovna pausalni § 7a/1"], ["ano", "ne (pism. b)", "ne (pism. a)"])
        self.assertEqual(rows["dilci zaklad § 8"], ["-", "60 000", "1"])
        self.assertEqual(rows["dilci zaklad § 7"][1], "0")

    def test_invalid_capital(self):
        for capital, error in [
                ({"zapujcky": [{}]}, "zapujcky[0].uroky"),
                ({"splaceni": [{"vyplaceno": 5}]}, "splaceni[0].nabyvaciCena"),
                ({"zahranicniPlneni": None}, "zahranicniPlneni musí být seznam"),
                ({"ostatni": -2}, "ostatni musí být nezáporné")]:
            with self.subTest(capital=capital):
                self.assert_error(self.calculate({"varianty": [{"kapital": capital}]}), 1,
                                  "$.varianty[0].kapital." + error)

    def form_receipt(self, *variants, **options):
        self.input.write_text(json.dumps(dict(options, varianty=variants)), encoding="utf-8")
        return json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input]))

    def test_variant_table_modes(self):
        variants = [{"nazev": "hranice", "osvc": {"zivnost": 293802},
                     "pojistne": {"duchodoveVedlejsiMesicu": 12}}]
        clean = variant_table(variants, 2026)
        forms = variant_table(variants, 2026, mode="formulare")
        self.assertEqual(amount(clean["dilci zaklad § 7"][0]), Decimal("117520.8"))
        self.assertEqual(amount(forms["dilci zaklad § 7"][0]), 117521)
        self.assertEqual(clean["duchodove: ucast na pojisteni § 10"], ["ne"])
        self.assertEqual(forms["duchodove: ucast na pojisteni § 10"], ["ano"])

    def test_form_thresholds(self):
        for year, income, exact, adjusted, premium in [(2025, 279339, 558678, 111736, 17948),
                                                        (2026, 293801, 587602, 117520, 0),
                                                        (2026, 293802, 587604, 117521, 18877)]:
            v = {"osvc": {"zivnost": income}, "pojistne": {"duchodoveVedlejsiMesicu": 12}}
            result = self.form_receipt(v, rok=year)
            self.assertEqual(result["korekce"], "formulare")
            person, = result["varianty"]
            self.assertEqual((person["radky"]["dilci zaklad § 7"], person["castky"]["duchodove"]), (adjusted, premium))
            change, = person["korekce"]
            self.assertEqual((change["id"], change["overeno"], change["overenoProObdobi"]),
                             ("formular.vydaje-7", True, [2020, 2021, 2022, 2023, 2024, 2025, 2026]))
            self.assertEqual(change["presne"], {"citatel": income * 3, "jmenovatel": 5})
            self.assertEqual(change["podleFormulare"], income - adjusted)
            self.assertTrue(change["duvod"] and (ROOT / change["doklad"]).is_file())
            text = invoke(MODEL_BIN, self.input).stdout
            self.assertIn("korekce: formulare", text)
            self.assertNotIn("neověřeno pro toto období", text)
            if year == 2025:
                self.assertIn("dilci zaklad § 7: 111 735,6 -> 111 736", text)
                self.assertIn("duchodove: pojistne OSVC § 7/1: 0 -> 17 948", text)
            clean = self.form_receipt(v, rok=year, korekce="zadne")["varianty"][0]
            self.assertEqual(clean["radky"]["dilci zaklad § 7"], {"citatel": exact, "jmenovatel": 5})
            self.assertEqual((clean["castky"]["duchodove"], clean["korekce"]), (0, []))
            self.assertIn("korekce: zadne", invoke(MODEL_BIN, self.input).stdout)
        for settings in ({"rok": 2027}, {"rok": 2026, "odhad": {"pravidlaRoku": 2025, "prumernaMzda": 48967, "minimalniMzda": 22400}}):
            self.assertFalse(self.form_receipt(v, **settings)["varianty"][0]["korekce"][0]["overeno"])
        for invalid in ("vypnuto", None, True, 1, []):
            self.assert_error(self.calculate({"korekce": invalid, "varianty": [v]}), 1, "$.korekce")

    def test_form_expense_lines(self):
        rent, cancel, each, capped, actual, flat, failed = self.form_receipt(
            {"najem": {"prijmy": 400005}}, {"osvc": {"zivnost": 1, "jine": 1}},
            {"osvc": {"zivnost": 4, "jine": 1}}, {"osvc": {"zivnost": 2000001}},
            {"osvc": {"zivnost": 1, "vydaje": "skutecne", "skutecneVydaje": 1}},
            {"osvc": {"zivnost": 279339}, "pausalniRezim": {"pasmo": 1}},
            {"osvc": {"zivnost": 279339}, "pausalniRezim": {"pasmo": 1}, "zamestnani": 500000},
            rok=2025)["varianty"]
        self.assertIn("CzLaw.Zdp.Dpfo.flatRentPct", rent["deklarace"])
        self.assertEqual((rent["radky"]["dilci zaklad § 9"], rent["korekce"][0]["podleFormulare"]), (280003, 120002))
        self.assertEqual([c["podleFormulare"] for c in cancel["korekce"]], [1, 0])
        self.assertEqual((cancel["radky"]["dilci zaklad § 7"], each["radky"]["dilci zaklad § 7"]), (1, 3))
        self.assertEqual([v["korekce"] for v in (capped, actual, flat)], [[], [], []])
        self.assertEqual(failed["radky"]["dilci zaklad § 7"], 111736)

    def test_historical_credit_basis(self):
        # Prilezitostny prijem vstupuje do zakladu do roku 2023. Doklad musi pouzit stejny zaklad jako vypocet.
        v = dict(kapital=dict(ostatni=60000), ostatni=dict(prilezitostne=40000),
                 zapocetZahranicniDane=[dict(stat="A", prijem=33333, dan=10000, sazbaSmlouvy=30)])
        for year in range(2020, 2025):
            person, = self.form_receipt(v, rok=year)["varianty"]
            change, = person["korekce"]
            self.assertEqual(person["radky"]["zaklad dane § 5"], 100000 if year <= 2023 else 60000)
            self.assertEqual(change["presne"], dict(citatel=99999, jmenovatel=20))
            self.assertEqual(change["podleFormulare"], dict(citatel=9999, jmenovatel=2) if year <= 2023
                             else dict(citatel=25002, jmenovatel=5))

    def test_form_separate_credit(self):
        # Priloha 4 omezi zapocet 15 % prijmu, ne podilem na dani ze zaokrouhleneho zakladu. Do roku 2022 v celych Kc.
        source = dict(stat="A", prijem=60030, dan=12000, sazbaSmlouvy=20, zaklad="samostatny")
        v = dict(zamestnani=600000, samostatnyZaklad=dict(zahranicniDividendy=100050), zapocetZahranicniDane=[source])
        for year in range(2021, 2027):
            person, = self.form_receipt(v, rok=year)["varianty"]
            change, = person["korekce"]
            self.assertEqual((change["radek"], change["presne"], change["podleFormulare"]), (
                "412" if year == 2021 else "413", 9000, 9005 if year <= 2022 else dict(citatel=18009, jmenovatel=2)))
            # Kdyz je zahranicni cely zaklad, strop z prijmu prevysi dan. Zapocist lze jen tu.
            whole = dict(v, zapocetZahranicniDane=[dict(source, prijem=100050, dan=20000)])
            person, = self.form_receipt(whole, rok=year)["varianty"]
            self.assertEqual((person["radky"]["zapocet § 38f: samostatny zaklad"], person["korekce"]), (15000, []))

    def test_form_credit_limits(self):
        def credit(state, income):
            return {"stat": state, "prijem": income, "dan": 60000, "sazbaSmlouvy": 25}
        v = {"zamestnani": 666667, "kapital": {"ostatni": 333333}, "zapocetZahranicniDane": [credit("A", 333333)]}
        both = dict(v, zapocetZahranicniDane=[dict(credit("A", 33333), zaklad="samostatny"),
                                              credit("B", 222222), credit("C", 111111)],
                    samostatnyZaklad={"zahranicniDividendy": 100000})
        general, separate, other, unknown = self.form_receipt(
            v, both, dict(v, ostatni={"cpPrijmy": 120000, "cpNaklady": 120000}),
            dict(v, kapital={}, osvc={"zivnost": 900000}), rok=2025)["varianty"]
        cap, = general["korekce"]
        self.assertEqual((cap["radek"], cap["presne"], cap["podleFormulare"]),
                         ("326", {"citatel": 999999, "jmenovatel": 20}, 49995))
        self.assertEqual(general["platby"]["posledniZnamaDan"], 69165)
        self.assertEqual([(c["stat"], c["polozka"]) for c in separate["korekce"]], [("B", 1), ("C", 2)])
        self.assertEqual(separate["radky"]["zapocet § 38f: samostatny zaklad"], {"citatel": 99999, "jmenovatel": 20})
        for case in (separate, other, unknown):
            self.assertFalse(case["omezeniKorekci"])
            self.assertNotIn("formular.zalohy-po-zapoctu", [c["id"] for c in case["korekce"]])

    def test_form_mode_survives_recalculation(self):
        v = {"osvc": {"zivnost": 279339}, "pojistne": {"duchodoveVedlejsiMesicu": 12}}
        for mode, threshold, due in [("formulare", 279339, 17948), ("zadne", 279340, 0)]:
            self.input.write_text(json.dumps({"rok": 2025, "korekce": mode, "varianty": [v]}))
            result = json.loads(self.tool("sensitivity.py", self.input))["varianty"][0]
            self.assertEqual(result["vychozi"]["duchodove"], due)
            self.assertEqual(result["hranice"][0]["po"], threshold)
            self.assertEqual("formular.vydaje-7" in self.tool("report.py", self.input), mode == "formulare")
            years = [{"rok": 2025, "varianta": v}, {"rok": 2026, "zmeny": {"osvc": {"zivnost": 293802}}}]
            self.input.write_text(json.dumps({"korekce": mode, "roky": years}))
            results = json.loads(self.tool("years.py", self.input, "--json"))["roky"]
            self.assertEqual([y["castky"]["duchodove"] for y in results], [due, 18877 if due else 0])

    def test_income_and_rounding(self):
        rows = self.table(
            {"ostatni": {"cpUhrn": 110000, "cpPrijmy": 20000, "cpNaklady": 12000}},
            {"ostatni": {"kryptoBezTestu": 20000, "kryptoNakladyBezTestu": 12000}},
            {"zamestnani": 300099, "osvc": {"remeslo": 1, "zivnost": 2}},
            {"najem": {"prijmy": 7}}, mode="zadne")
        self.assertEqual(rows["dilci zaklad § 10"], ["8 000", "8 000", "0", "0"])
        self.assertEqual(rows["dilci zaklad § 7"][2], "1")
        self.assertEqual(rows["zaklad zaokr. § 16/2"][2], "300 100")
        self.assertEqual(rows["dilci zaklad § 9"][3], "4,9")
        self.assertNotIn("penezni tok po rocni DPFO", rows)

    def test_assessment_and_annual_bonus(self):
        rent = {"najem": {"prijmy": 205700, "vydaje": "skutecne", "skutecneVydaje": 0}}
        children = {"osobni": {"deti": [False, False]}}
        rows = self.table(rent, dict(rent, vybranoSrazkou=True),
                          dict(children, zamestnani=134399), dict(children, zamestnani=134400))
        self.assertEqual(rows["dan poplatnika § 16ab"][:2], ["15", "15"])
        self.assertEqual(rows["predepsana dan § 38b"][:2], ["0", "15"])
        self.assertEqual(rows["narok na zvyhodneni § 35c"][2:], ["37 524", "37 524"])
        self.assertEqual(rows["uplatnena sleva na dite"][2:], ["0", "0"])
        self.assertEqual(rows["rocni narok na bonus"][2:], ["0", "37 524"])
        self.assertEqual(rows["rocni dan minus narok na bonus"][2:], ["0", "-37 524"])

    def test_health_premium(self):
        business = {"zivnost": 1500000, "skutecneVydaje": 1000000}
        insured = {"pojistne": {"zdravotniMinimumMesicu": 12}, "tok": {"prijato": 1500000, "zaplaceno": 1000000}}
        result = self.calculate({"varianty": [
            dict(insured, osvc=business), dict(insured, osvc=dict(business, vydaje="skutecne")),
            {"osvc": dict(business, vydaje="skutecne", skutecneVydaje=1600000), "pojistne": {"zdravotniMinimumMesicu": 12}},
            {"osvc": {"zivnost": 3}, "pojistne": {"zdravotniMinimumMesicu": 12.0}},
            {"zamestnani": 600000, "pojistne": {}}]})
        self.assertIn("zákon č. 592/1992 Sb.", result.stdout.splitlines()[1])
        rows = self.rows(result, 5)
        self.assertEqual(rows["dilci zaklad § 7"], ["600 000", "500 000", "-100 000", "1", "0"])
        self.assertEqual(rows["zdravotni: mesicu s minimem § 3a"], ["12"] * 4 + ["-"])
        self.assertEqual(rows["zdravotni: 50 % zakladu § 7"], ["300 000", "250 000", "-50 000", "0,5", "-"])
        self.assertEqual(rows["zdravotni: minimalni zaklad § 3a"], ["293 802"] * 4 + ["-"])
        self.assertEqual(rows["zdravotni: vymerovaci zaklad § 3a"], ["300 000"] + ["293 802"] * 3 + ["-"])
        self.assertEqual(rows["zdravotni: pojistne OSVC § 2"], ["40 500"] + ["39 664"] * 3 + ["-"])
        self.assertEqual(rows["penezni tok po rocni DPFO"], ["440 840", "455 840", "-", "-", "-"])
        self.assertEqual(rows["penezni tok po DPFO a pojistnem"], ["400 340", "416 176", "-", "-", "-"])

    def test_health_premium_by_months(self):
        business = {"zivnost": 1500000, "vydaje": "skutecne", "skutecneVydaje": 1000000}
        loss = dict(business, skutecneVydaje=1600000)
        flow = {"prijato": 1500000, "zaplaceno": 1000000}
        result = self.calculate({"varianty": [
            {"osvc": business, "pojistne": {"zdravotniMinimumMesicu": 0}, "tok": flow},
            {"osvc": loss, "pojistne": {"zdravotniMinimumMesicu": 0}},
            {"osvc": loss, "pojistne": {"zdravotniMinimumMesicu": 1}},
            {"osvc": business, "pojistne": {"zdravotniMinimumMesicu": 6}},
            {"osvc": business, "pojistne": {"zdravotniMinimumMesicu": 11}}]})
        rows = self.rows(result, 5)
        self.assertEqual(rows["zdravotni: mesicu s minimem § 3a"], ["0", "0", "1", "6", "11"])
        self.assertEqual(rows["zdravotni: 50 % zakladu § 7"], ["250 000", "-50 000", "-50 000", "250 000", "250 000"])
        self.assertEqual(rows["zdravotni: minimalni zaklad § 3a"], ["0", "0", "24 483,5", "146 901", "269 318,5"])
        self.assertEqual(rows["zdravotni: vymerovaci zaklad § 3a"], ["250 000", "0", "24 483,5", "250 000", "269 318,5"])
        self.assertEqual(rows["zdravotni: pojistne OSVC § 2"], ["33 750", "0", "3 306", "33 750", "36 358"])
        self.assertEqual(rows["penezni tok po DPFO a pojistnem"], ["422 090", "-", "-", "-", "-"])

    def test_health_premium_only_on_request(self):
        result = self.calculate({"varianty": [{"osvc": {"zivnost": 1500000}}]})
        self.assertEqual(result.stdout.splitlines()[1], "")
        self.assertFalse([label for label in self.rows(result, 1) if "zdravotni" in label or "pojistnem" in label])
        for invalid in (13, 12.5, -1, "12", True, None):
            with self.subTest(invalid=invalid):
                result = self.calculate({"varianty": [{"pojistne": {"zdravotniMinimumMesicu": invalid}}]})
                self.assert_error(result, 1, "$.varianty[0].pojistne.zdravotniMinimumMesicu")

    def test_pension_premium(self):
        business = {"zivnost": 1500000, "skutecneVydaje": 1000000}
        insured = {"pojistne": {"duchodoveHlavniMesicu": 12}, "tok": {"prijato": 1500000, "zaplaceno": 1000000}}
        result = self.calculate({"varianty": [
            dict(insured, osvc=business), dict(insured, osvc=dict(business, vydaje="skutecne")),
            {"osvc": dict(business, vydaje="skutecne", skutecneVydaje=1600000), "pojistne": {"duchodoveHlavniMesicu": 12}},
            {"osvc": {"zivnost": 12000000, "vydaje": "skutecne", "skutecneVydaje": 0},
             "pojistne": {"duchodoveHlavniMesicu": 6.0}},
            {"zamestnani": 600000, "pojistne": {}}]})
        header = result.stdout.splitlines()
        self.assertIn("zákony č. 589/1992 Sb. a č. 155/1995 Sb.", header[1])
        self.assertEqual(header[2], "")
        rows = self.rows(result, 5)
        self.assertEqual(rows["dilci zaklad § 7"], ["600 000", "500 000", "-100 000", "12 000 000", "0"])
        self.assertEqual(rows["duchodove: druh cinnosti § 9"], ["hlavni"] * 4 + ["-"])
        self.assertEqual(rows["duchodove: mesicu cinnosti § 5b"], ["12", "12", "12", "6", "-"])
        self.assertEqual(rows["duchodove: rozhodna castka § 10"], ["-"] * 5)
        self.assertEqual(rows["duchodove: ucast na pojisteni § 10"], ["ano"] * 4 + ["-"])
        self.assertEqual(rows["duchodove: 55 % zakladu § 7"], ["330 000", "275 000", "-55 000", "6 600 000", "-"])
        self.assertEqual(rows["duchodove: minimalni zaklad § 5b"], ["205 668"] * 3 + ["102 834", "-"])
        self.assertEqual(rows["duchodove: vymerovaci zaklad § 5b"], ["330 000", "275 000", "205 668", "2 350 416", "-"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["96 360", "80 300", "60 056", "686 322", "-"])
        self.assertEqual(rows["penezni tok po rocni DPFO"], ["440 840", "455 840", "-", "-", "-"])
        self.assertEqual(rows["penezni tok po DPFO a pojistnem"], ["344 480", "375 540", "-", "-", "-"])
        self.assertFalse([label for label in rows if "zdravotni" in label])

    def test_pension_participation_threshold(self):
        def secondary(income, months, **fields):
            return dict(fields, osvc={"zivnost": income, "vydaje": "skutecne", "skutecneVydaje": 0},
                        pojistne={"duchodoveVedlejsiMesicu": months})

        result = self.calculate({"varianty": [
            secondary(117520, 12, tok={"prijato": 117520, "zaplaceno": 0}),
            secondary(117521, 12, tok={"prijato": 117521, "zaplaceno": 0}),
            secondary(58756, 6), secondary(58757, 6), secondary(500000, 12), secondary(100000, 0)]})
        rows = self.rows(result, 6)
        self.assertEqual(rows["duchodove: druh cinnosti § 9"], ["vedlejsi"] * 6)
        self.assertEqual(rows["duchodove: mesicu cinnosti § 5b"], ["12", "12", "6", "6", "12", "0"])
        self.assertEqual(rows["duchodove: rozhodna castka § 10"], ["117 521"] * 2 + ["58 757"] * 2 + ["117 521", "-7"])
        self.assertEqual(rows["duchodove: ucast na pojisteni § 10"], ["ne", "ano", "ne", "ano", "ano", "ano"])
        self.assertEqual(rows["duchodove: 55 % zakladu § 7"],
                         ["64 636", "64 636,55", "32 315,8", "32 316,35", "275 000", "55 000"])
        self.assertEqual(rows["duchodove: minimalni zaklad § 5b"], ["-", "64 644", "-", "32 322", "64 644", "0"])
        self.assertEqual(rows["duchodove: vymerovaci zaklad § 5b"], ["0", "64 644", "0", "32 322", "275 000", "55 000"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["0", "18 877", "0", "9 439", "80 300", "16 060"])
        self.assertEqual(rows["penezni tok po DPFO a pojistnem"], ["117 520", "98 644", "-", "-", "-", "-"])

    def test_secondary_months_for_participation_and_minimum(self):
        business = {"zivnost": 110000, "vydaje": "skutecne", "skutecneVydaje": 0}
        inputs = [{"duchodoveVedlejsiMesicu": 12}, {"duchodoveVedlejsiMesicu": 12, "duchodoveRozhodneMesicu": 11},
                  {"duchodoveVedlejsiMesicu": 11, "duchodoveRozhodneMesicu": 11},
                  {"duchodoveVedlejsiMesicu": 11, "duchodoveRozhodneMesicu": 12}]
        rows = self.table(*({"osvc": business, "pojistne": counts} for counts in inputs))
        self.assertEqual(rows["duchodove: mesicu pro ucast § 10"], ["12", "11", "11", "12"])
        self.assertEqual(rows["duchodove: rozhodna castka § 10"], ["117 521", "107 727", "107 727", "117 521"])
        self.assertEqual(rows["duchodove: ucast na pojisteni § 10"], ["ne", "ano", "ano", "ne"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["0", "18 877", "17 666", "0"])
        for invalid in ({"duchodoveRozhodneMesicu": 11}, {"duchodoveHlavniMesicu": 12, "duchodoveRozhodneMesicu": 11},
                        {"duchodoveVedlejsiMesicu": 12, "duchodoveRozhodneMesicu": 13}):
            with self.subTest(invalid=invalid):
                result = self.calculate({"varianty": [{"pojistne": invalid}]})
                self.assert_error(result, 1, "$.varianty[0].pojistne.duchodoveRozhodneMesicu")

    def test_pension_base_rounds_before_premium(self):
        rows = self.table({"osvc": {"zivnost": 373953, "vydaje": "skutecne", "skutecneVydaje": 0},
                           "pojistne": {"duchodoveHlavniMesicu": 12}})
        self.assertEqual(rows["duchodove: 55 % zakladu § 7"], ["205 674,15"])
        self.assertEqual(rows["duchodove: vymerovaci zaklad § 5b"], ["205 675"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["60 058"])

    def test_both_premiums(self):
        business = {"zivnost": 1500000, "vydaje": "skutecne", "skutecneVydaje": 1000000}
        flow = {"prijato": 1500000, "zaplaceno": 1000000}
        result = self.calculate({"varianty": [
            {"osvc": business, "tok": flow, "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}},
            {"osvc": business, "tok": flow, "pojistne": {"zdravotniMinimumMesicu": 12}},
            {"osvc": business, "tok": flow, "pojistne": {"duchodoveVedlejsiMesicu": 12}},
            {"osvc": business, "tok": flow},
            {"osvc": business, "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}}]})
        header = result.stdout.splitlines()
        self.assertIn("zákon č. 592/1992 Sb.", header[1])
        self.assertIn("zákony č. 589/1992 Sb. a č. 155/1995 Sb.", header[2])
        self.assertEqual(header[3], "")
        rows = self.rows(result, 5)
        self.assertEqual(rows["zdravotni: pojistne OSVC § 2"], ["39 664", "39 664", "-", "-", "39 664"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["80 300", "-", "80 300", "-", "80 300"])
        self.assertEqual(rows["penezni tok po rocni DPFO"], ["455 840"] * 4 + ["-"])
        self.assertEqual(rows["penezni tok po DPFO a pojistnem"], ["335 876", "416 176", "375 540", "-", "-"])

    def test_pension_premium_only_on_request(self):
        result = self.calculate({"varianty": [{"osvc": {"zivnost": 1500000}, "pojistne": {"zdravotniMinimumMesicu": 12}}]})
        self.assertEqual(result.stdout.splitlines()[2], "")
        self.assertFalse([label for label in self.rows(result, 1) if "duchodove" in label])
        for key in ("duchodoveHlavniMesicu", "duchodoveVedlejsiMesicu"):
            for invalid in (13, 12.5, -1, "12", True, None):
                with self.subTest(key=key, invalid=invalid):
                    result = self.calculate({"varianty": [{"pojistne": {key: invalid}}]})
                    self.assert_error(result, 1, f"$.varianty[0].pojistne.{key}")

    def test_pension_maximum_with_employment(self):
        def variant(employee):
            return {"osvc": {"zivnost": 1000000, "vydaje": "skutecne", "skutecneVydaje": 0},
                    "pojistne": {"duchodoveHlavniMesicu": 12, "zakladyZeZamestnani": employee}}
        rows = self.table(*(variant(n) for n in (1800415, 1800416, 1800417, 2350416, 2350417)))
        self.assertEqual(rows["duchodove: vymerovaci zaklad § 5b"], ["550 000", "550 000", "549 999", "0", "0"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"][-2:], ["0", "0"])

    def test_pension_advances_from_report(self):
        """§ 14 odst. 2 a 6: zaloha z prehledu plati od mesice po jeho podani, do te doby dosavadni zaloha."""
        def schedule(activity="duchodoveHlavniMesicu", **fields):
            return {"osvc": {"zivnost": 1500000, "vydaje": "pausal"}, "pojistne": {activity: 12, "duchodoveZalohy": fields}}
        report = {"mesic": 4, "danovyZaklad": 600000, "mesicuVykonu": 12}
        low = {"mesic": 4, "danovyZaklad": 300000, "mesicuVykonu": 12}
        short = {"mesic": 4, "danovyZaklad": 300000, "mesicuVykonu": 10}
        start = {"zahajeniOsvc": {"rok": 2026}}
        exempt = schedule(prehled=report)
        exempt["pojistne"].update(start)
        rows = self.table(schedule(prehled=report, dosavadniZaloha=7000, zaplaceno=92240), schedule(prehled=low),
                          dict(schedule("duchodoveVedlejsiMesicu", prehled=short, mesice=list(range(5, 13))), zamestnani=600000),
                          exempt, {"zamestnani": 600000})
        def months(column):
            return [rows[f"duchodove: zaloha {m}"][column] for m in range(1, 13)]
        self.assertEqual(months(0), ["7 000"] * 4 + ["8 030"] * 8)
        self.assertEqual(months(1), ["5 720"] * 6 + ["5 005"] * 6)
        self.assertEqual(months(2), ["0"] * 4 + ["4 818"] * 8)
        self.assertEqual(months(3), ["0"] * 12)
        self.assertEqual(months(4), ["-"] * 12)
        self.assertEqual(rows["duchodove: soucet povinnych zaloh"], ["92 240", "64 350", "38 544", "0", "-"])
        self.assertEqual(rows["duchodove: doplatek/preplatek"], ["4 120", "-", "-", "-", "-"])
        # Dvanact zaloh z tehoz zakladu da rocni pojistne z ukazky.
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"][0], "96 360")
        self.assertEqual(amount(months(0)[-1]) * 12, 96360)
        rows = self.table(schedule(prehled=low), year=2025)
        self.assertEqual([rows[f"duchodove: zaloha {m}"][0] for m in (1, 12)], ["4 759", "4 759"])
        self.input.write_text(json.dumps({"varianty": [schedule(prehled=report, zaplaceno=100000)]}), encoding="utf-8")
        data = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input], text=True, encoding="utf-8"))
        case, = data["varianty"]
        self.assertEqual(case["platby"]["duchodoveZalohy"], [5720] * 4 + [8030] * 8)
        self.assertEqual(case["platby"]["doplatekDuchodove"], -3640)
        self.assertIn("pension-schedule.report", case["vyklady"])
        self.assertTrue(any("§ 14 odst. 6" in q["ustanoveni"] for q in data["pravidla"]["CzLaw.SocialniPojistne.Osvc.scheduledAdvance"]))
        for variant, message in (
                ({"pojistne": {"duchodoveZalohy": {}}}, "$.varianty[0].pojistne.duchodoveZalohy vyžaduje jeden druh činnosti"),
                ({"pojistne": {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6, "duchodoveZalohy": {}}},
                 "$.varianty[0].pojistne.duchodoveZalohy vyžaduje jeden druh činnosti"),
                (schedule(prehled={"mesic": 13, "danovyZaklad": 1, "mesicuVykonu": 12}), "duchodoveZalohy.prehled: neplatné měsíce"),
                (schedule(prehled={"mesic": 4, "mesicuVykonu": 12}), "duchodoveZalohy.prehled.danovyZaklad je povinné"),
                (dict(schedule(), pausalniRezim={"pasmo": 1}), "duchodoveZalohy jsou určeny pro běžný režim")):
            self.assert_error(self.calculate({"varianty": [variant]}), 1, message)

    def test_voluntary_pension_choices(self):
        """§ 10 odst. 4 zakona c. 155/1995 Sb. a § 5b odst. 1 zakona c. 589/1992 Sb.: prihlaska a urceny zaklad."""
        secondary = {"zamestnani": 600000, "osvc": {"zivnost": 210000, "vydaje": "skutecne", "skutecneVydaje": 100000},
                     "pojistne": {"duchodoveVedlejsiMesicu": 12}, "tok": {"prijato": 810000, "zaplaceno": 100000}}
        enrolled = {"zaklad": "varianta 1", "pojistne": {"duchodovaPrihlaska": True}}
        main = {"osvc": {"zivnost": 1500000, "vydaje": "pausal"},
                "pojistne": {"duchodoveHlavniMesicu": 12, "duchodovyUrcenyZaklad": 400000}}
        rows = self.table(secondary, enrolled, main)
        self.assertEqual(rows["duchodove: ucast na pojisteni § 10"], ["ne", "ano", "ano"])
        self.assertEqual(rows["duchodove: vymerovaci zaklad § 5b"], ["0", "64 644", "400 000"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["0", "18 877", "116 800"])
        self.assertEqual(rows["duchodove: prihlaska k ucasti § 10/4"], ["ne", "ano", "ne"])
        self.assertEqual(rows["duchodove: urceny zaklad § 5b/1"], ["-", "-", "400 000"])
        self.assertEqual(rows["duchodove: navic proti povinnemu"], ["0", "18 877", "20 440"])
        self.assertEqual((rows["rozdil odvodu proti zakladu"][1], rows["rozdil toku proti zakladu"][1]), ("18 877", "-18 877"))
        # Pojistne neni danovym vydajem: dan se prihlaskou nemeni.
        self.assertEqual(rows["dan poplatnika § 16ab"][0], rows["dan poplatnika § 16ab"][1])

        def chosen(base, **extra):
            return {"osvc": {"zivnost": 1500000, "vydaje": "pausal"},
                    "pojistne": dict({"duchodoveHlavniMesicu": 12, "duchodovyUrcenyZaklad": base}, **extra)}
        limit = "pojistne.duchodovyUrcenyZaklad vyžaduje účast na pojištění a částku od povinného základu do ročního maxima"
        self.assert_error(self.calculate({"varianty": [chosen(329999)]}), 1, "$.varianty[0]." + limit)
        self.assert_error(self.calculate({"varianty": [chosen(2350417)]}), 1, limit)
        rows = self.table(chosen(330000), chosen(2350416))
        self.assertEqual(rows["duchodove: navic proti povinnemu"], ["0", "589 962"])
        without = {"osvc": {"zivnost": 150000, "vydaje": "pausal"},
                   "pojistne": {"duchodoveVedlejsiMesicu": 12, "duchodovyUrcenyZaklad": 100000}}
        self.assert_error(self.calculate({"varianty": [without]}), 1, limit)
        without["pojistne"]["duchodovaPrihlaska"] = True
        self.assertEqual(self.table(without)["duchodove: pojistne OSVC § 7/1"], ["29 200"])
        mixed = {"pojistne": {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6, "duchodovaPrihlaska": True}}
        self.assert_error(self.calculate({"varianty": [mixed]}), 1, "vyžadují jeden druh činnosti")
        flat = {"osvc": {"zivnost": 800000}, "pausalniRezim": {"pasmo": 1},
                "pojistne": {"duchodoveHlavniMesicu": 12, "duchodovyUrcenyZaklad": 400000}}
        self.assert_error(self.calculate({"varianty": [flat]}), 1, "důchodové volby jsou určeny pro běžný režim")
        self.input.write_text(json.dumps({"varianty": [main]}), encoding="utf-8")
        data = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input], text=True, encoding="utf-8"))
        self.assertIn("pension-choices.scope", data["varianty"][0]["vyklady"])
        self.assertTrue(data["pravidla"]["CzLaw.SocialniPojistne.Osvc.Result.withChoices"])

    def test_employee_insurance_from_monthly_wages(self):
        """Pojistne zamestnance a zamestnavatele z `mzdyPoMesicich`, cista mzda a soubeh s OSVC."""
        def wages(gross, months=range(1, 13)):
            return [{"mesic": m, "hrubaMzda": gross} for m in months]
        employee = {"mzdyPoMesicich": wages(50000), "tok": {"prijato": 600000, "zaplaceno": 0}}
        rows = self.table(employee, {"zamestnani": 600000, "tok": {"prijato": 600000, "zaplaceno": 0}})
        self.assertEqual([rows[f"mzda 1: {label}"][0] for label in (
            "socialni zamestnance", "zdravotni zamestnance", "cista mzda", "naklad zamestnavatele")],
            ["3 550", "2 250", "39 270", "66 900"])
        self.assertEqual([rows[f"mzdy: {label}"] for label in (
            "socialni zamestnance", "zdravotni zamestnance", "uhrn cistych mezd", "pojistne zamestnavatele",
            "naklad zamestnavatele")],
            [["42 600", "-"], ["27 000", "-"], ["471 240", "-"], ["202 800", "-"], ["802 800", "-"]])
        self.assertEqual([rows[label][0] for label in ("mzdy: socialni zamestnavatele", "mzdy: zdravotni zamestnavatele",
                                                       "mzda 1: zaloha pred slevami", "mzda 1: zaloha po slevach")],
                         ["148 800", "54 000", "7 500", "4 930"])
        self.assertEqual(rows["rocni dan minus narok na bonus"], ["59 160", "59 160"])
        # Rocni udaj `zamestnani` mesice nezna, pojistne zamestnance proto nevycisli.
        self.assertEqual(rows["penezni tok po DPFO a pojistnem"], ["471 240", "-"])
        self.input.write_text(json.dumps({"varianty": [employee]}), encoding="utf-8")
        data = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input], text=True, encoding="utf-8"))
        case, = data["varianty"]
        self.assertEqual({k: case["castky"][k] for k in ("socialniZamestnance", "zdravotniZamestnance", "odvody", "tokPoOdvodech")},
                         {"socialniZamestnance": 42600, "zdravotniZamestnance": 27000, "odvody": 128760, "tokPoOdvodech": 471240})
        self.assertEqual(case["platby"]["mzda[1].pojistneZamestnavatele"], 16900)
        self.assertLessEqual({"employee-insurance.scope", "salary.health", "salary.insurance"}, set(case["vyklady"]))
        self.assertNotIn("salary.cost", case["vyklady"])
        self.assertTrue(data["pravidla"]["CzLaw.SocialniPojistne.Zamestnanec.year"])
        # Stejna mzda v prikazu sro dava stejne pojistne.
        self.input.write_text(json.dumps({"zisk": 1000000, "mesicu": 12, "mesicniMzda": 50000}), encoding="utf-8")
        payroll = json.loads(subprocess.check_output([MODEL_BIN, "sro", self.input], text=True))["mzdaAZbylaDividenda"]["payroll"]
        self.assertEqual((payroll["employeeSocial"], payroll["employeeHealth"],
                          payroll["gross"] + payroll["companySocial"] + payroll["companyHealth"]), (42600, 27000, 802800))

        # Rocni maximum 2 350 416 Kc: v cervnu zbyva zaklad 350 416 Kc, od cervence se socialni pojistne neplati.
        rows = self.table({"mzdyPoMesicich": wages(400000)})
        self.assertEqual([rows[f"mzda {m}: socialni zamestnance"][0] for m in (5, 6, 7)], ["28 400", "24 880", "0"])
        self.assertEqual(rows["mzdy: socialni zamestnance"], ["166 880"])
        self.assertEqual(rows["mzda 7: zdravotni zamestnance"], ["18 000"])

        # Soubeh: mzdy vycerpaji cast maxima a pokryji zdravotni minimum v mesicich s minimalni mzdou.
        osvc = {"zivnost": 3000000, "vydaje": "skutecne", "skutecneVydaje": 0}
        both = {"mzdyPoMesicich": wages(150000), "osvc": osvc, "pojistne": {"duchodoveVedlejsiMesicu": 12}}
        explicit = {"mzdyPoMesicich": wages(150000), "osvc": osvc,
                    "pojistne": {"duchodoveVedlejsiMesicu": 12, "zakladyZeZamestnani": 0}}
        rows = self.table(both, explicit)
        self.assertEqual(rows["duchodove: vymerovaci zaklad § 5b"], ["550 416", "1 650 000"])
        schedule = {"zahajeni": True}
        rows = self.table({"mzdyPoMesicich": wages(22400, range(1, 7)) + wages(22399, range(7, 13)),
                           "osvc": {"zivnost": 100000}, "pojistne": {"zdravotniZalohy": schedule}},
                          {"mzdyPoMesicich": wages(22400), "osvc": {"zivnost": 100000},
                           "pojistne": {"zdravotniZalohy": dict(schedule, zamestnaniSMinimem=[])}})
        self.assertEqual(rows["zdravotni: mesicu s minimem § 3a"], ["6", "12"])

    def test_employee_health_minimum(self):
        """§ 3 odst. 10: doplatek jde cely za urcenou stranou a nemeni dan ani socialni pojistne."""
        def wage(gross, payer, month=1):
            return {"mesic": month, "hrubaMzda": gross, "doplatekZdravotniho": payer}

        variants = [{"mzdyPoMesicich": [wage(15000, payer)], "tok": {"prijato": 15000, "zaplaceno": 0}}
                    for payer in ("zadny", "zamestnanec", "zamestnavatel")]
        rows = self.table(*variants, year=2025)
        self.assertEqual(rows["mzda 1: zdravotni zaklad"], ["15 000", "20 800", "20 800"])
        self.assertEqual(rows["mzda 1: doplatek zdravotniho"], ["0", "783", "783"])
        self.assertEqual(rows["mzda 1: zdravotni zamestnance"], ["675", "1 458", "675"])
        self.assertEqual(rows["mzdy: zdravotni zamestnavatele"], ["1 350", "1 350", "2 133"])
        self.assertEqual(rows["mzda 1: socialni zamestnance"], ["1 065"] * 3)
        self.assertEqual(rows["dilci zaklad § 6"], ["15 000"] * 3)
        self.assertEqual(rows["mzda 1: naklad zamestnavatele"], ["20 070", "20 070", "20 853"])
        for label in ("mzda 1: cista mzda", "penezni tok po DPFO a pojistnem"):
            self.assertEqual(rows[label], ["13 260", "12 477", "13 260"])

        data = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input], text=True, encoding="utf-8"))
        basic, employee, company = data["varianty"]
        rule = "CzLaw.ZdravotniPojistne.Zamestnanec.withMinimum"
        self.assertNotIn(rule, basic["deklarace"])
        self.assertIn(rule, employee["deklarace"])
        self.assertIn("CzLaw.Zdp.Dpfo.Params.minimumWage", employee["deklarace"])
        self.assertIn("health-minimum.rounding", company["vyklady"])
        self.assertEqual(employee["platby"]["mzda[1].zdravotniZamestnance"], 1458)
        self.assertEqual(company["platby"]["mzda[1].pojistneZamestnavatele"], 5853)
        self.assertEqual(employee["castky"]["odvody"], 2523)

        # Doplatek z jedne koruny se zaokrouhli nahoru, i kdyz pojistne ze mzdy uz dosahuje 3 024 Kc.
        rows = self.table({"mzdyPoMesicich": [wage(g, "zamestnanec", m) for m, g in
                                              [(3, 22401), (1, 22399), (2, 22400)]]}, year=2026)
        self.assertEqual([rows[f"mzda {m}: doplatek zdravotniho"][0] for m in (1, 2, 3)], ["1", "0", "0"])
        self.assertEqual(rows["mzda 1: zdravotni zamestnance"], ["1 009"])
        self.assertEqual(rows["mzda 3: zdravotni zaklad"], ["22 401"])
        self.assert_error(self.calculate({"varianty": [{"mzdyPoMesicich": [wage(15000, True)]}]}),
                          1, "mzdyPoMesicich[0].doplatekZdravotniho")

        # Doplatek pokryje zdravotni minimum pro soubeh s OSVC. Vyslovny rozpis ma prednost.
        wages = [wage(15000, payer, m) for m, payer in enumerate(("zamestnanec", "zadny", "zamestnavatel"), 1)]
        both = {"mzdyPoMesicich": wages, "osvc": {"zivnost": 100000}}
        rows = self.table(*(dict(both, pojistne={"zdravotniZalohy": dict(zahajeni=True, **schedule)})
                            for schedule in ({}, {"zamestnaniSMinimem": []})), year=2026)
        self.assertEqual(rows["zdravotni: mesicu s minimem § 3a"], ["10", "12"])

    def test_transition_between_expense_methods(self):
        """§ 23 odst. 8 pism. b): uprava zakladu roku pred zmenou zpusobu uplatnovani vydaju."""
        premiums = {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}
        year = {"osvc": {"zivnost": 1000000, "vydaje": "skutecne", "skutecneVydaje": 600000}, "pojistne": premiums}
        changed = {"zaklad": "varianta 1", "osvc": {"prechod": {"pohledavky": 200000, "dluhy": 50000}}}
        stock = {"zaklad": "varianta 1", "osvc": {"prechod": {"zasoby": 30000}}}
        flat = {"osvc": {"zivnost": 1000000, "prechod": {"pohledavky": 200000}}, "pojistne": premiums}
        rows = self.table(year, changed, stock, flat, year=2025)
        self.assertEqual(rows["dilci zaklad § 7"], ["400 000", "550 000", "430 000", "600 000"])
        self.assertEqual(rows["uprava zakladu § 23/8"], ["-", "150 000", "30 000", "200 000"])
        # Uprava se propise do dane i do pojistneho z dilciho zakladu § 7. Zdravotni pojistne zustava na minimu.
        self.assertEqual(rows["rocni dan minus narok na bonus"][:2], ["29 160", "51 660"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"][:2], ["64 240", "88 330"])
        self.assertEqual(rows["zdravotni: pojistne OSVC § 2"][:2], ["37 712", "37 712"])
        self.assertEqual(rows["rozdil odvodu proti zakladu"][:2], ["-", "46 590"])
        # Bez zadanych stavu se vysledek ani tabulka nemeni.
        self.assertNotIn("uprava zakladu § 23/8", self.table(year, year=2025))
        self.input.write_text(json.dumps({"rok": 2025, "varianty": [year, changed]}), encoding="utf-8")
        data = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input], text=True, encoding="utf-8"))
        plain, adjusted = data["varianty"]
        self.assertIn("transition.direction", adjusted["vyklady"])
        self.assertNotIn("transition.direction", plain["vyklady"])
        self.assertIn("actual-expenses.eligible", plain["vyklady"])
        quotes = data["pravidla"]["CzLaw.Zdp.Dpfo.SelfEmployed.transitionAdjustment"]
        self.assertTrue(any("§ 23 odst. 8 písm. b bod 2" in q["ustanoveni"] for q in quotes))
        for variant, message in (
                ({"osvc": {"zivnost": 1, "prechod": {"dluhy": 1}}}, "při výdajích procentem z příjmu se základ upravuje jen o pohledávky"),
                ({"osvc": {"zivnost": 1, "prechod": {"rezervy": 1}}}, "$.varianty[0].osvc.prechod.rezervy: neznámý klíč"),
                ({"osvc": {"zivnost": 800000, "prechod": {"pohledavky": 1}}, "pausalniRezim": {"pasmo": 1}},
                 "osvc.prechod patří do roku před změnou")):
            self.assert_error(self.calculate({"varianty": [variant]}), 1, message)

    def test_real_estate_sale(self):
        """§ 4 odst. 1 pism. a) a b): osvobozeni prodeje nemovitosti bydlistem, dobou od nabyti a bytovou potrebou."""
        def sale(**fields):
            base = {"nabyti": "2021-06-01", "prodej": "2026-09-01", "cena": 6000000, "nabyvaciCena": 4000000}
            return {"zamestnani": 600000, "ostatni": {"nemovitosti": [dict(base, **fields)]}}
        rows = self.table(sale(), sale(bydlisteOd="2024-09-01"), sale(bydlisteOd="2024-09-02"),
                          sale(bydlisteOd="2024-09-02", bytovaPotreba=True), sale(bytovaPotreba=True),
                          sale(nabyti="2020-12-31", prodej="2026-01-01"), sale(vydaje=2500000), {"zamestnani": 600000})
        self.assertEqual(rows["nemovitosti: zaklad § 10"], ["2 000 000", "0", "2 000 000", "0", "0", "0", "0", "-"])
        self.assertEqual(rows["dilci zaklad § 10"], ["2 000 000", "0", "2 000 000", "0", "0", "0", "0", "0"])
        self.assertEqual(rows["nemovitosti: osvobozeny prijem"],
                         ["0", "6 000 000", "0", "6 000 000", "6 000 000", "6 000 000", "0", "-"])
        # Deset let od nabyti 1. 6. 2021 presahne az 2. 6. 2031. Dva roky bydliste splni uz den vyroci.
        self.assertEqual(rows["nemovitost 1: osvobozeno od"],
                         ["2031-06-02", "2026-09-01", "2026-09-02", "2026-09-02", "2031-06-02", "2026-01-01", "2031-06-02", "-"])
        self.assertEqual(rows["rocni dan minus narok na bonus"][0], "426 136")
        self.assertEqual(set(rows["rocni dan minus narok na bonus"][1:2] + rows["rocni dan minus narok na bonus"][3:]), {"59 160"})
        # Vec nabyta v roce 2020 se ridi dobou 5 let a bytova potreba ji bez bydliste neosvobodi.
        rows = self.table(sale(nabyti="2020-12-31", prodej="2025-12-31", bytovaPotreba=True),
                          sale(nabyti="2021-01-01", prodej="2025-12-31", bytovaPotreba=True), year=2025)
        self.assertEqual(rows["nemovitosti: zaklad § 10"], ["2 000 000", "0"])
        self.assertEqual(rows["nemovitost 1: osvobozeno od"], ["2026-01-01", "2031-01-02"])
        # Citlivost na den prodeje: posledni zdanitelny a prvni osvobozeny den.
        self.input.write_text(json.dumps({"rok": 2026, "varianty": [sale(prodej="2026-08-15", bydlisteOd="2024-09-01")]}), encoding="utf-8")
        boundary, = json.loads(self.tool("sensitivity.py", self.input))["varianty"][0]["hranice"]
        self.assertEqual((boundary["pole"], boundary["pred"], boundary["po"], boundary["predOdvody"], boundary["poOdvody"]),
                         ("ostatni.nemovitosti[0].prodej", "2026-08-31", "2026-09-01", 426136, 59160))
        self.assertEqual(boundary["deklarace"], "CzLaw.Zdp.Dpfo.PropertySale.exempt")
        data = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input], text=True, encoding="utf-8"))
        case, = data["varianty"]
        self.assertLessEqual({"property.private", "property.residence", "property.housing", "property.kind", "property.day"},
                             set(case["vyklady"]))
        self.assertTrue(any(q["zneni"] == "sb-2020-386_2021-01-01" and q["ustanoveni"] == "čl. 4 bod 2"
                            for q in data["pravidla"]["CzLaw.Zdp.Dpfo.PropertySale.legacy"]))
        for fields, message in ((dict(prodej="2027-01-05"), "neplatné období prodeje"),
                                (dict(nabyti="2026-10-01"), "neplatné období prodeje"),
                                (dict(bydlisteOd="2026-09-02"), "bydlisteOd nesmí být po dni prodeje"),
                                (dict(cena=None), "cena")):
            variant = sale(**fields)
            if fields.get("cena", 1) is None:
                del variant["ostatni"]["nemovitosti"][0]["cena"]
            self.assert_error(self.calculate({"varianty": [variant]}), 1, message)

    def test_derivatives(self):
        def trades(income, cost, **other):
            return {"ostatni": dict(other, derivaty={"prijmy": income, "vydaje": cost})}
        gain = trades(500000, 0, cpPrijmy=200000, cpNaklady=400000)
        loss = trades(150000, 160000)
        for year in range(2020, 2028):
            rows = self.table(gain, loss, trades(100, 100), trades(0.01, 0), trades(0, 0.01),
                              trades(100000, 300000, kryptoPrijmy=600000, kryptoNaklady=100000), {}, year=year)
            self.assertEqual(rows["dilci zaklad § 10"], ["500 000", "0", "0", "0,01", "0", "500 000", "0"])
            self.assertEqual(rows["derivaty: neuplatnene vydaje"], ["0", "10 000", "0", "0", "0,01", "200 000", "-"])
            self.assertEqual(rows["podat priznani § 38g"][1], "ano (prijmy nad limit)")
            self.assertEqual(rows["derivaty: zaklad § 10"][5], "0")
        small = trades(205700, 0)
        rows = self.table(small, dict(small, vybranoSrazkou=True))
        self.assertEqual(rows["predepsana dan § 38b"], ["0", "15"])
        rows = self.table(dict(loss, osvc={"zivnost": 800000}, pausalniRezim={"pasmo": 1}),
                          dict(gain, najem={"prijmy": 600000}))
        self.assertEqual(rows["pausalni: duvody § 7a"][0], "uhrn § 8 az 10")
        self.assertEqual(rows["zalohy § 38a: posledni znama povinnost"][1], "32 160")
        for bad, message in (({}, "prijmy je povinné"), ({"prijmy": 1}, "vydaje je povinné"),
                             ({"prijmy": -1, "vydaje": 1}, "musí být nezáporné"),
                             ({"prijmy": 1, "vydaje": 1.001}, "nejvýše na haléře")):
            self.assert_error(self.calculate({"varianty": [{"ostatni": {"derivaty": bad}}]}), 1, message)
        years = self.years_result({"rok": 2025, "varianta": gain}, {"rok": 2026, "zmeny": {}})
        self.assertNotIn("derivaty", years[1]["vstup"].get("ostatni", {}))
        self.input.write_text(json.dumps({"varianty": [loss, {}]}), encoding="utf-8")
        data = json.loads(invoke(MODEL_BIN, "--json", self.input).stdout)
        a, b = data["varianty"]
        self.assertIn("derivatives.scope", a["vyklady"])
        self.assertNotIn("derivatives.scope", b["vyklady"])
        self.assertIn("CzLaw.Zdp.Dpfo.DerivativeIncome.gain", data["pravidla"])

    def test_derivative_totals_and_loss(self):
        for year in (2025, 2026, 2027, 2028):
            estimate = {"odhad": dict(rustPrumerneMzdy=5, rustMinimalniMzdy=10)} if year == 2028 else {}
            variants = [dict(zamestnani=589000, ostatni=dict(derivaty=dict(prijmy=180000, vydaje=cost)),
                             drivejsiZtraty=[dict(rok=2024, zustatek=300000, uplatnit=300000)])
                        for cost in (120000, 80000)]
            self.input.write_text(json.dumps(dict(rok=year, varianty=variants, **estimate)))
            result = invoke(MODEL_BIN, "--data", self.input)
            self.assertEqual(result.returncode, 0, result.stderr)
            rows = json.loads(result.stdout)["varianty"]
            self.assertEqual([v["radky"]["ztrata 2024: pro dalsi rok"] for v in rows], ["240 000", "200 000"])
            self.assertEqual([v["castky"]["danPoBonusu"] for v in rows], [57510, 57510])

    def test_unknown_investment_keys(self):
        result = self.calculate({"varianty": [
            {"nazev": "A", "ostatni": {"futures": 500000, "cpPrijm": 200000}, "kapital": {"fond": 10}},
            {"zaklad": "A", "ostatni": {"futures": None}, "zapocetZahranicniDane": [{"kurz": 25}]},
        ]})
        self.assert_error(result, 1, "$.varianty[0].ostatni.futures: neznámý klíč")
        self.assertIn("$.varianty[0].ostatni.cpPrijm: neznámý klíč. Možná jste mysleli `cpPrijmy`.", result.stderr)
        self.assertIn("$.varianty[0].kapital.fond: neznámý klíč", result.stderr)
        self.assertIn("$.varianty[1].zapocetZahranicniDane[0].kurz: neznámý klíč", result.stderr)
        self.assertEqual(result.stderr.count("neznámý klíč"), 4)
        result = self.calculate({"nezname": 1, "odhad": {"nic": 1}, "varianty": [
            {"spoluprace": {"manzel": {"osobni": {"deti": [False, {"vek": 7}]}}}},
        ]})
        for path in ("$.nezname", "$.odhad.nic", "$.varianty[0].spoluprace.manzel.osobni.deti[1].vek"):
            self.assert_error(result, 1, f"{path}: neznámý klíč")

    def test_dividend_choice_threshold(self):
        for year, wage in ((2021, 35441), (2022, 38911), (2023, 40324), (2024, 43967), (2025, 46557), (2026, 48967), (2027, 51663)):
            limit = (48 if year <= 2023 else 36) * wage

            def tax(base):
                base = base // 100 * 100
                return (15 * base + 8 * max(0, base - limit) + 99) // 100

            for salary in (limit // 100 * 100 - 100000, limit // 100 * 100, limit // 100 * 100 + 100):
                for dividend in (100000, 100001, 100099):
                    with self.subTest(year=year, salary=salary, dividend=dividend):
                        source = dict(stat="A", prijem=dividend, dan=0, sazbaSmlouvy=15)
                        rows = self.table(
                            dict(zamestnani=salary, kapital=dict(ostatni=dividend),
                                 zapocetZahranicniDane=[dict(source, zaklad="obecny")]),
                            dict(zamestnani=salary, samostatnyZaklad=dict(zahranicniDividendy=dividend),
                                 zapocetZahranicniDane=[dict(source, zaklad="samostatny")]),
                            year=year, mode="zadne")
                        a, b = [int(x.replace(" ", "")) for x in rows["rocni dan minus narok na bonus"]]
                        self.assertEqual(b - a, tax(salary) + tax(dividend) - tax(salary + dividend))

    def test_foreign_tax_credit(self):
        """§ 38f odst. 2 a 8: prosty zapocet zahranicni dane v samostatnem i obecnem zakladu."""
        def item(tax, base="samostatny", state="US", income=100000, rate=15):
            return {"stat": state, "zaklad": base, "prijem": income, "dan": tax, "sazbaSmlouvy": rate}
        separate = {"zamestnani": 600000, "samostatnyZaklad": {"zahranicniDividendy": 100000}}
        general = {"zamestnani": 600000, "kapital": {"ostatni": 100000}}
        rows = self.table(dict(separate, zapocetZahranicniDane=[item(15000)]), dict(separate, zapocetZahranicniDane=[item(30000)]),
                          dict(general, zapocetZahranicniDane=[item(20000, "obecny", rate=25)]), separate, general,
                          dict(separate, zapocetZahranicniDane=[item(10000)]), mode="zadne")
        self.assertEqual(rows["zapocet § 38f: samostatny zaklad"], ["15 000", "15 000", "0", "-", "-", "10 000"])
        self.assertEqual(rows["zapocet § 38f: obecny zaklad"], ["0", "0", "15 000", "-", "-", "0"])
        self.assertEqual(rows["zapocet § 38f: nezapocteno"], ["0", "15 000", "5 000", "-", "-", "0"])
        # Mzda sama dava 59 160 Kc. Dividenda prida 15 000 Kc ceske dane, ktere zapocet snizi nejvyse na nulu.
        self.assertEqual(rows["rocni dan minus narok na bonus"], ["59 160", "59 160", "59 160", "74 160", "74 160", "64 160"])
        self.assertEqual(rows["dan § 16"][2], "105 000")
        # Zapocet se pocita za kazdy stat zvlast: strop jednoho statu nepokryje vyssi dan druheho.
        two = dict(separate, zapocetZahranicniDane=[item(9000, income=60000), item(4000, state="DE", income=40000, rate=10)])
        rows = self.table(two)
        self.assertEqual((rows["zapocet § 38f: samostatny zaklad"], rows["zapocet § 38f: nezapocteno"]), (["13 000"], ["0"]))
        capped = dict(separate, zapocetZahranicniDane=[item(12000, income=60000, rate=20), item(4000, state="DE", income=40000)])
        rows = self.table(capped)
        self.assertEqual((rows["zapocet § 38f: samostatny zaklad"], rows["zapocet § 38f: nezapocteno"]), (["13 000"], ["3 000"]))
        # Dan 52 500 Kc nejdriv snizi zapocet 30 000 Kc. Sleva na poplatnika se uplatni jen do zbytku a cele zvyhodneni je bonus.
        low = {"zamestnani": 150000, "kapital": {"ostatni": 200000}, "osobni": {"deti": [{"poradi": 1}]}}
        rows = self.table(dict(low, zapocetZahranicniDane=[item(30000, "obecny", income=200000)]), low, mode="zadne")
        self.assertEqual(rows["dan § 16"], ["52 500", "52 500"])
        self.assertEqual(rows["uplatnene slevy § 35ba"], ["22 500", "30 840"])
        self.assertEqual(rows["rocni dan minus narok na bonus"], ["-15 204", "6 456"])
        self.input.write_text(json.dumps({"varianty": [dict(separate, zapocetZahranicniDane=[item(15000)])]}), encoding="utf-8")
        data = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input], text=True, encoding="utf-8"))
        case, = data["varianty"]
        self.assertLessEqual({"foreign-credit.base", "foreign-credit.scope"}, set(case["vyklady"]))
        self.assertTrue(any("§ 38f odst. 8" in q["ustanoveni"] for q in data["pravidla"]["CzLaw.Zdp.Dpfo.foreignCredit"]))
        for variant, message in (
                (dict(separate, zapocetZahranicniDane=[item(1, income=100001)]), "příjmy v samostatném základu přesahují"),
                (dict(separate, zapocetZahranicniDane=[item(1), item(1)]), "stát US je v základu samostatny uveden dvakrát"),
                (dict(separate, zapocetZahranicniDane=[item(1, rate=101)]), "sazbaSmlouvy: očekávám 0 až 100 %"),
                (dict(separate, zapocetZahranicniDane=[item(1, base="jiny")]), "zaklad musí být obecny nebo samostatny"),
                ({"osvc": {"zivnost": 800000}, "pausalniRezim": {"pasmo": 1}, "zapocetZahranicniDane": [item(1, "obecny")]},
                 "zapocetZahranicniDane je určen pro běžný režim")):
            self.assert_error(self.calculate({"varianty": [variant]}), 1, message)

    def test_disability_months(self):
        """§ 35ba odst. 3: sleva jen za mesice, na jejichz pocatku narok trval."""
        half = list(range(7, 13))
        rows = self.table(*({"zamestnani": 600000, "osobni": p} for p in (
            {}, {"invalidita": "3"}, {"invalidita": "3", "mesiceInvalidity": half}, {"invalidita": "1-2", "mesiceInvalidity": []},
            {"ztpp": True, "mesiceZtpp": half})))
        tax = [int(x.replace(" ", "")) for x in rows["rocni dan minus narok na bonus"]]
        self.assertEqual([tax[0] - x for x in tax[1:]], [5040, 2520, 0, 8070])

    def test_advance_after_foreign_credit(self):
        general = dict(stat="A", prijem=400000, dan=80000, sazbaSmlouvy=20)
        separate = dict(stat="B", prijem=100000, dan=10000, sazbaSmlouvy=15, zaklad="samostatny")
        v = dict(zamestnani=200000, osvc={"zivnost": 1000000}, kapital={"ostatni": 400000},
                 zapocetZahranicniDane=[general])
        other = dict(v, ostatni={"prilezitostne": 100000}, samostatnyZaklad={"zahranicniDividendy": 100000})
        mixed = dict(general, prijem=500000, dan=100000, prijem10=100000, dan10=20000)
        only = dict(general, prijem=100000, dan=20000, prijem10=100000, dan10=20000)
        zero = dict(zamestnani=333333, kapital={"ostatni": 666667},
                    zapocetZahranicniDane=[dict(general, prijem=666667, dan=120000)])
        for mode in ("zadne", "formulare"):
            rows = self.table(v, dict(other, zapocetZahranicniDane=[mixed, separate]),
                              dict(other, zapocetZahranicniDane=[only, separate]), zero, year=2025, mode=mode)
            self.assertEqual(rows["zalohy § 38a: posledni znama povinnost"],
                             ["59 160", "59 160", "119 160", "19 160" if mode == "zadne" else "19 155"])
            self.assertEqual(rows["zalohy § 38a: pocet v dalsim obdobi"], ["2", "2", "2", "0"])
            self.assertEqual(rows["zalohy § 38a: vyse jedne zalohy"], ["11 900", "11 900", "23 900", "-"])
        for bad in (dict(mixed, prijem10=100001), dict(mixed, dan10=100001), dict(general, prijem10=1),
                    dict(separate, prijem10=100000, dan10=10000), dict(only, dan10=1)):
            self.assert_error(self.calculate({"varianty": [dict(other, zapocetZahranicniDane=[bad])]}), 1, "prijem10")

    def test_dividend_choice_2026(self):
        source = {"stat": "A", "prijem": 200000, "dan": 30000, "sazbaSmlouvy": 15}
        general = {"kapital": {"ostatni": 200000}}
        separate = {"samostatnyZaklad": {"zahranicniDividendy": 200000}}
        for mode in ("zadne", "formulare"):
            rows = self.table(
                dict(general, zamestnani=2400000, zapocetZahranicniDane=[source]),
                dict(separate, zamestnani=2400000, zapocetZahranicniDane=[dict(source, zaklad="samostatny")]),
                general, separate, year=2026, mode=mode)
            self.assertEqual(rows["rocni dan minus narok na bonus"], ["396 136", "380 136", "0", "30 000"])

    def test_treaty_limit_from_gross_income(self):
        """§ 38f odst. 3: smluvni strop se pocita z hrube castky, cesky strop z prijmu po vydajich."""
        loan = {"zamestnani": 600000, "kapital": {"zapujcky": [{"uroky": 100000, "zaplaceneUroky": 60000}]}}
        source = {"stat": "A", "prijem": 40000, "dan": 5000, "sazbaSmlouvy": 10}
        rows = self.table(*(dict(loan, zapocetZahranicniDane=[dict(source, **extra)]) for extra in (
            {}, {"hrubyPrijem": 100000}, {"hrubyPrijem": 100000, "dan": 10000})))
        self.assertEqual(rows["zapocet § 38f: obecny zaklad"], ["4 000", "5 000", "6 000"])

    def test_foreign_credit_amounts(self):
        source = {"stat": "A", "prijem": 10000.0, "dan": 1000.0, "sazbaSmlouvy": 12.25}
        for field in ("prijem", "dan", "prijem10", "dan10"):
            result = self.calculate({"varianty": [{"zapocetZahranicniDane": [dict(source, **{field: 10.4})]}]})
            self.assert_error(result, 1, f"$.varianty[0].zapocetZahranicniDane[0].{field} musí být nezáporné celé číslo")
            self.assertIn("doc/vstup/prijmy.md#částky-po-přepočtu-měny", result.stderr)
        rows = self.table(*({"kapital": {"ostatni": 10000}, "zapocetZahranicniDane": [dict(source, dan=tax)]}
                            for tax in (1000.0, 1001)))
        self.assertEqual(rows["zapocet § 38f: obecny zaklad"], ["1 000", "1 001"])

    def test_foreign_income_coverage(self):
        def credit(state, income):
            return {"stat": state, "prijem": income, "dan": 1000, "sazbaSmlouvy": 15}
        one = [credit("A", 600000)]
        both = [credit("A", 60000), credit("B", 40000)]
        for variant in ({"zamestnani": 600000, "zapocetZahranicniDane": one},
                        {"kapital": {"ostatni": 99999}, "zapocetZahranicniDane": both},
                        {"ostatni": {"cpPrijmy": 100000}, "zapocetZahranicniDane": both},
                        {"osvc": {"zivnost": 1000000}, "spoluprace": {"podilProcent": 50, "mesicu": 12},
                         "zapocetZahranicniDane": one}):
            self.assert_error(self.calculate({"varianty": [variant]}), 1, "příjmy v obecném základu přesahují")
        # Ztrata z podnikani snizi zaklad, ale nesnizi prijem z kapitalu.
        result = self.table({"osvc": {"zivnost": 10000, "vydaje": "skutecne", "skutecneVydaje": 50000},
                             "kapital": {"ostatni": 100000}, "zapocetZahranicniDane": both})
        self.assertEqual(result["zapocet § 38f: obecny zaklad"], ["2 000"])

    def test_obzp(self):
        def variant(state, employee=None):
            return {"najem": {"prijmy": 300000}, "obzp": {"trvalyPobyt": True,
                    "zamestnani": employee or [], "osvc": [], "stat": state}}
        rows = self.table(variant([]), variant([5]), variant([5], [2]), {"najem": {"prijmy": 300000}})
        self.assertEqual(rows["OBZP: rok"], ["36 288", "33 264", "30 240", "-"])
        self.assertEqual(rows["OBZP: mesic 5"], ["3 024", "0", "0", "-"])
        december = {"osvc": {"zivnost": 100000}, "pausalniRezim": {"pasmo": 1, "mesicu": 1},
                    "tok": {"prijato": 100000, "zaplaceno": 0}}
        coverage = {"trvalyPobyt": True, "zamestnani": [], "osvc": [12], "stat": []}
        rows = self.table(december, dict(december, obzp=coverage))
        self.assertEqual(rows["OBZP: rok"], ["-", "33 264"])
        self.assertEqual(rows["penezni tok pri radne uhrade stejneho pasma"], ["90 838", "57 574"])

    def test_health_advance_schedule(self):
        def variant(plan):
            return {"osvc": {"zivnost": 200000, "vydaje": "skutecne", "skutecneVydaje": 0},
                    "pojistne": {"zdravotniZalohy": plan}}
        rows = self.table(variant({"stat": list(range(1, 13)), "zaplaceno": 3000}),
                          variant({"zahajeni": True}), variant({"dosavadniZaloha": 4000,
                          "prehled": {"mesic": 4, "vymerovaciZaklad": 600000, "mesicuVykonu": 12}}))
        self.assertEqual(rows["zdravotni: soucet povinnych zaloh"][:2], ["0", "39 672"])
        self.assertEqual(rows["zdravotni: pojistne OSVC § 2"][0], "13 500")
        self.assertEqual(rows["zdravotni: doplatek/preplatek"], ["10 500", "-", "-"])
        self.assertEqual(rows["zdravotni: zaloha 3"], ["0", "3 306", "4 000"])
        self.assertEqual(rows["zdravotni: zaloha 4"][2], "6 750")

    def test_retirement_discount(self):
        def variant(n):
            return {"osvc": {"zivnost": 360000, "vydaje": "skutecne", "skutecneVydaje": 0},
                    "pojistne": {"duchodoveVedlejsiMesicu": 12, "starobniDuchodMesicu": n}}
        rows = self.table(variant(9), variant(0))
        self.assertEqual(rows["duchodove: pred slevou"], ["57 816", "57 816"])
        self.assertEqual(rows["duchodove: sleva § 14bb"], ["9 653", "0"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["48 163", "57 816"])

    def test_pension_at_business_start(self):
        def variant(start, previous=None):
            history = {"rok": start}
            if previous is not None:
                history["posledniPredchoziRok"] = previous
            return {"pojistne": {"duchodoveHlavniMesicu": 12, "zahajeniOsvc": history}}
        rows = self.table(variant(2024), variant(2023), variant(2026, 2006), variant(2026, 2005), variant(2026, 2021))
        self.assertEqual(rows["duchodove: minimalni zaklad § 5b"], ["146 904", "205 668", "205 668", "146 904", "205 668"])
        self.assertEqual(rows["duchodove: zprosteni zaloh za zahajeni § 14/9"], ["ne", "ne", "ano", "ano", "ne"])

    def test_mixed_pension_threshold_and_bases(self):
        months = {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6}
        def variant(base):
            business = {"zivnost": max(base, 0), "vydaje": "skutecne", "skutecneVydaje": max(-base, 0)}
            return {"osvc": business, "pojistne": months}

        bases = (117512, 117513, 117514, 240000, 500001, 10000000, -100)
        rows = self.table(*(variant(b) for b in bases))
        self.assertEqual(rows["duchodove: rozhodna castka § 10"], ["58 757"] * len(bases))
        self.assertEqual(rows["duchodove: prijem vedlejsi pro ucast § 10"][:3], ["58 756", "58 756,5", "58 757"])
        self.assertEqual(rows["duchodove: ucast na pojisteni § 10"],
                         ["jen hlavni"] * 2 + ["hlavni i vedlejsi"] * 4 + ["jen hlavni"])
        self.assertEqual(rows["duchodove: 55 % zakladu § 7"][:3], ["32 315,8", "32 316,075", "64 632,7"])
        self.assertEqual(rows["duchodove: vymerovaci zaklad § 5b"],
                         ["102 834", "102 834", "135 156", "168 834", "275 002", "2 350 416", "102 834"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"],
                         ["30 028", "30 028", "39 466", "49 300", "80 301", "686 322", "30 028"])

    def test_mixed_pension_excluded_months(self):
        business = {"zivnost": 99000, "vydaje": "skutecne", "skutecneVydaje": 0}
        months = {"duchodoveHlavniVykonMesicu": 6, "duchodoveVedlejsiVykonMesicu": 6,
                  "duchodoveHlavniMesicu": 4, "duchodoveVedlejsiMesicu": 5}
        def variant(main, secondary):
            counts = dict(months, duchodoveHlavniRozhodneMesicu=main, duchodoveRozhodneMesicu=secondary)
            return {"osvc": business, "pojistne": counts}

        rows = self.table(variant(6, 5), variant(4, 5), variant(4, 6))
        self.assertEqual(rows["duchodove: mesicu vykonu § 9"], ["6 + 6"] * 3)
        self.assertEqual(rows["duchodove: mesicu cinnosti § 5b"], ["4 + 5"] * 3)
        self.assertEqual(rows["duchodove: mesicu pro ucast § 10"], ["6 + 5", "4 + 5", "4 + 6"])
        self.assertEqual(rows["duchodove: prijem vedlejsi pro ucast § 10"], ["45 000", "55 000", "59 400"])
        self.assertEqual(rows["duchodove: danovy zaklad hlavni § 5b"], ["44 000"] * 3)
        self.assertEqual(rows["duchodove: danovy zaklad vedlejsi § 5b"], ["55 000"] * 3)
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["20 019", "28 852", "28 852"])

        # Vsechny vedlejsi mesice jsou vyloucene pro § 5b. Podle § 10 se zapocitaji obe pololeti.
        counts = dict(months, duchodoveHlavniMesicu=1, duchodoveVedlejsiMesicu=0,
                      duchodoveHlavniRozhodneMesicu=6, duchodoveRozhodneMesicu=6)
        rows = self.table({"osvc": dict(business, zivnost=100000), "pojistne": counts})
        self.assertEqual(rows["duchodove: ucast na pojisteni § 10"], ["jen hlavni"])
        self.assertEqual(rows["duchodove: vymerovaci zaklad § 5b"], ["55 000"])

        # Jen treti mesic je vedlejsi. Pomerny zaklad musi zustat presny i pri periodickem rozvoji.
        counts = {"duchodoveHlavniMesicu": 2, "duchodoveVedlejsiMesicu": 1}
        rows = self.table({"osvc": dict(business, zivnost=1), "pojistne": counts})
        self.assertEqual(rows["duchodove: danovy zaklad hlavni § 5b"], ["2/3"])
        self.assertEqual(rows["duchodove: prijem vedlejsi pro ucast § 10"], ["1/3"])

    def test_mixed_pension_month_validation(self):
        months = {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6}
        for changes, error in [
                ({"duchodoveVedlejsiMesicu": 7}, ": součet měsíců výkonu"),
                ({"duchodoveHlavniRozhodneMesicu": 7}, ": součet měsíců výkonu"),
                ({"duchodoveHlavniVykonMesicu": 5}, ".duchodoveHlavniVykonMesicu"),
                ({"duchodoveVedlejsiVykonMesicu": 6, "duchodoveRozhodneMesicu": 7}, ".duchodoveVedlejsiVykonMesicu"),
                ({"duchodoveHlavniRozhodneMesicu": 13}, ".duchodoveHlavniRozhodneMesicu")]:
            with self.subTest(changes=changes):
                result = self.calculate({"varianty": [{"pojistne": dict(months, **changes)}]})
                self.assert_error(result, 1, "$.varianty[0].pojistne" + error)

        # Oba druhy byly vykonavany, ale po vylouceni nema jeden z pomeru jmenovatel.
        excluded = {"duchodoveHlavniMesicu": 0, "duchodoveVedlejsiMesicu": 0,
                    "duchodoveHlavniVykonMesicu": 6, "duchodoveVedlejsiVykonMesicu": 6}
        for inputs in (dict(excluded, duchodoveRozhodneMesicu=5),
                       dict(excluded, duchodoveHlavniMesicu=3, duchodoveHlavniRozhodneMesicu=0)):
            self.assertEqual(self.table({"pojistne": inputs})["duchodove: danovy zaklad hlavni § 5b"], ["0"])
            result = self.calculate({"varianty": [{}, {"osvc": {"zivnost": 100}, "pojistne": inputs}]})
            self.assert_error(result, 1, "$.varianty[1].pojistne: nenulový dílčí základ")

    def test_pension_year_with_one_activity(self):
        business = {"zivnost": 500000}
        for key, other in (("duchodoveHlavniMesicu", "duchodoveVedlejsiMesicu"),
                           ("duchodoveVedlejsiMesicu", "duchodoveHlavniMesicu")):
            rows = self.table({"osvc": business, "pojistne": {key: 12}},
                              {"osvc": business, "pojistne": {key: 12, other: 0}})
            for label, (single, explicit_zero) in rows.items():
                if label.startswith("duchodove:"):
                    self.assertEqual(single, explicit_zero, label)

    def test_mixed_pension_after_flat_regime(self):
        ordinary = {"osvc": {"zivnost": 117514, "vydaje": "skutecne", "skutecneVydaje": 0}, "zamestnani": 100000,
                    "pojistne": {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6, "zdravotniMinimumMesicu": 12},
                    "tok": {"prijato": 217514, "zaplaceno": 0}}
        after = dict(ordinary, pausalniRezim={"pasmo": 1, "mesicu": 6, "zaplaceneZalohy":
                                              {"dan": 600, "zdravotni": 0, "duchodove": 34536}})
        rows = self.table(ordinary, after, dict(after, zamestnani=0))
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["39 466", "39 466", "-"])
        self.assertEqual(rows["vyporadani: doplatek/preplatek duchodove"], ["-", "4 930", "-"])
        self.assertEqual(rows["penezni tok po DPFO a pojistnem"][0], rows["penezni tok po DPFO a pojistnem"][1])

    def test_header_versions(self):
        """Hlavicka jmenuje posledni zneni zakonu ucinne v danem roce podle manifestu."""
        def day(version, year=True):
            y, m, d = map(int, version.split("-"))
            return f"{d}. {m}." + (f" {y}" if year else "")

        versions = act_versions(manifest())
        for year in range(2020, 2028):
            with self.subTest(year=year):
                tax, health, social, pension = (versions[f"sb-{act}"][year][-1]
                                                for act in ("1992-586", "1992-592", "1992-589", "1995-155"))
                both = (day(social) if social == pension else
                        f"{day(social, year=social[:4] != pension[:4])} a {day(pension)}")
                result = self.calculate({"rok": year, "varianty": [EXAMPLE_TRADE]})
                header = result.stdout.splitlines()[:3]
                for line, expected in zip(header, (day(tax), day(health), both)):
                    self.assertIn(f"znění od {expected})", line)

    def test_flat_regime(self):
        def flat(band, osvc, notified=None, **fields):
            regime = {"pasmo": band}
            if notified is not None:
                regime["oznamenePasmo"] = notified
            if "mesicu" in fields:
                regime["mesicu"] = fields.pop("mesicu")
            return dict(fields, osvc=osvc, pausalniRezim=regime)

        result = self.calculate({"varianty": [
            flat(1, {"zivnost": 1500000, "vydaje": "skutecne", "skutecneVydaje": 1000000},
                 tok={"prijato": 1500000, "zaplaceno": 1000000}),
            flat(1, {"zivnost": 1500001}, notified=2, tok={"prijato": 1500001, "zaplaceno": 1000000}),
            flat(2, {"zivnost": 1500000}),
            flat(3, {"remeslo": 1500000, "jine": 500000}, mesicu=6.0),
            flat(1, {"remeslo": 1499999, "jine": 500001}, notified=3),
            flat(1, {"zivnost": 800000}, zamestnani=100000, tok={"prijato": 900000, "zaplaceno": 0}),
            flat(1, {"zivnost": 800000}, najem={"prijmy": 50001}),
            flat(1, {"zivnost": 800000}, najem={"prijmy": 50000}, tok={"prijato": 850000, "zaplaceno": 0}),
            {"zamestnani": 600000, "tok": {"prijato": 600000, "zaplaceno": 0}}]})
        header = result.stdout.splitlines()
        self.assertIn("Zdravotní pojistné OSVČ", header[1])
        self.assertIn("Důchodové pojistné OSVČ", header[2])
        self.assertIn("§ 2a, § 7a a § 38lk zákona č. 586/1992 Sb.", header[3])
        rows = self.rows(result, 9)
        self.assertEqual(rows["dilci zaklad § 7"], ["-"] * 5 + ["320 000", "320 000", "-", "0"])
        self.assertEqual(rows["predepsana dan § 38b"], ["-"] * 5 + ["32 160", "22 410", "-", "59 160"])
        self.assertEqual(rows["pausalni: rozhodne prijmy § 2a/5"],
                         ["1 500 000", "1 500 001", "1 500 000", "2 000 000", "2 000 000"] + ["800 000"] * 3 + ["-"])
        self.assertEqual(rows["pausalni: pripustna pasma § 2a/5"], ["1, 2, 3", "2, 3", "1, 2, 3", "1, 2, 3", "3"]
                         + ["1, 2, 3"] * 3 + ["-"])
        self.assertEqual(rows["pausalni: zvolene pasmo § 2a/1"], ["1", "1", "2", "3"] + ["1"] * 4 + ["-"])
        self.assertEqual(rows["pausalni: mesicu v rezimu § 7a/6"], ["12"] * 3 + ["6"] + ["12"] * 4 + ["-"])
        self.assertEqual(rows["pausalni: mesicni zaloha § 38lk"], ["9 162", "9 162", "16 745", "27 139"]
                         + ["9 162"] * 4 + ["-"])
        self.assertEqual(rows["pausalni: uhrn zaloh § 38lk"], ["109 944", "109 944", "200 940", "162 834"]
                         + ["109 944"] * 4 + ["-"])
        self.assertEqual(rows["pausalni: dan rovna pausalni § 7a/1"],
                         ["ano"] * 5 + ["ne (pism. b)"] * 2 + ["ano", "-"])
        self.assertEqual(rows["pausalni: pasmo pausalni dane § 7a/6"], ["1", "2", "2", "3", "3", "-", "-", "1", "-"])
        self.assertEqual(rows["pausalni: pausalni dan § 7a/6"],
                         ["1 200", "59 556", "59 556", "55 920", "111 840", "-", "-", "1 200", "-"])
        self.assertEqual(rows["pausalni: duchodove pojistne § 5b/3"],
                         ["69 064", "98 288", "98 288", "75 161", "150 322", "-", "-", "69 064", "-"])
        self.assertEqual(rows["pausalni: zdravotni pojistne § 3a/5"],
                         ["39 664", "43 092", "43 092", "31 752", "63 504", "-", "-", "39 664", "-"])
        self.assertEqual(rows["pausalni: dan a pojistne za rok"],
                         ["109 928", "200 936", "200 936", "162 833", "325 666", "-", "-", "109 928", "-"])
        self.assertEqual(rows["pausalni: rozdil rocniho modelu proti zaloham"],
                         ["-16", "90 992", "-4", "-1", "215 722", "-", "-", "-16", "-"])
        self.assertEqual(rows["penezni tok po rocni DPFO"],
                         ["498 800", "440 445", "-", "-", "-", "867 840", "-", "848 800", "540 840"])
        self.assertEqual(rows["penezni tok po DPFO a pojistnem"],
                         ["390 072", "299 065", "-", "-", "-", "768 120", "-", "740 072", "-"])
        self.assertEqual(rows["pausalni: saldo pri radne uhrade stejneho pasma"],
                         ["0", "-", "0", "0", "-", "-", "-", "0", "-"])
        self.assertEqual(rows["penezni tok pri radne uhrade stejneho pasma"],
                         ["390 056", "-", "-", "-", "-", "-", "-", "740 056", "-"])

    def test_return_after_flat_regime(self):
        basic = {"pausalniRezim": {"pasmo": 1, "mesicu": 1}, "zamestnani": 134400,
                 "osobni": {"deti": [False]}, "tok": {"prijato": 134400, "zaplaceno": 0}}
        side = dict(basic, pojistne={"duchodoveVedlejsiMesicu": 1, "zdravotniMinimumMesicu": 0})
        paid = {"dan": 100, "duchodove": 5756, "zdravotni": 3306, "vyplaceneBonusy": 1200,
                "srazeneZalohy": 800, "ostatniDanoveZalohy": 600,
                "ostatniZdravotniZalohy": 100, "ostatniDuchodoveZalohy": 400}
        def credit(v, a):
            return dict(v, pausalniRezim=dict(v["pausalniRezim"], zaplaceneZalohy=a))
        rows = self.table(basic, side, credit(side, paid),
                          credit(side, {"dan": 0, "duchodove": 0, "zdravotni": 0}),
                          dict(credit(side, paid), zamestnani=0))
        self.assertEqual(rows["zdravotni: mesicu s minimem § 3a"], ["12"] * 4 + ["-"])
        self.assertEqual(rows["zdravotni: pojistne OSVC § 2"], ["39 664"] * 4 + ["-"])
        self.assertEqual(rows["duchodove: ucast na pojisteni § 10"], ["ano", "ne", "ne", "ne", "-"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["5 005", "0", "0", "0", "-"])
        self.assertEqual(rows["rocni narok na bonus"], ["15 204"] * 4 + ["-"])
        self.assertEqual(rows["z pausalnich zaloh: dan (r. 86)"], ["-", "-", "100", "0", "-"])
        self.assertEqual(rows["vyporadani: doplatek/preplatek DPFO"], ["-", "-", "-15 504", "-15 204", "-"])
        self.assertEqual(rows["vyporadani: doplatek/preplatek duchodove"], ["-", "-", "-6 156", "0", "-"])
        self.assertEqual(rows["vyporadani: doplatek/preplatek zdravotni"], ["-", "-", "36 258", "39 664", "-"])
        self.assertEqual(rows["penezni tok po DPFO a pojistnem"][1:4], ["109 940"] * 3)

    def test_interest_cap(self):
        def sale(**kw):
            item = {"nabyti": "2020-06-01", "prevod": "2025-06-02", "cena": 50000000, "nabyvaciCena": 10000000}
            return {"ostatni": {"podily": [dict(item, **kw)]}}
        early = sale(nabyti="2018-12-30", prevod="2024-12-30")
        self.assertEqual(self.table(early, year=2024)["podily: osvobozeno"], ["50 000 000"])
        self.assertEqual(self.table(early, year=2025)["dilci zaklad § 10"], ["8 000 000"])
        self.assertEqual(self.table(early, year=2026)["dilci zaklad § 10"], ["0"])
        rows = self.table(sale(prevod="2025-06-01"), sale(), sale(trzniHodnota2024=30000000),
                          sale(cena=40000000), sale(cena=5000, nabyvaciCena=1000, prevod="2025-06-01"), year=2025)
        self.assertEqual(rows["dilci zaklad § 10"], ["40 000 000", "8 000 000", "4 000 000", "0", "4 000"])
        self.assertEqual(self.table(sale(), year=2026)["podily: osvobozeno"], ["50 000 000"])
        for bad in (sale(cena=0), sale(prijato=50000001), sale(prevod="2026-01-01"),
                    sale(trzniHodnotaPriPrevodu=1), sale(prevod="2025-06-01", trzniHodnota2024=1),
                    sale(prevod="2025-06-01", prijato=1000)):
            self.assert_error(self.calculate({"rok": 2025, "varianty": [bad]}), 1, "podily")

    def test_crypto_annual_cap(self):
        def scenario(*pairs):
            return {"ostatni": {"kryptoCasovyTest": [{"prijmy": p, "naklady": c} for p, c in pairs]}}
        rows = self.table(scenario((50000000, 10000000)), scenario((40000000, 10000000)),
                          scenario((10000000, 4500000), (40000000, 5500000)))
        self.assertEqual(rows["dilci zaklad § 10"], ["8 000 000", "0", "8 000 000"])

    def test_crypto_aggregate_must_cover_taxable_transfers(self):
        def sale(total, short=0, *held):
            return {"ostatni": {"kryptoUhrn": total, "kryptoPrijmy": short,
                                "kryptoCasovyTest": [{"prijmy": n, "naklady": 0} for n in held]}}
        for year, tax in [(2026, "2 128 136"), (2027, "2 120 371")]:
            for bad in (sale(50000000), sale(50000000, 0, 40000000), sale(50000000, 9999999, 1),
                        {"ostatni": {"kryptoCasovyTest": [{"prijmy": 50000000}]}}):
                self.assert_error(self.calculate({"rok": year, "varianty": [bad]}), 1, "kryptoCasovyTest")
            rows = self.table(sale(40000000), sale(50000000, 10000000), sale(50000000, 0, 50000000),
                              sale(50000000, 1000000, 20000000, 29000000), year=year)
            self.assertEqual(rows["dilci zaklad § 10"], ["0"] + ["10 000 000"] * 3)
            self.assertEqual(rows["predepsana dan § 38b"], ["0"] + [tax] * 3)
            self.assertTrue(rows["podat priznani § 38g"][2].startswith("ano"))
        self.assert_error(self.calculate({"rok": 2025, "varianty": [sale(40000000)]}), 1, "kryptoCasovyTest")

    def test_dated_share_sales(self):
        def sale(day, amount, purchase=80000):
            return {"nabyti": "2023-03-16", "prevod": "2026-03-" + day, "trzba": amount, "porizovaciCena": purchase}
        def scenario(*sales):
            return {"ostatni": {"akcie": sales}}
        long_sale, short = sale("17", 90000), sale("16", 20000, 12000)
        rows = self.table(scenario(sale("16", 100001)), scenario(sale("17", 100001)), scenario(sale("16", 100000)),
                          scenario(long_sale, short), scenario(short, long_sale),
                          scenario(sale("16", 50000, 40000), sale("16", 50000.01, 40000)))
        self.assertEqual(rows["dilci zaklad § 10"], ["20 001", "0", "0", "8 000", "8 000", "20 000,01"])

    def test_securities_exact_cents(self):
        def sale(receipts):
            return {"ostatni": {"cpPrijmy": receipts, "cpNaklady": 80000}}
        rows = self.table(sale(100000), sale(100000.01), dict(sale(100000.01), pausalniRezim={"pasmo": 1}))
        self.assertEqual(rows["dilci zaklad § 10"], ["0", "20 000,01", "20 000,01"])
        self.assertEqual(rows["pausalni: duvody § 7a"][-1], "uhrn § 8 az 10")

    def test_prior_losses(self):
        def scenario(y, waived=False):
            return {"zamestnani": 600000, "osvc": {"zivnost": 50000, "vydaje": "skutecne", "skutecneVydaje": 0},
                    "drivejsiZtraty": [{"rok": y, "zustatek": 80000, "uplatnit": 80000, "vzdani": waived}]}
        rows = self.table(scenario(2025), scenario(2021), scenario(2020), scenario(2025, True))
        self.assertEqual(rows["ztrata 2025: uplatneno"], ["50 000", "-", "-", "0"])
        self.assertEqual(rows["ztrata 2025: pro dalsi rok"], ["30 000", "-", "-", "0"])
        self.assertEqual(rows["ztrata 2021: pro dalsi rok"][1], "0")
        self.assertEqual(rows["predepsana dan § 38b"], ["59 160", "59 160", "66 660", "66 660"])

    def test_spouse_cooperation(self):
        def joint(share, months, **extra):
            return dict(osvc={"zivnost": 1200000, "vydaje": "skutecne", "skutecneVydaje": 600000},
                        spoluprace={"podilProcent": share, "mesicu": months}, **extra)
        def pair(share, months):
            return self.rows(self.calculate({"varianty": [joint(share, months)]}), 2)
        self.assertEqual(pair(45, 6)["dilci zaklad § 7"], ["330 000", "270 000"])
        self.assertEqual(pair(50, 12)["dilci zaklad § 7"], ["300 000", "300 000"])
        fractional = joint(50, 12)
        fractional["osvc"].update(zivnost=101, skutecneVydaje=0)
        rows = self.rows(self.calculate({"varianty": [fractional]}), 2)
        self.assertEqual(rows["dilci zaklad § 7"], ["50,5", "50,5"])
        # Vydajovy strop se posuzuje z puvodni cinnosti pred rozdelenim.
        capped = {"osvc": {"zivnost": 2400000},
                  "spoluprace": {"podilProcent": 40, "mesicu": 12}}
        rows = self.rows(self.calculate({"varianty": [capped]}), 2)
        self.assertEqual(rows["dilci zaklad § 7"], ["720 000", "480 000"])
        for variant, reason in [(joint(50, 6), "limit za měsíce"), (joint(51, 12), "podíl mimo"),
                                (joint(45, 6, osobni={"manzelSDitetemDo3": True}), "sleva na manžela"),
                                (joint(45, 6, pausalniRezim={"pasmo": 1}), "paušální dani")]:
            self.assert_error(self.calculate({"varianty": [variant]}), 1, reason)

    def test_received_gifts(self):
        def gift(donor, value, exemption="zadne"):
            return {"darce": donor, "castka": value, "prilezitostny": True, "osvobozeni": exemption}
        def scenario(*gifts):
            return {"ostatni": {"prijateDary": gifts}}
        a = gift(1, 30000)
        taxable = scenario(a, gift(1, 20001))
        rows = self.table(scenario(a, gift(1, 20000)), taxable, scenario(a, gift(2, 20001)),
                          scenario(gift(1, 80000, "pribuzny")), dict(taxable, pausalniRezim={"pasmo": 1}))
        self.assertEqual(rows["dilci zaklad § 10"], ["0", "50 001", "0", "0", "50 001"])
        self.assertEqual(rows["pausalni: dan rovna pausalni § 7a/1"][-1], "ne (pism. b)")

    def test_family_claim_months(self):
        def family(first):
            return {"zamestnani": 600000, "osobni": {"manzelSDitetemDo3": True,
                    "mesiceManzela": list(range(first, 13)), "deti": [{"poradi": 1, "mesice": list(range(7, 13))}]}}
        rows = self.table(family(8), family(7))
        self.assertEqual(rows["narok na zvyhodneni § 35c"], ["7 602", "7 602"])
        self.assertEqual(rows["narok na slevy § 35ba"], ["41 190", "43 260"])
        self.assertEqual(rows["sleva na manzela § 35bb"], ["10 350", "12 420"])

    def test_filing_duty(self):
        wage = {"zamestnani": 600000}
        confirmed = dict(wage, priznani={"soubezniPlatci": False, "prohlaseniUVsech": True})
        rows = self.table(wage, dict(confirmed, najem={"prijmy": 20000}), dict(confirmed, najem={"prijmy": 20001}),
                          {"osvc": {"zivnost": 1000, "vydaje": "skutecne", "skutecneVydaje": 1001}},
                          dict(wage, priznani={"soubezniPlatci": True}), dict(wage, priznani={"soubezniPlatci": False}))
        self.assertEqual(rows["podat priznani § 38g"], ["chybi soubeh platcu", "ne (vyjimka zamestnance)",
                         "ano (dalsi prijmy)", "ano (danova ztrata)", "ano (soubeh platcu)", "chybi prohlaseni"])

    def test_late_declaration(self):
        """§ 38k odst. 7: prohlaseni podepsane do 15. unora zaklada vyjimku i pro drivejsi mesice."""
        months = range(1, 13)
        wages = {"mzdyPoMesicich": [dict(mesic=m, hrubaMzda=30000, prohlaseni=m > 3) for m in months]}
        jobs = {"prace": dict(osoba=1, vztahy=[
            dict(platce=1, vztah=1, mesic=m, druh="pomer", sjednano=30000, castka=30000, prohlaseni=m > 3,
                 slevy=m > 3) for m in months])}
        late = {"priznani": {"prohlaseniUVsech": True}}
        for year in (2020, 2026, 2027):
            for work in (wages, jobs):
                with self.subTest(year=year, work=list(work)):
                    rows = self.table(work, {**work, **late}, year=year)
                    self.assertEqual(rows["podat priznani § 38g"], ["ano (bez prohlaseni)", "ne (vyjimka zamestnance)"])
                    self.assertEqual(*rows["mzda 1: zaloha po slevach"])
        signed = {"prace": dict(osoba=1, vztahy=[dict(jobs["prace"]["vztahy"][11])])}
        self.assert_error(self.calculate({"varianty": [dict(signed, priznani={"prohlaseniUVsech": False})]}), 1,
                          "pracovními vztahy")

    def test_payroll_by_payer(self):
        def job(payer, contract=1, **fields):
            return dict({"platce": payer, "vztah": contract, "mesic": 1, "druh": "pomer", "sjednano": 30000,
                         "castka": 30000, "prohlaseni": True}, **fields)

        def work(*jobs, **options):
            return {"prace": dict(osoba=1, vztahy=jobs, **options)}

        a, b = job(1, slevy=True), job(2)
        old = {"mzdyPoMesicich": [{"mesic": 1, "hrubaMzda": 60000}]}
        rows = self.table(old, work(a, job(1, 2)), work(a, dict(b, prohlaseni=False)),
                          work(dict(a, do=15), dict(b, od=16)))
        for key in ("mzda 1: zaloha po slevach", "mzdy: uhrn cistych mezd", "mzdy: naklad zamestnavatele"):
            self.assertEqual(rows[key][0], rows[key][1])
        self.assertEqual(rows["podat priznani § 38g"][2:], ["ano (soubeh platcu)", "ne (vyjimka zamestnance)"])
        for bad in [work(a, b), work(dict(a, do=15), dict(b, od=16, slevy=True))]:
            self.assert_error(self.calculate({"varianty": [bad]}), 1, "prohlášení")
        parts = [{"druh": k, "castka": v, "doklad": "podklad"} for k, v in
                 [("mzda", 30000), ("odstupne", 20000), ("zdravi", 48967), ("sporeni", 50000),
                  ("nepenezni", 100), ("odmena", 1500)]]
        parts.append({"druh": "nemoc", "castka": 2000, "doklad": "náhrada", "narok": 1900})
        first = dict(a, slozky=parts)
        del first["castka"]
        late = dict(first, mesic=2, poSkonceni=1, slevy=False, slozky=[dict(parts[2], castka=1)])
        case = self.payroll(work(late, first))
        first_pay, second = case["vyplaty"]
        self.assertEqual([first_pay[k] for k in ("zdanitelne", "socialniZaklad", "zdravotniZaklad", "penezni")],
                         [51700, 31700, 31700, 53500])
        self.assertEqual([second[k] for k in ("zdanitelne", "penezni", "spolecneMinimum")], [1, 0, 0])
        parts[0]["druh"] = "neznama"
        self.assert_error(self.calculate({"varianty": [work(first)]}), 1, "neznámá složka")

    def payroll(self, variant, year=2026):
        self.input.write_text(json.dumps({"rok": year, "varianty": [variant]}))
        return json.loads(subprocess.check_output([MODEL_BIN, "--data", self.input]))["varianty"][0]["prace"]

    def test_2021_children(self):
        def wages(count):
            person = dict(deti=[False] * count)
            return dict(mzdyPoMesicich=[dict(mesic=m, hrubaMzda=10000, osobni=person) for m in range(1, 13)],
                        osobni=person)

        rows = self.table(wages(3), wages(4), year=2021)
        for month in (1, 7, 8, 12):
            self.assertEqual(rows[f"mzda {month}: bonus na dite"], ["4 901", "5 025"])
        self.assertEqual(rows["rocni narok na bonus"], ["65 364", "93 204"])
        self.assertEqual(rows["narok na slevy § 35ba"], ["27 840", "27 840"])
        rules = self.form_receipt(wages(3), rok=2021)["pravidla"]
        for name in ("earlierSecond", "earlierThird", "earlierMonthlyMaximum", "creditTaxpayer2021"):
            self.assertIn("CzLaw.Zdp.Dpfo." + name, rules)
        self.assertEqual(self.table(wages(3), year=2022)["mzda 1: bonus na dite"], ["5 447"])

    def test_2020_wage(self):
        pay = dict(zamestnani=2100000, priznani=dict(soubezniPlatci=False, prohlaseniUVsech=True))
        loss = dict(pay, osvc=dict(zivnost=0, vydaje="skutecne", skutecneVydaje=427920))
        mort = dict(zamestnani=500000, odpocty=dict(uroky=320000))
        kids = dict(zamestnani=120000, osobni=dict(deti=[False] * 5))
        rows = self.table(pay, loss, mort, kids, dict(pay, povinnePojistne=603700), year=2020, mode="zadne")
        self.assertEqual(rows["povinne pojistne § 6/12"], ["603 676", "603 676", "169 000", "40 560", "603 700"])
        self.assertEqual(rows["dilci zaklad § 6"][:2], ["2 703 676"] * 2)
        self.assertEqual(rows["dan § 16"][:2], ["405 540"] * 2)
        self.assertEqual(rows["solidarni zvyseni § 16a"], ["29 954,4", "0", "0", "0", "29 954,4"])
        self.assertEqual(rows["dan vcetne solidarniho zvyseni"][:2], ["435 495", "405 540"])
        self.assertEqual(rows["podat priznani § 38g"][0], "ano (solidarni zvyseni)")
        self.assertEqual(rows["nezdanitelne casti § 15"][2], "300 000")
        self.assertEqual(rows["rocni narok na bonus"][3], "60 300")
        receipt = self.form_receipt(pay, mort, kids, rok=2020)
        boundary = next(b for b in receipt["varianty"][1]["hranice"] if b["id"] == "urokyStare")
        self.assertEqual((boundary["pole"], boundary["ustanoveni"]), (["odpocty.uroky"], "§ 15 odst. 4"))
        rules = receipt["pravidla"]
        for rule in ("legacyMortgageCap", "annualBonusMaximum", "solidarity", "creditTaxpayer2020"):
            self.assertIn("CzLaw.Zdp.Dpfo." + rule, rules)
        self.assertNotIn("CzLaw.Zdp.Dpfo.mortgageInterestCap", rules)
        def wage(n, **person):
            return dict(mzdyPoMesicich=[dict(mesic=1, hrubaMzda=n, osobni=person)])
        rows = self.table(wage(140000), wage(10000, deti=[False] * 5), year=2020)
        self.assertEqual(rows["mzda 1: naklad zamestnavatele"][0], "187 320")
        self.assertEqual(rows["mzda 1: zaloha pred slevami"][0], "28 157")
        self.assertEqual(rows["mzda 1: bonus na dite"][1], "5 025")

    def test_2020_relief(self):
        schedule = dict(duchodoveHlavniMesicu=12, zdravotniZalohy=dict(dosavadniZaloha=0, zaplaceno=14112),
                        duchodoveZalohy=dict(dosavadniZaloha=2544, zaplaceno=15264))
        year = dict(osvc=dict(zivnost=10000), pojistne=schedule)
        rows = self.table(year, year=2020)
        for key, amount in [("zdravotni", "2 352"), ("duchodove", "2 544")]:
            self.assertEqual([rows[f"{key}: zaloha {i}"][0] for i in range(1, 13)],
                             [amount] * 2 + ["0"] * 6 + [amount] * 4)
        self.assertEqual(rows["zdravotni: zapoctene zalohy § 28c"], ["14 112"])
        self.assertEqual(rows["zdravotni: pojistne OSVC § 2"], ["28 217"])
        self.assertEqual(rows["zdravotni: doplatek/preplatek"], ["-7"])
        self.assertEqual(rows["duchodove: pred snizenim"], ["30 517"])
        self.assertEqual(rows["duchodove: snizeni za brezen az srpen"], ["15 264"])
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["15 253"])
        self.assertEqual(rows["duchodove: doplatek/preplatek"], ["-11"])
        receipt = self.form_receipt(year, rok=2020)
        costs = receipt["varianty"][0]["castky"]
        self.assertEqual((costs["zdravotni"], costs["duchodove"], costs["odvody"]), (14105, 15253, 29358))
        rules = receipt["pravidla"]
        self.assertIn("CzLaw.SocialniPojistne.Osvc.pandemicReduction", rules)
        self.assertIn("CzLaw.ZdravotniPojistne.Osvc.creditedAdvance", rules)
        mixed = dict(duchodoveHlavniMesicu=6, duchodoveVedlejsiMesicu=6, ulevaHlavniMesicu=2,
                     ulevaVedlejsiMesicu=4, zdravotniMinimumMesicu=7, ulevaZdravotniMesicu=3)
        rows = self.table(dict(year, pojistne=mixed), year=2020)
        self.assertEqual(rows["duchodove: snizeni za brezen az srpen"], ["9 160"])
        self.assertEqual(rows["zdravotni: zapoctene zalohy § 28c"], ["7 056"])

    def test_2020_relief_after_excluding_full_months_of_sickness(self):
        insurance = dict(duchodoveHlavniVykonMesicu=12, duchodoveHlavniMesicu=10)
        variants = [dict(pojistne=dict(insurance, ulevaHlavniMesicu=n)) for n in (4, 6)]
        rows = self.table(*variants, year=2020)
        self.assertEqual(rows["duchodove: snizeni za brezen az srpen"], ["10 176", "15 264"])
        self.assert_error(self.calculate(dict(rok=2020, varianty=[dict(pojistne=insurance)])), 1, "ulevaHlavniMesicu")
        for key in ("Hlavni", "Vedlejsi"):
            months = {f"duchodove{key}VykonMesicu": 6, f"duchodove{key}Mesicu": 4, f"uleva{key}Mesicu": 5}
            self.assert_error(self.calculate(dict(rok=2020, varianty=[dict(pojistne=months)])), 1, "neodpovídá")

    def test_2020_validation(self):
        for year, variant, detail in [
            (2020, dict(pausalniRezim=dict(pasmo=1)), "od roku 2021"),
            (2020, dict(samostatnyZaklad={}), "od roku 2021"),
            (2020, dict(pojistne=dict(duchodoveHlavniMesicu=7)), "ulevaHlavniMesicu"),
            (2020, dict(pojistne=dict(zdravotniMinimumMesicu=8, ulevaZdravotniMesicu=1)), "neodpovídá"),
            (2020, dict(pojistne=dict(duchodoveHlavniMesicu=6, duchodoveVedlejsiMesicu=6,
                                     ulevaHlavniMesicu=5, ulevaVedlejsiMesicu=2)), "překrývají"),
            (2021, dict(zamestnani=100000, povinnePojistne=33800), "povinnePojistne"),
            (2021, dict(pojistne=dict(duchodoveHlavniMesicu=12, ulevaHlavniMesicu=6)), "ulevaHlavniMesicu"),
        ]:
            self.assert_error(self.calculate(dict(rok=year, varianty=[variant])), 1, detail)

    def test_earlier_filing(self):
        for year in [2020, 2021, 2022]:
            employee = dict(zamestnani=300000, priznani=dict(soubezniPlatci=False, prohlaseniUVsech=True))
            rows = self.table(*[dict(kapital=dict(ostatni=x)) for x in (15000, 15001)],
                              *[dict(employee, kapital=dict(ostatni=x)) for x in (6000, 6001)], year=year)
            self.assertEqual([x.split()[0] for x in rows["podat priznani § 38g"]], ["ne", "ano", "ne", "ano"])

    def test_single_flat(self):
        def variant(income=1000000, other=0, interest=0, **extra):
            return dict(osvc=dict(zivnost=income), pausalniRezim=dict(pasmo=1, **extra),
                        kapital=dict(ostatni=other, urokyPodnikatelskehoUctu=interest))

        for year, monthly in [(2021, "5 469"), (2022, "5 994")]:
            cases = [variant(other=15000), variant(other=15001), variant(interest=1), variant(1000001)]
            rows = self.table(*cases, year=year)
            self.assertEqual(rows["pausalni: mesicni zaloha § 38lk"], [monthly] * 4)
            self.assertEqual(rows["pausalni: dan rovna pausalni § 7a/1"], ["ano"] + ["ne (pism. a)"] * 3)
            self.assertFalse(any("§ 38ldb" in k for k in rows))
            receipt = self.form_receipt(*cases, rok=year)
            self.assertIn("CzLaw.Zdp.PausalniRezim.earlierOtherLimit", receipt["pravidla"])
            for invalid in [dict(pasmo=2), dict(pasmo=1, oznamenePasmo=1)]:
                bad = dict(variant(), pausalniRezim=invalid)
                self.assert_error(self.calculate(dict(rok=year, varianty=[bad])), 1, "pasmo 1")

    def test_2023_relief(self):
        personal = dict(manzel=True, prijemManzela=68000, student=True, mesiceStudia=[1, 2, 3, 4, 5, 6],
                        skolkovne=[20000, 3000])
        v = dict(zamestnani=2100000, osobni=personal, odpocty=dict(penze=60000, zivotniPojisteni=15000))
        no_claim = dict(v, osobni=dict(personal, prijemManzela=68001, student=False))
        del no_claim["osobni"]["mesiceStudia"]
        rows = self.table(v, no_claim, year=2023)
        self.assertEqual(rows["sleva na studenta § 35ba"], ["2 010", "0"])
        self.assertEqual(rows["skolkovne § 35bb"], ["20 300"] * 2)
        self.assertEqual(rows["sleva na manzela § 35ba"], ["24 840", "0"])
        self.assertEqual(rows["nezdanitelne casti § 15"], ["39 000"] * 2)
        self.assertEqual(rows["narok na slevy § 35ba"], ["77 990", "51 140"])
        receipt = self.form_receipt(v, rok=2023)
        limits = {r["id"]: r["mez"] for r in receipt["varianty"][0]["hranice"]}
        self.assertEqual([limits[k] for k in ("vyssiSazba", "skolkovne1", "penze", "zivotniPojisteni")],
                         [1935552, 17300, 24000, 24000])
        for key in ["creditStudent", "preschoolCredit", "individualSavingsCap"]:
            self.assertIn("CzLaw.Zdp.Dpfo." + key, receipt["pravidla"])
        for year, bad, error in [
                (2019, {}, "nepodporované období"), (2024, v, "2023"),
                (2024, dict(osobni=dict(student=True)), "2023"),
                (2023, dict(osobni=dict(mesiceStudia=[1])), "student"),
                (2023, dict(osobni=dict(student=True, mesiceStudia=[2, 2])), "mesiceStudia"),
                (2023, dict(osobni=dict(manzel=True, manzelSDitetemDo3=True)), "jeden příznak"),
                (2023, dict(odpocty=dict(sporeni=0)), "penze")]:
            self.assert_error(self.calculate(dict(rok=year, varianty=[bad])), 1, error)

    def test_2027_credits(self):
        """Student, skolkovne ve vice domacnostech a evidence trzeb vcetne hranic, na kterych sleva zacina a prestava rust."""
        def business(base, **fields):
            return dict(osvc=dict(zivnost=base, vydaje="skutecne", skutecneVydaje=0, **fields))
        first = [business(base, prvniEvidenceTrzeb=True) for base in (205600, 205607, 238933, 238934)]
        rows = self.table(*first, business(300000), dict(first[3], zamestnani=600000), year=2027)
        self.assertEqual(rows["sleva na evidenci trzeb § 35be"], ["0", "1", "4 999", "5 000", "0", "5 000"])
        self.assertEqual(rows["narok na slevy § 35ba"], ["30 840", "30 841", "35 839", "35 840", "30 840", "35 840"])
        self.assertFalse({"sleva na studenta § 35bc", "skolkovne § 35bd"} & set(rows))
        places = [30000, dict(vydaje=20000, pocetDomacnosti=2), dict(vydaje=20000, dohodnuteMaximum=17430), dict(vydaje=8000)]
        family = dict(zamestnani=1000000, osobni=dict(student=True, mesiceStudia=[1, 2, 3, 4], skolkovne=places))
        rows = self.table(family, dict(zamestnani=1000000), year=2027)
        self.assertEqual(rows["sleva na studenta § 35bc"], ["1 340", "0"])
        self.assertEqual(rows["skolkovne § 35bd"], ["62 780", "0"])
        self.assertNotIn("sleva na evidenci trzeb § 35be", rows)
        receipt = self.form_receipt(dict(family, **first[3]), rok=2027)
        limits = {b["id"]: (b["mez"], b["ustanoveni"], b["pole"]) for b in receipt["varianty"][0]["hranice"] if b["id"].startswith("skolkovne")}
        self.assertEqual(limits, {
            "skolkovne1": (24900, "§ 35bd odst. 1", ["osobni.skolkovne[0]"]),
            "skolkovne2": (12450, "§ 35bd odst. 2", ["osobni.skolkovne[1].vydaje"]),
            "skolkovne3": (17430, "§ 35bd odst. 2", ["osobni.skolkovne[2].vydaje"]),
            "skolkovne4": (24900, "§ 35bd odst. 1", ["osobni.skolkovne[3].vydaje"])})
        for key in ["studentCredit", "preschoolMaximum", "salesRegistrationCredit"]:
            self.assertIn("CzLaw.Zdp.Dpfo." + key, receipt["pravidla"])
        wages = [dict(mzdyPoMesicich=[dict(mesic=1, hrubaMzda=30000, osobni=dict(student=flag))]) for flag in (False, True)]
        self.assertEqual(self.table(*wages, year=2027)["mzda 1: zaloha po slevach"], ["1 930", "1 595"])

    def test_first_registration_is_not_carried_over(self):
        """Slevu lze uplatnit jen v prvnim roce, priznak proto dalsi rok nezdedi. Skolkovne a studium ano."""
        first = dict(osvc=dict(zivnost=900000, prvniEvidenceTrzeb=True), osobni=dict(student=True, skolkovne=[10000]))
        years = self.years_result({"rok": 2027, "varianta": first}, {"rok": 2028, "zmeny": {}, "odhad": {"rustPrumerneMzdy": 0, "rustMinimalniMzdy": 0}})
        # 54 000 Kc pred slevami, z toho zakladni sleva 30 840, student 4 020, skolkovne 10 000 a jen poprve evidence 5 000 Kc.
        self.assertEqual([year["castky"]["danPoBonusu"] for year in years], [4140, 9140])

    def test_2023_other(self):
        def scenario(income, gift):
            return dict(ostatni=dict(prilezitostne=income,
                        prijateDary=[dict(darce=1, castka=n, prilezitostny=True) for n in (10000, gift)]))
        variants = [scenario(30000, 5000), scenario(30001, 5000), scenario(30000, 5001),
                    dict(ostatni=dict(kryptoPrijmy=90000, kryptoNaklady=10000))]
        self.assertEqual(self.table(*variants, year=2023)["dilci zaklad § 10"], ["0", "30 001", "15 001", "80 000"])
        self.assertEqual(self.table(*variants, year=2024)["dilci zaklad § 10"], ["0", "0", "0", "80 000"])
        for year, letter in [(2023, "w"), (2024, "t")]:
            securities = self.form_receipt(dict(ostatni=dict(cpPrijmy=100000)), rok=year)
            boundary = next(b for b in securities["varianty"][0]["hranice"] if b["id"] == "cennePapiry")
            self.assertEqual(boundary["ustanoveni"], f"§ 4 odst. 1 písm. {letter})")
        receipt = self.form_receipt(dict(zamestnani=1000000, odpocty=dict(dary=400000)), rok=2023)
        self.assertEqual(receipt["varianty"][0]["radky"]["nezdanitelne casti § 15"], 300000)
        sources = {q["zneni"] for q in receipt["pravidla"]["CzLaw.Zdp.Dpfo.Params.giftMaxPct"]}
        self.assertIn("sb-2023-349_2024-01-01", sources)

    def test_2023_payroll(self):
        def wage(n, **person):
            return dict(mzdyPoMesicich=[dict(mesic=1, hrubaMzda=n, osobni=person)])
        rows = self.table(wage(161200), wage(161300, student=True), wage(8649, deti=[False]),
                          wage(8650, deti=[False]), year=2023)
        self.assertEqual(rows["mzda 1: zaloha po slevach"][:2], ["21 610", "21 291"])
        self.assertEqual(rows["mzda 1: socialni zamestnance"][:2], ["10 478", "10 485"])
        self.assertEqual(rows["mzda 1: bonus na dite"][2:], ["0", "1 267"])
        jobs = [dict(mesic=i, platce=1, vztah=1, druh="pomer", sjednano=30000, prohlaseni=False,
                     slozky=[dict(druh=k, castka=n, doklad="potvrzení")])
                for i, (k, n) in enumerate([("zdravi", 60000), ("rekreace", 20000), ("rekreace", 1)], 1)]
        pay = self.payroll({"prace": {"osoba": 1, "vztahy": jobs}}, 2023)
        self.assertEqual([m["zdanitelne"] for m in pay["vyplaty"]], [0, 0, 1])

    def test_2023_pension(self):
        v = dict(osvc=dict(zivnost=241942), pojistne=dict(duchodoveVedlejsiMesicu=12))
        corrected, = self.form_receipt(v, rok=2023)["varianty"]
        clean, = self.form_receipt(v, rok=2023, korekce="zadne")["varianty"]
        self.assertEqual((clean["castky"]["duchodove"], corrected["castky"]["duchodove"]), (0, 14132))
        self.assertEqual(corrected["korekce"][0]["doklad"], "validation/formulare/dpfdp6-prilohy.json")
        for prior, base, expected in [(2841, 600000, [2841] * 4 + [7300] * 8), (7000, 120000, [7000] * 3 + [2944] * 9)]:
            plan = dict(dosavadniZaloha=prior, prehled=dict(mesic=4, danovyZaklad=base, mesicuVykonu=12))
            amounts = self.table(dict(pojistne=dict(duchodoveHlavniMesicu=12, duchodoveZalohy=plan)), year=2023)
            self.assertEqual([amount(amounts[f"duchodove: zaloha {m}"][0]) for m in range(1, 13)], expected)

    def test_2024_payroll(self):
        def job(kind, payer, month, value):
            return dict(mesic=month, platce=payer, vztah=payer, druh="pomer", sjednano=30000, prohlaseni=False,
                        slozky=[dict(druh=kind, castka=value, doklad="potvrzení")])

        rows = [job("rekreace", 1, 2, 10000), job("zdravi", 1, 1, 12000), job("zdravi", 2, 3, 12000)]
        for year, values in ((2024, [0, 17, 0]), (2025, [0, 0, 0])):
            payments = self.payroll({"prace": {"osoba": 1, "vztahy": rows}}, year)["vyplaty"]
            self.assertEqual([p["zdanitelne"] for p in payments], values)
        dpp = dict(mesic=1, platce=1, odmeny=[5000])
        same = dict(dpp=[dict(dpp, odmeny=[5000, 5001])])
        split = dict(dpp=[dpp, dict(dpp, platce=2, odmeny=[5001])])
        signed = dict(dpp=[dict(dpp, prohlaseni=True)])
        self.assertEqual(self.table(same, split, signed, year=2024)["dilci zaklad § 6"], ["10 001", "0", "5 000"])

        boundary = dict(dpp=[dict(dpp, odmeny=[10000])])
        included = dict(boundary, zahrnoutSrazkuDpp=True, platbyDane={"srazeneZalohy": 0})
        combined = dict(boundary, mzdyPoMesicich=[dict(mesic=1, platce=1, hrubaMzda=30000, prohlaseni=False)])
        rows = self.table(boundary, included, combined, year=2024)
        self.assertEqual(rows["dilci zaklad § 6"], ["0", "10 000", "30 000"])
        self.assertEqual(rows["doplatek/preplatek DPFO (r. 91)"][1], "-1 500")

    def test_2024_bonus(self):
        def wages(amount):
            return dict(mzdyPoMesicich=[dict(mesic=m, hrubaMzda=amount, osobni=dict(deti=[False]))
                                        for m in range(1, 13)], osobni=dict(deti=[False]))
        rows = self.table(wages(9449), wages(9450), year=2024)
        self.assertEqual(rows["mzda 1: bonus na dite"], ["0", "1 267"])
        self.assertEqual(rows["rocni narok na bonus"], ["0", "15 204"])
        self.assertEqual(rows["mzda 1: naklad zamestnavatele"], ["12 643", "12 644"])
        self.assertEqual(rows["mzdy: naklad zamestnavatele"], ["151 716", "151 728"])

    def test_2024_income(self):
        manual = dict(ostatni=dict(kryptoPrijmy=90000, kryptoNaklady=10000))
        dated = dict(ostatni=dict(kryptoPrevody=[dict(prevod="2024-12-31", prijmy=90000,
                                                       naklady=10000, casovyTest=True)]))
        held = dict(ostatni=dict(kryptoCasovyTest=[dict(prijmy=90000, naklady=10000)]))
        self.assertEqual(self.table(manual, dated, held, year=2024)["dilci zaklad § 10"], ["80 000"] * 3)
        self.assertEqual(self.table(manual, year=2025)["dilci zaklad § 10"], ["0"])
        tax = dict(rok=2024, varianty=[dict(manual, zamestnani=1000000, odpocty=dict(dary=400000))])
        self.input.write_text(json.dumps(tax))
        receipt = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input]))
        row, = receipt["varianty"]
        self.assertEqual(row["radky"]["nezdanitelne casti § 15"], 324000)
        self.assertNotIn("krypto", [b["id"] for b in row["hranice"]])
        self.assertNotIn("CzLaw.Zdp.Dpfo.cryptoExemptLimit", receipt["pravidla"])
        gifts = receipt["pravidla"]["CzLaw.Zdp.Dpfo.Params.giftMaxPct"]
        self.assertEqual({q["zneni"] for q in gifts}, {"sb-2022-128_2024-01-01", "sb-2025-24_2025-02-11"})

    def test_2024_corrections(self):
        v = dict(osvc=dict(zivnost=263799), pojistne=dict(duchodoveVedlejsiMesicu=12))
        corrected, = self.form_receipt(v, rok=2024)["varianty"]
        clean, = self.form_receipt(v, rok=2024, korekce="zadne")["varianty"]
        self.assertEqual((clean["castky"]["duchodove"], corrected["castky"]["duchodove"]), (0, 16949))
        change, = corrected["korekce"]
        self.assertTrue(change["overeno"])
        self.assertEqual(change["overenoProObdobi"], [2020, 2021, 2022, 2023, 2024, 2025, 2026])

    def test_2024_pension(self):
        def secondary(amount):
            return dict(osvc=dict(zivnost=amount, vydaje="skutecne", skutecneVydaje=0),
                        pojistne=dict(duchodoveVedlejsiMesicu=12))
        rows = self.table(*(secondary(n) for n in (105519, 105520, 105521)), year=2024)
        self.assertEqual(rows["duchodove: pojistne OSVC § 7/1"], ["0", "16 949", "16 949"])
        report = dict(mesic=4, danovyZaklad=600000, mesicuVykonu=12)
        plan = dict(pojistne=dict(duchodoveHlavniMesicu=12, duchodoveZalohy=dict(prehled=report)))
        amounts = self.table(plan, year=2024)
        self.assertEqual([amounts[f"duchodove: zaloha {m}"][0] for m in range(1, 13)], ["3 852"] * 4 + ["8 030"] * 8)
        old = dict(pojistne=dict(duchodoveHlavniMesicu=12, starobniDuchodMesicu=1))
        self.assert_error(self.calculate(dict(rok=2024, varianty=[old])), 1, "od roku 2025")
        flat = dict(osvc=dict(zivnost=500000), pausalniRezim=dict(pasmo=1))
        self.assertEqual(self.table(flat, year=2024)["pausalni: dan rovna pausalni § 7a/1"], ["ano"])

    def test_agreement_insurance(self):
        for year, dpp, dpc in [(2020, 10000, 3000), (2021, 10000, 3500), (2022, 10000, 3500), (2023, 10000, 4000), (2024, 10000, 4000), (2025, 11500, 4500), (2026, 12000, 4500), (2027, 12500, 5000)]:
            for kind, threshold in [("dpp", dpp), ("dpc", dpc)]:
                for diff in (-1, 0, 1):
                    job = dict(mesic=1, platce=1, vztah=1, druh=kind, castka=threshold+diff, prohlaseni=False)
                    if kind == "dpc":
                        job["sjednano"] = None
                    pay = self.payroll({"prace": {"osoba": 1, "vztahy": [job]}}, year)["vyplaty"][0]
                    insured = diff > 0 if year <= 2024 and kind == "dpp" else diff >= 0
                    self.assertEqual(pay["vztahy"][0]["socialni"], insured)
                    self.assertEqual(pay["vztahy"][0]["zdravotni"], insured)
                    if year <= 2024:
                        base = job["castka"] + (744 + 270 if year == 2020 and kind == "dpc" and diff == 0 else 0)
                        self.assertEqual(pay["srazka"], base * 15 // 100 if diff <= 0 else 0)
        job = dict(mesic=1, platce=1, vztah=1, druh="dpc", castka=3000, sjednano=None, prohlaseni=False)
        # Dohoda o pracovni cinnosti se od roku 2026 presunula z bodu 5 do bodu 6.
        for year, point in ((2025, "§ 5 písm. a bod 5"), (2026, "§ 5 písm. a bod 6")):
            rules = self.form_receipt(dict(prace=dict(osoba=1, vztahy=[dict(job, sjednano=3000)])), rok=year)["pravidla"]
            self.assertEqual([c["ustanoveni"] for c in rules["CzLaw.Zdp.Mzdy.health"] if "dohody o pracovní činnosti" in c["text"]], [point])
        def one(*jobs):
            return self.payroll({"prace": {"osoba": 1, "vztahy": jobs}})["vyplaty"][0]
        self.assertEqual(one(job, dict(job, vztah=2))["socialniZaklad"], 6000)
        self.assertEqual(one(job)["socialniZaklad"], 0)
        assured = one(dict(job, sjednano=5000))
        self.assertEqual((assured["socialniZaklad"], assured["zdravotniZaklad"], assured["srazka"]), (3000, 0, 450))
        dpp = dict(mesic=1, platce=1, vztah=2, druh="dpp", castka=11000, prohlaseni=False)
        self.assertEqual(one(job, dpp)["socialniZaklad"], 0)
        d = {"mesic": 1, "platce": 1, "odmeny": [6000]}
        v = {"dpp": [dict(d, odmeny=[6000, 6000])]}
        two = {"dpp": [d, dict(d, platce=2)]}
        self.assertEqual(self.payroll(v)["socialniZaklady"], 12000)
        self.assertEqual(self.payroll(two)["socialniZaklady"], 0)
        self.assertEqual(self.payroll(v), self.payroll(dict(v, zahrnoutSrazkuDpp=True)))
        rows = self.table(dict(v, obzp=dict(zamestnani=[], osvc=[], stat=[], trvalyPobyt=True)))
        self.assertEqual(rows["OBZP: mesic 1"], ["0"])

    def test_joint_minimum_and_maximum(self):
        job = dict(mesic=2, platce=1, vztah=1, druh="pomer", castka=5000, sjednano=25000, prohlaseni=False)

        def work(*jobs, **opts):
            return {"prace": dict(osoba=1, vztahy=jobs, **opts)}
        periods = [{"duvod": d, "od": 1, "do": 7} for d in ("nemoc", "stat")]
        partial = self.payroll(work(dict(job, do=21), zdravotni=[dict(mesic=2, doby=periods)]))
        self.assertEqual(partial["vyplaty"][0]["spolecneMinimum"], 11200)
        longer = self.payroll(work(dict(job, mesic=3, do=14)))["vyplaty"][0]
        self.assertEqual(longer["spolecneMinimum"], {"citatel": 313600, "jmenovatel": 31})
        a, b = job, dict(job, platce=2)
        rows = self.payroll(work(a, b, zdravotni=[dict(mesic=2, presPlatce=2, prekazkaZamestnavatele=True)]))["vyplaty"]
        self.assertEqual([x["doplatek"] for x in rows], [0, 1674])
        self.assertEqual(rows[1]["zdravotniZamestnavatele"], 2124)
        self.assertEqual(sum(r["doplatek"] for r in self.payroll(work(a, dict(b, castka=18000)))["vyplaty"]), 0)
        self.assertEqual(self.payroll(work(dict(a, castka=15000)), 2025)["vyplaty"][0]["doplatek"], 783)
        high = dict(a, castka=2000000)
        first = self.payroll(work(high, dict(high, mesic=3)))["vyplaty"]
        self.assertEqual(first[1]["socialniZaklad"], 350416)
        large = work(high, dict(b, castka=500000), potvrzeni=[{"platce": 1, "zaklad": 2000000}])
        large.update(osvc={"zivnost": 1000000}, pojistne={"duchodoveVedlejsiMesicu": 12})
        annual = self.payroll(large)
        self.assertEqual((annual["preplatek"], annual["vraceno"], annual["zbyvaProOsvc"]), (10621, 0, 0))
        large["pojistne"]["zakladyZeZamestnani"] = 1
        self.assert_error(self.calculate({"varianty": [large]}), 1, "nesouhlasí")

    def test_agreement_tax_in_cash_flow(self):
        def agreement(payer, pay):
            return {"platce": payer, "mesic": 1, "odmeny": [pay]}
        def with_cash(*agreements):
            return {"dpp": agreements, "tok": {"prijato": sum(a["odmeny"][0] for a in agreements), "zaplaceno": 0}}
        base = with_cash(agreement(1, 10000))
        included = dict(base, zahrnoutSrazkuDpp=True, platbyDane={"srazeneZalohy": 0})
        more = with_cash(agreement(1, 10000), agreement(2, 6000), agreement(3, 12000))
        no_flow = {"dpp": base["dpp"]}
        rows = self.table(base, included, more, no_flow)
        self.assertEqual(rows["DPP: dan mimo rocni DPFO"], ["1 500", "0", "2 400", "1 500"])
        self.assertEqual(rows["penezni tok po rocni DPFO"], ["8 500", "10 000", "25 600", "-"])
        self.assertEqual(rows["dilci zaklad § 6"], ["0", "10 000", "12 000", "0"])
        self.assertEqual(rows["doplatek/preplatek DPFO (r. 91)"][1], "-1 500")
        self.input.write_text(json.dumps({"varianty": [base, included, more, no_flow]}))
        for mode in ("--json", "--data"):
            cases = json.loads(subprocess.check_output([MODEL_BIN, mode, self.input]))["varianty"]
            for key, expected in (("odvody", [1500, 0, 3792, 1500]), ("danPoBonusu", [0] * 4),
                                  ("danDppMimoPriznani", [1500, 0, 2400, 1500]), ("tokPoOdvodech", [8500, 10000, 24208, None])):
                self.assertEqual([v["castky"][key] for v in cases], expected)
        flat = dict(base, pausalniRezim={"pasmo": 1}, osvc={"zivnost": 900000})
        rows = self.table(flat, dict(flat, dpp=[]))
        for row in ("penezni tok po rocni DPFO", "penezni tok po DPFO a pojistnem", "penezni tok pri radne uhrade stejneho pasma"):
            self.assertEqual(amount(rows[row][1]) - amount(rows[row][0]), 1500)
        separate = with_cash(agreement(1, 10001))
        self.assertEqual(self.table(separate, dict(separate, zahrnoutSrazkuDpp=True), year=2027)["penezni tok po rocni DPFO"],
                         ["8 500", "10 001"])

    def test_agreements_by_payer(self):
        def group(payer, *wages, signed=False):
            return {"platce": payer, "mesic": 1, "odmeny": wages, "prohlaseni": signed}
        groups = [group(1, 6000), group(2, 6000)]
        rows = self.table({"dpp": [group(1, 11999)]}, {"dpp": [group(1, 12000)]},
                          {"dpp": [group(1, 6000, 6000)]}, {"dpp": groups},
                          {"dpp": groups, "zahrnoutSrazkuDpp": True, "platbyDane": {"srazeneZalohy": 0}},
                          {"dpp": [group(1, 6000, signed=True)]})
        self.assertEqual(rows["DPP 1/1: ucast"], ["ne", "ano", "ano", "ne", "ne", "ne"])
        self.assertEqual(rows["DPP 1/1: srazka"], ["1 799", "0", "0", "900", "900", "0"])
        self.assertEqual(rows["dilci zaklad § 6"], ["0", "12 000", "12 000", "0", "12 000", "6 000"])
        self.assertEqual(rows["doplatek/preplatek DPFO (r. 91)"][4], "-1 800")
        rows = self.table(*[{"dpp": [group(1, w)], "pausalniRezim": {"pasmo": 1}} for w in (11999, 12000)])
        self.assertEqual(rows["pausalni: dan rovna pausalni § 7a/1"], ["ano", "ne (pism. b)"])

    def test_agreement_and_salary_with_one_payer(self):
        def variant(amount, signed):
            return {"mzdyPoMesicich": [{"mesic": 1, "platce": 7, "hrubaMzda": 30001,
                                        "prohlaseni": signed}],
                    "dpp": [{"mesic": 1, "platce": 7, "odmeny": [amount]}]}
        rows = self.table(variant(6000, True), variant(11999, False), variant(12000, False))
        self.assertEqual(rows["mzda 1: zaloha po slevach"], ["2 845", "4 515", "6 315"])
        self.assertEqual(rows["DPP 7/1: zaloha"], ["ve mzde", "0", "ve mzde"])
        self.assertEqual(rows["DPP 7/1: srazka"], ["0", "1 799", "0"])
        self.assertEqual(rows["dilci zaklad § 6"], ["36 001", "30 001", "42 001"])
        value = variant(6000, True)
        value["dpp"][0].update(platce=8, prohlaseni=True)
        self.assert_error(self.calculate({"varianty": [value]}), 1, "prohlaseni")
        sequential = {"dpp": [{"mesic": m, "platce": m, "prohlaseni": True, "odmeny": [30000]}
                              for m in (1, 2)]}
        self.assertEqual(self.table(sequential)["podat priznani § 38g"], ["ne (vyjimka zamestnance)"])

    def test_small_wage_without_declaration(self):
        def wage(gross, signed=False, **other):
            return {"mzdyPoMesicich": [{"mesic": 1, "platce": 1, "hrubaMzda": gross, "prohlaseni": signed}], **other}

        for year, threshold, kind, tax in ((2025, 4500, "srazka", "674"), (2026, 4500, "srazka", "674"),
                                           (2027, 5000, "samostatna zaloha", "750")):
            rows = self.table(wage(threshold - 1), wage(threshold), wage(threshold - 1, True), year=year)
            self.assertEqual(rows["mzda 1: druh dane"], [kind, "zaloha", "zaloha"])
            self.assertEqual(rows["mzda 1: srazka"], [tax, "0", "0"])
            self.assertEqual(list(map(amount, rows["dilci zaklad § 6"])), [0, threshold, threshold - 1])
            for premium in ("socialni", "zdravotni"):
                cells = rows[f"mzda 1: {premium} zamestnance"]
                self.assertEqual(cells[0], cells[2])

        def combined(pay):
            return wage(2000, dpp=[{"mesic": 1, "platce": 1, "odmeny": [pay]}])

        base = dict(combined(10000), tok={"prijato": 12000, "zaplaceno": 0}, platbyDane={"srazeneZalohy": 0})
        included = dict(base, zahrnoutSrazkuDpp=True)
        rows = self.table(base, included, combined(12000))
        self.assertEqual(rows["mzda 1: srazka"], ["300"] * 3)
        self.assertEqual(rows["DPP 1/1: srazka"], ["1 500", "1 500", "0"])
        self.assertEqual(rows["DPP 1/1: zaloha"][2], "1 800")
        self.assertEqual(rows["mzdy a DPP: uhrn srazek"], ["1 800", "1 800", "300"])
        self.assertEqual(rows["dilci zaklad § 6"], ["0", "12 000", "12 000"])
        self.assertEqual(rows["doplatek/preplatek DPFO (r. 91)"][:2], ["0", "-1 800"])
        self.assertEqual(rows["mzda 1: cista mzda"], ["1 468"] * 3)
        self.input.write_text(json.dumps({"varianty": [base, included]}))
        people = json.loads(invoke(MODEL_BIN, "--data", self.input).stdout)["varianty"]
        self.assertEqual([v["castky"]["danMzdyMimoPriznani"] for v in people], [300, 0])
        self.assertEqual([v["castky"]["tokPoOdvodech"] for v in people], [9968, 11768])
        self.assertEqual([v["platby"]["mzda[1].srazka"] for v in people], [300, 300])
        flat = wage(3500, pausalniRezim={"pasmo": 1}, osvc={"zivnost": 800000})
        self.assertEqual(self.table(flat)["pausalni: dan rovna pausalni § 7a/1"], ["ano"])
        self.assertIn("CzLaw.Zdp.Dpfo.wageThreshold", invoke(MODEL_BIN, "--json", self.input).stdout)

    def test_monthly_wages(self):
        def month(m, wage, children=None):
            return {"mesic": m, "hrubaMzda": wage, "osobni": {"deti": children or []}}
        rows = self.table({"mzdyPoMesicich": [month(m, 30001) for m in range(1, 13)]},
                          {"mzdyPoMesicich": [month(1, 11199, [False]), month(2, 11200, [False])]})
        self.assertEqual(rows["mzda 1: zaloha po slevach"][0], "1 945")
        self.assertEqual(rows["mzdy: uhrn zaloh"][0], "23 340")
        self.assertEqual(rows["predepsana dan § 38b"][0], "23 160")
        self.assertEqual([rows[f"mzda {m}: bonus na dite"][1] for m in (1, 2)], ["0", "1 267"])

    def test_ordinary_tax_balance(self):
        wage = {"zamestnani": 600000}
        def paid(amount, refund=0):
            return dict(wage, platbyDane={"srazeneZalohy": amount, "vracenyPreplatek": refund})
        rows = self.table(wage, paid(0), paid(60000), paid(60000, 800))
        self.assertEqual(rows["doplatek/preplatek DPFO (r. 91)"], ["-", "59 160", "-840", "-40"])

    def test_advances_for_next_period(self):
        """§ 38a: periodicita a vyse zaloh z posledni zname danove povinnosti."""
        def rent(tax):
            # Najem s 30% pausalem: dan = 15 % ze zakladu minus zakladni sleva.
            return {"najem": {"prijmy": (tax + 30840) * 100 // 15 * 10 // 7 + 1}}
        rows = self.table(rent(30000), rent(30015), rent(150000), rent(150015), {"zamestnani": 900000},
                          {"zamestnani": 200000, "najem": {"prijmy": 1000000}},
                          {"zamestnani": 100000, "najem": {"prijmy": 1000000}},
                          {"najem": {"prijmy": 600000}, "ostatni": {"cpPrijmy": 900000, "cpNaklady": 100000},
                           "samostatnyZaklad": {"zahranicniDividendy": 1000000}},
                          {"osvc": {"zivnost": 800000}, "pausalniRezim": {"pasmo": 1}})
        self.assertEqual(rows["zalohy § 38a: posledni znama povinnost"],
                         ["30 000", "30 015", "150 000", "150 015", "104 160", "104 160", "89 160", "32 160", "-"])
        self.assertEqual(rows["zalohy § 38a: pocet v dalsim obdobi"], ["0", "2", "2", "4", "0", "2", "2", "2", "-"])
        self.assertEqual(rows["zalohy § 38a: vyse jedne zalohy"],
                         ["-", "12 100", "60 000", "37 600", "-", "20 900", "35 700", "12 900", "-"])
        self.assertEqual(rows["dan poplatnika § 16ab"][7], "302 160")
        self.input.write_text(json.dumps({"varianty": [rent(150015), EXAMPLE_TRADE]}), encoding="utf-8")
        data = json.loads(subprocess.check_output([MODEL_BIN, "--json", self.input], text=True, encoding="utf-8"))
        quarterly, trade = data["varianty"]
        self.assertEqual(quarterly["platby"]["zalohyDalsiObdobi"], [{"mesic": m, "castka": 37600} for m in (3, 6, 9, 12)])
        self.assertEqual((trade["platby"]["posledniZnamaDan"], trade["platby"]["zalohyDalsiObdobi"]),
                         (59160, [{"mesic": 6, "castka": 23700}, {"mesic": 12, "castka": 23700}]))
        self.assertIn("advances.liability", trade["vyklady"])
        rounding = data["pravidla"]["CzLaw.Zdp.Dpfo.incomeTaxAdvances"]
        self.assertTrue(any("§ 38a odst. 4" in q["ustanoveni"] and "1/4" in q["text"] for q in rounding))
        self.assertTrue(data["pravidla"]["CzLaw.DanovyRad.Rounding.roundAdvanceUp"])

    def test_advance_share_with_included_withholding(self):
        """§ 38a odst. 5: prijmy podle § 6 odst. 4 zahrnute do priznani jsou do roku 2026 mimo podil zamestnani."""
        advance_rows = ("zalohy § 38a: posledni znama povinnost", "zalohy § 38a: pocet v dalsim obdobi",
                        "zalohy § 38a: vyse jedne zalohy")
        dpp = [{"platce": 9, "mesic": m, "odmeny": [10000]} for m in range(1, 11)]

        def agreements(wage, other, included=True):
            return {"zamestnani": wage, "kapital": {"ostatni": other}, "dpp": dpp, "zahrnoutSrazkuDpp": included}

        def small(regular, other, included=True, months=range(1, 7)):
            wages = [{"mesic": m, "platce": 2, "hrubaMzda": 3000, "prohlaseni": False} for m in months]
            wages += [{"mesic": m, "platce": 1, "hrubaMzda": regular, "prohlaseni": True} for m in range(7, 13)]
            return {"mzdyPoMesicich": wages, "kapital": {"ostatni": other}, "zahrnoutSrazkuDpp": included}

        for year in range(2022, 2028):
            # Od roku 2027 plati platce z prijmu podle § 6 odst. 4 samostatnou zalohu podle § 38h.
            counted = year == 2027
            # Zaklad dane 1 000 000 Kc s DPP 100 000 Kc: mzda pod hranici, presne na ni a nad ni.
            cases = [agreements(wage, 900000 - wage) for limit in (150000, 500000) for step in (-1, 0, 1)
                     for wage in [limit + step - (100000 if counted else 0)]]
            rows = self.table(*cases, year=year)
            self.assertEqual(rows[advance_rows[0]], ["119 160"] * 6)
            self.assertEqual(rows[advance_rows[1]], ["2", "2", "2", "2", "0", "0"])
            self.assertEqual(rows[advance_rows[2]], ["47 700", "23 900", "23 900", "23 900", "-", "-"])
            # Zaklad 1 200 000 Kc s nizkou mzdou 18 000 Kc bez prohlaseni a beznou mzdou v sesti mesicich.
            cases = [small(regular, 1182000 - 6 * regular) for limit in (180000, 600000) for step in (-1, 0, 1)
                     for regular in [limit // 6 + step - (3000 if counted else 0)]]
            rows = self.table(*cases, year=year)
            self.assertEqual(rows[advance_rows[0]], ["149 160"] * 6)
            self.assertEqual(rows[advance_rows[1]], ["2", "2", "2", "2", "0", "0"])
            self.assertEqual(rows[advance_rows[2]], ["59 700", "29 900", "29 900", "29 900", "-", "-"])
            # Bez rocni volby zustava prijem podle § 6 odst. 4 mimo zaklad i podil.
            pairs = [(agreements(wage, other, included=False), {"zamestnani": wage, "kapital": {"ostatni": other}})
                     for wage, other in ((75000, 425000), (250000, 250000), (449999, 450001))]
            pairs.append((small(30000, 1020000, included=False), small(30000, 1020000, included=False, months=())))
            rows = self.table(*(v for pair in pairs for v in pair), year=year)
            for row in advance_rows + ("dilci zaklad § 6",):
                self.assertEqual(rows[row][0::2], rows[row][1::2], row)
            self.assertEqual(rows[advance_rows[1]][0::2], ["2", "0", "2", "2"])

    def test_withheld_advance_in_return(self):
        def variant(withheld):
            return {"zamestnani": 205700, "pausalniRezim": {"pasmo": 1, "zaplaceneZalohy":
                    {"dan": 100, "duchodove": 0, "zdravotni": 0, "srazeneZalohy": withheld}}}
        rows = self.table(variant(0), variant(15))
        self.assertEqual(rows["predepsana dan § 38b"], ["0", "15"])
        self.assertEqual(rows["vyporadani: doplatek/preplatek DPFO"], ["-100", "-100"])

    def test_all_flat_failures(self):
        def variant(income, other=0, notified=None, wage=0):
            regime = {"pasmo": 1}
            if notified:
                regime["oznamenePasmo"] = notified
            return {"osvc": {"zivnost": income}, "kapital": {"ostatni": other},
                    "zamestnani": wage, "pausalniRezim": regime}
        rows = self.table(variant(2000001, 50001), variant(2000001), variant(100000, 50001),
                          variant(1500001, 50001, 2), variant(100000, 50001, wage=1))
        self.assertEqual(rows["pausalni: duvody § 7a"], ["prijmy nad pasmo, uhrn § 8 az 10", "prijmy nad pasmo",
                         "uhrn § 8 az 10", "uhrn § 8 az 10", "zamestnani, uhrn § 8 az 10"])
        self.assertEqual(rows["pausalni: dan rovna pausalni § 7a/1"][0], "ne (pism. a, b)")

    def test_flat_regime_notification(self):
        def variant(income, chosen, notified=None):
            regime = {"pasmo": chosen}
            if notified is not None:
                regime["oznamenePasmo"] = notified
            return {"osvc": {"zivnost": income}, "pausalniRezim": regime}

        rows = self.table(variant(1500001, 1), variant(1500001, 1, 3), variant(1500000, 2, 1),
                          variant(1500001, 2, 1), variant(2000001, 1, 3),
                          dict(variant(1500000, 2, 1), zamestnani=100))
        self.assertEqual(rows["pausalni: oznamene pasmo § 38ldb"], ["-", "3", "1", "1", "3", "1"])
        self.assertEqual(rows["pausalni: dan rovna pausalni § 7a/1"],
                         ["ne (pism. a)", "ano", "ano", "ano", "ne (pism. a)", "ne (pism. b)"])
        self.assertEqual(rows["pausalni: pasmo pausalni dane § 7a/6"], ["-", "3", "1", "2", "-", "-"])
        self.assertEqual(rows["pausalni: uhrn zaloh § 38lk"][:4], ["109 944", "109 944", "200 940", "200 940"])
        self.assertEqual(rows["pausalni: dan a pojistne za rok"][:4], ["-", "325 666", "109 928", "200 936"])
        self.assertEqual(rows["predepsana dan § 38b"][0], "59 160")

    def test_flat_regime_input(self):
        for invalid in (0, 4, 1.5, "1", True, None):
            with self.subTest(pasmo=invalid):
                result = self.calculate({"varianty": [{"pausalniRezim": {"pasmo": invalid}}]})
                self.assert_error(result, 1, "$.varianty[0].pausalniRezim.pasmo musí být 1, 2 nebo 3")
                result = self.calculate({"varianty": [{"pausalniRezim": {"pasmo": 1, "oznamenePasmo": invalid}}]})
                self.assert_error(result, 1, "$.varianty[0].pausalniRezim.oznamenePasmo musí být 1, 2 nebo 3")
        self.assert_error(self.calculate({"varianty": [{"pausalniRezim": {}}]}), 1,
                          "$.varianty[0].pausalniRezim.pasmo musí být 1, 2 nebo 3")
        for invalid in (0, 13, -1, 6.5, "12", None):
            with self.subTest(mesicu=invalid):
                result = self.calculate({"varianty": [{"pausalniRezim": {"pasmo": 1, "mesicu": invalid}}]})
                self.assert_error(result, 1, "$.varianty[0].pausalniRezim.mesicu musí být počet měsíců 1 až 12")
        self.assert_error(self.calculate({"varianty": [{"pausalniRezim": {"pasmo": 1, "pojistne": 1}}]}), 1,
                          "$.varianty[0].pausalniRezim.pojistne: neznámý klíč")
        self.assert_error(self.calculate({"varianty": [{"pausalniRezim": [1]}]}), 1,
                          "$.varianty[0].pausalniRezim musí být objekt")
        for paid, error in [({"dan": 100}, ".duchodove je povinné"),
                            ({"dan": None}, ".dan musí být nezáporné"), (None, " musí být objekt")]:
            regime = {"pasmo": 1, "zaplaceneZalohy": paid}
            self.assert_error(self.calculate({"varianty": [{"pausalniRezim": regime}]}), 1,
                              "$.varianty[0].pausalniRezim.zaplaceneZalohy" + error)

    def test_wide_columns(self):
        names = ["Varianta se shodnym zacatkem A", "Varianta se shodnym zacatkem B"]
        rows = self.table(*({"nazev": n, "zamestnani": 12345678901234567} for n in names))
        self.assertEqual(rows["Varianta"], ["1. " + names[0], "2. " + names[1]])
        self.assertEqual(rows["dilci zaklad § 6"], ["12 345 678 901 234 567"] * 2)

    def test_alignment_by_display_width(self):
        names = [unicodedata.normalize("NFD", "Živnost"), "給与", "🏠 dům"]
        result = self.calculate({"varianty": [{"nazev": name, "zamestnani": 1000000} for name in names]})
        self.assertEqual(result.returncode, 0, result.stderr)
        widths = {tuple(display_width(cell) for cell in line.split(" | "))
                  for line in table_lines(result.stdout)}
        self.assertEqual(len(widths), 1, widths)

    def test_whole_number_notation(self):
        notations = ["1000000", "1000000.0", "1e6", "10000000E-1"]
        text = '{"varianty": [%s]}' % ", ".join('{"zamestnani": %s}' % notation for notation in notations)
        rows = self.rows(self.calculate_text(text), len(notations))
        self.assertEqual(rows["dilci zaklad § 6"], ["1 000 000"] * len(notations))
        for invalid in ("1000000.5", "1e-1", "-1.0", "10e-100000000000000000000"):
            with self.subTest(invalid=invalid):
                result = self.calculate_text('{"varianty": [{"zamestnani": %s}]}' % invalid)
                self.assert_error(result, 1, "$.varianty[0].zamestnani")

    def test_byte_order_mark(self):
        text = json.dumps({"varianty": [{"zamestnani": 500000}]})
        plain = self.calculate_text(text)
        self.assertEqual(plain.returncode, 0, plain.stderr)
        marked = self.calculate_text(text, encoding="utf-8-sig")
        self.assertEqual((marked.returncode, marked.stdout), (0, plain.stdout), marked.stderr)

    def test_invalid_inputs(self):
        cases = [
            ({"varianty": []}, "$.varianty"),
            ({"varianty": [42]}, "$.varianty[0]"),
            ({"varianty": [{}, {"zamestnaniX": 1}]}, "$.varianty[1].zamestnaniX"),
            ({"varianty": [{"zamestnani": None}]}, "$.varianty[0].zamestnani"),
            ({"varianty": [{"osvc": "pausal"}]}, "$.varianty[0].osvc"),
            ({"varianty": [{"pojistne": 12}]}, "$.varianty[0].pojistne"),
            ({"varianty": [{"pojistne": {"zdravotni": 12}}]}, "$.varianty[0].pojistne.zdravotni"),
            ({"varianty": [{"nazev": False}]}, "$.varianty[0].nazev"),
            ({"varianty": [{"nazev": " "}]}, "$.varianty[0].nazev"),
            ({"varianty": [{"najem": {"vydaje": "chyba"}}]}, "$.varianty[0].najem.vydaje"),
            ({"varianty": [{"najem": {"prijmy": 1, "vydaje": "skutecne"}}]}, "$.varianty[0].najem.skutecneVydaje"),
            ({"varianty": [{"osvc": {"zivnost": 1, "vydaje": "skutecne"}}]}, "$.varianty[0].osvc.skutecneVydaje"),
            ({"varianty": [{"odpocty": {"urokyMesicu": 13}}]}, "$.varianty[0].odpocty.urokyMesicu"),
            ({"varianty": [{"odpocty": {"dary": -1}}]}, "$.varianty[0].odpocty.dary"),
            ({"varianty": [{"ostatni": {"cpPrijmy": 100000.001}}]}, "$.varianty[0].ostatni.cpPrijmy"),
            ({"varianty": [{"ostatni": {"cpPrijmy": 2, "cpUhrn": 1}}]}, "$.varianty[0].ostatni.cpUhrn"),
            ({"varianty": [{"tok": {"prijato": 1}}]}, "$.varianty[0].tok.zaplaceno"),
            ({"varianty": [{"osobni": {"deti": [{"poradi": 2}, False]}}]}, "$.varianty[0].osobni.deti[1].poradi"),
        ]
        for data, path in cases:
            with self.subTest(data=data):
                self.assert_error(self.calculate(data), 1, path)

    def test_monthly_flat_advance_2027(self):
        def calc(year, band, *options):
            return invoke(MODEL_BIN, "pausalni-zaloha", year, band, *options)
        for year, band, opts, total in [("2026", "1", [], "9 162"), ("2027", "1", [], "9 661"),
                                        ("2027", "1", ["--eet-off", "1000000"], "11 061"),
                                        ("2027", "2", [], "16 745"), ("2027", "3", [], "27 139")]:
            result = calc(year, band, *opts)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("celkem: " + total, result.stdout)
        self.assert_error(calc("2027", "1", "--eet-off", "1000001"), 1, "§ 2b")
        self.assert_error(calc("2027", "2", "--eet-off", "0"), 1, "první pásmo")
        self.assert_error(self.calculate({"rok": 2028, "varianty": [{}]}), 1, "nepodporované období")
        self.assertEqual(self.calculate({"rok": 2027, "varianty": [{}]}).returncode, 0)

    def test_year_2027(self):
        """Rok 2027: pausalni zalohy shodne s mesicnim prikazem, prirazka, dohody podle § 6 odst. 4 a limity § 38g."""
        def data(*variants, year=2027, command="--data", **top):
            self.input.write_text(json.dumps(dict(rok=year, varianty=list(variants), **top)), encoding="utf-8")
            result = invoke(MODEL_BIN, command, self.input)
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        flat = lambda income, **regime: {"osvc": {"zivnost": income}, "pausalniRezim": regime}
        first, surcharged, second, third = data(flat(900000, pasmo=1), flat(900000, pasmo=1, prirazka=True),
                                                flat(1400000, pasmo=2), flat(1900000, pasmo=3))["varianty"]
        monthly = lambda *options: invoke(MODEL_BIN, "pausalni-zaloha", "2027", *options).stdout.splitlines()[-1].removeprefix("celkem: ")
        for variant, options in ((first, ["1"]), (surcharged, ["1", "--eet-off", "900000"]), (second, ["2"]), (third, ["3"])):
            self.assertEqual(variant["radky"]["pausalni: mesicni zaloha § 38lk"], monthly(*options))
        self.assertEqual([v["radky"]["pausalni: mesicni zaloha § 38lk"] for v in (first, surcharged, second, third)],
                         ["9 661", "11 061", "16 745", "27 139"])
        # § 16ab odst. 4: prirazka 12 × 1 400 Kc zvysuje pausalni dan i odvody.
        self.assertEqual((surcharged["radky"]["pausalni: prirazka za rok § 2b a § 16ab/4"], first["radky"]["pausalni: prirazka za rok § 2b a § 16ab/4"]),
                         ("16 800", "-"))
        self.assertEqual((first["radky"]["pausalni: pausalni dan § 7a/6"], surcharged["radky"]["pausalni: pausalni dan § 7a/6"]), ("1 200", "18 000"))
        self.assertEqual(surcharged["castky"]["odvody"] - first["castky"]["odvody"], 16800)
        self.assertIn("flat-surcharge", surcharged["skupiny"])
        self.assertNotIn("flat-surcharge", first["skupiny"])
        # Prirazka zustava i po nesplneni § 7a, kdy se dan pocita bezne.
        insurance = {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12}
        failed, plain = data(dict(flat(2100000, pasmo=1, prirazka=True), pojistne=insurance),
                             dict(flat(2100000, pasmo=1), pojistne=insurance))["varianty"]
        self.assertEqual(failed["radky"]["podat priznani § 38g"], "ano (nesplneni § 7a)")
        self.assertEqual(failed["castky"]["danPoBonusu"] - plain["castky"]["danPoBonusu"], 16800)
        # Po nesplneni § 7a zvysuje prirazka i posledni znamou dan, az po odecteni bonusu.
        case = dict(flat(800000, pasmo=1, prirazka=True), kapital={"ostatni": 50001})
        common = dict(case, pausalniRezim={"pasmo": 1})
        children = dict(case, osobni={"deti": [False, False]})
        paid, zero, bonus, full, excluded = data(case, common, children,
            dict(case, osobni={"deti": [False] * 3}), dict(case, ostatni={"prilezitostne": 70000}))["varianty"]
        self.assertEqual((paid["castky"]["danPoBonusu"], paid["platby"]["posledniZnamaDan"]), (41460, 41460))
        self.assertEqual(paid["platby"]["zalohyDalsiObdobi"], [{"mesic": m, "castka": 16600} for m in (6, 12)])
        self.assertEqual((zero["platby"]["posledniZnamaDan"], zero["platby"]["zalohyDalsiObdobi"]), (24660, []))
        self.assertEqual((bonus["castky"]["danPoBonusu"], bonus["platby"]["posledniZnamaDan"]), (3936, 3936))
        self.assertEqual(full["platby"]["posledniZnamaDan"], 0)
        self.assertEqual(excluded["platby"]["posledniZnamaDan"], 41460)
        self.assertIsNone(surcharged["platby"]["posledniZnamaDan"])
        self.assertIsNone(surcharged["platby"]["zalohyDalsiObdobi"])
        receipt = data(case, command="--json")["varianty"][0]
        self.assertIn("CzLaw.Zdp.PausalniRezim.liabilityWithSurcharge", receipt["deklarace"])
        self.assertIn("surcharged-advances.liability", receipt["vyklady"])
        for regime, year, message in (({"pasmo": 1, "prirazka": True}, 2026, "prirazka je dostupná od roku 2027"),
                                      ({"pasmo": 2, "prirazka": True}, 2027, "prirazka vyžaduje první pásmo")):
            self.assert_error(self.calculate({"rok": year, "varianty": [flat(900000, **regime)]}), 1, message)
        self.assertNotIn("prirazka", self.calculate({"rok": 2026, "varianty": [flat(900000, pasmo=1)]}).stdout)
        # Dohoda bez prohlaseni: do roku 2026 srazka dolu, od roku 2027 samostatna zaloha nahoru (§ 6 odst. 4 a 18).
        agreement = {"dpp": [{"platce": 1, "mesic": 3, "odmeny": [10001], "prohlaseni": False}]}
        kinds = lambda result: [(v["radky"]["DPP 1/3: druh dane"], v["radky"]["DPP 1/3: srazka"], v["radky"]["dilci zaklad § 6"])
                                for v in result["varianty"]]
        included = dict(agreement, zahrnoutSrazkuDpp=True)
        self.assertEqual(kinds(data(agreement, included, year=2026)), [("srazka", "1 500", "0"), ("srazka", "1 500", "10 001")])
        self.assertEqual(kinds(data(agreement, included)),
                         [("samostatna zaloha", "1 501", "0"), ("samostatna zaloha", "1 501", "10 001")])
        # Rozhodnou castku 12 500 Kc pro rok 2027 vyhlasilo sdeleni c. 184/2026 Sb.
        self.assertEqual([v["radky"]["DPP 1/3: ucast"] for v in data(*(dict(agreement, dpp=[dict(agreement["dpp"][0], odmeny=[amount])])
                                                                        for amount in (12499, 12500)))["varianty"]], ["ne", "ano"])
        receipt = data(agreement, command="--json")
        self.assertNotIn("odhad", receipt)
        self.assertEqual([c["zneni"] for c in receipt["pravidla"]["CzLaw.Zdp.Dpfo.agreementThreshold"]],
                         ["sb-2026-184_2026-10-13", "sb-2006-187_2026-11-01"])
        self.assertEqual([c["ustanoveni"] for c in receipt["pravidla"]["CzLaw.Zdp.Dpfo.AgreementMonth.withheld"]],
                         ["§ 38h odst. 5", "§ 6 odst. 4", "§ 6 odst. 18", "§ 38h odst. 2"])
        self.assertNotIn("CzLaw.Zdp.Dpfo.agreementWithholdingRate", receipt["pravidla"])
        # § 38g: limity 50 000 a 20 000 Kc se od roku 2027 zdvojnasobuji.
        filing = lambda year, *variants: [v["radky"]["podat priznani § 38g"] for v in data(*variants, year=year)["varianty"]]
        rent = lambda amount: {"najem": {"prijmy": amount}}
        employee = lambda amount: {"zamestnani": 600000, "najem": {"prijmy": amount}}
        self.assertEqual(filing(2026, rent(50000), rent(50001)), ["ne (do limitu)", "ano (prijmy nad limit)"])
        self.assertEqual(filing(2027, rent(100000), rent(100001)), ["ne (do limitu)", "ano (prijmy nad limit)"])
        self.assertEqual([f.startswith("ano") for f in filing(2026, employee(20000), employee(20001))], [False, True])
        self.assertEqual([f.startswith("ano") for f in filing(2027, employee(40000), employee(40001))], [False, True])
        limits = data(rent(100001), command="--json")["pravidla"]
        self.assertEqual([c["text"] for c in limits["CzLaw.Zdp.Dpfo.filingIncomeLimitFrom2027"]], ["přesáhly 100 000 Kč"])
        self.assertNotIn("CzLaw.Zdp.Dpfo.filingIncomeLimit", limits)
        # Dary: zvyseni na 30 % zakladu podle zakona c. 128/2022 Sb. konci rokem 2026, pak plati 15 % z § 15 odst. 1.
        gift = lambda year: data({"zamestnani": 600000, "odpocty": {"dary": 200000}}, year=year)["varianty"][0]["radky"]["nezdanitelne casti § 15"]
        self.assertEqual((gift(2026), gift(2027)), ("180 000", "90 000"))
        # Hranice vyssi sazby: 36 × 51 663 Kc.
        bounds = {b["id"]: b["mez"] for b in data({"osvc": {"zivnost": 1200000}, "pojistne": insurance})["varianty"][0]["hranice"]}
        self.assertEqual(bounds["vyssiSazba"], 1859868)

    def test_2024_vat(self):
        def run(**fields):
            self.input.write_text(json.dumps(dict(rok=2024, **fields)))
            return invoke(MODEL_BIN, "dph", self.input)
        for key in ("plneni", "prodeje"):
            self.assert_error(run(**{key: []}), 1, "obrat2023")
        self.assert_error(run(obrat2023=[], plneni=[], drivejsiPlatcovstvi=True), 1, "2025")
        rows = [dict(datum="2024-01-31", uplata=1000000.01)]
        result = run(obrat2023=[dict(mesic=2, obrat=1000000)], plneni=rows)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Přihláška do: 2024-02-15", result.stdout)
        self.assertIn("Plátcovství DPH: 2024-03-01", result.stdout)
        self.assertIn("Plátcovství DPH: nevzniká", run(obrat2023=[], plneni=rows).stdout)

    def test_vat_registration(self):
        def vat(early, *supplies):
            self.input.write_text(json.dumps({"rok": 2026, "drivejsiPlatcovstvi": early,
                "plneni": [{"datum": day, "uplata": amount} for day, amount in supplies]}), encoding="utf-8")
            result = invoke(MODEL_BIN, "dph", self.input)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.splitlines()[-1]
        day = "2026-09-10"
        for value, early, expected in [(2536500, False, "2027-01-01"), (2536501, False, "2026-09-11"),
                                       (2000000, True, "nevzniká"), (2000000.01, True, "2026-09-11")]:
            self.assertEqual(vat(early, (day, value)), "Plátcovství DPH: " + expected)
        later = ("2026-10-31", 600000)
        self.assertEqual(vat(False, later, (day, 2000001)), "Plátcovství DPH: 2026-11-01")
        self.assertEqual(vat(True, later, (day, 2000001)), "Plátcovství DPH: 2026-09-11")
        # Tri zadani z nametu studijnich materialu: rozhoduje koruna, nebo vcasna volba.
        for first, second, early, expected in [(2100000, 436500, False, "2027-01-01"), (2100000, 436501, False, "2026-06-17"),
                                               (1900000, 100001, True, "2026-06-17")]:
            self.assertEqual(vat(early, ("2026-04-15", first), ("2026-06-16", second)), "Plátcovství DPH: " + expected)

    def test_2025_transfer_dates_and_shared_cap(self):
        def sale(day, amount, cost=0, held=False):
            return {"prevod": day, "prijmy": amount, "naklady": cost, "casovyTest": held}
        # Hranice ucinnosti dne 15. 2. 2025.
        dated = {"ostatni": {"kryptoPrevody": [sale("2025-02-14", 50000, 1000, True), sale("2025-02-15", 80000, 5000, True)]}}
        self.assertEqual(self.table(dated, year=2025)["dilci zaklad § 10"], ["49 000"])
        def mixed(year, valuation=None, shares=30000000):
            share = {"nabyti": "2021-01-01", "prevod": f"{year}-07-01", "trzba": shares, "porizovaciCena": 5000000}
            if valuation is not None:
                share["trzniHodnota2024"] = valuation
            return {"ostatni": {"akcie": [share], "kryptoPrevody": [sale(f"{year}-08-01", 20000000, 4000000, True)]}}
        aggregate = {"ostatni": {"cpUhrn": 30000000, "cpNakladyCasovyTest": 5000000,
                                 "kryptoCasovyTest": [{"prijmy": 20000000, "naklady": 4000000}]}}
        self.assertEqual(self.table(mixed(2024), year=2024)["dilci zaklad § 10"], ["16 000 000"])
        self.assertNotEqual(self.calculate({"rok": 2024, "varianty": [mixed(2024, 8000000)]}).returncode, 0)
        rows = self.table(mixed(2025), aggregate, mixed(2025, 8000000), mixed(2025, shares=20000000), year=2025)
        self.assertEqual(rows["dilci zaklad § 10"], ["8 200 000", "8 200 000", "7 600 000", "0"])
        self.assertEqual(self.table(mixed(2026), year=2026)["dilci zaklad § 10"], ["0"])
        for bad in (mixed(2026), {"ostatni": {"kryptoUhrn": 200000, "kryptoPrijmy": 90000}},
                    {"ostatni": {"kryptoPrevody": [], "kryptoPrijmy": 50000}}):
            self.assertNotEqual(self.calculate({"rok": 2025, "varianty": [bad]}).returncode, 0)

    def test_2025_health_advance_duties(self):
        def plan(**fields):
            return {"pojistne": {"zdravotniZalohy": dict(cinnost=[1], **fields)}}
        report = {"mesic": 1, "vymerovaciZaklad": 120000, "mesicuVykonu": 12}
        variants = [plan(stat=[1], zahajeni=True), plan(stat=[1], prehled=report),
                    plan(zamestnaniSMinimem=[1], zamestnaniHlavniZdroj=[1]), plan(zahajeni=True),
                    plan(jinaVyjimka=[1], prehled=report), plan(neschopnost=[1])]
        self.assertEqual(self.table(*variants, year=2024)["zdravotni: zaloha 1"], ["0", "1 350", "0", "2 968", "1 350", "0"])
        self.assertEqual(self.table(*variants, year=2025)["zdravotni: zaloha 1"], ["0", "1 350", "0", "3 143", "1 350", "0"])
        self.assertEqual(self.table(*variants, year=2026)["zdravotni: zaloha 1"], ["0", "0", "0", "3 306", "0", "0"])

    def test_annual_dispatch(self):
        variants = [{"dpp": [{"platce": 1, "mesic": 1, "odmeny": [n]}]} for n in (11499, 11500, 11999, 12000)]
        self.assertEqual(self.table(*variants, year=2025)["DPP 1/1: ucast"], ["ne", "ano", "ano", "ano"])
        self.assertEqual(self.table(*variants, year=2026)["DPP 1/1: ucast"], ["ne", "ne", "ne", "ano"])
        obzp = {"obzp": {"trvalyPobyt": True, "zamestnani": [], "osvc": [], "stat": []}}
        self.assertEqual(self.table(obzp, year=2024)["OBZP: rok"], ["30 624"])
        self.assertEqual(self.table(obzp, year=2025)["OBZP: rok"], ["33 696"])
        self.assertEqual(self.calculate({"varianty": variants}).stdout, self.calculate({"rok": 2026, "varianty": variants}).stdout)

    def test_filing_starts_and_losses_in_selected_year(self):
        failed = {"zamestnani": 1000, "pausalniRezim": {"pasmo": 1}}
        self.assertEqual(self.table(failed, year=2024)["podat priznani § 38g"], ["ne (do limitu)"])
        self.assertEqual(self.table(failed, year=2025)["podat priznani § 38g"], ["ne (do limitu)"])
        self.assertEqual(self.table(failed, year=2026)["podat priznani § 38g"], ["ano (nesplneni § 7a)"])
        starts = [{"pojistne": {"duchodoveHlavniMesicu": 12, "zahajeniOsvc": {"rok": y}}} for y in (2024, 2025)]
        self.assertNotIn("duchodove: zprosteni zaloh za zahajeni § 14/9", self.table(starts[0], year=2024))
        self.assertEqual(self.table(*starts, year=2025)["duchodove: zprosteni zaloh za zahajeni § 14/9"], ["ne", "ano"])
        loss = {"osvc": {"zivnost": 100000}, "drivejsiZtraty": [{"rok": 2020, "zustatek": 10000, "uplatnit": 10000}]}
        self.assertEqual(self.table(loss, year=2025)["ztrata 2020: uplatneno"], ["10 000"])
        self.assertEqual(self.table(loss, year=2026)["ztrata 2020: uplatneno"], ["0"])
        income = {"zamestnani": 1700000}
        self.assertEqual(self.table(income, year=2024)["dan § 16"], ["264 376"])
        self.assertEqual(self.table(income, year=2025)["dan § 16"], ["256 916"])
        self.assertEqual(self.table(income, year=2026)["dan § 16"], ["255 000"])

    def test_help(self):
        for arguments in [("--help",), ("-h",), ("sro", "--help"), ("dph", "-h")]:
            result = invoke(MODEL_BIN, *arguments)
            self.assertEqual((result.returncode, result.stderr), (0, ""))
            for phrase in ("Použití", "--data", "--json", "korekce", "doc/vstup.md", "standardní vstup"):
                self.assertIn(phrase, result.stdout)
        for arguments in [("--json",), ("--data",), ("--preklep",), ("sro",), ("dph",), ("terminy",)]:
            self.assert_error(invoke(MODEL_BIN, *arguments), 2, "Použití")

    def test_usage_and_file_errors(self):
        self.assert_error(invoke(MODEL_BIN), 2, "Použití")
        self.assert_error(invoke(MODEL_BIN, self.input), 1, str(self.input))
        self.input.write_text("{", encoding="utf-8")
        self.assert_error(invoke(MODEL_BIN, self.input), 1, "neplatný JSON")

    def test_law_subtree(self):
        path = "norma/cast_1/par_16"
        valid = invoke(*LAW_SHOW, path)
        self.assertEqual(valid.returncode, 0, valid.stderr)
        self.assertIn("cast_1/par_16/odst_1/pism_a", valid.stdout)
        self.assertNotIn("cast_1/par_16a", valid.stdout)
        missing = invoke(*LAW_SHOW, path + "/chybi", path, path + "a/chybi")
        self.assert_error(missing, 1, path + "/chybi")
        self.assertIn(path + "a/chybi", missing.stderr)


if __name__ == "__main__":
    unittest.main()
