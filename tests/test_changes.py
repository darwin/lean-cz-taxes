#!/usr/bin/env python3
"""Zmeny zdedenych hodnot a seznamu ve variantach, letech a pruzkumech, skladani variant, puvod a jistota."""

from itertools import permutations
import html
import json
import re
import shutil
import unittest

from fixtures import ROOT
from fixtures.markdown import blocks
from fixtures.scenario import EXAMPLES, ScenarioCase

from model_cli import run_model
from scenario_reader import ScenarioError
from scenarios import compile_document

HEADER = "verze 1\nrok 2026\n"
TRADE = HEADER + """varianta A
    osvc.zivnost = 1 000 000
    osvc.vydaje = pausal
    tok.prijato = 900 000
    tok.zaplaceno = 100 000
"""
SALE = HEADER + """varianta A
    dph.platceOd = 1.1.2025
    dph.prodeje.servis:
        druh = sluzba
        datum = 31. 1. 2026
        cena = 12 100,50
        sDani = ano
        sazba = 21 %
        zarazeni = Servis
        puvod = Objednávka
        platby.a:
            datum = 31. 3. 2026
            castka = 12 100,50
"""
PLAN = HEADER + """osoba jan Jan
    prohlaseniU = dilna
osoba eva Eva
    prohlaseniU = dilna
firma dilna Dílna
    mzda.jan = 40 000
    mzda.eva = 30 000
    starsiZisk = 0
    vyplataZisku = 0
    vysledekPredMzdou = 3 000 000
    ucast.jan.podilNaZisku = 60 %
    ucast.jan.podilNaKapitalu = 60 %
    ucast.eva.podilNaZisku = 40 %
    ucast.eva.podilNaKapitalu = 40 %
varianta A
"""
YEARS = """verze 1
roky
rok 2025
    osvc.zivnost = 1 000 000
    tok.prijato = 1 000 000
    tok.zaplaceno = 0
rok 2026 z 2025
"""
WORK = HEADER + """varianta A
    prace.osoba = 1
    prace.vztahy:
""" + "".join(f"""        - platce = 1
          vztah = 1
          mesic = {month}
          druh = pomer
          sjednano = 45 000
          castka = 45 000
          prohlaseni = ano
          rizikoveSmeny:
              - pocet = 3
                delka = 8
""" for month in (4, 5, 6))


class ChangeCase(ScenarioCase):
    def compiled(self, code, **options):
        return compile_document(self.write(code), **options)

    def fields(self, code, part=-1, **options):
        """Vlastni pole posledni varianty nebo roku tak, jak pujdou do modelu."""
        return {key: value for key, (value, _) in self.compiled(code, **options).sections[part].inputs.entries.items()}

    def variant(self, base, *lines):
        return base + "varianta B z A\n" + "".join(f"    {line}\n" for line in lines)

    def problem(self, code):
        """Prvni chyba. Misto je radek a sloupec v bloku scenare, chyba modelu ma pred polem i poradi varianty."""
        first = json.loads(self.cli("over", self.write(code), "--json", error=True))["chyby"][0]
        field = re.sub(r"^\$(\.varianty\[1\])?\.", "", first.get("pole", ""))
        return first["zprava"], code.splitlines()[first["radek"] - 4].strip(), first["sloupec"], field

    def evidence(self, code):
        """Podklady variant z HTML zpravy. U kazde zvlast radky zvyraznene jako zmena proti zakladu a ostatni."""
        page = self.cli("zprava", self.write(code), "--html").replace("\u00a0", " ")
        result = []
        while (part := page.partition(f'id="source-{len(result)}"')[2].split("</details>")[0]):
            found = {True: [], False: []}
            for row in re.findall(r"<tr.*?</tr>", part)[1:]:
                found["highlight" in row].append(tuple(html.unescape(cell) for cell in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row)))
            result.append((found[True], found[False]))
        return result


class ChangeTests(ChangeCase):
    def test_numbers(self):
        """Podil se pocita ze zdedene hodnoty, vysledek je na cele koruny nebo halere, polovina nahoru."""
        def result(base, change, key="osvc.zivnost"):
            return self.fields(HEADER + f"varianta A\n    {key} = {base}\nvarianta B z A\n    {key} {change}\n")[key]

        for base, change, expected in (
                ("1 500 000", "+= 200 000 Kč", 1700000), ("1 500 000", "-= 200_000", 1300000), ("1 500 000", "+= 0", 1500000),
                ("1 500 000", "+= 2,5 %", 1537500), ("1 500 000", "+= 2.5%", 1537500), ("1 500 001", "-= 33,3333 %", 1000001),
                ("10", "+= 5 %", 11), ("9", "+= 5 %", 9), ("30", "-= 5 %", 29), ("31", "-= 5 %", 29), ("100", "-= 100 %", 0)):
            with self.subTest(base=base, change=change):
                self.assertEqual(result(base, change), expected)
        for key, base, change, expected in (
                ("ostatni.cpPrijmy", "0,10", "+= 0,20", "0.3"), ("ostatni.cpPrijmy", "100,05", "+= 10 %", "110.06"),
                ("ostatni.cpPrijmy", "100,05", "-= 0,05", "100"), ("odpocty.urokyMesicu", "6", "+= 6", "12")):
            with self.subTest(key=key, change=change):
                self.assertEqual(str(result(base, change, key)), expected)

    def test_dates(self):
        """Mesic a rok zustanou v kalendari. Kratsi mesic zkrati den, na pracovni den se nic neposouva."""
        for change, expected in (
                ("+= 1 den", "2026-02-01"), ("-= 31 dní", "2025-12-31"), ("+= 2 dny", "2026-02-02"), ("+= 10 dnu", "2026-02-10"),
                ("+= 1 měsíc", "2026-02-28"), ("+= 2 mesice", "2026-03-31"), ("-= 11 měsíců", "2025-02-28"), ("+= 25 mesicu", "2028-02-29"),
                ("+= 1 rok", "2027-01-31"), ("-= 2 roky", "2024-01-31"), ("+= 5 let", "2031-01-31")):
            with self.subTest(change=change):
                self.assertEqual(self.fields(self.variant(SALE, "dph.prodeje.servis.datum " + change)),
                                 {"dph.prodeje.servis.datum": expected})

    def test_follows_base(self):
        """Smysl zapisu: po oprave zakladu se posunou i vsichni potomci, na poradi radku nezalezi."""
        chain = TRADE + """varianta B z A
    tok.prijato += 200 000
    osvc.zivnost += 200 000
varianta C z B
    osvc.zivnost += 5 %
varianta D z C
    osvc.zivnost -= 60 000
"""
        for base, expected in (("1 000 000", [1000000, 1200000, 1260000, 1200000]), ("1 420 000", [1420000, 1620000, 1701000, 1641000])):
            sections = self.compiled(chain.replace("osvc.zivnost = 1 000 000", "osvc.zivnost = " + base)).sections
            self.assertEqual([part.inputs.entries["osvc.zivnost"][0] for part in sections], expected)

    def test_several_fields(self):
        """Vyctena pole jsou totez jako samostatne radky, vcetne sloupce hodnoty u kazdeho z nich."""
        pairs = (
            ("osvc.zivnost, tok.prijato += 200 000 Kč zdroj Smlouva", ["osvc.zivnost += 200 000 Kč zdroj Smlouva",
                                                                       "tok.prijato += 200 000 Kč zdroj Smlouva"]),
            ("osvc.zivnost , tok.prijato = 5", ["osvc.zivnost = 5", "tok.prijato = 5"]),
            ("odeber osvc.vydaje, tok", ["odeber osvc.vydaje", "odeber tok"]))
        for short, long in pairs:
            with self.subTest(short=short):
                self.assertEqual(self.compiled(self.variant(TRADE, short)).data, self.compiled(self.variant(TRADE, *long)).data)
        family = PLAN.replace("varianta A\n", "domacnost rodina Rodina\n    clenove, spravci: jan eva\nvarianta A\n")
        own = self.fields(family)
        self.assertEqual((own["rodina.clenove"], own["rodina.spravci"]), (["jan", "eva"], ["jan", "eva"]))

    def test_linked_plan(self):
        """Ve skupine i v propojenem planu patri zmena k poli konkretniho subjektu."""
        code = self.variant(PLAN, "dilna:", "    mzda.jan, mzda.eva += 5 000", "    ucast.jan:",
                            "        podilNaZisku, podilNaKapitalu -= 10", "dilna.ucast.eva.podilNaZisku += 10",
                            "dilna.ucast.eva.podilNaKapitalu += 10")
        self.assertEqual(self.fields(code), {
            "dilna.mzda.jan": 45000, "dilna.mzda.eva": 35000, "dilna.ucast.jan.podilNaZisku": 50,
            "dilna.ucast.jan.podilNaKapitalu": 50, "dilna.ucast.eva.podilNaZisku": 50, "dilna.ucast.eva.podilNaKapitalu": 50})

    def test_named_rows(self):
        """U pojmenovaneho dokladu se zmeni jedine pole, do modelu jde cely seznam."""
        code = self.variant(SALE, "dph.prodeje.servis:", "    cena, platby.a.castka -= 10 %", "    platby.a.datum += 10 dni")
        row = json.loads(self.cli("preloz", self.write(code)))["varianty"][1]["dph"]["prodeje"][0]
        self.assertEqual((row["id"], row["cena"], row["datum"]), ("servis", 10890.45, "2026-01-31"))
        self.assertEqual(row["platby"], [{"castka": 10890.45, "datum": "2026-04-10"}])

    def test_years(self):
        """Zaklad roku je predchozi rok po vynechani poli, ktera patri jen jemu."""
        series = YEARS + "    osvc.zivnost += 10 %\nrok 2027 z 2026\n    osvc.zivnost -= 50 000\n"
        document = self.compiled(series)
        self.assertEqual([part.inputs.entries["osvc.zivnost"][0] for part in document.sections], [1000000, 1100000, 1050000])
        self.assertEqual(document.data["roky"][2], {"rok": 2027, "zmeny": {"osvc": {"zivnost": 1050000}}})
        self.assertEqual(self.problem(YEARS + "    tok.prijato += 5")[1:], ("tok.prijato += 5", 5, "tok.prijato"))
        loans = """verze 1
roky
rok 2020
    odpocty.uroky = 100 000
    odpocty.urokyMesicu = 6
rok 2021 z 2020
    odpocty.urokyStare -= 10 %
    odpocty.urokyStareMesicu += 6
"""
        self.assertEqual(self.fields(loans), {"odpocty.urokyStare": 90000, "odpocty.urokyStareMesicu": 12})
        origin = json.loads(self.cli("ukaz", self.write(loans), "--json"))["roky"][1]["puvod"]["odpocty.urokyStare"]
        self.assertEqual((origin["zmena"]["pred"], origin["zmena"]["puvod"]["radek"]), (100000, 7))

    def test_survey(self):
        """Volby pruzkumu mohou byt zmeny proti jeho zakladu. Do vysledku i prekladu jdou pevne castky."""
        survey = "prozkoumej Mzdy z B\n    subjekt = jan\n    cil = nejnizsiDan\n    dilna.mzda.jan"
        code = self.variant(PLAN, "dilna.mzda.jan += 5 000") + survey
        fixed = self.compiled(code + " = [45 000, 55 000, 47 250]").data
        for change in ("+= [0, 10 000, 5 %]", "+= [0; 10 000; 5 %]", "+= [0 10_000 5%]"):
            with self.subTest(change=change):
                self.assertEqual(self.compiled(code + " " + change).data, fixed)
        several = code + ", dilna.mzda.eva += [0, 1 000]"
        self.assertEqual([(o["pole"], o["hodnoty"]) for o in self.compiled(several).data["pruzkumy"][0]["volby"]],
                         [("dilna.mzda.jan", [45000, 46000]), ("dilna.mzda.eva", [30000, 31000])])
        shown = self.cli("ukaz", self.write(code + " -= [0, 1 000]"), "--pruzkum", "Mzdy")
        self.assertIn("-[0, 1 000] od 45 000 z plán.md:22:5, +5 000 k 40 000 z plán.md:11:5)", shown)

    def test_survey_estimate(self):
        """Pevna volba odhad v zakladu nahradi i v radcich seznamu, zmena proti nemu z nej vychazi dal."""
        survey = "prozkoumej Mzdy z A\n    subjekt = jan\n    cil = nejnizsiDan\n    dilna.mzda.jan "
        halves = "mzda.jan:\n        - castka = ~40 000\n        - castka = 45 000"
        for wage, choice, expected in (("mzda.jan = ~40 000", "= [40 000, 50 000]", set()),
                                       ("mzda.jan = ~40 000", "+= [0, 10 000]", {"dilna.mzda.jan"}),
                                       (halves, "= [40 000, 50 000]", set())):
            with self.subTest(wage=wage, choice=choice):
                path = self.write(PLAN.replace("mzda.jan = 40 000", wage) + survey + choice)
                control = json.loads(self.cli("spocitej", path, "--pruzkum", "Mzdy", "--json"))["kontrola"]
                self.assertEqual({note["pole"] for note in control["upozorneni"] if note["id"] == "vstup.odhad"}, expected)

    def test_certainty(self):
        """Odhad a otaznik plati i pro vysledek, at stoji v zakladu, nebo ve zmene. Potvrzeny je, jen kdyz jsou potvrzene obe casti."""
        def outcome(base, change):
            code = TRADE.replace("osvc.zivnost = 1 000 000", "osvc.zivnost = " + base)
            path = self.write(self.variant(code, "osvc.zivnost += " + change))
            part = json.loads(self.cli("otazky", path, "--json"))["oddily"][1]
            found = [(kind, item["radek"]) for kind in ("chybi", "odhady") for item in part[kind]]
            if any(kind == "chybi" for kind, _ in found):
                return found
            return found, json.loads(self.cli("ukaz", path, "--json"))["varianty"][1]["puvod"]["osvc.zivnost"].get("potvrzeno")

        # Hlaseni vede na radek, na kterem otaznik nebo odhad skutecne stoji.
        self.assertEqual(outcome("1 000 000", "5"), ([], None))
        self.assertEqual(outcome("~1 000 000", "5"), ([("odhady", 7)], None))
        self.assertEqual(outcome("1 000 000", "~5 %"), ([("odhady", 12)], None))
        self.assertEqual(outcome("?", "5"), [("chybi", 7)])
        self.assertEqual(outcome("1 000 000", "? zdroj Banka"), [("chybi", 12)])
        self.assertEqual(outcome("~1 000 000", "?"), [("chybi", 12)])
        self.assertEqual(outcome("1 000 000 potvrzeno 3.2.2026", "5"), ([], None))
        self.assertEqual(outcome("1 000 000", "5 potvrzeno 3.2.2026"), ([], None))
        self.assertEqual(outcome("1 000 000 potvrzeno 3.2.2026", "5 potvrzeno 5.2.2026"), ([], "2026-02-03"))

    def test_unknown_base(self):
        """Otaznik se dedi, dokud ho nenahradi pevna hodnota. Ostatni varianty lze zatim pocitat."""
        code = TRADE.replace("osvc.zivnost = 1 000 000", "osvc.zivnost = ?") + """varianta B z A
    osvc.zivnost += 5 %
varianta C z B
    osvc.zivnost = 500 000
varianta D z C
    osvc.zivnost += 5 %
"""
        data = json.loads(self.cli("ukaz", self.write(code), "--pripravene", "--json"))
        self.assertEqual([(v["nazev"], v["vstup"]["osvc"]["zivnost"]) for v in data["varianty"]], [("C", 500000), ("D", 525000)])
        self.assertEqual([v["nazev"] for v in data["vynechane"]], ["A", "B"])

    def test_origin(self):
        """U zmenene hodnoty dohledame vlastni radek, hodnotu pred zmenou i cely retez zakladu."""
        code = TRADE.replace("= 1 000 000", "= 1 000 001 zdroj Evidence potvrzeno 3.2.2026") + """varianta B z A
    osvc.zivnost += 200 000 Kč zdroj Smlouva
varianta C z B
    osvc.zivnost -= 5 %
"""
        path = self.write(code)
        self.assertIn("osvc.zivnost = 1 140 001  (plán.md:14:5, přesně 1 140 000,95, -5 % od 1 200 001 z plán.md:12:5, Smlouva, "
                      "+200 000 Kč k 1 000 001 z plán.md:7:5, Evidence, potvrzeno 2026-02-03)", self.cli("ukaz", path))
        site = json.loads(self.cli("ukaz", path, "--json"))["varianty"][2]["puvod"]["osvc.zivnost"]
        change, base = site["zmena"], site["zmena"]["puvod"]
        self.assertEqual((site["radek"], site["stav"], change["zapis"], change["pred"], change["presne"]),
                         (14, "znamy", "-5 %", 1200001, 1140000.95))
        self.assertEqual((base["radek"], base["zdroj"], base["zmena"]["zapis"], base["zmena"]["pred"]),
                         (12, "Smlouva", "+200 000 Kč", 1000001))
        self.assertEqual({k: base["zmena"]["puvod"][k] for k in ("radek", "zdroj", "potvrzeno")},
                         {"radek": 7, "zdroj": "Evidence", "potvrzeno": "2026-02-03"})
        self.assertNotIn("presne", base["zmena"])

    def test_other_sources(self):
        """Zaklad muze byt vlozeny podklad, objekt JSON i varianta prevzata do rady let."""
        self.write("verze 1\nosvc.zivnost = 1 000 000 zdroj Výpis\nosvc.vydaje = pausal", "podklad.md")
        plan = self.variant("verze 1\nrok 2025\npouzij podklad.md\nvarianta A\n", "osvc.zivnost += 5 %")
        site = self.compiled(plan).sections[1].sources["osvc.zivnost"]
        self.assertEqual((site.shift.base.file, site.shift.base.origin), ("podklad.md", "Výpis"))
        self.write(plan, "plan.md")
        years = "verze 1\nroky\nrok 2025\n    prevezmi plan.md variantu B\nrok 2026 z 2025\n    osvc.zivnost += 50 000\n"
        self.assertEqual(self.fields(years), {"osvc.zivnost": 1100000})
        packed = HEADER + 'varianta A\n    osvc = {"zivnost": 100, "vydaje": "pausal"}\n'
        self.assertEqual(self.fields(self.variant(packed, "osvc.zivnost += 5")), {"osvc.zivnost": 105})

    def test_outputs(self):
        """Prekladem, snimkem ani zpravou neprojde znacka zmeny, jen pevna castka. Zprava k ni pripoji zapis."""
        code = self.variant(TRADE, "osvc.zivnost, tok.prijato += 200 000 Kč")
        self.assertEqual(self.evidence(code)[1][0], [("osvc.zivnost", "1 000 000 → 1 200 000", "+200 000 Kč k 1 000 000"),
                                                     ("tok.prijato", "900 000 → 1 100 000", "+200 000 Kč k 900 000")])
        path = self.write(code)
        data = json.loads(self.cli("preloz", path))
        self.assertEqual(data["varianty"][1], {"nazev": "B", "zaklad": "A", "osvc": {"zivnost": 1200000}, "tok": {"prijato": 1100000}})
        snapshot = self.root / "snimek.json"
        self.cli("snimek", "vytvor", path, "--vystup", snapshot)
        self.assertEqual(json.loads(snapshot.read_text(encoding="utf-8"))["udaje"][1]["osvc.zivnost"]["zmena"],
                         {"zapis": "+200 000 Kč", "pred": 1000000, "puvod": {"stav": "znamy"}})
        self.assertIn("Výsledek včetně dokladů se shoduje.", self.cli("snimek", "porovnej", snapshot))

    def test_errors(self):
        """Chyba ukaze na radek a sloupec zmeny a poradi, co zapsat misto ni."""
        derived = lambda *lines: self.variant(TRADE, *lines)
        inherited = "Tady zapište hodnotu pomocí =."
        survey = PLAN + "prozkoumej Mzdy z A\n    subjekt = jan\n    cil = nejnizsiDan\n    "
        for code, message, line, column, field in (
                (derived("osvc.zivnost += -5"), "Směr změny určuje += nebo -=", "osvc.zivnost += -5", 21, "osvc.zivnost"),
                (derived("osvc.zivnost += hodně"), "Za += pište částku, podíl nebo dobu", "osvc.zivnost += hodně", 21, "osvc.zivnost"),
                (derived("osvc.zivnost -= [1, 2]"), "pole není seznam", "osvc.zivnost -= [1, 2]", 5, "osvc.zivnost"),
                (derived("osvc.zivnost +="), "Doplňte hodnotu nebo ?", "osvc.zivnost +=", 20, "osvc.zivnost"),
                (derived("osvc.zivnost += 600.000"), "Tisíce oddělte mezerou", "osvc.zivnost += 600.000", 21, "osvc.zivnost"),
                (derived("osvc.zivnost += 2,500 %"), "Tisíce oddělte mezerou", "osvc.zivnost += 2,500 %", 21, "osvc.zivnost"),
                (derived("osvc.zivnost = +5"), "Zvýšení zděděné hodnoty zapište pomocí +=.", "osvc.zivnost = +5", 20, "osvc.zivnost"),
                (derived("osvc.zivnost *= 2"), "pole = hodnota nebo pole += změna", "osvc.zivnost *= 2", 5, ""),
                (derived("osvc.vydaje += 5"), "hodnotu tohoto pole nelze zvýšit ani snížit", "osvc.vydaje += 5", 5, "osvc.vydaje"),
                (derived("tok.zaplaceno, osvc.zivnosti += 5"), "Možná jste mysleli `zivnost`",
                 "tok.zaplaceno, osvc.zivnosti += 5", 20, "osvc.zivnosti"),
                (derived("osvc.zivnost += 5", "osvc.zivnost += 6"), "Kolize s polem", "osvc.zivnost += 6", 5, "osvc.zivnost"),
                (derived("osvc.zivnost, osvc.zivnost += 5"), "Kolize s polem", "osvc.zivnost, osvc.zivnost += 5", 19, "osvc.zivnost"),
                (derived("osvc, tok:", "    prijato = 5"), "otevřete vždy pro jedno pole", "osvc, tok:", 5, ""),
                (TRADE + "    najem.prijmy += 5", inherited, "najem.prijmy += 5", 5, "najem.prijmy"),
                (HEADER + "osvc.zivnost += 5\nvarianta A", inherited, "osvc.zivnost += 5", 1, "osvc.zivnost"),
                (YEARS + "    mesicPrehledu += 1", inherited, "mesicPrehledu += 1", 5, "mesicPrehledu"),
                (self.variant(HEADER + "varianta A\n    dpp:\n        - platce = 1\n          mesic = 1\n          odmeny: 5\n"
                              "          prohlaseni = ano\n", "dpp:", "    - platce = 1", "      mesic += 1"),
                 "Za pomlčkou je celý nový řádek, hodnoty zapište pomocí =.", "mesic += 1", 11, "dpp[0].mesic"),
                (survey + "dilna.mzda.jan += 5 000", "V průzkumu uveďte seznam změn", "dilna.mzda.jan += 5 000", 23, "dilna.mzda.jan"),
                (survey + "dilna.mzda.jan += [5, -5]", "Směr změny určuje", "dilna.mzda.jan += [5, -5]", 27, "dilna.mzda.jan"),
                (survey + "seskupitPodle += [1]", "Volbu průzkumu zapište pomocí =.", "seskupitPodle += [1]", 5, "seskupitPodle")):
            with self.subTest(line=line):
                found = self.problem(code)
                self.assertIn(message, found[0])
                self.assertEqual(found[1:], (line, column, field))

    def test_documentation(self):
        """Ukazky v navodu odpovidaji skutecnemu vystupu prikazu ukaz."""
        text = (ROOT / "doc/scenare.md").read_text(encoding="utf-8").split("\n## Změny proti základu\n")[1].split("\n## ")[0]
        for part in text.split("\n### "):
            found = {kind: body for _, kind, body in blocks(part)}
            path = self.root / "plan.md"
            path.write_text("```berne\n" + found["berne"] + "\n```\n", encoding="utf-8")
            output = [line.strip() for line in self.cli("ukaz", path).splitlines()]
            for line in found["text"].splitlines():
                self.assertIn(line, output)


class ListTests(ChangeCase):
    def rows(self, *lines, base=WORK, key="prace.vztahy"):
        """Radky seznamu v odvozene variante, z pracovnich vztahu jen mesic, castka a smeny."""
        return [(row["mesic"], row["castka"], *(shift["pocet"] for shift in row["rizikoveSmeny"]))
                for row in self.fields(self.variant(base, *lines))[key]]

    def test_rows(self):
        """Vyber urci radky podle hodnot, vsechno ostatni v nich zustane. Kolik jich ma byt, je videt ze zapisu."""
        same = lambda month: (month, 45000, 3)
        for lines, expected in (
                (["prace.vztahy[mesic = 5].castka += 2 000 Kč"], [same(4), (5, 47000, 3), same(6)]),
                (["prace.vztahy[platce = 1, mesic = 5..6].castka -= 10 %"], [same(4), (5, 40500, 3), (6, 40500, 3)]),
                (["prace.vztahy[mesic = 4, 6].castka = 50 000"], [(4, 50000, 3), same(5), (6, 50000, 3)]),
                (["prace.vztahy[mesic = 4 6, platce = 1].castka = 50 000"], [(4, 50000, 3), same(5), (6, 50000, 3)]),
                (["prace.vztahy[].castka, prace.vztahy[].sjednano = 50 000"], [(m, 50000, 3) for m in (4, 5, 6)]),
                (["prace.vztahy[mesic = 5].rizikoveSmeny[].pocet -= 1"], [same(4), (5, 45000, 2), same(6)]),
                (["prace.vztahy[mesic = 5].rizikoveSmeny[delka = 8].pocet = 0"], [same(4), (5, 45000, 0), same(6)]),
                (["prace.vztahy[mesic = 5].rizikoveSmeny +:", "    - pocet = 1", "      delka = 12"],
                 [same(4), (5, 45000, 3, 1), same(6)]),
                (["prace:", "    vztahy[mesic = 5]:", "        castka, sjednano += 1 000", "    vztahy[mesic = 6].castka = 1"],
                 [same(4), (5, 46000, 3), (6, 1, 3)]),
                (["odeber prace.vztahy[mesic = 4], prace.vztahy[platce = 1, mesic = 5]"], [same(6)]),
                (["odeber prace.vztahy[]"], []),
                (["odeber prace.vztahy[]", "prace.vztahy +:", "    - mesic = 7", "      castka = 5", "      rizikoveSmeny = []"], [(7, 5)]),
                (["odeber prace.vztahy[mesic = 4]", "prace.vztahy[mesic = 6].castka += 5",
                  "prace.vztahy +:", "    - mesic = 7", "      castka = 5", "      rizikoveSmeny = []"],
                 [same(5), (6, 45005, 3), (7, 5)])):
            with self.subTest(lines=lines):
                self.assertEqual(self.rows(*lines), expected)
        # Vynechane pole ma pri vyberu vychozi hodnotu z katalogu.
        self.assertEqual(self.rows("prace.vztahy[slevy = ne, mesic = 4].castka = 5"), [(4, 5, 3), same(5), same(6)])

    def test_rows_by_other_values(self):
        """Radek lze vybrat i podle dne, textu nebo priznaku a zmenit u nej den."""
        discounts = HEADER + """varianta A
    prace.slevyPojistneho:
        - druh = zaZamestnance
          platce = 1
          od = 1. 10. 2026
          oznameno = 5. 10. 2026
        - druh = starobniDuchodce
          platce = 1
          od = 1. 11. 2026
"""
        for choice in ("druh = zaZamestnance", 'druh = "zaZamestnance"', "od = 1. 10. 2026", "od = 1.10.2026", "od = 2026-10-01"):
            with self.subTest(choice=choice):
                found = self.fields(self.variant(discounts, f"prace.slevyPojistneho[{choice}].oznameno += 1 mesic"))
                self.assertEqual([row.get("oznameno") for row in found["prace.slevyPojistneho"]], ["2026-11-05", None])
        deals = HEADER + 'varianta A\n    dpp = [{"platce": 1, "mesic": 1, "odmeny": [100], "prohlaseni": false}, {"platce": 1, "mesic": 1, "odmeny": [200], "prohlaseni": true}]\n'
        found = self.fields(self.variant(deals, "dpp[prohlaseni = ano].odmeny[] += 50", "dpp[prohlaseni = ne].odmeny +: 5 6"))
        self.assertEqual([row["odmeny"] for row in found["dpp"]], [[100, 5, 6], [250]])

    def test_items(self):
        """Polozky seznamu hodnot pribudou na konci, ubrane zmizi a ostatni zustanou v poradi."""
        base = HEADER + "varianta A\n    osobni.ztpp = ano\n    osobni.mesiceZtpp: 1..5\n    osobni.skolkovne: 5 5\n"
        for lines, expected in (
                (["mesiceZtpp +: 7 8"], [1, 2, 3, 4, 5, 7, 8]), (["mesiceZtpp += [7, 8]"], [1, 2, 3, 4, 5, 7, 8]),
                (["mesiceZtpp +: 7..9"], [1, 2, 3, 4, 5, 7, 8, 9]), (["mesiceZtpp -: 2..4"], [1, 5]), (["mesiceZtpp -= [5]"], [1, 2, 3, 4]),
                (["odeber mesiceZtpp[]"], []), (["odeber mesiceZtpp[]", "mesiceZtpp +: 7"], [7]),
                (["mesiceZtpp +: 7", "mesiceZtpp -: 1"], [2, 3, 4, 5, 7]), (["mesiceZtpp -: 1", "mesiceZtpp +: 7"], [2, 3, 4, 5, 7])):
            with self.subTest(lines=lines):
                found = self.fields(self.variant(base, "osobni:", *("    " + line for line in lines)))
                self.assertEqual(found["osobni.mesiceZtpp"], expected)
        self.assertEqual(self.fields(self.variant(base, "osobni.skolkovne +: 5"))["osobni.skolkovne"], [5, 5, 5])
        family = PLAN.replace("varianta A\n", "domacnost rodina Rodina\n    clenove: jan\nvarianta A\n")
        self.assertEqual(self.fields(self.variant(family, "rodina.clenove +: eva"))["rodina.clenove"], ["jan", "eva"])

    def test_wages(self):
        """Mzda pro rok nebo pololeti se rozepise na mesice, jen kdyz ji zmena rozdeli."""
        change = "dilna.mzda.jan[mesic = 11..12] += 5 000"
        for wage, lines, expected in (
                ("= 40 000", [change], [40000] * 10 + [45000] * 2),
                (": 40_000 50_000", [change], [40000] * 6 + [50000] * 4 + [55000] * 2),
                (": 6x0 6x30_000", ["dilna.mzda.jan[mesic = 1] = 20 000", change], [20000] + [0] * 5 + [30000] * 4 + [35000] * 2),
                (".castka = 40 000", ["dilna.mzda.jan[mesic = 12].castka += 10 %"], [{"castka": 40000}] * 11 + [{"castka": 44000}]),
                ("= 40 000", ["dilna.mzda.jan[mesic = 12]:", "    castka += 10 %", "    do = 15"],
                 [40000] * 11 + [{"castka": 44000, "do": 15}]),
                ("= 40 000", ["dilna.mzda.jan[] += 1"], [40001] * 12)):
            with self.subTest(wage=wage, lines=lines):
                found = self.fields(self.variant(PLAN.replace("mzda.jan = 40 000", "mzda.jan" + (" " if wage[0] == "=" else "") + wage), *lines))
                self.assertEqual(found, {"dilna.mzda.jan": expected})

    def test_layers(self):
        """Zaklad muze byt podklad, prevzata varianta i predchozi rok. Dalsi varianta meni uz zmeneny seznam."""
        chain = self.variant(WORK, "prace.vztahy[mesic = 5].castka += 5 000", "odeber prace.vztahy[mesic = 4]") + \
            "varianta C z B\n    prace.vztahy[].castka -= 10 %\n"
        self.assertEqual([row["castka"] for row in self.fields(chain)["prace.vztahy"]], [45000, 40500])
        self.write("verze 1\n    vztahy[mesic = 6].castka += 7", "zmeny.md")
        included = self.variant(WORK, "prace:", "    pouzij zmeny.md")
        self.assertEqual(self.fields(included)["prace.vztahy"][2]["castka"], 45007)
        self.write(self.variant(HEADER.replace("2026", "2025") + "varianta A\n    osobni.mesiceInvalidity: 1 2\n    osobni.invalidita = 1\n",
                                "osobni.mesiceInvalidity +: 3"), "plan.md")
        years = "verze 1\nroky\nrok 2025\n    prevezmi plan.md variantu B\nrok 2026 z 2025\n    osobni.mesiceInvalidity -: 1\n"
        self.assertEqual(self.fields(years), {"osobni.mesiceInvalidity": [2, 3]})

    def test_origin(self):
        """Nezmenena cast vede na zaklad, zmenena na oba zapisy a pridany radek jen na vlastni. Odebrany nezanecha nic."""
        code = WORK.replace("          castka = 45 000\n", "          castka = ~45 000 zdroj Vymer\n", 2).replace(
            "mesic = 4\n", "mesic = 4 zdroj Smlouva\n") + """varianta B z A
    odeber prace.vztahy[mesic = 4]
    prace.vztahy[mesic = 5].castka += 5 % zdroj Dodatek
    prace.vztahy[mesic = 6]:
        slevy = ano
    prace.vztahy +:
        - platce = 1
          vztah = 1
          mesic = 7
          druh = pomer
          sjednano = 45 000
          castka = 45 000
          prohlaseni = ano
varianta C z B
    prace.vztahy[mesic = 5].castka = 50 000
"""
        path = self.write(code)
        lines = [line.strip() for line in self.cli("ukaz", path, "--pripravene").split("\nB\n")[1].splitlines()]
        second, third = lines[:lines.index("C")], lines[lines.index("C"):]
        at = lambda text, nth=0: [i for i, line in enumerate(code.splitlines(), 4) if text in line][nth]
        self.assertIn(f"prace.vztahy[0].castka = 47 250  (plán.md:{at('+= 5 %')}:5, odhad, Dodatek, +5 % k 45 000 z "
                      f"plán.md:{at('castka = ~', 1)}:11, odhad, Vymer)", second)
        self.assertIn(f"prace.vztahy[0].mesic = 5  (plán.md:{at('mesic = 5')}:11)", second)
        self.assertIn(f"prace.vztahy[1].slevy = ano  (plán.md:{at('slevy = ano')}:9)", second)
        self.assertIn(f"prace.vztahy[2].mesic = 7  (plán.md:{at('mesic = 7')}:11)", second)
        self.assertNotIn("Smlouva", "".join(second))
        # Pevna castka odhad ze zakladu nahradi, do puvodu proto uz nepatri.
        self.assertIn(f"prace.vztahy[0].castka = 50 000  (plán.md:{at('= 50 000')}:5)", third)

    def test_origin_of_values(self):
        """Seznam hodnot je jedna hodnota. Zmeny na sebe navazuji v poradi zapisu, presny vysledek ukazeme jen u podilu."""
        code = HEADER + """varianta A
    zamestnani = 500 000
    osobni.ztpp = ano
    osobni.mesiceZtpp: 1..3 zdroj Prukaz
varianta B z A
    osobni.mesiceZtpp +: 4 5
    osobni.mesiceZtpp -: 1 zdroj Odebrani
"""
        path = self.write(code)
        self.assertIn("osobni.mesiceZtpp = [2,3,4,5]  (plán.md:12:5, Odebrani, -[1] od [1,2,3,4,5] z plán.md:11:5, "
                      "+[4 5] k [1,2,3] z plán.md:9:5, Prukaz)", self.cli("ukaz", path))
        last = json.loads(self.cli("ukaz", path, "--json"))["varianty"][1]["puvod"]["osobni.mesiceZtpp"]
        first = last["zmena"]["puvod"]
        self.assertEqual((last["radek"], last["zmena"]["zapis"], last["zmena"]["pred"]), (12, "-[1]", [1, 2, 3, 4, 5]))
        self.assertEqual((first["radek"], first["zmena"]["zapis"], first["zmena"]["pred"]), (11, "+[4 5]", [1, 2, 3]))
        self.assertEqual(first["zmena"]["puvod"], {"soubor": "plán.md", "radek": 9, "sloupec": 5, "stav": "znamy", "zdroj": "Prukaz"})
        wages = PLAN.replace("mzda.jan = 40 000", "mzda.jan = 40 001")
        shown = lambda *lines: next(line.strip() for line in self.cli("ukaz", self.write(self.variant(wages, *lines))).splitlines()
                                    if "[40" in line)
        raised = "[40001,40001,40001,40001,40001,40001,40001,40001,40001,40001,40001,42001]"
        self.assertEqual(shown("dilna.mzda.jan[mesic = 12] += 5 %"), f"dilna.mzda.jan = {raised}  (plán.md:22:5, přesně 42 001,05, "
                         "[mesic = 12] +5 % k 40 001 z plán.md:11:5)")
        self.assertEqual(shown("dilna.mzda.jan[mesic = 12] = 42 001"),
                         f"dilna.mzda.jan = {raised}  (plán.md:22:5, [mesic = 12] = 42 001 místo 40 001 z plán.md:11:5)")

    def test_certainty(self):
        """Odhad patri jen casti, ktere se tyka. Neznamy seznam zustane neznamy, dokud ho nenahradi cely novy."""
        def pending(base, *lines):
            part = json.loads(self.cli("otazky", self.write(self.variant(base, *lines)), "--json"))["oddily"][1]
            return {kind: [item["pole"] for item in part[kind]] for kind in ("chybi", "odhady") if part[kind]}

        april = WORK.replace("castka = 45 000", "castka = ~45 000", 1)
        amount = ["prace.vztahy[0].castka"]
        self.assertEqual(pending(april, "prace.vztahy[mesic = 5].castka += 5"), {"odhady": amount})
        self.assertEqual(pending(april, "prace.vztahy[mesic = 4].castka += 5"), {"odhady": amount})
        self.assertEqual(pending(april, "prace.vztahy[mesic = 4].castka = 5"), {})
        self.assertEqual(pending(april, "odeber prace.vztahy[mesic = 4]"), {})
        self.assertEqual(pending(WORK, "prace.vztahy[mesic = 4].castka += ~5 %"), {"odhady": amount})
        self.assertEqual(pending(WORK, "prace.vztahy[mesic = 4].castka = ? zdroj Firma"), {"chybi": amount})
        self.assertEqual(pending(april.replace("~45 000", "?"), "prace.vztahy[mesic = 4].castka += 5"), {"chybi": amount})
        self.assertEqual(pending(april.replace("~45 000", "?"), "odeber prace.vztahy[mesic = 4]"), {})
        self.assertEqual(pending(april, "prace.vztahy +:", "    - mesic = 7", "      castka = ~5"),
                         {"odhady": [*amount, "prace.vztahy[3].castka"]})
        plain = HEADER + "varianta A\n    osobni.mesiceZtpp: 1 2\n    osobni.skolkovne = ?\n"
        whole = ["osobni.skolkovne"]
        self.assertEqual(pending(plain, "osobni.skolkovne +: 5", "osobni.mesiceZtpp +: ~3"),
                         {"chybi": whole, "odhady": ["osobni.mesiceZtpp"]})
        self.assertEqual(pending(plain, "osobni.skolkovne[] += 5", "osobni.mesiceZtpp -: ?"), {"chybi": ["osobni.mesiceZtpp", *whole]})
        self.assertEqual(pending(plain, "osobni.skolkovne: 5"), {})
        # Odebrani vseho nezakryje odhad pridane polozky, at stoji pred ni, nebo za ni.
        everything, added = "odeber osobni.mesiceZtpp[]", "osobni.mesiceZtpp +: ~3"
        for lines in ((everything, added), (added, everything)):
            self.assertEqual(pending(plain, *lines), {"chybi": whole, "odhady": ["osobni.mesiceZtpp"]})
        estimated = plain.replace(": 1 2", ": ~1 2")
        self.assertEqual(pending(estimated, everything), {"chybi": whole})
        self.assertEqual(pending(estimated, "osobni.mesiceZtpp -: 1"), {"chybi": whole, "odhady": ["osobni.mesiceZtpp"]})

    def test_shared_certainty(self):
        """Jeden zapis muze platit pro vic poli seznamu. Otazka i upozorneni na odhad jsou pak jedny, se spolecnou cestou."""
        rows = json.dumps([dict(platce=1, vztah=1, mesic=m, druh="pomer", sjednano=45000, castka=45000, prohlaseni=True) for m in (4, 5, 6)])
        listed = (HEADER + "varianta A\n    prace.osoba = 1\n    prace.vztahy = {}{} zdroj Firma{}\n").format
        field, wage = "prace.vztahy", PLAN.replace("mzda.jan = 40 000", "mzda.jan = ~40 000")
        for base, lines, expected in (
                (listed("~", rows, ""), [f"{field}[mesic = 5].castka = 50 000"], [field]),
                (listed("~", rows, ""), [f"{field}[mesic = 5].castka += 5 %"], [field]),
                (listed("~", rows, ""), [f"odeber {field}[mesic = 4..5]"], [f"{field}[0]"]),
                (listed("~", rows, ""), [f"{field}[mesic = 5].castka += ~5 %"], [field, f"{field}[1].castka"]),
                (listed("", rows, ""), [f"{field}[].castka += ~5 %"], [f"{field}[].castka"]),
                (listed("", rows, ""), [f"{field}[mesic = 4, 6].castka = ~50 000", f"{field}[mesic = 5].castka = ~1"],
                 [f"{field}[].castka", f"{field}[1].castka"]),
                (listed("", rows, ""), [f"{field} += ~" + rows.replace('"mesic": 4', '"mesic": 7').partition("}")[0] + "}]"], [f"{field}[3]"]),
                (WORK.replace("castka = 45 000", "castka = ~45 000"), [f"{field}[mesic = 5].sjednano = 1"],
                 [f"{field}[{i}].castka" for i in range(3)]),
                (wage, ["dilna.mzda.jan[mesic = 12]:", "    castka += 5", "    do = 15"], ["dilna.mzda.jan"])):
            with self.subTest(lines=lines):
                path = self.write(self.variant(base, *lines))
                part = json.loads(self.cli("otazky", path, "--json"))["oddily"][1]
                self.assertEqual([item["pole"] for item in part["odhady"]], expected)
                control = json.loads(self.cli("over", path, "--json"))["kontrola"]
                self.assertEqual({note["pole"] for note in control["upozorneni"] if note["id"] == "vstup.odhad" and note["nazev"] == "B"},
                                 set(expected))
        # Stejny odhad v zakladu i v odvozene variante spoji vypis do jednoho radku.
        path = self.write(self.variant(listed("~", rows, ""), f"{field}[mesic = 5].castka += 5 %"))
        self.assertEqual(self.cli("otazky", path).splitlines(), ["2026 / A, B", f"  Odhad – {field} (plán.md:8:5, Firma)"])
        unknown = json.loads(self.cli("otazky", self.write(self.variant(listed("", rows, ""), f"{field}[].castka = ? zdroj Mzdové listy")),
                                      "--json"))["oddily"][1]["chybi"]
        self.assertEqual(unknown, [{"pole": f"{field}[].castka", "soubor": "plán.md", "radek": 10, "sloupec": 5, "stav": "chybi",
                                    "zdroj": "Mzdové listy"}])
        confirmed = self.write(self.variant(listed("", rows, " potvrzeno 2026-07-20"), f"{field}[mesic = 5].castka = 1"))
        for part in json.loads(self.cli("otazky", confirmed, "--predani", "--json"))["oddily"]:
            self.assertEqual({item["pole"] for item in part["posledniPotvrzeni"]}, {field})
        # Snimek uz nezna misto zapisu, odhady jednoho zapisu presto drzi pohromade a ostatni nespoji.
        separate = WORK.replace("mesic = 5", "mesic = 5 zdroj Výkaz").replace("castka = 45 000", "castka = ~45 000", 2)
        for name, base, expected in (("celek", listed("~", rows, ""), [field]),
                                     ("radky", separate, [f"{field}[0].castka", f"{field}[1].castka"])):
            plan = self.write(self.variant(base, f"{field}[mesic = 6].sjednano = 1"), name + ".md")
            self.cli("snimek", "vytvor", plan, "--vystup", plan.with_suffix(".json"))
            series = self.write(f'roky\nrok 2026\n    prevezmi "{name}.json" variantu B\nrok 2027 z 2026', "rada.md")
            for part in json.loads(self.cli("otazky", series, "--json"))["oddily"]:
                self.assertEqual([item["pole"] for item in part["odhady"]], expected)

    def test_outputs(self):
        """Prekladem ani snimkem neprojde vyber ani znacka, jen cely novy seznam. U zmeny zustane jeji zneni."""
        change = "[mesic = 5].castka += 5 %"
        path = self.write(self.variant(WORK, "prace.vztahy" + change))
        text = self.cli("preloz", path)
        self.assertNotIn("$", text)
        self.assertEqual([row["castka"] for row in json.loads(text)["varianty"][1]["prace"]["vztahy"]], [45000, 47250, 45000])
        snapshot = self.root / "snimek.json"
        self.cli("snimek", "vytvor", path, "--vystup", snapshot)
        self.assertEqual(json.loads(snapshot.read_text(encoding="utf-8"))["udaje"][1], {
            "prace.vztahy[1].castka": {"stav": "znamy", "zmena": {"zapis": "+5 %", "pred": 45000, "puvod": {"stav": "znamy"}}}})
        self.assertIn("Výsledek včetně dokladů se shoduje.", self.cli("snimek", "porovnej", snapshot))
        self.assertIn("  prace.vztahy[1].castka: 45 000 → 47 250\n", self.cli("porovnej", path))
        wages = json.loads(self.cli("ukaz", self.write(self.variant(PLAN, "dilna.mzda.jan[mesic = 7..12] += 5")), "--json"))
        self.assertEqual(wages["puvod"]["B"]["dilna.mzda.jan"]["zmena"]["vyber"], "[mesic = 7..12]")

    def test_report(self):
        """Zprava ukaze zmeny nahore, radek seznamu jednou polozkou a na pole ho rozepise jen kvuli zdroji nebo odhadu."""
        base = WORK.replace("castka = 45 000", "castka = ~45 000 zdroj Výměr", 1)
        code = self.variant(base, "odeber prace.vztahy[mesic = 4]", "prace.vztahy[mesic = 5].castka += 5 % zdroj Dodatek",
                            "prace.vztahy +:", "    - platce = 1", "      vztah = 1", "      mesic = 7", "      druh = pomer",
                            "      sjednano = 45 000", "      castka = 40 000", "      prohlaseni = ano")
        plain, derived = self.evidence(code)
        row = ("castka = {1}, druh = \"pomer\", mesic = {0}, platce = 1, prohlaseni = ano, "
               "rizikoveSmeny = [{{\"delka\":8,\"pocet\":3}}], sjednano = 45 000, vztah = 1").format
        changed, rest = plain
        self.assertEqual(changed, [])
        self.assertIn(("prace.vztahy[0].castka", "45 000", "Výměr · odhad"), rest)
        self.assertIn(("prace.vztahy[0].mesic", "4", ""), rest)
        self.assertEqual(rest[-2:], [("prace.vztahy[1]", row(5, "45 000"), ""), ("prace.vztahy[2]", row(6, "45 000"), "")])
        changed, rest = derived
        self.assertEqual(changed, [
            ("prace.vztahy[0] v základu", row(4, "45 000") + " → —", ""),
            ("prace.vztahy[0].castka", "45 000 → 47 250", "+5 % k 45 000 · Dodatek"),
            ("prace.vztahy[2]", "— → " + row(7, "40 000").replace('rizikoveSmeny = [{"delka":8,"pocet":3}], ', ""), "")])
        self.assertIn(("prace.vztahy[0].mesic", "5", ""), rest)
        self.assertEqual(rest[-1], ("prace.vztahy[1]", row(6, "45 000"), ""))
        self.assertNotIn("Výměr", str(rest))

    def test_errors(self):
        """Chyba ukaze na konkretni zapis i podminku a poradi, jak vybrat nebo zapsat jinak."""
        derived = lambda *lines: self.variant(WORK, *lines)
        field, choose = "prace.vztahy", "Ve výběru řádků uveďte pole a známou hodnotu"
        survey = PLAN + "prozkoumej Mzdy z A\n    subjekt = jan\n    cil = nejnizsiDan\n    "
        for code, message, line, column, path in (
                (derived(f"{field}[mesic = 7].castka = 5"), "V základu je mesic = 4, 5, 6.", f"{field}[mesic = 7].castka = 5", 5,
                 f"{field}[mesic = 7].castka"),
                (derived(f"{field}[platce = 1]:", "    castka = 5"), "celkem 3. Doplňte do něj mesic.", "castka = 5", 9,
                 f"{field}[platce = 1].castka"),
                (derived(f"{field}[mesic = 4].castka += 5", f"{field}[].castka += 6"), "totéž místo mění i zápis",
                 f"{field}[].castka += 6", 5, f"{field}[].castka"),
                (derived(f"{field}[mesic = 4].castka += 5", f"{field} = []"), "Kolize s polem", f"{field} = []", 5, field),
                (derived(f"{field}[4].castka = 5"), choose, f"{field}[4].castka = 5", 18, f"{field}[4].castka"),
                (derived(f"{field}[platce = 1, mesic = ?].castka = 5"), choose, f"{field}[platce = 1, mesic = ?].castka = 5", 38,
                 f"{field}[platce = 1, mesic = ?].castka"),
                (derived(f"{field}[mesic = 4, mesic = 5].castka = 5"), "Další hodnoty oddělte čárkou.",
                 f"{field}[mesic = 4, mesic = 5].castka = 5", 37, f"{field}[mesic = 4, mesic = 5].castka"),
                (derived(f"{field}[platce = 1; mesic = 4].castka = 5"), "Podmínky výběru oddělte čárkou",
                 f"{field}[platce = 1; mesic = 4].castka = 5", 27, f"{field}[platce = 1; mesic = 4].castka"),
                (derived(f"{field}[mesic == 4].castka = 5"), choose, f"{field}[mesic == 4].castka = 5", 25, f"{field}[mesic == 4].castka"),
                (derived(f"{field}[mesic = 4, 4].castka = 5"), "Stejná hodnota je ve výběru dvakrát.",
                 f"{field}[mesic = 4, 4].castka = 5", 29, f"{field}[mesic = 4, 4].castka"),
                (derived(f"{field}[mesic = 5..4]:", "    castka = 5"), "Rozsah měsíců", f"{field}[mesic = 5..4]:", 26,
                 f"{field}[mesic = 5..4]"),
                (derived(f"{field}[mesic = 4].castka = csv mzdy.csv"), "Z CSV načtete jen celé pole",
                 f"{field}[mesic = 4].castka = csv mzdy.csv", 5, f"{field}[mesic = 4].castka"),
                (derived(f"{field} -:", "    - mesic = 4"), "Řádky odeberte výběrem", f"{field} -:", 5, field),
                (derived(f"{field} +:", "    mesic = 4"), "odsaďte řádky s pomlčkou", f"{field} +:", 5, field),
                (derived(f"{field} +:", "    - neco = 4"), "neznámý klíč", "- neco = 4", 11, f"{field}[3].neco"),
                (derived(f"{field}[mesic = 5].neco = 4"), "neznámý klíč", f"{field}[mesic = 5].neco = 4", 5, f"{field}[1].neco"),
                (derived("prace.osoba +: 2"), "pole není seznam", "prace.osoba +: 2", 5, "prace.osoba"),
                (WORK + f"    {field}[mesic = 4].castka = 5", "Tady zapište řádky celé.", f"{field}[mesic = 4].castka = 5", 5,
                 f"{field}[mesic = 4].castka"),
                (HEADER + "osobni.mesiceZtpp +: 5\nvarianta A", "Tady zapište seznam pomocí :.", "osobni.mesiceZtpp +: 5", 1,
                 "osobni.mesiceZtpp"),
                (survey + "dilna.mzda.jan[mesic = 7] = [1, 2]", "V průzkumu vyberte celé pole.", "dilna.mzda.jan[mesic = 7] = [1, 2]",
                 5, "dilna.mzda.jan[mesic = 7]"),
                (survey + "jan.prohlaseniU += [[1], [2]]", "uveďte v průzkumu celé pomocí =", "jan.prohlaseniU += [[1], [2]]", 25,
                 "jan.prohlaseniU")):
            with self.subTest(line=line, message=message):
                found = self.problem(code)
                self.assertIn(message, found[0])
                self.assertEqual(found[1:], (line, column, path))


class CompositionTests(ChangeCase):
    """Skladani variant. Vysledek ani stret nesmi zaviset na poradi a prvni skladana varianta muze stat rovnou za z."""

    def plan(self, base, *parts, own=(), head=None):
        """Varianty B, C a dalsi vychazeji z A. Za nimi stoji X, ktera je sklada."""
        names = "BCDEF"[:len(parts)]
        titles = [*(f"{name} z A" for name in names), "X z " + (head or " + ".join(["A", *names]))]
        return base + "".join(f"varianta {title}\n" + "".join(f"    {line}\n" for line in lines)
                              for title, lines in zip(titles, [*parts, own]))

    def heads(self, count):
        return [start + " + ".join(order) for order in permutations("BCDEF"[:count]) for start in ("A + ", "")]

    def expanded(self, code):
        """Cely vstup posledni varianty, jak ho z vysledneho JSON rozbali Lean."""
        return run_model({"varianty": self.compiled(code).data["varianty"]}, "rozbal")[-1]

    def result(self, base, *parts, own=()):
        first, *others = (self.expanded(self.plan(base, *parts, own=own, head=head)) for head in self.heads(len(parts)))
        for other in others:
            self.assertEqual(other, first)
        return first

    def conflicts(self, code):
        with self.assertRaises(ScenarioError) as caught:
            self.compiled(code)
        return [(issue["zprava"], issue["pole"]) for issue in caught.exception.issues]

    def test_sum(self):
        """Pevne posuny se sectou, stejna hodnota zustane jednou a ruzna pole se jen spoji."""
        small = TRADE.replace("osvc.zivnost = 1 000 000", "osvc.zivnost = 100")
        for base, parts, expected in (
                (TRADE, (["osvc.zivnost += 200 000"], ["osvc.zivnost += 50 000"], ["osvc.zivnost -= 7"]), {"zivnost": 1249993}),
                (TRADE, (["osvc.zivnost += 5 %"], ["osvc.jine = 3"], ["odeber osvc.vydaje"]), {"zivnost": 1050000, "jine": 3, "vydaje": None}),
                (TRADE, (["osvc.zivnost = 5"], ["osvc.zivnost = 5"]), {"zivnost": 5}),
                (TRADE, (["odeber osvc.vydaje"], ["odeber osvc.vydaje", "osvc.zivnost += 1"]), {"zivnost": 1000001, "vydaje": None}),
                # Meze musi splnit az soucet, cestou k nemu muze hodnota klesnout pod nulu.
                (small, (["osvc.zivnost -= 80"], ["osvc.zivnost -= 50"], ["osvc.zivnost += 100"]), {"zivnost": 70})):
            with self.subTest(parts=parts):
                self.assertEqual(self.result(base, *parts)["osvc"], {
                    key: value for key, value in ({"zivnost": 100, "vydaje": "pausal"} | expected).items() if value is not None})
        moved = self.result(SALE, ["dph.prodeje.servis.datum += 10 dni"], ["dph.prodeje.servis.datum -= 3 dny"])
        self.assertEqual(moved["dph"]["prodeje"][0]["datum"], "2026-02-07")
        self.assertNotIn("osvc", self.result(TRADE, ["odeber osvc"], ["odeber osvc"]))
        # Vlastni radky se vztahuji ke slozenemu vysledku.
        own = self.result(TRADE, ["osvc.zivnost += 200 000"], ["osvc.zivnost += 100 000"], own=["osvc.zivnost += 10 %"])
        self.assertEqual(own["osvc"]["zivnost"], 1430000)

    def test_conflicts(self):
        """Kde by vysledek zavisel na poradi, rozhodne vlastni radek slozene varianty. Posun k tomu nestaci."""
        income, day, small = "osvc.zivnost", "dph.prodeje.servis.datum", TRADE.replace("1 000 000", "100")
        different, percent, removed = ("každá určuje jinou hodnotu", "sečíst lze jen posuny o pevnou částku",
                                       "jedna z nich toto místo odebírá")
        for base, first, second, reason, field in (
                (TRADE, f"{income} = 5", f"{income} = 6", different, income),
                (TRADE, f"{income} = 5", f"{income} += 5", different, income),
                (TRADE, f"{income} += 5 %", f"{income} += 5", percent, income),
                (TRADE, f"{income} += 5 %", f"{income} += 5 %", percent, income),
                (SALE, f"{day} += 1 mesic", f"{day} += 1 den", percent, day),
                (TRADE, f"odeber {income}", f"{income} += 5", removed, income),
                (TRADE, "odeber osvc", f"{income} = 5", removed, "osvc"),
                (small, f"{income} -= 80", f"{income} -= 50",
                 "z 100 vychází po změně -30. Nejmenší přípustná hodnota je 0", income)):
            with self.subTest(first=first, second=second):
                for head in self.heads(2):
                    issues = self.conflicts(self.plan(base, [first], [second], head=head))
                    self.assertEqual([path for _, path in issues], [field])
                    self.assertIn(f" nelze spojit, {reason}. ", issues[0][0])
                shifted, value = (f"{day} += 1 den", "2026-05-01") if base is SALE else (f"{income} += 5", 7)
                self.conflicts(self.plan(base, [first], [second], own=[shifted]))
                found = self.result(base, [first], [second], own=["odeber osvc" if field == "osvc" else f"{field} = {value}"])
                decided = found["dph"]["prodeje"][0]["datum"] if base is SALE else found.get("osvc", {}).get("zivnost")
                self.assertEqual(decided, None if field == "osvc" else value)
        self.assertNotIn("zivnost", self.result(TRADE, [f"odeber {income}"], [f"{income} += 5"], own=[f"odeber {income}"])["osvc"])
        code = self.plan(TRADE, ["tok.prijato += 1", f"{income} = 5"], [f"{income} += 5 %"])
        self.assertEqual(self.problem(code), (
            "Varianty 'B' (plán.md:13) a 'C' (plán.md:15) nelze spojit, každá určuje jinou hodnotu. "
            "Výsledek určete vlastním řádkem pod touto hlavičkou.", "varianta X z A + B + C", 1, income))
        group = self.plan(TRADE, ["odeber osvc"], [f"{income} += 5"], ["osvc.jine = 1"])
        self.assertEqual(self.conflicts(group), [(
            "Varianty 'B' (plán.md:12), 'C' (plán.md:14) a 'D' (plán.md:16) nelze spojit, jedna z nich toto místo odebírá. "
            "Skupinu odeberte i tady, nebo jednu z variant vynechte.", "osvc")])

    def test_rows(self):
        """Radky a polozky se spoji podle mista v seznamu. Odebrani radku ma prednost pred zmenou vsech."""
        field = "prace.vztahy"
        row = lambda month: [f"{field} +:", f"    - mesic = {month}", "      castka = 5", "      rizikoveSmeny = []"]
        for parts, expected in (
                (([f"{field}[].castka += 1 000"], [f"{field}[mesic = 5].castka += 500"]), [(4, 46000, 3), (5, 46500, 3), (6, 46000, 3)]),
                (([f"{field}[].castka += 5 %"], [f"odeber {field}[mesic = 4]"]), [(5, 47250, 3), (6, 47250, 3)]),
                (([f"{field}[mesic = 5].castka = 1"], [f"{field}[mesic = 5].castka = 1", f"odeber {field}[mesic = 4, 6]"]), [(5, 1, 3)]),
                (([f"{field}[mesic = 5].rizikoveSmeny[].pocet += 1"], [f"{field}[mesic = 5].rizikoveSmeny +:", "    - pocet = 1", "      delka = 12"],
                  [f"odeber {field}[mesic = 4, 6]"]), [(5, 45000, 4, 1)]),
                ((row(7), [f"odeber {field}[]"]), [(7, 5)])):
            with self.subTest(parts=parts):
                rows = self.result(WORK, *parts)["prace"]["vztahy"]
                self.assertEqual([(r["mesic"], r["castka"], *(shift["pocet"] for shift in r["rizikoveSmeny"])) for r in rows], expected)
        # Pridane radky stoji v poradi variant.
        for head, months in (("A + B + C", [4, 5, 6, 7, 8]), ("C + B", [4, 5, 6, 8, 7])):
            rows = self.expanded(self.plan(WORK, row(7), row(8), head=head))["prace"]["vztahy"]
            self.assertEqual([r["mesic"] for r in rows], months)
        items = HEADER + "varianta A\n    osobni.ztpp = ano\n    osobni.mesiceZtpp: 1..4\n    osobni.skolkovne: 5 5\n"
        for parts, expected in (((["mesiceZtpp +: 7"], ["mesiceZtpp +: 7"]), [1, 2, 3, 4, 7]),
                                ((["mesiceZtpp -: 1 2"], ["mesiceZtpp -: 2 3"], ["mesiceZtpp +: 8"]), [4, 8])):
            found = self.result(items, *(["osobni:", *("    " + line for line in lines)] for lines in parts))
            self.assertEqual(found["osobni"]["mesiceZtpp"], expected)
        for parts, reason, path in (
                (([f"{field}[mesic = 5].castka += 5 %"], [f"{field}[].castka += 5"]), "sečíst lze jen posuny", f"{field}[1].castka"),
                (([f"{field}[].castka += 5 %"], [f"{field}[].castka += 5"]), "sečíst lze jen posuny", f"{field}[].castka"),
                (([f"{field}[mesic = 5].castka = 5"], [f"odeber {field}[mesic = 5]"]), "toto místo odebírá", f"{field}[1].castka"),
                ((row(7), row(7)), "obě přidávají stejný řádek", field),
                (([f"{field} = []"], [f"{field}[].castka += 5"]), "každá určuje jinou hodnotu", field),
                (([f"{field}[].castka -= 40 000"], [f"{field}[].castka -= 40 000"]), "Nejmenší přípustná hodnota je 0", f"{field}[].castka")):
            for head in self.heads(len(parts)):
                with self.subTest(parts=parts, head=head):
                    issues = self.conflicts(self.plan(WORK, *parts, head=head))
                    self.assertEqual([place for _, place in issues], [path])
                    self.assertIn(reason, issues[0][0])
        decided = self.result(WORK, [f"{field}[].castka += 5 %"], [f"{field}[mesic = 4..5].castka += 5"],
                              own=[f"{field}[mesic = 4..5].castka = 9"])
        self.assertEqual([r["castka"] for r in decided["prace"]["vztahy"]], [9, 9, 47250])
        # Podle pole, ktere kazda varianta urcuje jinak, radek vybrat nejde.
        disputed = self.plan(WORK, [f"{field}[mesic = 4].mesic = 7"], [f"{field}[mesic = 4].mesic = 8"], own=[f"{field}[mesic = 7].castka = 1"])
        self.assertIn("podle pole mesic vybírat nelze, skládané varianty ho určují různě", self.conflicts(disputed)[0][0])

    def test_wages(self):
        """Cislo u mesice je jeho castka. Posun cele mzdy se proto secte s vybranymi mesici i s mesicem o vic polich."""
        wage = "dilna.mzda.jan"
        for parts, expected in (
                ((f"{wage} += 5 000", f"{wage} -= 1 000"), 44000),
                ((f"{wage} += 5 000", f"{wage}[mesic = 7..12] += 1 000"), [45000] * 6 + [46000] * 6),
                ((f"{wage} += 5 000", f"{wage}[mesic = 3].od = 15"), [45000] * 2 + [{"castka": 45000, "od": 15}] + [45000] * 9),
                ((f"{wage}[mesic = 1] -= 30 000", f"{wage}[mesic = 1..2] -= 30 000", f"{wage} += 25 000"), [5000, 35000] + [65000] * 10)):
            with self.subTest(parts=parts):
                self.assertEqual(self.result(PLAN, *([part] for part in parts))["udaje"]["dilna"]["mzda"]["jan"], expected)
        for first, path in ((f"{wage} += 5 %", wage), (f"{wage}[mesic = 7..12] += 5 %", wage + "[]"), (f"{wage}[mesic = 12] += 5 %", wage + "[11]")):
            with self.subTest(first=first):
                self.assertEqual([place for _, place in self.conflicts(self.plan(PLAN, [first], [f"{wage} += 5 000"]))], [path])

    def test_chains(self):
        """Za + jdou jen vlastni radky varianty, vse zdedene uz ve vysledku musi byt. Skladat lze i slozene varianty."""
        chain = TRADE + """varianta B z A
    osvc.zivnost += 200 000
varianta C z B
    osvc.zivnost += 5 %
varianta D z A
    tok.prijato += 5
varianta E z D + B
    osvc.jine = 1
"""
        for head, income, other in (("A + B + C", 1260000, None), ("D + B + C", 1260000, None), ("C + D", 1260000, None),
                                    ("E + C", 1260000, 1), ("A + D + B + E", 1200000, 1), ("B + D + C + E", 1260000, 1)):
            with self.subTest(head=head):
                found = self.expanded(chain + f"varianta X z {head}\n")
                self.assertEqual((found["osvc"]["zivnost"], found["osvc"].get("jine")), (income, other))
        # Stret B a C nerozhodne, ze ho D odvozena z C srovnala. Zalezelo by na poradi. Rozhodne az varianta z obou.
        parts = "varianta B z A\n    osvc.zivnost = 3\nvarianta C z A\n    osvc.zivnost = 2\n"
        for head in ("A + B + C + D", "A + C + B + D", "A + C + D + B", "D + B"):
            self.conflicts(TRADE + parts + f"varianta D z C\n    osvc.zivnost = 3\nvarianta X z {head}\n")
        common = TRADE + parts + "varianta D z B + C\n    osvc.zivnost = 9\n"
        for head in ("A + B + C + D", "C + B + D", "D"):
            self.assertEqual(self.expanded(common + f"varianta X z {head}\n    tok.prijato = 1\n")["osvc"]["zivnost"], 9)
        lists = self.variant(WORK, "odeber prace.vztahy[mesic = 4]") + "varianta C z B\n    prace.vztahy[].castka += 1\n" \
            "varianta D z A\n    prace.vztahy[].castka += 2\n"
        self.assertEqual([row["castka"] for row in self.expanded(lists + "varianta X z B + D")["prace"]["vztahy"]], [45002] * 2)
        for head in ("A + B + C + D", "D + B + C"):
            self.assertIn("každá vychází z jiné podoby seznamu", self.conflicts(lists + f"varianta X z {head}")[0][0])

    def test_origin(self):
        """Puvod vede pres zapisy vsech variant az do zakladu, i kdyz varianta za + stoji nad jinou hodnotou."""
        code = self.plan(TRADE, ["osvc.zivnost += 200 000 zdroj Zakázka"], ["osvc.zivnost += 50 000", "odeber osvc.vydaje"],
                         own=["osvc.zivnost -= 1"])
        shown = self.cli("ukaz", self.write(code)).split("\nX\n")[1]
        self.assertIn("  osvc.zivnost = 1 249 999  (plán.md:17:5, -1 od 1 250 000 z plán.md:14:5, +50 000 k 1 200 000 z "
                      "plán.md:12:5, Zakázka, +200 000 k 1 000 000 z plán.md:7:5)\n", shown)
        self.assertNotIn("vydaje", shown)
        rows = self.plan(WORK, ["prace.vztahy[].castka += 5"], ["prace.vztahy[mesic = 5].castka += 7", "odeber prace.vztahy[mesic = 4]"])
        shown = self.cli("ukaz", self.write(rows)).split("\nX\n")[1]
        lines = rows.splitlines()
        at = lambda text: next(i for i, line in enumerate(lines, 4) if text in line)
        base = [i for i, line in enumerate(lines, 4) if "castka = 45 000" in line]
        self.assertIn(f"prace.vztahy[0].castka = 45 012  (plán.md:{at('+= 7')}:5, +7 k 45 005 z plán.md:{at('+= 5')}:5, "
                      f"+5 k 45 000 z plán.md:{base[1]}:11)", shown)
        self.assertIn(f"prace.vztahy[1].castka = 45 005  (plán.md:{at('+= 5')}:5, +5 k 45 000 z plán.md:{base[2]}:11)", shown)

    def test_certainty(self):
        """Odhad kterekoli varianty zustane odhadem. Stejna hodnota je jista, jen kdyz ji zadna neodhaduje."""
        def pending(code):
            part = json.loads(self.cli("otazky", self.write(code), "--json"))["oddily"][-1]
            return {kind: [(item["pole"], item["radek"]) for item in part[kind]] for kind in ("chybi", "odhady") if part[kind]}

        income = "osvc.zivnost"
        for head in ("A + B + C", "C + B"):
            with self.subTest(head=head):
                self.assertEqual(pending(self.plan(TRADE, [f"{income} += ~5"], [f"{income} += 5"], head=head)), {"odhady": [(income, 12)]})
                self.assertEqual(pending(self.plan(TRADE, [f"{income} = ~5"], [f"{income} = 5"], head=head)), {"odhady": [(income, 12)]})
                self.assertEqual(pending(self.plan(TRADE, [f"{income} += ?"], [f"{income} += 5"], head=head)), {"chybi": [(income, 12)]})
                field = "prace.vztahy[mesic = 4].castka"
                line = len(WORK.splitlines()) + 5
                self.assertEqual(pending(self.plan(WORK, [f"{field} = ~5"], [f"{field} = 5"], head=head)),
                                 {"odhady": [("prace.vztahy[0].castka", line)]})
        self.assertEqual(pending(self.plan(TRADE, [f"{income} += ~5"], [f"{income} += ?"], own=[f"{income} = 5"])), {})
        dates = json.loads(self.cli("otazky", self.write(self.plan(
            TRADE, [f"{income} += 5 potvrzeno 2026-07-01"], [f"{income} += 5 potvrzeno 2026-07-20"]).replace(
                "osvc.zivnost = 1 000 000", "osvc.zivnost = 1 000 000 potvrzeno 2026-07-10")), "--predani", "--json"))["oddily"]
        self.assertEqual([part["posledniPotvrzeni"][0]["potvrzeno"] for part in dates], ["2026-07-10", "2026-07-01", "2026-07-10", "2026-07-01"])

    def test_outputs(self):
        """Prelozeny vstup ma jen zaklad a pevne hodnoty. Slozena varianta v nem vypada jako kazda jina odvozena."""
        def last(code):
            text = self.cli("preloz", self.write(code))
            for internal in ("$", "slozky", "stret"):
                self.assertNotIn(internal, text)
            return json.loads(text)["varianty"][-1]

        parts = ["osvc.zivnost += 200 000", "odeber tok"], ["osvc.zivnost += 50 000", "osvc.jine = 5"]
        self.assertEqual(last(self.plan(TRADE, *parts)), {"nazev": "X", "zaklad": "A", "osvc": {"zivnost": 1250000, "jine": 5}, "tok": None})
        self.assertEqual(last(self.plan(TRADE, *parts, head="C + B")), {"nazev": "X", "zaklad": "C", "osvc": {"zivnost": 1250000}, "tok": None})
        # Do odebrane skupiny lze zapsat znovu, jeji dalsi pole zustanou odebrana.
        self.assertEqual(last(self.plan(TRADE, ["odeber osvc"], ["tok.prijato = 5"], own=["osvc.zivnost = 7"])),
                         {"nazev": "X", "zaklad": "A", "osvc": {"zivnost": 7, "vydaje": None}, "tok": {"prijato": 5}})
        path = self.write(self.plan(TRADE, ["osvc.zivnost += 200 000"], ["tok.zaplaceno += 5 000"], own=["osvc.jine = 1"]))
        by_hand = self.write(self.variant(TRADE, "osvc.zivnost = 1 200 000", "tok.zaplaceno = 105 000", "osvc.jine = 1"), "rucne.md")
        results = [json.loads(self.cli("spocitej", *args, "--json"))["varianty"] for args in ((path, "--varianta", "X"), (by_hand, "--varianta", "B"))]
        for (found,) in results:
            del found["nazev"]
        self.assertEqual(*results)
        self.assertIn("X proti variantě A\n  osvc.jine: — → 1\n  osvc.zivnost: 1 000 000 → 1 200 000\n  tok.zaplaceno: 100 000 → 105 000\n",
                      self.cli("porovnej", path))
        snapshot = self.root / "snimek.json"
        self.cli("snimek", "vytvor", path, "--vystup", snapshot)
        self.assertIn("Výsledek včetně dokladů se shoduje.", self.cli("snimek", "porovnej", snapshot))
        for source in ("plán.md", "snimek.json"):
            series = self.write(f'verze 1\nroky\nrok 2026\n    prevezmi "{source}" variantu X\nrok 2027 z 2026\n    osvc.zivnost += 5\n', "rada.md")
            self.assertEqual(compile_document(series).sections[1].inputs.entries["osvc.zivnost"][0], 1200005)

    def test_report(self):
        """Zprava srovnava se zakladem za z. U zmeneneho pole uvede vsechny kroky od nej, u ostatnich jen posledni zmenu."""
        code = self.plan(TRADE.replace("1 000 000", "1 000 000 zdroj Evidence"),
                         ["osvc.zivnost += 200 000 zdroj Smlouva", "tok.prijato = 950 000 zdroj Výpis"],
                         ["osvc.zivnost += ~50 000"], own=["tok.prijato += 7 zdroj Úvaha"])
        self.assertEqual(self.evidence(code)[3][0], [
            ("osvc.zivnost", "1 000 000 → 1 250 000", "+200 000 k 1 000 000 · Smlouva, +~50 000 k 1 200 000 · odhad"),
            ("tok.prijato", "900 000 → 950 007", "Výpis, +7 k 950 000 · Úvaha")])
        found = self.evidence(self.plan(TRADE, ["osvc.zivnost += 200 000 zdroj Smlouva"], ["osvc.zivnost += 50 000"],
                                        ["tok.prijato += 5"], head="B + C + D") + "varianta Y z X\n    osvc.jine = 1\n")
        self.assertEqual(found[4][0], [("osvc.zivnost", "1 200 000 → 1 250 000", "+50 000 k 1 200 000"),
                                       ("tok.prijato", "900 000 → 900 005", "+5 k 900 000")])
        self.assertIn(("osvc.zivnost", "1 250 000", "+50 000 k 1 200 000"), found[5][1])
        rows = self.evidence(self.plan(WORK, ["odeber prace.vztahy[mesic = 4]", "prace.vztahy[mesic = 5].castka += 500 zdroj Dodatek"],
                                       ["prace.vztahy[].castka += 100 zdroj Příplatek"]))[3][0]
        self.assertEqual(rows[1:], [("prace.vztahy[0].castka", "45 000 → 45 600", "+500 k 45 000 · Dodatek, +100 k 45 500 · Příplatek"),
                                    ("prace.vztahy[1].castka", "45 000 → 45 100", "+100 k 45 000 · Příplatek")])

    def test_tables(self):
        """Tabulka v zakladu i ve skladane variante a pruzkum nad slozenou variantou."""
        shutil.copytree(EXAMPLES / "dph", self.root / "dph")
        base = HEADER + "varianta A\n    dph.rozhodnuti = 31.05.2026\n    dph.prodeje = csv dph/prodeje.csv\n    dph.platby = csv dph/platby.csv\n"
        found = self.result(base, ["dph.nakupy = csv dph/nakupy.csv", "dph.uplatneni = csv dph/uplatneni.csv"],
                            ["dph.prodeje.servis.platby.doplatek.castka += 100"])["dph"]
        self.assertEqual(found["nakupy"][0]["uplatneni"][0]["castka"], 840)
        self.assertEqual({row["castka"] for row in found["prodeje"][0]["platby"]}, {2000, 10200})
        survey = self.plan(PLAN, ["dilna.starsiZisk = 100 000"], ["dilna.vyplataZisku += 40 000"]) + \
            "prozkoumej Výplaty z X\n    dilna.vyplataZisku += [0, 10 000]\n    subjekt = jan\n    cil = nejvyssiCistyPrijem\n"
        self.assertEqual(self.compiled(survey).data["pruzkumy"][0]["volby"], [{"pole": "dilna.vyplataZisku", "hodnoty": [40000, 50000]}])

    def test_errors(self):
        """Hlavicka smi pridat jen drivejsi odvozene varianty, jejichz zaklad uz vysledek obsahuje."""
        known = TRADE + "varianta B z A\n    osvc.zivnost += 1\nvarianta C z B\n    osvc.jine = 1\nvarianta D\n    osvc.zivnost = 1\n" \
            "varianta E z D\n    osvc.zivnost += 1\n"
        for line, message in (
                ("varianta X z A + Y", "Varianta 'Y' za + není dřívější varianta."),
                ("varianta X z A + X", "Varianta 'X' za + není dřívější varianta."),
                ("varianta X z A + B + B", "Řádky varianty 'B' už výsledek obsahuje, podruhé je nepřidávejte."),
                ("varianta X z C + B", "Řádky varianty 'B' už výsledek obsahuje, podruhé je nepřidávejte."),
                ("varianta X z B + A", "Řádky varianty 'A' už výsledek obsahuje, podruhé je nepřidávejte."),
                ("varianta X z A + C", "Varianta 'C' vychází z varianty 'B'. Přidejte před ni i tu."),
                ("varianta X z A + C + B", "Varianta 'C' vychází z varianty 'B'. Přidejte před ni i tu."),
                ("varianta X z A + D", "Varianta 'D' nic nemění. Za + patří jen varianty odvozené pomocí z."),
                ("varianta X z A + E", "Varianta 'E' vychází z varianty 'D'. Skládat lze jen varianty odvozené ze stejného základu."),
                ("varianta X + B", "Varianty složte až za základem, například varianta Obojí z Základ + \"Vyšší mzda\" + Zakázka. "
                 "Patří-li + do názvu, uzavřete název do uvozovek."),
                ("varianta X z A + B, C", "Varianty složte až za základem"), ("varianta X z A +", "Varianty složte až za základem"),
                ("varianta X z Práce + B", "Základ 'Práce' není dřívější varianta. Patří-li + do názvu, uzavřete název do uvozovek."),
                ("rok 2027 z 2026 + B", "Skládat lze jen varianty."),
                ("prozkoumej X z A + B", "Průzkum má jediný základ. Varianty nejdřív složte, například varianta Obojí z Základ + Zakázka.")):
            with self.subTest(line=line):
                self.assertIn(message, self.problem(known + line + "\n")[0])
        self.assertEqual(self.expanded(known.replace("varianta B z A", 'varianta "B + 1" z A').replace("z B\n", 'z "B + 1"\n')
                                       + 'varianta X z A+"B + 1"+C')["osvc"], {"jine": 1, "vydaje": "pausal", "zivnost": 1000001})


if __name__ == "__main__":
    unittest.main()
