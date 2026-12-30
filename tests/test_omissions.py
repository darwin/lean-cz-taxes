#!/usr/bin/env python3
"""Vynechane udaje: kazda vychozi hodnota ma oznameni nebo duvod a oznameni zmizi, kdyz uzivatel udaj doplni."""

import json
import re
import unittest

from fixtures import ROOT
from fixtures.scenario import ScenarioCase

import omissions
from omissions import ANNOUNCED, REPORTED, SILENT
from scenario_names import load_catalog
from shared_report import REASONS

# Nula, ne a prazdny seznam rikaji jen to, ze uzivatel nic nezadal.
NOTHING = (0, False, None, "", [], {})
MONTHS = list(range(1, 13))

# Zadani bez udaje a radek, ktery ho doplni. Hodnota muze byt i ta vychozi, rozhoduje potvrzeni od uzivatele.
ANNUAL = {
    "dite.mesice": ('osobni.deti = [{"poradi": 1}]', f'osobni.deti = [{{"poradi": 1, "mesice": {MONTHS}}}]'),
    "osobni.mesiceManzela": ("osobni.manzelSDitetemDo3 = ano", f"osobni.mesiceManzela = {MONTHS}"),
    "osobni.mesiceStudia": ("osobni.student = ano", "osobni.mesiceStudia = [1, 2]"),
    "osobni.mesiceInvalidity": ('osobni.invalidita = "3"', "osobni.mesiceInvalidity = [12]"),
    "osobni.mesiceZtpp": ("osobni.ztpp = ano", "osobni.mesiceZtpp = [12]"),
    "odpocty.urokyMesicu": ("odpocty.uroky = 1 000", "odpocty.urokyMesicu = 12"),
    "odpocty.urokyStareMesicu": ("odpocty.urokyStare = 1 000", "odpocty.urokyStareMesicu = 5"),
    "pausalniRezim.mesicu": ("osvc.zivnost = 900 000\n    pausalniRezim.pasmo = 1", "pausalniRezim.mesicu = 12"),
    "zdravotniZalohy.cinnost": ("osvc.zivnost = 900 000\n    pojistne.zdravotniZalohy.dosavadniZaloha = 0",
                                f"pojistne.zdravotniZalohy.cinnost = {MONTHS}"),
    "duchodoveZalohy.mesice": ("osvc.zivnost = 900 000\n    pojistne.duchodoveVedlejsiMesicu = 6\n    "
                               "pojistne.duchodoveZalohy.dosavadniZaloha = 0",
                               "pojistne.duchodoveZalohy.mesice = [1, 2, 3, 4, 5, 6]"),
    "umisteniDitete.pocetDomacnosti": ("osobni.skolkovne = [18000]",
                                       'osobni.skolkovne = [{"vydaje": 18000, "pocetDomacnosti": 1}]'),
    "zapocet.zaklad": ("""najem.prijmy = 10 000
    samostatnyZaklad.zahranicniDividendy = 1 000
    zapocetZahranicniDane = [{"stat": "US", "prijem": 1000, "dan": 150, "sazbaSmlouvy": 15}]""",
                       'zapocetZahranicniDane = [{"stat": "US", "prijem": 1000, "dan": 150, "sazbaSmlouvy": 15, '
                       '"zaklad": "samostatny"}]'),
    "rocniZuctovani.doklady": ("""zamestnani = 600 000
    platbyDane.srazeneZalohy = 62 000
    priznani.soubezniPlatci = ne
    priznani.prohlaseniUVsech = ano
    rocniZuctovani.zadost = ano""", "rocniZuctovani.doklady = ano"),
    "mesicniMzda.prohlaseni": ('mzdyPoMesicich = [{"mesic": 1, "hrubaMzda": 40000, "doplatekZdravotniho": "zadny"}]',
                               'mzdyPoMesicich = [{"mesic": 1, "hrubaMzda": 40000, "doplatekZdravotniho": "zadny", '
                               '"prohlaseni": true}]'),
    "mesicniMzda.doplatekZdravotniho": (
        'mzdyPoMesicich = [{"mesic": 1, "hrubaMzda": 40000, "prohlaseni": true}]',
        'mzdyPoMesicich = [{"mesic": 1, "hrubaMzda": 40000, "prohlaseni": true, "doplatekZdravotniho": "zadny"}]'),
}

LOAN = "dilna.vyplataZisku = 0\n    dum.uplatnuje = jan\n    "
LINKED = {
    "hypoteka.urokyMesicu": (LOAN + "dum.obstaranoDne = 2022-05-01\n    dum.uroky = 90 000", "dum.urokyMesicu = 12"),
    "hypoteka.obstaranoDne": (LOAN + "dum.urokyMesicu = 12\n    dum.uroky = 220 000", "dum.obstaranoDne = 2022-05-01"),
    "firma.urazovePojisteni": (LOAN + "dum.uroky = 0\n    dilna.mzda.jan = 40 000\n    jan.prohlaseniU = dilna",
                               "dilna.urazovePojisteni.sazbaPromile = 4.2\n    "
                               "dilna.urazovePojisteni.novyZamestnavatel = ano"),
}

FAMILY = """rok 2026
osoba jan Jan
osoba eva Eva
osoba klara Klárka
    pouzeEvidence = ano
firma dilna Dílna
    ucast.jan.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000
    starsiZisk = 0
domacnost rodina Novákovi
    clenove: jan eva klara
hypoteka dum Dům
    domacnost = rodina
    dluznici: jan eva
"""


class OmissionTests(ScenarioCase):
    def notices(self, code, purpose, *args):
        """Oznameni o vynechanych udajich podle nazvu varianty."""
        found = {}
        for note in json.loads(self.cli("over", self.write(code), "--json", "--ucel", purpose, *args))["kontrola"]["upozorneni"]:
            if note["id"] in {item.code for item in ANNOUNCED.values()}:
                self.assertEqual(note["druh"], "predpoklad")
                found.setdefault(note["nazev"], []).append(note)
        return found

    def check_pairs(self, head, cases, purpose, *args):
        """Kazde pole ma dve varianty. Druha dedi z prvni a lisi se jen doplnenym udajem."""
        code = head + "".join(f'varianta "{key}"\n    {omitted}\nvarianta "{key} doplněno" z "{key}"\n    {given}\n'
                              for key, (omitted, given) in cases.items())
        found = self.notices(code, purpose, *args)
        for key in cases:
            with self.subTest(pole=key):
                first, = {(note["id"], note["zprava"]) for note in found[key]}
                self.assertEqual(first[0], ANNOUNCED[key].code)
                self.assertIn(key.partition(".")[2], first[1])
                self.assertNotIn(key + " doplněno", found)

    def test_every_default(self):
        """Nova vychozi hodnota, ktera neco rika o uzivateli, potrebuje oznameni nebo zapsany duvod."""
        fields = {f"{group}.{name}": spec for group, definition in load_catalog()["skupiny"].items()
                  for name, spec in definition["pole"].items()}
        known = [*ANNOUNCED, *REPORTED, *SILENT]
        self.assertEqual(len(known), len(set(known)))
        self.assertEqual(set(known) - fields.keys(), set())
        telling = {key for key, spec in fields.items() if spec.get("vychozi") not in NOTHING}
        self.assertEqual(telling - set(known), set(), "Doplňte oznámení nebo důvod do tools/omissions.py")
        self.assertEqual({key for key in known if key not in telling and "priVynechani" not in fields[key]}, set())
        for key, path in REPORTED.items():
            self.assertIn(key.partition(".")[2], (ROOT / path).read_text(encoding="utf-8"))

    def test_every_notice(self):
        self.assertEqual(ANNUAL.keys() | LINKED.keys(), ANNOUNCED.keys())
        self.check_pairs("rok 2027\n", ANNUAL, "tok")
        # Mzda ma ve spolecnem planu vlastni oznameni jen u firmy, uroky u osoby.
        self.check_pairs(FAMILY, {key: LINKED[key] for key in ("hypoteka.urokyMesicu", "hypoteka.obstaranoDne")},
                         "dan", "--subjekt", "jan")
        self.check_pairs(FAMILY, {"firma.urazovePojisteni": LINKED["firma.urazovePojisteni"]}, "dppo", "--subjekt", "dilna")

    def test_private_reasons(self):
        """Zprava ke sdileni nazev pole neukaze, proto potrebuje vlastni vetu."""
        self.assertEqual({item.code for item in ANNOUNCED.values()} - REASONS.keys(), set())

    def test_guide(self):
        """Navod vyjmenuje vsechna pole, o kterych vystup mluvi."""
        text = (ROOT / "doc/scenare.md").read_text(encoding="utf-8")
        section = text.partition("### Co výpočet předpokládá\n")[2].partition("\n### ")[0]
        self.assertEqual({key.partition(".")[2] for key in ANNOUNCED} - set(re.findall(r"`(\w+)`", section)), set())

    def test_one_sentence(self):
        """Naroky a uroky za cely rok uvede jedina veta, pausalni rezim vlastni. Otazka na pojistne se slev nedotkne."""
        code = """rok 2026
varianta Rodina
    osvc.zivnost = 900 000
    pausalniRezim.pasmo = 1
    osobni.deti = [ne, ano]
    osobni.manzelSDitetemDo3 = ano
    odpocty.uroky = 10 000
    odpocty.urokyStare = 10 000
"""
        claims, regime = self.notices(code, "dan")["Rodina"]
        self.assertEqual((claims["id"], claims["pole"], claims["zprava"]), (
            "rok.cely", "odpocty.urokyMesicu", "Úroky z úvěru na bydlení, slevu na manžela a zvýhodnění na děti "
            "počítáme za celý rok. Pokud to neplatí, doplňte urokyMesicu, urokyStareMesicu, mesiceManzela a mesice."))
        self.assertEqual((regime["id"], regime["pole"]), ("pausalni.mesicu", "pausalniRezim.mesicu"))
        self.assertEqual(self.notices(code, "zdravotni")["Rodina"], [regime])

    def test_unused_values(self):
        """Neuplatneny narok, dvanact mesicu rozepsanych v pojistnem ani odmitnuty pausalni rezim zadny udaj nepotrebuji."""
        code = """rok 2027
varianta "Bez nároku"
    zamestnani = 600 000
    osobni.manzelSDitetemDo3 = ne
    osobni.student = ne
    osobni.invalidita = "zadna"
    odpocty.uroky = 0
varianta "Měsíce v pojistném"
    osvc.zivnost = 900 000
    pojistne.duchodoveHlavniMesicu = 12
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.zdravotniZalohy.dosavadniZaloha = 0
    pojistne.duchodoveZalohy.dosavadniZaloha = 0
varianta "Příjem nad pásmem"
    osvc.zivnost = 1 500 001
    pausalniRezim.pasmo = 1
varianta "Jeden základ"
    zamestnani = 600 000
    zapocetZahranicniDane = [{"stat": "US", "prijem": 0, "dan": 0, "sazbaSmlouvy": 15}]
varianta "Přiznání místo zúčtování"
    zamestnani = 600 000
    platbyDane.srazeneZalohy = 62 000
    priznani.soubezniPlatci = ne
    priznani.prohlaseniUVsech = ano
    rocniZuctovani.zadost = ano
    rocniZuctovani.priznani = "misto"
"""
        self.assertEqual(self.notices(code, "tok"), {})

    def test_household(self):
        """Zvyhodneni i uroky patri tomu, kdo je uplatni. Rozpis mesicu podle rodicu uz na nic neceka."""
        code = FAMILY + """varianta Jan
    dilna.vyplataZisku = 0
    rodina.deti.klara.rodice: jan eva
    rodina.deti.klara.poradi = 1
    dum.uroky = 0
    dum.uplatnuje = jan
    jan.zamestnani = 600 000
    eva.zamestnani = 500 000
    rodina.deti.klara.uplatnuje = jan
varianta Napůl z Jan
    rodina.deti.klara.uplatnuje = {"jan": [1, 2, 3, 4, 5, 6], "eva": [7, 8, 9, 10, 11, 12]}
varianta Úroky z Napůl
    dum.uroky = 100 000
    dum.uplatnuje = eva
varianta "Úroky napůl" z Úroky
    dum.uplatnuje = rovnymDilem
"""
        chosen = [part for key in ("jan", "eva", "rodina") for part in ("--subjekt", key)]
        # Prijate podily na zvyhodneni ani na urocich nezavisi.
        self.assertEqual(self.notices(code, "vyplaty", *chosen), {})
        control = json.loads(self.cli("over", self.write(code), "--json", "--ucel", "dan", *chosen))["kontrola"]
        found = {}
        for note in control["upozorneni"]:
            if note["id"] == "rok.cely":
                found.setdefault((note["nazev"], note["pole"]), []).append(control["polozky"][note["index"]]["subjekt"])
        self.assertEqual(found, {("Jan", "rodina.deti.klara.mesice"): ["jan", "rodina"],
                                 ("Úroky", "dum.urokyMesicu"): ["eva", "rodina"],
                                 ("Úroky napůl", "dum.urokyMesicu"): ["jan", "eva", "rodina"]})

    def test_interest_cap(self):
        """Na datu obstarani zalezi, jen kdyz uroky omezil nizsi strop. V roce 2020 byl strop jediny."""
        code = FAMILY + """    urokyMesicu = 12
varianta "Pod stropem"
    dilna.vyplataZisku = 0
    dum.uplatnuje = jan
    jan.zamestnani = 900 000
    dum.uroky = 150 000
varianta "Nad stropem" z "Pod stropem"
    dum.uroky = 150 001
"""
        found = self.notices(code, "dan", "--subjekt", "jan")
        self.assertEqual({name: [note["id"] for note in notes] for name, notes in found.items()},
                         {"Nad stropem": ["hypoteka.obstarano"]})

    def test_payroll(self):
        """Urazove pojisteni chybi jen firme, ktera nekoho zamestnava, treba jediny mesic."""
        code = FAMILY + f"""    uplatnuje = jan
    uroky = 0
varianta "Bez mezd"
    dilna.vyplataZisku = 0
    dilna.mzda = {{}}
varianta "Jediný měsíc" z "Bez mezd"
    jan.prohlaseniU = {{}}
    dilna.mzda.jan = {[0] * 11 + [40000]}
"""
        found = self.notices(code, "dppo", "--subjekt", "dilna")
        self.assertEqual({name: [note["pole"] for note in notes] for name, notes in found.items()},
                         {"Jediný měsíc": ["dilna.urazovePojisteni"]})

    def test_untouched_records(self):
        """Doklady DPH a radky vypisu od brokera se kvuli oznamenim neprochazeji."""
        self.assertEqual(omissions.leading() & {"dph", "prodej", "nakup", "broker", "udalostBrokera"}, set())


if __name__ == "__main__":
    unittest.main()
