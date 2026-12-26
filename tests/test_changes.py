#!/usr/bin/env python3
"""Zmeny zdedenych hodnot ve variantach, letech a pruzkumech, jejich puvod a jistota."""

import json
import re
import unittest

from fixtures import ROOT
from fixtures.markdown import blocks
from fixtures.scenario import ScenarioCase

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


class ChangeTests(ScenarioCase):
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
        path = self.write(self.variant(TRADE, "osvc.zivnost, tok.prijato += 200 000 Kč"))
        data = json.loads(self.cli("preloz", path))
        self.assertEqual(data["varianty"][1], {"nazev": "B", "zaklad": "A", "osvc": {"zivnost": 1200000}, "tok": {"prijato": 1100000}})
        self.assertIn("+200 000 Kč", self.cli("zprava", path, "--html"))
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
                (derived("osvc.zivnost -= [1, 2]"), "Za -= pište částku", "osvc.zivnost -= [1, 2]", 21, "osvc.zivnost"),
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
                 "Řádek seznamu nahrazuje celý původní řádek.", "mesic += 1", 11, "dpp[0].mesic"),
                (survey + "dilna.mzda.jan += 5 000", "V průzkumu uveďte seznam změn", "dilna.mzda.jan += 5 000", 23, "dilna.mzda.jan"),
                (survey + "dilna.mzda.jan += [5, -5]", "Směr změny určuje", "dilna.mzda.jan += [5, -5]", 27, "dilna.mzda.jan"),
                (survey + "seskupitPodle += [1]", "Volbu průzkumu zapište pomocí =.", "seskupitPodle += [1]", 5, "seskupitPodle")):
            with self.subTest(line=line):
                found = self.problem(code)
                self.assertIn(message, found[0])
                self.assertEqual(found[1:], (line, column, field))

    def test_documentation(self):
        """Ukazka v navodu odpovida skutecnemu vystupu prikazu ukaz."""
        text = (ROOT / "doc/scenare.md").read_text(encoding="utf-8").split("\n## Změny proti základu\n")[1].split("\n## ")[0]
        found = {}
        for _, kind, body in blocks(text):
            found.setdefault(kind, body)
        path = self.root / "plan.md"
        path.write_text("```berne\n" + found["berne"] + "\n```\n", encoding="utf-8")
        output = [line.strip() for line in self.cli("ukaz", path).splitlines()]
        for line in found["text"].splitlines():
            self.assertIn(line, output)


if __name__ == "__main__":
    unittest.main()
