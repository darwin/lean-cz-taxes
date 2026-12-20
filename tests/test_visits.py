#!/usr/bin/env python3
"""Regrese skutecne vyzkousenych rozhovoru. Modely agentu v CI nespoustime."""

from contextlib import contextmanager
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from fixtures import ROOT

from model_cli import run_model
from scenarios import compile_document

CASES = ROOT / "tests/zkousky/behy"
ORIGINAL = CASES / "2026-12-12-osobni"
REPEAT = CASES / "2026-12-19-opakovani"
LINKED = CASES / "2026-12-19-propojene"

# Ocekavane vysledky syntetickych prikladu v poradi variant nebo let.
VISITS = {
    "01": ("tok", [692088, 769664]),
    "02": ("doplatek", [-2840, -5840]),
    "03": ("dan", [65160, 72660]),
    "04": ("duchodove", [17948, 0]),
    "05": ("dan", [6960, 5160]),
    "06": ("dan", [59160, 59160, 69660]),
    "07": ("dan", [31236, 29886]),
    "08": ("tok", [471240, 493260]),
    "09": ("odvody", [133632, 136632]),
    "10": ("dan-celkem", [1500, 0]),
}


def query(path, command, *args, error=False):
    proc = subprocess.run([ROOT / "cz-tax", command, path, *args, "--json"],
                          text=True, encoding="utf-8", capture_output=True, timeout=90)
    if bool(proc.returncode) != error:
        raise AssertionError(f"{command} {path}: {proc.stderr or proc.stdout[:300]}")
    return json.loads(proc.stderr if error else proc.stdout)


def calculate(path, purpose, command):
    return query(path, command, "--strict", "--ucel", purpose)


@contextmanager
def first_visit(path):
    original, _ = path.read_text(encoding="utf-8").split("\n<!-- dalsi-navsteva -->\n")
    with tempfile.TemporaryDirectory() as tmp:
        first = Path(tmp) / path.name
        for extra in path.parent.iterdir():
            if extra != path and extra.suffix in (".md", ".csv"):
                shutil.copyfile(extra, first.parent / extra.name)
        first.write_text(original, encoding="utf-8")
        yield first


class VisitTests(unittest.TestCase):
    def test_published_results(self):
        table = (ORIGINAL / "README.md").read_text(encoding="utf-8").splitlines()
        for name, (purpose, values) in VISITS.items():
            with self.subTest(case=name):
                row, = [line for line in table if line.startswith(f"| [{name} ")]
                amounts = [f"{n:,}".replace(",", " ").replace("-", "−") for n in values]
                self.assertIn(f"]({name}/plan.md) | `{purpose}` | {' a '.join(amounts[:-1])} | {amounts[-1]} |", row)

    def two_visits(self, root, name):
        purpose, expected = VISITS[name]
        path = root / name / "plan.md"
        doc = compile_document(path)
        key = "roky" if doc.series else "varianty"
        with first_visit(path) as first:
            self.assertEqual(compile_document(first).data[key], doc.data[key][:-1])
            initial = calculate(first, purpose, "check")["kontrola"]["polozky"]
        current = calculate(path, purpose, "years" if doc.series else "run")
        items = current["kontrola"]["polozky"]
        self.assertEqual(initial, items[:-1])
        self.assertEqual([item["hodnota"] for item in items], expected)
        if doc.series:
            self.assertEqual([year["ztraty"] for year in current["roky"]],
                             [[], [{"rok": 2025, "uplatneno": 50000, "proDalsiRok": 30000}],
                              [{"rok": 2025, "uplatneno": 30000, "proDalsiRok": 0}]])
        else:
            self.assertEqual(doc.sections[-1].base, doc.sections[0].name)
            self.assertEqual(current["varianty"][-1]["zaklad"], items[0]["nazev"])
        if name == "04":
            clean = calculate(path.with_name("cisty.md" if root == ORIGINAL else "model.md"), purpose, "check")
            self.assertEqual(clean["kontrola"]["polozky"][0]["hodnota"], 0)
            pair, = calculate(path, purpose, "diff")
            self.assertEqual(pair["rozdily"][0]["ucast"], {"pred": "ano", "po": "ne"})
        if name == "07":
            source = "rodina-2026.md" if root == ORIGINAL else "rodina.md"
            self.assertEqual(doc.sections[0].sources["odpocty.uroky"].file, source)
            self.assertEqual(doc.sections[1].sources["odpocty.uroky"].file, "plan.md")
            before, after = query(path, "pending")["oddily"]
            # V prvni serii byl odhad pouze v proze, v opakovani i primo u hodnoty.
            estimates = [] if root == ORIGINAL else [("odpocty.uroky", source)]
            self.assertEqual([(x["pole"], x["soubor"]) for x in before["odhady"]], estimates)
            self.assertEqual(after["odhady"], [])
        if name == "09":
            self.assertEqual([x["odhady"] for x in query(path, "pending")["oddily"]], [[], []])
            self.assertIn("rok.odhad", [n["id"] for n in current["kontrola"]["upozorneni"]])

    def test_returning_clients(self):
        for root in (ORIGINAL, REPEAT):
            self.assertEqual({p.parent.name for p in root.glob("*/plan.md")}, set(VISITS))
            for name in VISITS:
                with self.subTest(root=root.name, case=name):
                    self.two_visits(root, name)


class LinkedVisitCase(unittest.TestCase):
    def both(self, number, *args, command="run", added=1):
        """Zopakuje prvni navstevu i navrat a zkontroluje puvodni cast vysledku."""
        path = self.root / str(number) / "plan.md"
        key = "roky" if command == "years" else "varianty"
        doc = compile_document(path)
        if not doc.series and added == 1:
            self.assertEqual(doc.sections[-1].base, doc.sections[0].name)
        with first_visit(path) as first:
            self.assertEqual(compile_document(first).data[key], doc.data[key][:-added])
            initial = query(first, command, *args)
        current = query(path, command, *args)
        self.assertEqual(initial[key], current[key][:-added])
        return current


class ExtendedVisitTests(LinkedVisitCase):
    root = LINKED

    def published(self, number, before, after):
        # Hodnoty z vypoctu i pripadny neurceny vysledek patri do stejneho radku navodu.
        def display(value):
            return "neurčeno" if value is None else f"{value:,}".replace(",", " ")

        lines = (self.root / "README.md").read_text(encoding="utf-8").splitlines()
        row, = [line for line in lines if line.startswith(f"| [{number} ")]
        self.assertIn(f"]({number}/plan.md) | {display(before)} | {display(after)} |", row)

    def annual(self, number, purpose, *subjects):
        args = [arg for who in subjects for arg in ("--subjekt", who)]
        result = self.both(number, "--strict", "--ucel", purpose, *args)
        self.published(number, *(p["hodnota"] for p in result["kontrola"]["polozky"] if p["subjekt"] == subjects[0]))
        return result["varianty"]

    def test_child(self):
        before, after = self.annual(11, "dan", "rodina")
        claims = after["udaje"]["rodina"]["deti"]["julie"]["uplatnuje"]
        self.assertEqual(claims, {"petr": list(range(1, 7)), "lea": list(range(7, 13))})
        self.assertEqual([v["osoby"]["lea"]["danPoBonusu"] for v in (before, after)], [0, 0])
        self.assertEqual([v["osoby"]["petr"]["danPoBonusu"] for v in (before, after)], [61956, 69558])

    def test_loans(self):
        before, after = self.annual(12, "dan", "rodina")
        for v in before, after:
            flat = v["hypoteky"]["byt"]
            self.assertEqual((v["hypoteky"]["dum"]["poLimitu"], flat["poLimitu"], flat["neuplatneno"]),
                             (210000, 90000, 0))
        self.assertEqual(before["hypoteky"]["byt"]["podily"], {"ota": 45000, "iva": 45000})
        self.assertEqual(after["hypoteky"]["byt"]["podily"], {"ota": 90000})
        self.assertEqual(before["domacnosti"]["rodina"]["danPoBonusu"] - after["domacnosti"]["rodina"]["danPoBonusu"],
                         5190)

    def test_owner(self):
        before, after = self.annual(13, "tok", "radek")
        self.assertEqual([v["osoby"]["radek"]["vyplaty"] for v in (before, after)], [85000, 85000])
        self.assertEqual([sum(f["ostatnimHrube"] for f in v["firmy"].values()) for v in (before, after)],
                         [300000, 150000])
        self.assertEqual(after["firmy"]["papir"]["naklad"] - before["firmy"]["papir"]["naklad"], 48168)

    def test_parent(self):
        before, after = self.annual(14, "vyplaty", "dana", "koruna", "list")
        for v in before, after:
            self.assertEqual(v["skupinaFirem"]["vnitrniHrube"], 360000)
        self.assertEqual(after["skupinaFirem"]["srazkyZnamychPrijemcu"], 27000)
        self.assertEqual(after["skupinaFirem"]["vyplacenoCiste"], 153000)

    def test_fund(self):
        before, after = self.annual(15, "vyplaty", "tomas")
        self.assertEqual(before["fondy"]["skola"]["zbyvaZisk"], 30000)
        payment, = after["prevody"]
        self.assertEqual((payment["zeZisku"], payment["zMajetku"], payment["srazka"]), (90000, 60000, 13500))
        self.assertEqual(after["fondy"]["skola"]["zustatky"], {"vklad": 120000})

    def test_missing_treaty(self):
        path = self.root / "16/plan.md"
        args = ("--subjekt", "vlna", "--ucel", "dppo")
        result = self.both(16, *args)
        before, after = result["kontrola"]["polozky"]
        self.published(16, before["hodnota"], after["hodnota"])
        self.assertIsNone(before["hodnota"])
        self.assertFalse(before["srovnatelne"])
        self.assertEqual([x["chybi"] for x in query(path, "pending")["oddily"]], [[], []])
        errors = query(path, "check", *args, "--strict", error=True)["chyby"]
        self.assertIn("zahranici.chybi", [e["id"] for e in errors])
        valid = query(path, "run", *args, "--strict", "--varianta", after["nazev"])
        firm = valid["varianty"][0]["firmy"]["vlna"]
        self.assertEqual((firm["zapocet"], firm["dan"]), (12500, 113350))

    def test_vat_credit_note(self):
        before, after = self.both(17, command="dph")["varianty"]
        self.published(17, before["penize"]["inkaso"], after["penize"]["inkaso"])
        self.assertEqual(before["priznani"][2], after["priznani"][2])
        self.assertEqual(after["priznani"][2]["vlastniDan"], 4200)
        self.assertEqual(after["priznani"][4]["nadmernyOdpocet"], 420)
        note, = after["opravy"]
        self.assertEqual((note["obdobiOdberatele"]["do"], note["obdobiDodavatele"]["do"], note["celkem"]),
                         ("2026-04-30", "2026-05-31", -2420))
        shown = query(self.root / "17/plan.md", "show")["varianty"]
        self.assertEqual(shown[0]["vstup"]["dph"]["prodeje"], shown[1]["vstup"]["dph"]["prodeje"])
        self.assertEqual(shown[1]["vstup"]["dph"]["opravy"][0]["zaplaceno"], "2026-05-11")

    def test_employees(self):
        before, after = self.annual(18, "dppo", "kruh")
        self.assertEqual(after["firmy"]["kruh"]["naklad"] - before["firmy"]["kruh"]["naklad"], 40140)
        people = query(self.root / "18/plan.md", "run", "--strict", "--ucel", "tok",
                       "--subjekt", "karel", "--subjekt", "bara")["varianty"]
        self.assertEqual([v["osoby"]["karel"]["tokPoOdvodech"] for v in people], [427200, 449220])
        self.assertEqual([v["osoby"]["bara"]["tokPoOdvodech"] for v in people], [347928, 347928])

    def test_years(self):
        args = ("--subjekt", "jerab", "--ucel", "dppo", "--strict")
        rows = self.both(19, *args, command="years")["roky"]
        firms = [r["vysledek"]["varianty"][0]["firmy"]["jerab"] for r in rows]
        self.published(19, firms[1]["dan"], firms[2]["dan"])
        self.assertEqual([f["odecetZtrat"] for f in firms], [0, 65000, 30000])
        self.assertEqual([f["evidenceZtrat"]["drivejsi"][0]["dalsi"] for f in firms[1:]], [30000, 0])
        for row in rows[1:]:
            carry, = [t for t in row["prenosy"] if t["pole"] == "jerab.starsiZisk"]
            self.assertEqual(carry["stav"], "kPotvrzeni")
            replay = run_model(row["vstup"], "propojene")
            self.assertEqual(replay["varianty"][0]["firmy"], row["vysledek"]["varianty"][0]["firmy"])
        path = self.root / "19/plan.md"
        incomplete = query(path.with_name("2026.md"), "check", *args, error=True)
        self.assertTrue(any(e.get("pole", "").endswith("jerab.starsiZisk") for e in incomplete["chyby"]))
        with first_visit(path) as first:
            snapshot = first.with_suffix(".json")
            latest = first.with_name("current.json")
            query(first.with_name("2025.md"), "snapshot", *args, "--out", snapshot)
            query(path.with_name("2025.md"), "snapshot", *args, "--out", latest)
            for comparison in query(snapshot, "compare"), query(snapshot, "compare", latest):
                self.assertTrue(comparison["shodaVstupu"])
                self.assertTrue(comparison["shodaVysledku"])

    def test_survey(self):
        args = ("--subjekt", "simona", "--strict")
        base = self.both(20, *args, "--ucel", "vyplaty")
        self.assertIsNone(base["varianty"][0]["osoby"]["simona"]["tokPoOdvodech"])
        self.assertEqual(base["varianty"][1]["udaje"]["simona"]["zamestnani"], 0)
        for name, purpose in (("Jen výplaty", "vyplaty"), ("Výplaty obou firem", "tok")):
            result = query(self.root / "20/plan.md", "run", *args, "--pruzkum", name, "--ucel", purpose)
            group, = result["skupiny"]
            self.assertEqual((group["platne"], group["nepripustne"]), (4, 5))
            self.assertEqual(sorted(r["hodnota"] for r in result["kontrola"]["polozky"]), [0, 25500, 25500, 51000])
            if purpose == "vyplaty":
                self.assertEqual(group["nejlepsi"], [])
                self.assertTrue(group["duvod"])
            else:
                self.published(20, base["kontrola"]["polozky"][0]["hodnota"], group["hodnota"])
                best, = [v for v in result["varianty"] if v["nazev"] in group["nejlepsi"]]
                self.assertEqual(best["volby"], {"vlna.vyplataZisku": 60000, "nitka.vyplataZisku": 60000})


class InvestorVisitTests(LinkedVisitCase):
    root = CASES / "2026-12-19-derivaty"

    def test_foreign_dividend_without_derivatives(self):
        data = self.both(22, "--ucel", "dan", "--strict")
        self.assertEqual([item["hodnota"] for item in data["kontrola"]["polozky"]], [59160, 64160])
        first, second = compile_document(self.root / "22/plan.md").data["varianty"]
        self.assertNotIn("ostatni", first)
        self.assertNotIn("ostatni", second)
        source, = first["zapocetZahranicniDane"]
        self.assertEqual(source["dan"], 15000)
        self.assertEqual(second["zapocetZahranicniDane"], [dict(source, dan=10000)])


class AnnualInvestorVisitTests(InvestorVisitTests):
    root = CASES / "2026-12-19-rocni-derivaty"


class OwnerInvestorVisitTests(LinkedVisitCase):
    root = CASES / "2026-12-19-investor"

    def test_company_and_private_income(self):
        for name in ("vypis.csv", "poplatky.csv"):
            self.assertEqual((self.root / "23" / name).read_bytes(), (CASES.parent / "zadani/23" / name).read_bytes())
        result = self.both(23, "--subjekt", "ja", "--ucel", "tok", "--strict", added=4)
        rows = result["varianty"]
        people = [v["osoby"]["ja"] for v in rows]
        self.assertEqual([p["tokPoOdvodech"] for p in people],
                         [747888, 924048, 1002888, 781890, 958050, 1036890, 1036890])
        self.assertEqual([p["danPoBonusu"] for p in people], [66512, 102512, 66512, 77510, 113510, 77510, 77510])
        self.assertEqual([v["firmy"]["a"]["poDani"] for v in rows],
                         [945830, 692120, 945830, 945830, 692120, 945830, 945830])
        for row, left, paid in zip(rows[-4:], ((600000, 400000), (600000, 400000), (0, 400000), (600000, 100000)),
                                   (0, 0, 600000, 300000)):
            firms = row["firmy"]
            self.assertEqual(tuple(firms[k]["nerozdeleno"] for k in ("b", "c")), left)
            self.assertEqual(sum(f["vyplaceno"] for f in firms.values()), paid)
            self.assertEqual((firms["b"]["poDani"], firms["c"]["poDani"]), (474000, 237000))


class LinkedStatementVisitTests(OwnerInvestorVisitTests):
    root = CASES / "2026-12-20-investor"

    def test_statement_matches_original_transfer(self):
        def calculate_plan(folder):
            return run_model(compile_document(folder / "23/plan.md").data, "propojene")

        previous = calculate_plan(OwnerInvestorVisitTests.root)
        current = calculate_plan(self.root)
        self.assertEqual(len(current["doklady"]), 4)
        self.assertEqual([{k: v for k, v in doc.items() if k != "broker"} for doc in current["doklady"]],
                         previous["doklady"])
        for i, (a, b) in enumerate(zip(previous["varianty"], current["varianty"])):
            with self.subTest(variant=b["nazev"]):
                self.assertEqual(a["firmy"], b["firmy"])
                owner = b["osoby"]["ja"]
                self.assertEqual(owner, dict(a["osoby"]["ja"], tokBrokera=284000 if i < 3 else 289000))
                data = b["udaje"]["ja"]
                self.assertEqual(data["broker"]["udalosti"]["rijen"]["srazka"], 300 if i < 3 else 100)
                self.assertNotIn("zapocetZahranicniDane", data)
                self.assertNotIn("akcie", data.get("ostatni", {}))
        first = current["varianty"][0]["osoby"]["ja"]
        self.assertEqual(first["zapocet"], dict(citatel=599949, jmenovatel=40))
        self.assertEqual(current["varianty"][3]["osoby"]["ja"]["zapocet"], 10000)


class GroupingVisitTests(unittest.TestCase):
    def test_return_with_selection(self):
        folder = CASES / "2026-12-20-vyklady/24"
        path = folder / "plan.md"
        for name in ("vypis.csv", "poplatky.csv"):
            self.assertEqual((folder / name).read_bytes(), (CASES / "2026-12-20-investor/23" / name).read_bytes())
        options = ["--pruzkum", "Výplata", "--subjekt", "ja", "--strict"]
        with tempfile.TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / "prvni.json"
            with first_visit(folder / "opce.md") as source:
                first = source.parent / "plan.md"
                pending = query(first, "pending")["oddily"]
                self.assertTrue(all(v["otevreneVyklady"][0]["pole"] == "ja.volbaVykladu.seskupeni" for v in pending))
                query(first, "snapshot", *options, "--vyklady", "--obe-korekce", "--out", snapshot)
                saved = snapshot.read_bytes()
                original = json.loads(saved)
            # Puvodni soubory uz nejsou dostupne. Druha navsteva prida pouze pracovni volbu.
            initial = original["vysledek"]
            data = compile_document(path, survey="Výplata").data
            choice = data["varianty"][0]["udaje"]["ja"].pop("volbaVykladu")
            self.assertEqual(choice, {"seskupeni": "derivatives.grouping.separate"})
            self.assertEqual(original["vstup"], data)
            current = query(path, "vyklady", *options, "--obe-korekce")
            single = query(path, "run", *options)
            self.assertEqual(single["rozhodnuti"], current["doklady"][1]["rozhodnuti"])
            self.assertEqual([s["jedinySpolecny"] for s in current["zavery"]], ["Výplata C"] * 2)
            self.assertEqual(initial["zavery"], current["zavery"])
            self.assertFalse(any(v["ulozeno"] for v in initial["vetve"]))
            self.assertEqual([v["hodnota"] for v in initial["vetve"]], [v["hodnota"] for v in current["vetve"]])
            self.assertTrue(query(snapshot, "compare")["shodaVysledku"])
            self.assertEqual(snapshot.read_bytes(), saved)


class OwnerVisitTests(LinkedVisitCase):
    root = CASES / "2026-12-19-spolecnik"

    def test_equal_net_payouts(self):
        result = self.both(21, "--subjekt", "ja", "--ucel", "vyplaty", "--strict")
        rows = result["varianty"]
        self.assertEqual([v["osoby"]["ja"]["vyplaty"] for v in rows], [0, 306000, 306000, 255000, 306000])
        self.assertEqual([v["firmy"]["c"]["nerozdeleno"] for v in rows], [310000, 310000, 310000, 10000, 10000])
        self.assertEqual(rows[-1]["firmy"]["b"]["nerozdeleno"], 680000)

        table = (self.root / "README.md").read_text(encoding="utf-8").splitlines()
        for label, row in zip(("Bez výplaty", "A", "B", "C", "B + C"), rows):
            with self.subTest(case=label):
                owner = row["osoby"]["ja"]
                firms = row["firmy"]
                total = sum(row["udaje"][key]["vyplataZisku"] for key in firms)
                others = sum(firm["ostatnimHrube"] for firm in firms.values())
                values = (total, owner["hrubePodily"], owner["vyplaty"], others)
                self.assertIn(f"| {label} | " + " | ".join(f"{n:,}".replace(",", " ") for n in values) + " |", table)
                self.assertIsNone(owner["tokPoOdvodech"])

        errors = query(self.root / "21/plan.md", "run", "--subjekt", "ja", "--ucel", "tok", "--strict", error=True)
        self.assertIn("subjekt.chybi", [e["id"] for e in errors["chyby"]])


if __name__ == "__main__":
    unittest.main()
