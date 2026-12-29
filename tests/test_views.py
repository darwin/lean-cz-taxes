#!/usr/bin/env python3
"""Porovnani vykladu nad tymiz podklady, od zjisteni voleb po reprodukci vysledku."""

from copy import deepcopy
from decimal import Decimal
import json
import subprocess
import unittest

from fixtures import ROOT
from fixtures.scenario import EXAMPLES, ScenarioCase, spaced
from epo_fields import FULL, from_scenario
from epo_transfer import compare
from epo_xml import read
from interpretations import calculate
from model_cli import build_receipt, run_model, with_quotes
from progress import silent
from scenarios import compile_document
import snapshots
from view_report import render
from years import read_years


EXAMPLE = EXAMPLES / "vyklady.md"
JOINT, SEPARATE = ("derivatives.grouping." + s for s in ("joint", "separate"))
OPTIONS = ("--ucel", "dan", "--striktni", "--obe-korekce")
GROUPS = """ostatni.skupinyDerivatu.a.vymezeni = "X"
ostatni.skupinyDerivatu.a.prijmy = 120000
ostatni.skupinyDerivatu.a.vydaje = 20000
ostatni.skupinyDerivatu.b.vymezeni = "Y"
ostatni.skupinyDerivatu.b.prijmy = 60000
ostatni.skupinyDerivatu.b.vydaje = 100000"""
OPEN = "verze 1\nrok 2026\nvarianta A\nzamestnani = 589000\n" + GROUPS
SAVED = OPEN + f'\nvolbaVykladu.seskupeni = "{JOINT}" zdroj "Pro porovnání"'


def receipt(result, branch):
    return result["doklady"][branch["doklad"]]["varianty"][branch["sloupec"]]


def groups():
    return dict(a=dict(vymezeni="X", prijmy=120000, vydaje=20000), b=dict(vymezeni="Y", prijmy=60000, vydaje=100000))


def annual(**kwargs):
    return dict(rok=2026, varianty=[dict(nazev="A", ostatni=dict(skupinyDerivatu=groups()), **kwargs)])


class ViewTests(ScenarioCase):
    def test_matrix(self):
        before = EXAMPLE.read_bytes()
        result = json.loads(self.cli("vyklady", EXAMPLE, *OPTIONS, "--json"))
        self.assertEqual(EXAMPLE.read_bytes(), before)
        self.assertTrue(result["kontrola"]["srovnatelne"])
        self.assertEqual([(v["osa"], v["rozdil"]) for v in result["rozdily"]],
                         [("vyklad", 6004), ("korekce", 2), ("korekce", 6), ("vyklad", 6000)])
        single = json.loads(self.cli("spocitej", EXAMPLE, "--ucel", "dan", "--striktni", "--json"))
        data = compile_document(EXAMPLE).data
        self.assertEqual(len(result["vetve"]), 4)
        for b, value in zip(result["vetve"], [66512, 72516, 66510, 72510]):
            doc, row = result["doklady"][b["doklad"]], receipt(result, b)
            view, = row["pouziteVyklady"]
            joint = b["id"] == JOINT
            self.assertEqual((view["id"], view["ulozenaVolba"], b["ulozeno"]), (b["id"], JOINT, joint))
            self.assertEqual((b["hodnota"], b["korekce"]), (value, doc["korekce"]))
            self.assertEqual({key for key in doc["vyklady"] if key.startswith("derivatives.")}, {b["id"]})
            self.assertIn("CzLaw.Zdp.Dpfo.DerivativeIncome.gain", doc["pravidla"])
            self.assertEqual(view["puvod"]["volbaVykladu.seskupeni"]["zdroj"], "Pro porovnání")
            self.assertEqual(view["puvod"]["ostatni.skupinyDerivatu.a.vydaje"]["soubor"], EXAMPLE.name)
            self.assertEqual([x["vstupy"] for x in view["skupiny"]], [["a", "b"]] if joint else [["a"], ["b"]])
            for key, total in (("prijmy", 180000), ("vydaje", 120000)):
                self.assertEqual(sum(x[key] for x in view["skupiny"]), total)
            self.assertEqual(row["radky"]["derivaty: neuplatnene vydaje"], 0 if joint else 40000)
            self.assertEqual(row["radky"]["derivaty: zaklad § 10"], 60000 if joint else 100000)
            data["varianty"][0]["volbaVykladu"]["seskupeni"] = b["id"]
            standalone = build_receipt(*with_quotes(dict(data, korekce=b["korekce"])))["varianty"][0]
            for key in ("castky", "platby", "korekce", "radky"):
                self.assertEqual(row[key], standalone[key])
        self.assertEqual(receipt(result, result["vetve"][0]), single["varianty"][0])
        reverse = calculate(dict(data, korekce="zadne"), True, "dan", True)
        self.assertEqual([b["hodnota"] for b in reverse["vetve"]], [66510, 72510, 66512, 72516])
        self.assertEqual([b["ulozeno"] for b in reverse["vetve"]], [False, True, False, True])

    def test_periods_and_flow(self):
        data = compile_document(EXAMPLE).data
        for year in (2025, 2027):
            results = calculate(dict(data, rok=year), True, "dan", True)
            self.assertEqual([v["hodnota"] for v in results["vetve"]], [66512, 72516, 66510, 72510])
            warnings = [n for n in results["kontrola"]["upozorneni"] if n["id"] == "korekce.neoverena"]
            self.assertEqual([n["korekce"] for n in warnings], ["formulare"] * (2 if year == 2027 else 0))
        flow = annual(kapital=dict(ostatni=310000), tok=dict(prijato=420000, zaplaceno=100000))
        result = calculate(flow, False, "auto", True)
        self.assertEqual(result["kontrola"]["ucel"], "tok")
        for b in result["vetve"]:
            self.assertEqual(b["hodnota"] + b["danPoBonusu"], 320000)
        self.assertEqual(result["rozdily"][0]["rozdil"], -6000)

    def test_broker(self):
        event = dict(den="2026-04-15", mena="CZK", kurz=1, jednotek=1, castka=100000, druh="dividenda",
                     statZdroje="A", srazka=15000, sazbaSmlouvy=15, prostyZapocet=True)
        data = annual(broker=dict(metodaKurzu="jednotny", zaklad="obecny", udalosti=dict(duben=event)), zamestnani=589000)
        result = calculate(data, True, "dan", True)
        self.assertEqual([b["hodnota"] for b in result["vetve"]], [66512, 72516, 66510, 72510])
        for doc in result["doklady"]:
            self.assertEqual(doc["vstup"]["varianty"], data["varianty"])

    def test_losses(self):
        for key, entry in [
                ("ztrata 2024: pro dalsi rok", dict(drivejsiZtraty=[dict(rok=2024, zustatek=300000, uplatnit=300000)])),
                ("nevyuzita letosni ztrata", dict(osvc=dict(zivnost=0, vydaje="skutecne", skutecneVydaje=300000)))]:
            result = calculate(annual(zamestnani=589000, **entry), False, "dan", True)
            self.assertEqual([(b["hodnota"], b["ztraty"][key]) for b in result["vetve"]], [(57510, 240000), (57510, 200000)])
            diff, = result["rozdily"]
            self.assertTrue(diff["zmenaZtrat"])
            self.assertEqual(diff["rozdil"], 0)
            self.assertIn("liší se zůstatky ztrát", render(result))
            self.assertIn("240 000 Kč", spaced(render(result, "html")))

    def test_checks(self):
        data = annual(volbaVykladu=dict(seskupeni=JOINT))
        for bad in [None, {}, {"a": groups()["a"]}, dict(groups(), c=groups()["b"]),
                    {"1": groups()["a"], "b": groups()["b"]}]:
            with self.assertRaisesRegex(ValueError, "skupinyDerivatu"):
                run_model(dict(varianty=[dict(ostatni=dict(skupinyDerivatu=bad))]))
        for field, invalid in [("prijmy", -1), ("vydaje", Decimal("0.001")), ("prijmy", None),
                               ("vymezeni", "   "), ("chyba", 3)]:
            obj = deepcopy(data)
            obj["varianty"][0]["ostatni"]["skupinyDerivatu"]["a"][field] = invalid
            with self.assertRaisesRegex(ValueError, "skupinyDerivatu.a"):
                run_model(obj)
        for variant in [dict(volbaVykladu=dict(seskupeni=JOINT)),
                        dict(data["varianty"][0], volbaVykladu=dict(seskupeni="jiny")),
                        dict(data["varianty"][0], spoluprace={}),
                        dict(spoluprace=dict(manzel=data["varianty"][0], podilProcent=10, mesicu=12))]:
            with self.assertRaises(ValueError):
                run_model(dict(varianty=[variant]))
        del data["varianty"][0]["ostatni"]["skupinyDerivatu"]["b"]["prijmy"]
        with self.assertRaisesRegex(ValueError, "prijmy"):
            run_model(data)
        zero = annual()
        for g in zero["varianty"][0]["ostatni"]["skupinyDerivatu"].values():
            g.update(prijmy=0, vydaje=0)
        out = calculate(zero, True, "dan", True)
        self.assertEqual(len(out["vetve"]), 4)
        for b in out["vetve"]:
            self.assertEqual(b["korekce"], out["doklady"][b["doklad"]]["korekce"])
            self.assertEqual(receipt(out, b)["radky"]["derivaty: prijmy"], 0)

    def test_limits(self):
        data = annual()
        other = data["varianty"][0]["ostatni"]
        other["skupinyDerivatu"]["b"].update(prijmy=40000, vydaje=10000)
        other.update(kryptoPrijmy=200000, kryptoNaklady=260000)
        for branch in calculate(data, False, "dan", True)["doklady"]:
            row, = branch["varianty"]
            self.assertEqual(row["radky"]["derivaty: zaklad § 10"], 130000)
            warnings = " ".join(row["pouziteVyklady"][0]["omezeni"])
            self.assertIn("Skupina b", warnings)
            self.assertIn("kryptoaktivy", warnings)
        future = dict(data, rok=2028, odhad=dict(rustPrumerneMzdy=5, rustMinimalniMzdy=3))
        limited = calculate(future, False, "dan", False)
        self.assertFalse(limited["kontrola"]["srovnatelne"])
        self.assertEqual([b["stav"] for b in limited["vetve"]], ["mimoRozsah", "mimoRozsah"])
        self.assertEqual(limited["rozdily"], [])
        with self.assertRaisesRegex(ValueError, "2028"):
            calculate(future, False, "dan", True)
        with self.assertRaisesRegex(ValueError, "skupinyDerivatu"):
            calculate(dict(future, varianty=[{}]), False, "dan", False)
        with self.assertRaisesRegex(ValueError, "jedinečné"):
            calculate(dict(data, varianty=data["varianty"] * 2), False, "dan", False)
        partial = calculate(data, False, "tok", False)
        self.assertFalse(partial["kontrola"]["uplne"])
        self.assertTrue(all(b["hodnota"] is None for b in partial["vetve"]))
        self.assertEqual(partial["rozdily"], [])

    def test_choice_and_inheritance(self):
        path = self.write(OPEN)
        part, = json.loads(self.cli("otazky", path, "--json"))["oddily"]
        self.assertEqual(part["chybi"], [])
        self.assertEqual(part["otevreneVyklady"][0]["pole"], "volbaVykladu.seskupeni")
        self.assertIn("vyklady", self.cli("otazky", path))
        for command in ("over", "spocitej", "porovnej"):
            self.assertIn("vyklady", self.cli(command, path, error=True))
        result = json.loads(self.cli("vyklady", path, "--pripravene", "--ucel", "dan", "--striktni", "--json"))
        self.assertEqual([v["ulozeno"] for v in result["vetve"]], [False, False])
        path = self.write(SAVED + '\nvarianta B z A\nostatni.skupinyDerivatu.b.vydaje = 70000 zdroj "Oprava"'
                          '\nvarianta C z B\nodeber volbaVykladu')
        data = json.loads(self.cli("vyklady", path, "--ucel", "dan", "--json"))
        self.assertEqual([v["ulozeno"] for v in data["vetve"]], [True, True, False, False, False, False])
        a, b, c = data["doklady"][0]["varianty"]
        self.assertEqual([v["radky"]["derivaty: zaklad § 10"] for v in (a, b, c)], [60000, 90000, 90000])
        self.assertEqual(b["pouziteVyklady"][0]["puvod"]["ostatni.skupinyDerivatu.b.vydaje"]["zdroj"], "Oprava")
        self.assertNotIn("volbaVykladu.seskupeni", c["pouziteVyklady"][0]["puvod"])
        chosen = json.loads(self.cli("spocitej", path, "--varianta", "B", "--ucel", "dan", "--json"))
        self.assertEqual(chosen["varianty"][0]["pouziteVyklady"], b["pouziteVyklady"])
        self.assertIn("vyklady", self.cli("spocitej", path, "--varianta", "C", error=True))
        removed = self.write(SAVED + "\nvarianta B z A\nodeber volbaVykladu.seskupeni")
        out = json.loads(self.cli("vyklady", removed, "--varianta", "B", "--ucel", "dan", "--json"))
        self.assertEqual([b["ulozeno"] for b in out["vetve"]], [False, False])
        self.assertIn("vyklady", self.cli("over", removed, "--varianta", "B", error=True))
        collision = '\nvarianta B z A\nostatni.derivaty.prijmy = 10\nostatni.derivaty.vydaje = 0'
        self.assertIn("ostatni.derivaty", self.cli("spocitej", self.write(SAVED + collision), error=True))
        path = self.write(SAVED + collision + "\nodeber ostatni.skupinyDerivatu\nodeber volbaVykladu")
        manual, = json.loads(self.cli("spocitej", path, "--varianta", "B", "--json"))["varianty"]
        self.assertNotIn("pouziteVyklady", manual)
        self.assertIn("derivatives.scope", manual["vyklady"])

    def test_ready(self):
        for field in ("volbaVykladu.seskupeni", "ostatni.skupinyDerivatu.b.vydaje"):
            path = self.write(OPEN + f'\nvarianta B z A\n{field} = ? zdroj "Chybí doklad"')
            part = json.loads(self.cli("otazky", path, "--json"))["oddily"][1]
            self.assertEqual(part["chybi"][0]["pole"], field)
            self.assertEqual(part["chybi"][0]["zdroj"], "Chybí doklad")
            self.assertIn(field, self.cli("vyklady", path, error=True))
            self.assertIn("všechny", self.cli("vyklady", path, "--pripravene", "--striktni", error=True))
            partial = json.loads(self.cli("vyklady", path, "--pripravene", "--ucel", "dan", "--json"))
            self.assertEqual([v["varianta"] for v in partial["vetve"]], ["A", "A"])
            self.assertFalse(partial["kontrola"]["srovnatelne"])
            self.assertEqual(partial["kontrola"]["vynechane"][0]["nazev"], "B")
        estimated = self.write(OPEN.replace("120000", "~120000"))
        self.assertIn("vstup.odhad", self.cli("vyklady", estimated, "--ucel", "dan"))
        failure = json.loads(self.cli("vyklady", estimated, "--ucel", "tok", "--striktni", "--json", error=True))
        self.assertFalse(failure["kontrola"]["uplne"])

    def test_scope_and_id_compatibility(self):
        legacy = self.write('rok 2026\nosoba volbaVykladu "Já"\nvarianta A\nvolbaVykladu.zamestnani = 250000')
        self.cli("over", legacy, "--ucel", "dan")
        self.assertIn("skupinyDerivatu", self.cli("vyklady", legacy, error=True))
        linked = 'rok 2026\nosoba ja "Já"\nvarianta A\n'
        for names in (["volbaVykladu.seskupeni = " + json.dumps(JOINT)], GROUPS.splitlines()):
            self.cli("over", self.write(linked + "\n".join("ja." + name for name in names)), error=True)
        survey = (linked + "ja.zamestnani = 250000\nprozkoumej Volby z A\n"
                  f'ja.volbaVykladu.seskupeni = ["{JOINT}", "{SEPARATE}"]\nsubjekt = "ja"\ncil = "nejnizsiDan"')
        self.assertIn("volbaVykladu", self.cli("spocitej", self.write(survey), "--pruzkum", "Volby", error=True))
        with self.assertRaisesRegex(ValueError, "samostatný rok"):
            read_years(dict(roky=[dict(rok=2026, varianta=annual()["varianty"][0]), dict(rok=2027, varianta={})]))
        for options in ([], ["--vyklady"]):
            snap = self.root / ("oba.json" if options else "volba.json")
            self.cli("snimek", "vytvor", self.write(SAVED), "--vystup", snap, *options)
            years = self.write(f"roky\nrok 2026\nprevezmi {snap.name} variantu A\nrok 2027\nzamestnani = 250000")
            self.assertIn("výklad", self.cli("roky", years, error=True))
        for command in [("snimek", "vytvor"), ("zprava",)]:
            wrong = subprocess.run([ROOT / "alenka", *command, EXAMPLE, "--obe-korekce"], capture_output=True, text=True)
            self.assertEqual((wrong.returncode, wrong.stdout), (2, ""))
            self.assertIn("--vyklady", wrong.stderr)

    def test_reports(self):
        path = self.write(SAVED.replace('"X"', '"<X>"'))
        for command in (["spocitej"], ["zprava"], ["zprava", "--html"]):
            text = self.cli(*command, path, "--ucel", "dan")
            self.assertIn(JOINT, text)
            self.assertNotIn(SEPARATE, text)
        for command in (["vyklady"], ["zprava", "--vyklady"], ["zprava", "--vyklady", "--html"]):
            text = spaced(self.cli(*command, path, *OPTIONS))
            if "--html" in command:
                self.assertIn("Soukromá zpráva", text)
            self.assertIn("uložená volba", text)
            self.assertIn("6 000 Kč", text)
            self.assertIn("40 000 Kč", text)
            self.assertIn("Pro porovnání", text)
            self.assertIn(SEPARATE, text)
            if "--html" in command:
                self.assertIn("&lt;X&gt;", text)
                self.assertNotIn("<X>", text)
                self.assertLess(text.index("6 000 Kč"), text.index("<details"))

    def test_snapshots(self):
        path = self.write(OPEN)
        snap = self.root / "porovnani.json"
        self.cli("snimek", "vytvor", path, "--vyklady", *OPTIONS, "--vystup", snap)
        path.unlink()
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", snap, "--json"))["shodaVysledku"])
        old = snapshots.load(snap)
        self.assertEqual(old["schema"], snapshots.VIEWS_SCHEMA)
        self.assertEqual(len(snapshots.rows(old["vysledek"])), 4)
        later = deepcopy(old)
        record = later["vysledek"]["doklady"][0]["varianty"][0]
        record["pouziteVyklady"][0]["revize"] += 1
        diff = snapshots.compare(old, later)
        changed, = diff["vysledky"]
        self.assertEqual((changed["id"], changed["rezim"]), (JOINT, "formulare"))
        self.assertNotIn("castky", changed)
        self.assertIn("Použité výklady", snapshots.explanation(diff))
        unknown = deepcopy(old)
        unknown["vysledek"]["vetve"][0]["id"] = "historicky"
        self.assertEqual(snapshots.compare(unknown)["nedostupne"], ["historicky"])
        self.assertEqual(snapshots.compare(unknown, summary=True)["nedostupne"], ["historicky"])
        path = self.write(SAVED.replace('"Y"', '"Upřesnění"'))
        new = self.root / "zmena.json"
        self.cli("snimek", "vytvor", path, "--vyklady", *OPTIONS, "--vystup", new)
        changes = json.loads(self.cli("snimek", "porovnej", snap, new, "--json"))["vysledky"]
        self.assertEqual(len(changes), 4)
        for v in changes:
            self.assertNotIn("castky", v)
            fields = [x["pole"] for x in v["pouziteVyklady"]]
            self.assertIn("derivatives.grouping.ulozenaVolba", fields)
            self.assertIn("derivatives.grouping.vstupy[1].vymezeni", fields)
        self.assertEqual(old, snapshots.load(snap))

    def test_changed_origin(self):
        field = "ostatni.skupinyDerivatu.b.vydaje"
        origin = SAVED.replace("= 100000", '= 100000 zdroj "První podklad"')
        revised = origin.replace('100000 zdroj "První podklad"', '80000 zdroj "Oprava"')
        states = []
        for code in (origin, revised):
            doc = compile_document(self.write(code))
            states.append(snapshots.create(doc.data, {}, "dan", True, doc.notes(), views=True))
        changes = snapshots.compare(*states)["vysledky"]
        self.assertEqual({v["id"] for v in changes if "castky" in v}, {JOINT})
        for variant in changes:
            found = {c["pole"]: (c["pred"], c["po"]) for c in variant["pouziteVyklady"]}
            self.assertEqual(found["derivatives.grouping.puvod." + field + ".zdroj"], ("První podklad", "Oprava"))
            self.assertEqual(found["derivatives.grouping.vstupy[1].vydaje"], (100000, 80000))
        html = spaced(render(states[-1]["vysledek"], "html"))
        self.assertIn("Oprava", html)
        self.assertIn("80 000 Kč", html)

    def test_epo(self):
        path = self.root / "vstup.json"
        path.write_text(self.cli("preloz", EXAMPLE))
        base = self.root / "start.xml"
        out = self.root / "vystup.xml"
        salary = self.write("rok 2026\nvarianta A\nzamestnani = 589000")
        self.cli("epo", "export", salary, "--fu", "451", "--vystup", base)
        original = base.read_bytes()
        for source in (EXAMPLE, path):
            plan = from_scenario(source, None, None, FULL)
            self.assertEqual(plan.hypothesis, JOINT)
            guide = json.loads(self.cli("epo", "navod", source, "--json"))
            rows = {r["radek"]: r["scenar"] for r in guide["radky"]}
            self.assertEqual(rows["38"], 100000)
            for key in ("40", "42", "57", "60", "91"):
                self.assertIsNone(rows[key])
            checked = compare(plan, read(base))
            self.assertTrue(all(r["stav"] == "neovereno" for r in checked["radky"] if r["scenar"] is None))
            for options in [("--fu", "451"), ("--zaklad", base)]:
                error = self.cli("epo", "export", source, *options, "--vystup", out, error=True)
                self.assertIn("hypotézu", error)
                self.assertFalse(out.exists())
                self.assertEqual(original, base.read_bytes())
        for command in (["vyklady"], ["snimek", "vytvor", "--vyklady"]):
            path.write_text(self.cli(*command, EXAMPLE, "--ucel", "dan", "--json"))
            self.assertIn("Porovnání výkladů", self.cli("epo", "navod", path, error=True))


class CreditTests(ScenarioCase):
    example = EXAMPLES / "zapocet.md"

    @staticmethod
    def scenario(*items, total=10000, year=2026):
        return dict(rok=year, varianty=[dict(nazev="A", kapital=dict(ostatni=total), zapocetZahranicniDane=[
            dict(dict(stat=chr(65 + i), sazbaSmlouvy=15), **item) for i, item in enumerate(items)])])

    def test_credit_survives_tax_relief(self):
        entry = json.loads(self.cli("otazky", self.example, "--json"))["oddily"][0]
        self.assertEqual(entry["chybi"], [])
        choice, = entry["otevreneVyklady"]
        self.assertEqual((choice["pole"], choice["moznosti"]), ("zapocetZahranicniDane[0].danPresne", [1000, 1001]))
        for command in ("spocitej", "over"):
            self.assertIn("vyklady", self.cli(command, self.example, error=True))
        self.assertIn("vyklady", self.cli("spocitej", self.example, "--pripravene", error=True))
        default = json.loads(self.cli("vyklady", self.example, "--striktni", "--json"))
        self.assertEqual(default["kontrola"]["ucel"], "dan")
        self.assertTrue(all(b["hodnota"] == b["danPoBonusu"] for b in default["vetve"]))
        result = json.loads(self.cli("vyklady", self.example, *OPTIONS, "--json"))
        self.assertEqual([b["hodnota"] for b in result["vetve"]], [59660, 0, 59659, 0] * 2)
        self.assertEqual([b["zapocet"] for b in result["vetve"]], [1000, 1000, 1001, 1001] * 2)
        for b in result["vetve"]:
            doc = result["doklady"][b["doklad"]]
            row = receipt(result, b)
            view, = row["pouziteVyklady"]
            self.assertEqual((view["id"], view["opora"], view["ulozenaVolba"]), (b["id"], "hypoteza", None))
            self.assertEqual(view["puvod"][choice["pole"]]["zdroj"], "Přepočet srážky za stát A")
            self.assertIn("16", view["zdroje"][0]["rozsah"])
            self.assertEqual(view["zapocty"][0]["zapocetPredOmezenim"], b["zapocet"])
            refs = doc["vetyKPravidlum"]["CzLaw.Zdp.Dpfo.simpleCredit"]
            self.assertIn("CzViews.Zdp.Dpfo.ForeignCredit.simpleCredit_gap", refs)
            self.assertIn("CzViews.Zdp.Dpfo.ForeignCredit.neighbors", doc["vety"])
            self.assertFalse(any("Derivatives." in v for v in doc["vety"]))
            self.assertEqual([v["id"] for v in b["shodneVyklady"]],
                             ["foreignCredit.rounding.half"] if b["id"].endswith(".down") else [])
        diff = json.loads(self.cli("porovnej", self.example, "--vyklady", *OPTIONS, "--json"))
        self.assertEqual(diff, result)
        self.assertEqual({(d["rozdil"], d["rozdilZapoctu"]) for d in diff["rozdily"] if d["osa"] == "vyklad"},
                         {(-1, 1), (0, 1)})
        for style in ("text", "markdown", "html"):
            text = spaced(render(result, style))
            for phrase in ("zápočet § 38f", "změna zápočtu 1 Kč", "foreignCredit.rounding.half", "český strop"):
                self.assertIn(phrase, text)

    def test_replay_and_epo(self):
        output = self.root / "porovnani.json"
        snapshot = self.root / "snimek.json"
        output.write_text(self.cli("vyklady", self.example, *OPTIONS, "--json"))
        self.cli("snimek", "vytvor", self.example, "--vyklady", *OPTIONS, "--vystup", snapshot)
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", snapshot, "--json"))["shodaVysledku"])
        xml = self.root / "pracovni.xml"
        for source in (output, snapshot, self.example):
            problem = self.cli("epo", "export", source, "--fu", "451", "--vystup", xml, error=True)
            self.assertIn("vyklady" if source == self.example else "Porovnání výkladů", problem)
            self.assertFalse(xml.exists())

    def test_explicit_unknown_is_missing(self):
        text = self.example.read_text(encoding="utf-8")
        path = self.root / self.example.name
        path.write_text(text.replace('1 000,40 Kč zdroj "Přepočet srážky za stát A"', '?'), encoding="utf-8")
        for item in json.loads(self.cli("otazky", path, "--json"))["oddily"]:
            self.assertNotIn("otevreneVyklady", item)
            self.assertEqual(item["chybi"][0]["pole"], "zapocetZahranicniDane[0].danPresne")
        self.assertIn("danPresne", self.cli("vyklady", path, error=True))

    def test_rounding_threshold(self):
        data = self.scenario(dict(prijemPresne=999899.50, dan=300000, sazbaSmlouvy=30), total=2000000)
        result = calculate(data, True, "dan", True)
        self.assertEqual([b["hodnota"] for b in result["vetve"]], [128680, 128648, 128664, 128664])
        a, b = [receipt(result, v)["pouziteVyklady"][0]["zapocty"][0] for v in result["vetve"][:2]]
        self.assertEqual(a["koeficientPct"], {"citatel": 4999, "jmenovatel": 100})
        self.assertEqual(b["koeficientPct"], 50)

    def test_directions_and_whole_amounts(self):
        for year in range(2020, 2028):
            data = self.scenario(dict(prijemPresne=1000.20, danPresne=0), dict(prijemPresne=2000.80, dan=0),
                                 dict(prijemPresne=3000, danPresne=150.50), year=year)
            branches = calculate(data, False, "dan", True)["vetve"]
            self.assertEqual([b["id"].rsplit(".", 1)[1] for b in branches], ["down", "up", "half"])
            result = run_model(dict(vstup=data), "--views")
            states = [b["data"]["varianty"][0]["pouziteVyklady"][0]["staty"] for b in result["vetve"]]
            self.assertEqual([[(s["prijem"], s["dan"]) for s in row] for row in states], [
                [(1000, 0), (2000, 0), (3000, 150)], [(1001, 0), (2001, 0), (3000, 151)],
                [(1000, 0), (2001, 0), (3000, 151)]])
        one, = calculate(self.scenario(dict(prijemPresne=0, danPresne=0)), False, "dan", True)["vetve"]
        self.assertEqual((one["zapocet"], len(one["shodneVyklady"])), (0, 2))
        self.assertFalse(one["ulozeno"])

    def test_expenses_before_or_after_rounding(self):
        # 5000,6 - 50,4 = 4950,2. Matematicky po uhrnech 5001 - 50 = 4951.
        data = self.scenario(dict(prijemPresne=5000.60, vydajePresne=50.40, danPresne=100.20))
        result = calculate(data, False, "dan", True)
        policies = {}
        for b in result["vetve"]:
            view, = receipt(result, b)["pouziteVyklady"]
            state, = view["staty"]
            for policy in [b, *b["shodneVyklady"]]:
                policies[policy["id"].removeprefix("foreignCredit.rounding.")] = (state["prijem"], state["dan"], state["hrubyPrijem"])
        # Smluvni strop se pocita z prijmu pred vydaji, proto se dolu a matematicky lisi i pri stejnem rozdilu.
        self.assertEqual(policies, {"down": (4950, 100, 5000), "up": (4951, 101, 5001), "half": (4950, 100, 5001),
                                    "totals.down": (4950, 100, 5000), "totals.up": (4950, 101, 5001),
                                    "totals.half": (4951, 100, 5001)})
        self.assertEqual(len(result["doklady"]), len(set(policies.values())))

    def test_combine_only_if_all_variants_match(self):
        data = self.scenario(dict(prijem=10000, danPresne=1000.20))
        data["varianty"].append(dict(nazev="B", zaklad="A", zapocetZahranicniDane=[
            dict(stat="A", prijem=10000, danPresne=1000.80, sazbaSmlouvy=15)]))
        result = calculate(data, False, "dan", True)
        self.assertEqual([b["zapocet"] for b in result["vetve"]], [1000, 1000, 1001, 1001, 1000, 1001])
        self.assertTrue(all(not b["shodneVyklady"] for b in result["vetve"]))

    def test_reject_ambiguous_or_imprecise_inputs(self):
        for item, field in [
                (dict(prijem=1000, prijemPresne=1000, dan=1), "prijemPresne"),
                (dict(prijem=1000, dan=1, danPresne=1.1), "danPresne"),
                (dict(prijem=1000.1, danPresne=1), "prijem"),
                (dict(prijemPresne=1000, dan=1.1), "dan"),
                (dict(prijemPresne=1000.001, dan=1), "haléře"),
                (dict(prijemPresne=1000, vydajePresne=1001, dan=1), "vydajePresne"),
                (dict(prijem=1000, vydajePresne=5, dan=1), "vydajePresne"),
                (dict(prijemPresne=1000, vydajePresne=5, dan=1, zaklad="samostatny"), "vydajePresne"),
                (dict(prijem=1000, danPresne=-1), "danPresne")]:
            with self.subTest(item=item), self.assertRaisesRegex(ValueError, field):
                calculate(self.scenario(item), False, "dan", True)
        data = self.scenario(dict(prijem=1000, danPresne=5))
        with self.assertRaisesRegex(ValueError, "vyklady"):
            run_model(data)
        data["varianty"][0]["ostatni"] = dict(skupinyDerivatu=groups())
        with self.assertRaisesRegex(ValueError, "Různé otázky"):
            calculate(data, True, "dan", True)


INVESTOR = EXAMPLES / "vyplata.md"


class InvestorTests(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.plan = compile_document(INVESTOR, survey="Výplata")
        self.data = self.plan.data
        self.goal, = self.data["pruzkumy"]
        self.rows = self.data["varianty"]
        self.who = self.rows[0]["udaje"]["ja"]

    def compare(self, both=True, strict=True):
        return calculate(self.data, both, "auto", strict)

    def test_credit_in_payout_survey(self):
        self.who.pop("ostatni")
        self.who.pop("volbaVykladu")
        self.who["broker"]["udalosti"]["rijen"]["castka"] = Decimal("4000.024")
        result = self.compare()
        self.assertEqual(result["kombinace"], [4, 2, 2])
        self.assertEqual([s["jedinySpolecny"] for s in result["zavery"]], ["Výplata C"] * 2)
        self.assertEqual({b["otazka"] for b in result["vetve"]}, {"foreignCredit.rounding"})
        for doc in result["doklady"]:
            self.assertEqual(doc["varianty"][0]["osoby"]["ja"]["tokPoOdvodech"], Decimal("807890.6"))

    def test_matrix(self):
        result = json.loads(self.cli("vyklady", INVESTOR, "--pruzkum", "Výplata", "--subjekt", "ja",
                                     "--obe-korekce", "--striktni", "--json"))
        self.assertEqual(result["kombinace"], [4, 2, 2])
        self.assertEqual(result["kontrola"]["ucel"], "tok")
        self.assertEqual(len(result["vetve"]), 16)
        for doc in result["doklady"]:
            separate = doc["id"] == SEPARATE
            expected = [792890, 969050, 1047890, 1047890] if separate else [798890, 975050, 1053890, 1053890]
            self.assertEqual([v["osoby"]["ja"]["tokPoOdvodech"] for v in doc["varianty"]], expected)
            self.assertEqual(len(doc["doklady"]), 2)
            self.assertEqual(doc["rozhodnuti"]["vitezove"], ["Výplata C"])
            a, b, c = doc["rozhodnuti"]["kandidati"]
            self.assertEqual([a["prirustek"], b["prirustek"], c["prirustek"]], [176160, 255000, 255000])
            self.assertEqual([a["vyplaceno"], b["vyplaceno"], c["vyplaceno"]], [0, 600000, 300000])
            self.assertFalse(a["splnuje"])
            self.assertIn("nižší", b["duvod"])
            self.assertIsNone(c["duvod"])
            for i, v in enumerate(doc["varianty"]):
                if i:
                    self.assertEqual(v["zaklad"], "Bez výplaty")
                person = v["osoby"]["ja"]
                self.assertEqual(person["puvodVykladu"]["ja.ostatni.skupinyDerivatu.a.prijmy"]["zdroj"], "Přehled A")
                self.assertIn("ja.volbaVykladu.seskupeni", v["odvozeno"][f"doklady[{person['doklad']}].pouziteVyklady"])
                view, = doc["doklady"][person["doklad"]]["pouziteVyklady"]
                self.assertEqual((view["ulozenaVolba"], view["id"], view["revize"]), (SEPARATE, doc["id"], 1))
            self.who["volbaVykladu"]["seskupeni"] = doc["id"]
            single = run_model(dict(self.data, korekce=doc["korekce"]), "propojene", parse_float=Decimal)
            self.assertEqual(single["rozhodnuti"], doc["rozhodnuti"])
            for reference, actual in zip(single["doklady"], doc["doklady"]):
                for key in ("castky", "platby", "korekce"):
                    self.assertEqual(reference[key], actual[key])
        self.assertTrue(all(b["ulozeno"] == (b["id"] == SEPARATE) for b in result["vetve"]))
        for summary in result["zavery"]:
            self.assertEqual(summary["jedinySpolecny"], "Výplata C")
            self.assertFalse(summary["shodaCastek"])
            self.assertTrue(summary["shodaPoradi"] and summary["shodaVitezu"])
        self.assertIn("Jediný společný vítěz · Výplata C", render(result, "markdown"))
        self.assertIn("Přehled A", render(result, "html"))
        self.assertIn("Pracovní hypotéza", self.cli("epo", "navod", INVESTOR, "--subjekt", "ja",
                                                  "--varianta", "Bez výplaty", error=True))

    def test_switch_by_grouping(self):
        self.rows[0]["udaje"]["a"]["mzda"]["ja"] = 100000
        self.rows[1]["udaje"]["a"]["mzda"]["ja"] = 128500
        result = self.compare()
        for d in result["doklady"]:
            joint = d["id"] == JOINT
            a, b, c = d["rozhodnuti"]["kandidati"]
            self.assertEqual([a["prirustek"], b["prirustek"], c["prirustek"]],
                             [251016 if joint else 248760, 255000, 255000])
            self.assertEqual(d["rozhodnuti"]["vitezove"], ["Mzda A" if joint else "Výplata C"])
        for s in result["zavery"]:
            self.assertEqual((s["stav"], s["spolecni"], s["jedinySpolecny"]), ("rozdil", [], None))
            self.assertFalse(s["shodaVitezu"])
            self.assertTrue(s["shodaPoradi"])
        self.assertIn("různé vítěze", render(result))
        # Jednoprvkovy prunik pri remize v jedne vetvi nedava jedineho viteze.
        self.goal.update(firmy=["a"], kandidati=["Výplata C", "Mzda A"])
        s, = self.compare(False)["zavery"]
        self.assertEqual((s["stav"], s["spolecni"], s["jedinySpolecny"]), ("remiza", ["Výplata C"], None))
        self.assertFalse(s["shodaVitezu"])

    def test_withholding_change_by_branch(self):
        # Puvodni srazka lezi mimo pruzkum. Porovname oba stavy pri stejnem vykladu a korekcich.
        original = 'varianta "Před opravou" z "Bez výplaty"\n    ja.investicniVypis.udalosti.rijen.srazka = 600\n\n'
        path = self.root / "plan.md"
        source = INVESTOR.read_text(encoding="utf-8")
        survey = source.index("\nprozkoumej ") + 1
        path.write_text(source[:survey] + original + source[survey:], encoding="utf-8")
        result = json.loads(self.cli("vyklady", path, "--varianta", "Před opravou", "--varianta", "Bez výplaty",
                                     "--subjekt", "ja", "--ucel", "tok", "--obe-korekce", "--striktni", "--json"))
        people = {(b["id"], b["korekce"], b["varianta"]): receipt(result, b)["osoby"]["ja"]
                  for b in result["vetve"]}
        self.assertEqual(len(people), 8)
        for view in (JOINT, SEPARATE):
            for mode in ("formulare", "zadne"):
                with self.subTest(view=view, mode=mode):
                    before = people[view, mode, "Před opravou"]
                    after = people[view, mode, "Bez výplaty"]
                    limited = view == JOINT and mode == "formulare"
                    self.assertEqual(before["zapocet"], {"citatel": 749943, "jmenovatel": 50} if limited else 15000)
                    self.assertEqual(after["zapocet"], 10000)
                    self.assertEqual(after["tokBrokera"] - before["tokBrokera"], 5000)
                    self.assertEqual(after["danPoBonusu"] - before["danPoBonusu"], 4998 if limited else 5000)
                    self.assertEqual(after["tokPoOdvodech"] - before["tokPoOdvodech"], 2 if limited else 0)

    def test_switch_by_corrections(self):
        self.who["broker"]["udalosti"]["rijen"]["srazka"] = 600
        self.goal["minimalniPrirustek"] = 176160
        for first in ("zadne", "formulare"):
            self.data["korekce"] = first
            result = self.compare()
            self.assertEqual(result["zavery"][0]["korekce"], first)
            for doc in result["doklady"]:
                forms = doc["korekce"] == "formulare"
                target = (176157 if doc["id"] == JOINT else 176155) if forms else 176160
                a, b, c = doc["rozhodnuti"]["kandidati"]
                self.assertEqual([a["prirustek"], b["prirustek"], c["prirustek"]], [target, 255000, 255000])
                self.assertEqual(a["splnuje"], not forms)
                self.assertEqual(doc["rozhodnuti"]["vitezove"], ["Výplata C" if forms else "Mzda A"])
            self.assertEqual({s["korekce"]: s["jedinySpolecny"] for s in result["zavery"]},
                             {"zadne": "Mzda A", "formulare": "Výplata C"})
        self.data["korekce"] = "zadne"
        self.goal["minimalniPrirustek"] = Decimal("176160.01")
        self.assertEqual(self.compare(False)["zavery"][0]["jedinySpolecny"], "Výplata C")

    def test_order_and_tie(self):
        expected = [d["rozhodnuti"] for d in self.compare(False)["doklady"]]
        expanded = run_model(dict(varianty=self.rows), "rozbal", parse_float=Decimal)
        self.rows[:] = reversed(expanded)
        self.assertEqual([d["rozhodnuti"] for d in self.compare(False)["doklady"]], expected)
        self.rows[1]["udaje"] = deepcopy(self.rows[0]["udaje"])
        s, = self.compare(False)["zavery"]
        self.assertEqual(s["stav"], "remiza")
        self.assertEqual(set(s["spolecni"]), {"Výplata B", "Výplata C"})
        self.assertIsNone(s["jedinySpolecny"])
        self.goal["minimalniPrirustek"] = 255001
        impossible = self.compare(False)
        self.assertEqual(impossible["zavery"][0]["stav"], "nesplnitelne")
        self.assertIn("Cíl nesplní žádná možnost", render(impossible))

    def test_missing_flow(self):
        del self.who["dalsiTok"]
        result = self.compare(strict=False)
        self.assertFalse(result["kontrola"]["uplne"])
        for d in result["doklady"]:
            self.assertFalse(d["rozhodnuti"]["uplne"])
            self.assertEqual(d["rozhodnuti"]["vitezove"], [])
            self.assertIsNone(d["rozhodnuti"]["kandidati"][0]["prirustek"])
        for s in result["zavery"]:
            self.assertEqual(s["stav"], "neuplne")
            self.assertIsNone(s["jedinySpolecny"])
        with self.assertRaisesRegex(ValueError, "dalsiTok"):
            self.compare()

    def test_private_correction(self):
        before = self.compare(False)
        self.who["ostatni"]["skupinyDerivatu"]["a"]["prijmy"] += 50000
        after = self.compare(False)
        for a, b in zip(before["doklady"], after["doklady"]):
            self.assertNotEqual(a["rozhodnuti"]["tokZakladu"], b["rozhodnuti"]["tokZakladu"])
            for old, new in zip(a["varianty"], b["varianty"]):
                self.assertEqual(old["firmy"], new["firmy"])
                self.assertNotEqual(old["osoby"]["ja"]["danPoBonusu"], new["osoby"]["ja"]["danPoBonusu"])

    def test_constraints(self):
        for field, value in (("firmy", []), ("firmy", ["a", "a"]), ("firmy", ["ja"]),
                             ("kandidati", ["Bez výplaty"]), ("kandidati", []), ("kandidati", ["Mzda A"] * 2),
                             ("minimalniPrirustek", -1), ("minimalniPrirustek", Decimal("0.001"))):
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, field):
                data = dict(self.data, pruzkumy=[dict(self.goal, **{field: value})])
                calculate(data, False, "auto", True)
        for fields in (dict(volbaVykladu=dict(seskupeni=JOINT)), dict(dalsiTok=dict(prijato=1)),
                       dict(ostatni=dict(skupinyDerivatu=dict(a=dict(prijmy=50)))),
                       dict(broker=dict(udalosti=dict(rijen=dict(srazka=200))))):
            self.rows[1]["udaje"]["ja"] = fields
            with self.assertRaisesRegex(ValueError, "soukromé investice"):
                self.compare(False)
        del self.rows[1]["udaje"]["ja"]
        self.data["subjekty"]["druhy"] = dict(druh="osoba", nazev="Druhý")
        self.rows[0]["udaje"]["druhy"] = deepcopy(self.who)
        with self.assertRaisesRegex(ValueError, "jednoho investora"):
            self.compare(False)

    def test_unavailable_year(self):
        self.data.update(rok=2028, odhad=dict(rustPrumerneMzdy=5, rustMinimalniMzdy=3))
        result = self.compare(strict=False)
        self.assertEqual(len(result["vetve"]), 16)
        self.assertTrue(all(b["stav"] == "mimoRozsah" for b in result["vetve"]))
        self.assertTrue(all(s["stav"] == "neuplne" and s["jedinySpolecny"] is None for s in result["zavery"]))
        with self.assertRaisesRegex(ValueError, "2028"):
            self.compare()

    def test_selection_preserves_comparison(self):
        path = self.root / "plan.md"
        source = INVESTOR.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join(line for line in source if "volbaVykladu.seskupeni" not in line), encoding="utf-8")
        pending = json.loads(self.cli("otazky", path, "--json"))["oddily"]
        self.assertTrue(all(v["otevreneVyklady"][0]["pole"] == "ja.volbaVykladu.seskupeni" for v in pending))
        snapshot = self.root / "vyklady.json"
        self.cli("snimek", "vytvor", path, "--pruzkum", "Výplata", "--subjekt", "ja", "--striktni",
                 "--vyklady", "--obe-korekce", "--vystup", snapshot)
        path.unlink()
        saved = snapshot.read_bytes()
        original = json.loads(saved)
        unselected = deepcopy(self.data)
        choice = unselected["varianty"][0]["udaje"]["ja"].pop("volbaVykladu")
        self.assertEqual(choice, {"seskupeni": SEPARATE})
        self.assertEqual(original["vstup"], unselected)
        before, after = original["vysledek"], self.compare()
        self.assertEqual(before["zavery"], after["zavery"])
        self.assertFalse(any(v["ulozeno"] for v in before["vetve"]))
        self.assertEqual([v["hodnota"] for v in before["vetve"]], [v["hodnota"] for v in after["vetve"]])
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", snapshot, "--json"))["shodaVysledku"])
        self.assertEqual(snapshot.read_bytes(), saved)

    def test_snapshot_changes(self):
        def snapshot():
            return snapshots.create(deepcopy(self.data), {}, notes=self.plan.notes(), views=True, subjects=["ja"])
        before = snapshot()
        self.goal["minimalniPrirustek"] = 176160
        self.who["volbaVykladu"]["seskupeni"] = JOINT
        diff = snapshots.compare(before, snapshot())
        self.assertTrue(any("zaver.formulare" in field["pole"] for field in diff["prehled"]))
        self.assertTrue(any("rozhodnuti." in field["pole"] for field in diff["prehled"]))
        self.assertTrue(all("castky" not in change for change in diff["vysledky"]))
        self.assertEqual({change["id"] for change in diff["vysledky"]}, {JOINT, SEPARATE})

    def test_survey(self):
        self.rows[1:] = []
        option = dict(pole="a.mzda.ja", hodnoty=[50000, 70000])
        self.data["pruzkumy"] = [dict(nazev="Výplata", zaklad="Bez výplaty", volby=[option],
                                       subjekt="ja", cil="nejvyssiCistyPrijem")]
        result = self.compare()
        self.assertEqual(result["kombinace"], [2, 2, 2])
        for doc in result["doklady"]:
            self.assertEqual(doc["skupiny"][0]["nejlepsi"], ["Výplata 2"])
        for key in ("volbaVykladu.seskupeni", "volbaVykladu", "ostatni.skupinyDerivatu",
                    "ostatni.skupinyDerivatu.b.vydaje", "ostatni", "broker.udalosti.rijen.srazka"):
            option["pole"] = "ja." + key
            with self.assertRaisesRegex(ValueError, "nelze měnit"):
                self.compare()
        option.update(pole="a.mzda.ja", hodnoty=list(range(257)))
        with self.assertRaisesRegex(ValueError, "257 × 2 × 2 = 1028.*Zužte"):
            self.compare()


CONTRACTS = EXAMPLES / "kontrakty.md"


def event(contract, action, day, amount, direction, instrument="put", role="kratka", **extra):
    return dict(kontrakt=contract, plneni=action, obchod=day, narok=day, den=day, vyporadani=day,
                mnozstvi=1, mena="CZK", kurz=1, jednotek=1, castka=amount, smer=direction,
                nastroj=instrument, role=role, definitivni=True, pravidla="Doklad trhu", bezPoplatku=True, **extra)


def statement(events):
    return dict(metodaKurzu="jednotny", uplnyPocatek=True, kontrakty=events)


class ContractTests(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.sale = compile_document(CONTRACTS).data["varianty"][0]["broker"]
        self.events = self.sale["kontrakty"]

    def inspect(self):
        return run_model(dict(rok=2026, broker=self.sale), "kontrakty", parse_float=Decimal)

    def test_import(self):
        row, = json.loads(self.cli("kontrakty", CONTRACTS, "--striktni", "--json"))["varianty"]
        self.assertEqual(row["celkem"], 60000)
        self.assertEqual(row["prepocet"]["koupe"]["poplatkyKc"], {"naklad": 100})
        self.assertEqual([p["tok"] for p in row["pozice"]], [-40000, 100000])
        origin = row["puvod"]["broker.kontrakty.koupe.nakladyKontraktu.naklad.castka"]
        self.assertEqual((origin["soubor"], origin["radek"], origin["sloupec"]), ("kontrakty/poplatky.csv", 2, 7))
        path = self.root / "plan.md"
        import shutil
        shutil.copytree(CONTRACTS.parent / "kontrakty", self.root / "kontrakty")
        path.write_text(CONTRACTS.read_text().replace('\n```\n', '\nvarianta Oprava z "Výpis"\n'
                        '    broker.kontrakty.prodej.castka = 4700\n```\n', 1))
        a, b = json.loads(self.cli("kontrakty", path, "--json"))["varianty"]
        self.assertEqual((a["celkem"], b["celkem"]), (60000, 57500))
        self.assertEqual(b["puvod"]["broker.kontrakty.prodej.castka"]["soubor"], "plan.md")
        events, fees = [self.root / "kontrakty" / name for name in ("udalosti.csv", "poplatky.csv")]
        original = events.read_text()
        events.write_text(original.replace("koupe;opce;kupniOpce;dlouha;otevreni;2026-03-02;2026-03-02;2026-03-03;2026-03-03;1;",
                                           "koupe;opce;kupniOpce;dlouha;otevreni;2026-03-02;2026-03-02;2026-03-03;2026-03-03;2;"))
        # Duvod vyrazeni ukaze na bunku udalosti a ve vypisu pouzije nazev ze scenare.
        self.assertIn("kontrakty/udalosti.csv:2:1: ", self.cli("kontrakty", path, "--striktni", error=True))
        events.write_text(original.replace(";25;1;796;", ";;1;796;"))
        text = self.cli("kontrakty", path)
        self.assertIn("investicniVypis.kontrakty.koupe.kurz: chybí číslo", text)
        self.assertNotIn("$.", text)
        events.write_text(original)
        fees.write_text(fees.read_text().replace(";koupe;", ";nakup;"))
        with self.assertRaisesRegex(ValueError, r"poplatky.csv:2:2: .*chybí událost se stejným ID"):
            compile_document(path)

    def test_incomplete(self):
        for key, update, message in [("koupe", None, "otevření"), ("prodej", None, "uzavření"),
                                     ("prodej", dict(mnozstvi=2), "množství"),
                                     ("koupe", dict(strategie="spread"), "strategii"),
                                     ("prodej", dict(definitivni=False), "definitivní"),
                                     ("prodej", dict(kurz=24), "různý kurz"),
                                     ("prodej", dict(smer="vydaj"), "směr")]:
            with self.subTest(key=key, update=update):
                old = self.events.pop(key)
                if update:
                    self.events[key] = dict(old, **update)
                audit = self.inspect()
                self.events[key] = old
                self.assertIsNone(audit["celkem"])
                self.assertEqual(audit["dilciTok"], -40000)
                self.assertIn(message, audit["vynechane"][0]["duvod"])
        self.events["druhy"] = self.events["prodej"]
        self.assertIn("dvojí", self.inspect()["vynechane"][0]["duvod"])
        self.sale["uplnyPocatek"] = False
        self.assertFalse(self.inspect()["pozice"])

    def test_open_written(self):
        source = EXAMPLES / "otevrene.md"
        row, = json.loads(self.cli("kontrakty", source, "--striktni", "--json"))["varianty"]
        self.assertEqual(row["celkem"], 72000)
        self.assertEqual(row["hotovost"]["stav"], "souhlasi")
        self.assertEqual(row["pozice"][1]["zbyvaNaKonciRoku"], 2)
        self.assertIsNone(row["pozice"][1]["uzavreni"])
        result = json.loads(self.cli("vyklady", source, *OPTIONS, "--json"))
        self.assertEqual([r["hodnota"] for r in result["vetve"]], [69960, 69960, 59160] * 2)
        for b in result["vetve"]:
            view, = receipt(result, b)["pouziteVyklady"]
            self.assertEqual(view["tokKontraktu"], 72000)
            self.assertEqual(view["puvod"]["broker.konecnePozice.rijen.mnozstvi"]["soubor"], "kontrakty/konec.csv")
        self.sale = compile_document(source).data["varianty"][0]["broker"]
        self.sale["konecnePozice"]["rijen"]["mnozstvi"] = 1
        self.assertIn("nesouhlasí", self.inspect()["vynechane"][0]["duvod"])
        del self.sale["konecnePozice"]
        self.assertIn("konecnePozice", self.inspect()["vynechane"][0]["duvod"])
        self.assertEqual(self.inspect()["hotovost"]["stav"], "souhlasi")

    def test_partial_buyback(self):
        o = event("put", "otevreni", "2026-01-28", 9000, "prijem")
        c = event("put", "uzavreni", "2026-04-23", 24000, "vydaj")
        o.update(mnozstvi=30, mena="EUR", kurz=25)
        c.update(mnozstvi=24, mena="EUR", kurz=25)
        self.sale = statement(dict(o=o, c=c))
        self.assertIn("rozdeleni", self.inspect()["vynechane"][0]["duvod"])
        o["rozdeleni"] = "pomerne"
        self.assertIn("konecnePozice", self.inspect()["vynechane"][0]["duvod"])
        self.sale.update(konecnePozice=dict(put=dict(mnozstvi=6, doklad="Konec")),
                         dalsiZbytkove=dict(prijmy=0, vydaje=0))
        audit = self.inspect()
        self.assertEqual(audit["celkem"], -375000)
        row, = audit["pozice"]
        self.assertEqual([r["zbyva"] for r in row["prubeh"]], [30, 6])
        self.assertEqual([r["premieKc"] for r in row["casti"]], [180000, 45000])
        result = self.compare_contracts()
        self.assertTrue(result["vetve"])
        for b in result["vetve"]:
            view, = receipt(result, b)["pouziteVyklady"]
            self.assertEqual(view["tokKontraktu"], -375000)
        c["mnozstvi"] = 31
        self.assertIn("převyšuje", self.inspect()["vynechane"][0]["duvod"])

    def test_open_purchase_and_daily(self):
        opening = event("opce", "otevreni", "2026-02-01", 10000, "vydaj", role="dlouha")
        self.sale.update(konecnePozice=dict(opce=dict(mnozstvi=1, doklad="Konec")))
        self.sale["kontrakty"] = dict(otevreno=opening)
        compared = self.compare_contracts()
        for b in compared["vetve"]:
            view, = receipt(compared, b)["pouziteVyklady"]
            self.assertEqual(view["tokKontraktu"], -10000)
            self.assertFalse(view["skupiny"])
            self.assertIn("čeká", view["vstupy"][0]["druh"])
        opening.update(nastroj="future", mnozstvi=2, castka=0, smer="zadny", rozdeleni="pomerne")
        self.sale["kontrakty"].update(
            platba=dict(opening, plneni="denni", castka=100001.01, smer="prijem"),
            konec=event("opce", "konecne", "2026-02-02", 30000, "vydaj", "future", "dlouha"))
        del self.sale["kontrakty"]["platba"]["rozdeleni"]
        compared = self.compare_contracts()
        for b in compared["vetve"]:
            view, = receipt(compared, b)["pouziteVyklady"]
            self.assertEqual(view["tokKontraktu"], Decimal("70001.01"))
            self.assertEqual(sum(r["prijmy"] for r in view["vstupy"]), Decimal("100001.01"))
        self.sale["kontrakty"]["platba"]["mnozstvi"] = 1
        self.assertIn("množství", self.inspect()["vynechane"][0]["duvod"])

    def test_duplicate_and_margin(self):
        for action in ("souhrn", "zajisteni", "denni"):
            self.events["dalsi"] = dict(self.events["den"], plneni=action)
            self.assertIsNone(self.inspect()["celkem"])
        del self.events["dalsi"]
        self.events["prodej"].update(bezPoplatku=False, nakladyKontraktu=self.events["koupe"]["nakladyKontraktu"])
        with self.assertRaisesRegex(ValueError, "opakovaný poplatek"):
            self.inspect()

    def test_written(self):
        self.sale = statement(dict(o=event("p", "otevreni", "2026-03-01", 80000, "prijem"),
                                   c=event("p", "uzavreni", "2026-05-01", 30000, "vydaj")))
        self.assertEqual(self.inspect()["celkem"], 50000)
        self.sale["kontrakty"]["c"].update(plneni="expirace", castka=0, smer="zadny")
        self.assertEqual(self.inspect()["celkem"], 80000)

    def compare_contracts(self, **kw):
        plan = dict(rok=2026, varianty=[dict(nazev="Výpis", zamestnani=589000, broker=self.sale, **kw)])
        return calculate(plan, False, "dan", True)

    def test_control_variant(self):
        source = EXAMPLES / "prevod-opce.md"
        result = json.loads(self.cli("vyklady", source, *OPTIONS, "--json"))
        self.assertEqual(len(result["vetve"]), 8)
        self.assertEqual(len(result["kontrola"]["polozky"]), 8)
        for notice in result["kontrola"]["upozorneni"]:
            row = result["kontrola"]["polozky"][notice["index"]]
            for key in ("nazev", "vyklad", "korekce"):
                self.assertEqual(notice[key], row[key])
        for b in result["vetve"]:
            if b["varianta"] == "Bez opce":
                self.assertTrue(b["bezKontraktu"])
                self.assertEqual(b["hodnota"], 59160)
                self.assertFalse(receipt(result, b).get("pouziteVyklady"))
            else:
                self.assertEqual(b["hodnota"], 66660)
                self.assertEqual(b["protiZakladu"], dict(varianta="Bez opce", rozdil=7500))
        short = self.cli("vyklady", source, *OPTIONS)
        self.assertIn("proti „Bez opce“ 7 500 Kč", short)
        self.assertEqual(short.count("Pohyby kontraktů"), 1)
        self.assertIn("ověřte potřebu změny", short)
        field = "investicniVypis.kontrakty.nakup.castka"
        self.assertNotIn(field, short)
        self.assertIn(field, self.cli("porovnej", source, "--vyklady", *OPTIONS, "--detail"))
        self.assertIn(field, render(result, "html"))
        doc = compile_document(source)
        snap = snapshots.create(doc.data, {}, "dan", views=True, notes=doc.notes())
        self.assertTrue(snapshots.compare(snap)["shodaVysledku"])
        doc.data["varianty"].append(dict(nazev="Jiná mzda", zamestnani=605000))
        mixed = calculate(doc.data, False, "dan", True)
        self.assertFalse(any("protiZakladu" in b for b in mixed["vetve"]))
        doc.data["varianty"][-1]["ostatni"] = dict(derivaty=dict(prijmy=20, vydaje=10))
        with self.assertRaisesRegex(ValueError, "Jiná mzda.*--varianta"):
            calculate(doc.data, False, "dan", True)

    def test_from_events(self):
        result = json.loads(self.cli("vyklady", CONTRACTS, *OPTIONS, "--json"))
        self.assertEqual([r["hodnota"] for r in result["vetve"]], [72510, 66510, 72510, 66510])
        for branch in result["vetve"]:
            row = receipt(result, branch)
            view, = row["pouziteVyklady"]
            self.assertEqual(view["puvod"]["broker.kontrakty.koupe.castka"]["radek"], 2)
            self.assertEqual(row["broker"]["kontrakty"]["celkem"], 60000)
            self.assertEqual({e["udalost"] for e in view["vstupy"]}, set(self.events))
            single = dict(rok=2026, korekce=branch["korekce"], varianty=[dict(
                nazev="A", broker=self.sale, zamestnani=589000, volbaVykladu=dict(kontrakty=branch["id"]))])
            direct = build_receipt(*with_quotes(single))["varianty"][0]
            self.assertEqual(direct["castky"], row["castky"])
            manual = annual(zamestnani=589000, volbaVykladu=dict(
                seskupeni=JOINT if branch["id"].endswith("portfolio") else SEPARATE))
            ref = build_receipt(*with_quotes(dict(manual, korekce=branch["korekce"])))["varianty"][0]
            self.assertEqual(row["castky"], ref["castky"])

    def test_combined_kind(self):
        for gross, cost, base in ((150000, 190000, 60000), (100000, 140000, 100000)):
            result = self.compare_contracts(ostatni=dict(kryptoPrijmy=gross, kryptoNaklady=cost))
            view, = receipt(result, result["vetve"][0])["pouziteVyklady"]
            self.assertEqual(view["skupiny"][0]["zaklad"], base)
            self.assertIn("bod 3", view["skupiny"][0]["druh"])
        self.events["prodej"]["plneni"] = "uzavreni"
        result = self.compare_contracts(ostatni=dict(kryptoPrijmy=150000, kryptoNaklady=190000))
        view, = receipt(result, result["vetve"][0])["pouziteVyklady"]
        self.assertEqual(view["skupiny"][0]["zaklad"], 60000)
        self.assertIn("písm. r)", view["skupiny"][0]["druh"])

    def test_expiry(self):
        self.sale = statement(dict(o=event("p", "otevreni", "2026-03-01", 40000, "prijem"),
                                   c=event("p", "expirace", "2026-05-01", 0, "zadny")))
        for rest, tax in ((0, 0), (10000, 0), (10001, 50001), (15000, 55000)):
            self.sale["dalsiZbytkove"] = dict(prijmy=rest, vydaje=0)
            result = self.compare_contracts()
            view, = receipt(result, result["vetve"][0])["pouziteVyklady"]
            self.assertEqual(view["skupiny"][0]["zaklad"], tax)
        self.sale["kontrakty"].update(a=event("x", "otevreni", "2026-03-01", 13000, "vydaj", role="dlouha"),
                                      b=event("x", "expirace", "2026-05-01", 0, "zadny", role="dlouha"))
        result = self.compare_contracts()
        self.assertEqual(len(result["vetve"]), 3)
        ordinary, _, experiment = [receipt(result, r)["pouziteVyklady"][0] for r in result["vetve"]]
        self.assertEqual(ordinary["skupiny"][0]["zaklad"], 55000)
        self.assertEqual(ordinary["skupiny"][-1]["neuplatneneVydaje"], 13000)
        self.assertEqual(experiment["skupiny"][0]["zaklad"], 42000)
        self.assertEqual(experiment["opora"], "modelovyPokus")

    def test_errors_name_the_field(self):
        """Duvod vyrazeni i chyba rocniho vypoctu ukazou na pole, ktere je treba opravit."""
        def bought(**more):
            return dict(o=dict(event("k", "otevreni", "2026-02-02", 100, "vydaj", "call", "dlouha"), mnozstvi=3, **more),
                        p=event("k", "prevod", "2026-03-02", 50, "prijem", "call", "dlouha"))
        def assigned(**more):
            return dict(o=event("k", "otevreni", "2026-02-02", 100, "prijem"),
                        p=event("k", "prirazeni", "2026-03-02", 90, "vydaj", akcie="davka", pocetAkcii=100, **more))
        fee = dict(den="2028-01-03", mena="CZK", kurz=1, jednotek=1, castka=1)
        for events, state, field, message in (
                (bought(), None, "kontrakty.o.rozdeleni", "pro dílčí uzavření"),
                (bought(rozdeleni="pomerne"), None, "konecnePozice.k", "Doplňte uzavření"),
                (bought(rozdeleni="pomerne"), 1, "konecnePozice.k.mnozstvi", "nesouhlasí s obchody, k 31. 12. 2026 zbývá 2"),
                (dict(o=event("k", "otevreni", "2019-12-02", 100, "prijem"), p=event("k", "uzavreni", "2026-01-09", 50, "vydaj")),
                 None, "kontrakty.o.den", "mimo podporované roky"),
                (dict(assigned(), o=dict(event("k", "otevreni", "2026-02-02", 100, "prijem"), bezPoplatku=False,
                                         nakladyKontraktu=dict(f=fee))), None, "kontrakty.o.nakladyKontraktu.f.den", "mimo podporované roky"),
                (assigned(), None, "kontrakty.p.castka", "zápornou pořizovací cenu"),
                (dict(assigned(), s=dict(event("k", "prodejAkcii", "2026-05-04", 300, "prijem", akcie="davka", pocetAkcii=100), mnozstvi=2)),
                 None, "kontrakty.s.mnozstvi", "očekávám počet kontraktů 1")):
            self.sale = dict(statement(events), dalsiZbytkove=dict(prijmy=0, vydaje=0))
            if state:
                self.sale["konecnePozice"] = dict(k=dict(mnozstvi=state, doklad="Výpis"))
            with self.subTest(field=field), self.assertRaises(ValueError) as caught:
                self.compare_contracts()
            error = str(caught.exception)
            self.assertIn(f"$.varianty[0].broker.{field}: ", error)
            self.assertIn(message, error)
            self.assertNotIn(". (kontrakt", error)

    def test_fees_and_confirmation(self):
        fees = self.events["koupe"]["nakladyKontraktu"]
        for change, field in ((dict(bezPoplatku=True), "bezPoplatku: poplatky už jsou uvedené"),
                              (dict(nakladyKontraktu={}), "nakladyKontraktu: přiřaďte všechny poplatky")):
            self.events["koupe"].update(dict(nakladyKontraktu=fees, bezPoplatku=False), **change)
            self.assertIn("$.broker.kontrakty.koupe." + field, self.inspect()["vynechane"][0]["duvod"])

    def test_expiry_against_transfer(self):
        for key in ["start", "den", "konec"]:
            del self.events[key]
        self.events.update(a=event("x", "otevreni", "2026-03-01", 1000, "vydaj", role="dlouha"),
                           b=event("x", "expirace", "2026-05-01", 0, "zadny", role="dlouha"))
        result = self.compare_contracts()
        self.assertEqual([x["hodnota"] for x in result["vetve"]], [72510, 72510, 72510, 72360])
        self.assertEqual(result["vetve"][-1]["id"], "derivatives.contracts.all-costs")
        self.events["a"]["strategie"] = "spread"
        with self.assertRaisesRegex(ValueError, "strategii"):
            self.compare_contracts()

    def test_only_broker(self):
        who = dict(broker=self.sale)
        plan = dict(rok=2026, druh="propojeny", subjekty=dict(ja=dict(druh="osoba", nazev="Já")),
                    varianty=[dict(nazev="A", udaje=dict(ja=who))])
        result = calculate(plan, False, "tok", False)
        self.assertTrue(all(b["hodnota"] is None for b in result["vetve"]))
        who["tokBrokera"] = "podleVypisu"
        paid = calculate(plan, False, "tok", True)
        for doc in paid["doklady"]:
            person = doc["varianty"][0]["osoby"]["ja"]
            self.assertEqual(person["tokPoOdvodech"] + person["danPoBonusu"], 60000)

    def test_safeguards(self):
        for key in ("derivaty", "skupinyDerivatu"):
            with self.assertRaisesRegex(ValueError, key):
                self.compare_contracts(ostatni={key: {}})
        with self.assertRaisesRegex(ValueError, "neznámý výklad, zadejte podlePlneni, .*premieUAkcii"):
            self.compare_contracts(volbaVykladu=dict(kontrakty=JOINT))
        with self.assertRaisesRegex(ValueError, "seskupeni: pole patří k ostatni.skupinyDerivatu"):
            self.compare_contracts(volbaVykladu=dict(seskupeni=JOINT))
        with self.assertRaisesRegex(ValueError, "zvolte podlePlneni, spolecnyDruh, nebo použijte"):
            with_quotes(dict(rok=2026, varianty=[dict(broker=self.sale)]))
        with self.assertRaisesRegex(ValueError, "volbaVykladu"):
            with_quotes(dict(rok=2026, varianty=[dict(broker=self.sale)]))
        del self.sale["dalsiZbytkove"]
        with self.assertRaisesRegex(ValueError, "dalsiZbytkove"):
            self.compare_contracts()


PREMIUM = EXAMPLES / "premie.md"
MECHANISM = "derivatives.contracts.mechanism"


class PeriodTests(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.plan = compile_document(PREMIUM)
        self.data = self.plan.data
        self.opening = self.data["roky"][0]["varianta"]
        self.closing = self.data["roky"][1]["zmeny"]

    def test_earlier_transfers(self):
        self.check_transfer(2020)
        self.check_transfer(2021)
        self.check_transfer(2022)
        self.check_transfer(2023)
        self.check_transfer(2024)

    def check_transfer(self, start):
        buy = event("call", "otevreni", f"{start}-06-11", 100000, "vydaj", "call", "dlouha",
                    puvodniZdaneni="nezahrnuto")
        sale = event("call", "prevod", f"{start + 1}-01-14", 150000, "prijem", "call", "dlouha")
        self.opening["broker"]["kontrakty"] = dict(koupe=buy)
        self.closing["broker"]["kontrakty"] = dict(prodej=sale)
        for i, year in enumerate(self.data["roky"]):
            year["rok"] = start + i
        result = calculate(self.data, True, "dan", True)
        self.assertEqual({(b["rok"], b["hodnota"]) for b in result["vetve"]}, {(start, {2020: 95580, 2021: 62160}.get(start, 59160)), (start + 1, 69660 if start == 2020 else 66660)})
        for b in result["vetve"]:
            view, = receipt(result, b)["pouziteVyklady"]
            self.assertEqual({e["rok"] for e in view["vstupy"]}, {start + 1})

    def test_long_transfer(self):
        buy = event("call", "otevreni", "2025-06-11", 100000, "vydaj", "call", "dlouha",
                    puvodniZdaneni="nezahrnuto")
        sale = event("call", "prevod", "2026-01-14", 150000, "prijem", "call", "dlouha")
        self.opening["broker"]["kontrakty"] = dict(koupe=buy)
        self.closing["broker"]["kontrakty"] = dict(prodej=sale)
        for fees in (False, True):
            if fees:
                buy.update(bezPoplatku=False, mena="EUR", kurz=25, castka=3996,
                           nakladyKontraktu=dict(f=dict(den=buy["den"], mena="EUR", kurz=25, jednotek=1, castka=4)))
                sale.update(mena="EUR", kurz=24, castka=6250)
                self.opening["broker"]["zustatky"] = dict(eur=dict(mena="EUR", pocatek=4000, konec=0))
                self.closing["broker"]["zustatky"] = dict(eur=dict(mena="EUR", pocatek=0, konec=6250))
            trial = deepcopy(self.data)
            result = calculate(trial, True, "dan", True)
            self.assertEqual(len(result["vetve"]), 12)
            for b in result["vetve"]:
                first = b["rok"] == 2025
                self.assertEqual(b["tokKontraktu"], -100000 if first else 150000)
                self.assertEqual(b["hodnota"], 59160 if first else 66660)
                view, = receipt(result, b)["pouziteVyklady"]
                self.assertEqual({e["rok"] for e in view["vstupy"]}, {2026})
                self.assertEqual(sum(e["vydaje"] for e in view["vstupy"]), 100000)
                self.assertEqual(len(view["vstupy"]), 3 if fees else 2)

    def test_branch_inputs(self):
        """Kazda volba a rezim korekci patri k vlastni rade dokladu."""
        original = deepcopy(self.data)
        result = calculate(self.data, True, "dan", True, self.plan.notes())
        self.assertEqual(self.data, original)
        control = result["kontrola"]
        self.assertEqual(len(result["doklady"]), len(result["vetve"]))
        self.assertEqual(len(control["polozky"]), len(result["vetve"]))
        for i, (branch, item) in enumerate(zip(result["vetve"], control["polozky"])):
            self.assertEqual((branch["doklad"], branch["sloupec"]), (i, 0))
            doc = result["doklady"][i]
            view, = receipt(result, branch)["pouziteVyklady"]
            self.assertEqual((doc["rok"], view["id"], doc["korekce"]),
                             (branch["rok"], branch["id"], branch["korekce"]))
            self.assertEqual((item["vyklad"], item["korekce"]), (branch["id"], branch["korekce"]))
            self.assertEqual(view["ulozenaVolba"], MECHANISM)
        for notice in control["upozorneni"]:
            item = control["polozky"][notice["index"]]
            self.assertEqual((notice["vyklad"], notice["korekce"]), (item["vyklad"], item["korekce"]))

    def test_income_year(self):
        result = json.loads(self.cli("porovnej", PREMIUM, "--vyklady", *OPTIONS, "--json"))
        self.assertEqual(len(result["vetve"]), 16)
        for b in result["vetve"]:
            self.assertEqual(b["tokKontraktu"], 80000 if b["rok"] == 2025 else -30000)
            self.assertEqual(b["ulozeno"], b["id"] == MECHANISM)
            view, = receipt(result, b)["pouziteVyklady"]
            self.assertEqual(view["puvod"]["broker.kontrakty.vypis.castka"]["soubor"], "kontrakty/premie.csv")
            self.assertEqual(view["puvod"]["broker.kontrakty.zavreni.castka"]["soubor"], "kontrakty/odkup.csv")
            self.assertEqual(view["drivejsiPosouzeni"][0]["puvodniZdaneni"], "zdaneno")
            self.assertEqual(sum(r["prijmy"] for r in view["vstupy"]), 80000)
            self.assertEqual(sum(r["vydaje"] for r in view["vstupy"]), 30000)
        self.assertEqual([x["danPoBonusu"] for x in result["celkem"]], [130320, 130320, 125820, 125820] * 2)
        self.assertEqual([b["hodnota"] for b in result["vetve"][:8]],
                         [71160, 59160, 71160, 59160, 66660, 59160, 59160, 66660])
        self.assertIn("Celé období", render(result))
        self.assertIn("2025–2026", render(result, "html"))

    def test_partial_years(self):
        opening = event("prosinec", "otevreni", "2025-12-01", 9000.01, "prijem", puvodniZdaneni="zdaneno")
        opening.update(mnozstvi=3, rozdeleni="pomerne", bezPoplatku=False,
                       nakladyKontraktu=dict(f=dict(den=opening["den"], mena="CZK", kurz=1, jednotek=1, castka=1)))
        self.opening["broker"].update(kontrakty=dict(
            o=opening, z=event("prosinec", "uzavreni", "2025-12-15", 1000, "vydaj")),
            konecnePozice=dict(prosinec=dict(mnozstvi=2, doklad="Výpis")))
        self.closing["broker"]["kontrakty"] = dict(
            a=event("prosinec", "uzavreni", "2026-01-05", 2000, "vydaj"),
            b=event("prosinec", "expirace", "2026-01-16", 0, "zadny"))
        result = calculate(self.data, False, "dan", True)
        self.assertEqual(len(result["vetve"]), 8)
        for b in result["vetve"]:
            row = receipt(result, b)
            audit, = row["broker"]["kontrakty"]["pozice"]
            self.assertEqual([r["zbyva"] for r in audit["prubeh"]], [3, 2, 1, 0])
            self.assertEqual(audit["zbyvaNaKonciRoku"], 2 if b["rok"] == 2025 else 0)
            self.assertEqual(sum(r["premieKc"] for r in audit["casti"]), Decimal("9000.01"))
            self.assertEqual(sum(r["poplatkyOtevreniKc"] for r in audit["casti"]), 1)
            self.assertEqual(b["tokKontraktu"], Decimal("7999.01") if b["rok"] == 2025 else -2000)
            view, = row["pouziteVyklady"]
            self.assertEqual(len(view["drivejsiPosouzeni"]), 1)
            self.assertEqual(len({r["id"] for r in view["vstupy"]}), len(view["vstupy"]))
        del self.closing["broker"]["kontrakty"]
        with self.assertRaisesRegex(ValueError, "konecnePozice"):
            calculate(self.data, False, "dan", True)

    def test_snapshot(self):
        snap = snapshots.create(self.data, {}, "dan", views=True, notes=self.plan.notes())
        baseline = deepcopy(snap)
        self.assertTrue(snapshots.compare(snap)["shodaVysledku"])
        self.closing["broker"]["kontrakty"]["zavreni"]["castka"] = 1550
        new = snapshots.create(self.data, {}, "dan", views=True, notes=self.plan.notes())
        changes = snapshots.compare(snap, new)
        self.assertEqual({v["rok"] for v in changes["vysledky"] if "castky" in v}, {2025, 2026})
        self.assertEqual(snap, baseline)

    def test_prior(self):
        self.closing["volbaVykladu"]["kontrakty"] = "derivatives.contracts.closure"
        with self.assertRaisesRegex(ValueError, "dvakrát"):
            read_years(self.data)
        del self.closing["volbaVykladu"]
        self.assertNotIn("volbaVykladu", read_years(self.data)[1]["vlastni"])
        del self.opening["broker"]["kontrakty"]["vypis"]["puvodniZdaneni"]
        result = calculate(self.data, False, "dan", True)
        self.assertEqual([x["danPoBonusu"] for x in result["celkem"]], [130320, 130320, 125820, 125820])
        for b in result["vetve"]:
            view, = receipt(result, b)["pouziteVyklady"]
            prior, = view["drivejsiPosouzeni"]
            self.assertIsNone(prior["puvodniZdaneni"])
            self.assertTrue(prior["overitPriznani"])
            self.assertIn("hypotetický", " ".join(view["omezeni"]))

    def test_prior_single_year(self):
        buyback = event("loni", "uzavreni", "2026-01-14", 3, "vydaj", "call")
        buyback.update(mena="USD", kurz=20)
        opening = event("loni", "otevreni", "2025-06-11", 6500, "prijem", "call")
        opening.update(mena="USD", kurz=21)
        broker = dict(metodaKurzu="denni", uplnyPocatek=True, kontrakty=dict(c1=opening, c2=buyback),
                      dalsiZbytkove=dict(prijmy=0, vydaje=0))
        data = dict(rok=2026, varianty=[dict(zamestnani=600000, broker=broker)])
        for status in (None, "zdaneno", "nezahrnuto", "nepodano", "osvobozeno"):
            if status:
                opening["puvodniZdaneni"] = status
            result = calculate(data, True, "dan", True)
            self.assertEqual([b["hodnota"] for b in result["vetve"]], [59160, 59160, 59160, 79620] * 2)
            for b in result["vetve"]:
                view, = receipt(result, b)["pouziteVyklady"]
                self.assertEqual(view["tokKontraktu"], -60)
                self.assertEqual(view["drivejsiPosouzeni"], [dict(kontrakt="loni", rok=2025,
                    puvodniZdaneni=status, overitPriznani=status != "nepodano")])
            self.assertIn(status or "nedoloženo", render(result))

    def test_linked(self):
        series = []
        for year, who in [(2025, self.opening), (2026, self.closing)]:
            who.pop("zamestnani", None)
            who["tokBrokera"] = "podleVypisu"
            item = dict(nazev="Výpis", udaje=dict(ja=who), subjekty=dict(ja=dict(druh="osoba", nazev="Já")))
            series.append(dict(rok=year, varianta=item))
        result = calculate(dict(druh="propojeny", roky=series), False, "tok", True, subjects=["ja"])
        self.assertEqual([b["hodnota"] for b in result["vetve"]], [80000, -30000] * 4)
        self.assertTrue(all(b["hodnota"] == 50000 for b in result["celkem"]))

    def test_year_without_payment(self):
        closing = deepcopy(self.closing)
        del self.closing["broker"]["kontrakty"]
        row = closing["broker"]["kontrakty"]["zavreni"]
        for field in ("den", "obchod", "narok", "vyporadani"):
            row[field] = row[field].replace("2026", "2027")
        self.data["roky"].append(dict(rok=2027, zmeny=closing))
        result = calculate(self.data, False, "dan", True)
        self.assertEqual(len(result["celkem"]), 4)
        for total in result["celkem"]:
            part = [b for b in result["vetve"] if b["id"] == total["id"]]
            self.assertEqual([b["tokKontraktu"] for b in part], [80000, 0, -30000])
            self.assertEqual(total["hodnota"], sum(b["hodnota"] for b in part))
            entries = [e for b in part for view in receipt(result, b)["pouziteVyklady"]
                       for e in view["vstupy"] if e["rok"] == b["rok"]]
            self.assertCountEqual([e["id"] for e in entries], ["vypis", "zavreni"])
            self.assertEqual(sum(e["prijmy"] - e["vydaje"] for e in entries), 50000)

    def test_view_needed_in_one_year(self):
        """Vyklad, ktery se projevi jen v nekterem roce, zustane v porovnani cele rady i v prikazu roky."""
        self.data["roky"].append(dict(rok=2027, zmeny=dict(broker=dict(
            statement(dict(n=event("treti", "otevreni", "2027-02-02", 1000, "vydaj", "call", "dlouha"),
                           m=event("treti", "prevod", "2027-03-02", 1000, "prijem", "call", "dlouha"))),
            metodaKurzu="denni", dalsiZbytkove=dict(prijmy=0, vydaje=0)))))
        result = calculate(self.data, False, "dan", True)
        self.assertEqual([(t["id"].rpartition(".")[2], t["danPoBonusu"]) for t in result["celkem"]],
                         [("mechanism", 189480), ("portfolio", 189480), ("premium-year", 184980), ("closure", 184980)])
        for year in self.data["roky"]:
            year.get("varianta", year.get("zmeny"))["volbaVykladu"] = dict(kontrakty="derivatives.contracts.premium-year")
        saved = calculate(self.data, False, "dan", True)
        self.assertEqual([b["ulozeno"] for b in saved["vetve"]], [b["id"].endswith("premium-year") for b in saved["vetve"]])
        single = snapshots.calculate(self.data, "dan", True, None, silent)
        self.assertEqual([item["hodnota"] for item in single["kontrola"]["polozky"]], [66660, 59160, 59160])
        self.closing["volbaVykladu"] = dict(kontrakty="jiny")
        with self.assertRaisesRegex(ValueError, "2026 · neznámý výklad"):
            calculate(self.data, False, "dan", True)

    def test_expired_premium(self):
        """Cena drzeneho prava ceka na vyporadani. Pokusy, ktere propadlou premii uplatni, ji daji do roku expirace."""
        rows = dict(o=event("call", "otevreni", "2025-11-10", 30000, "vydaj", "call", "dlouha"),
                    x=event("call", "expirace", "2026-02-20", 0, "zadny", "call", "dlouha"))
        for who, key in ((self.opening, "o"), (self.closing, "x")):
            who["broker"].update(kontrakty={key: rows[key]}, dalsiZbytkove=dict(prijmy=100000, vydaje=0))
        result = calculate(self.data, False, "dan", True)
        taxes = {}
        for b in result["vetve"]:
            taxes.setdefault(b["id"].rpartition(".")[2], []).append(b["hodnota"])
        self.assertEqual(taxes, dict(mechanism=[74160, 74160], portfolio=[74160, 74160], closure=[74160, 74160], expiry=[74160, 69660]))
        # Samostatne pocitane roky daji totez, v prvnim je pozice jeste otevrena.
        for year, events, more, tax in ((2025, dict(o=rows["o"]), dict(konecnePozice=dict(call=dict(mnozstvi=1, doklad="Výpis"))), 74160),
                                        (2026, rows, {}, 69660)):
            alone = dict(statement(events), dalsiZbytkove=dict(prijmy=100000, vydaje=0), **more)
            doc = with_quotes(dict(rok=year, varianty=[dict(zamestnani=600000, broker=alone, volbaVykladu=dict(
                kontrakty="derivatives.contracts.expiry"))]))[0]
            self.assertEqual(doc["varianty"][0]["castky"]["danPoBonusu"], tax)

    def test_future(self):
        def row(day, reason, amount=0, direction="zadny"):
            return event("f", reason, day, amount, direction, "future", "dlouha")
        self.opening["broker"]["kontrakty"] = dict(a=row("2025-12-30", "otevreni"),
                                                   b=row("2025-12-31", "denni", 80000, "prijem"))
        self.closing["broker"]["kontrakty"] = dict(c=row("2026-01-02", "konecne", 30000, "vydaj"))
        result = calculate(self.data, False, "dan", True)
        self.assertEqual([b["tokKontraktu"] for b in result["vetve"]], [80000, -30000] * 3)
        self.assertEqual([b["hodnota"] for b in result["celkem"]], [130320, 130320, 125820])


ASSIGNED = EXAMPLES / "prirazeni.md"


class AssignmentTests(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.plan = compile_document(ASSIGNED).data
        self.who = self.plan["varianty"][0]
        self.broker = self.who["broker"]
        self.events = self.broker["kontrakty"]

    def compare(self):
        return calculate(self.plan, False, "dan", True)

    def test_put(self):
        result = self.compare()
        self.assertEqual([b["hodnota"] for b in result["vetve"]], [65160, 66660, 66660])
        for branch, basis in zip(result["vetve"], [200000, 200000, 190000]):
            row = receipt(result, branch)
            view, = row["pouziteVyklady"]
            lot, = view["akcie"]
            self.assertEqual((lot["akcie"], lot["nabyti"], lot["porizovaciCena"]), ("davkaA", "2026-04-17", basis))
            self.assertEqual((lot["prodejId"], lot["prodej"]["trzba"]), ("odprodej", 240000))
            self.assertEqual(row["broker"]["vstup"]["ostatni"]["akcie"], [lot["prodej"]])
            self.assertEqual(view["tokKontraktu"], 50000)
            self.assertEqual(sum(g["prijmy"] for g in view["skupiny"]), 0 if basis == 190000 else 10000)
        del self.events["odprodej"], self.broker["vsechnyProdeje"]
        result = self.compare()
        record = receipt(result, result["vetve"][-1])
        self.assertEqual(record["pouziteVyklady"][0]["akcie"][0]["porizovaciCena"], 190000)
        self.assertEqual(record["broker"]["prodeje"], [])
        self.assertEqual(record["broker"]["kontrakty"]["celkem"], -190000)

    def test_call_purchase(self):
        for e in self.events.values():
            e.update(nastroj="call", role="dlouha")
        self.events["premie"]["smer"] = "vydaj"
        self.events["nabyti"]["plneni"] = "uplatneni"
        result = self.compare()
        row = receipt(result, result["vetve"][-1])
        view, = row["pouziteVyklady"]
        self.assertEqual(view["akcie"][0]["porizovaciCena"], 210000)
        self.assertEqual(view["tokKontraktu"], 30000)
        self.assertEqual(result["vetve"][-1]["hodnota"], 63660)

    def sale(self, written, acquired="2026-02-02"):
        instrument, role = ("call", "kratka") if written else ("put", "dlouha")
        def stock(reason, day, value, direction):
            return event("cover", reason, day, value, direction, instrument, role, akcie="davka", pocetAkcii=100)
        self.broker["kontrakty"] = dict(
            b=stock("nakupAkcii", acquired, 50000, "vydaj"),
            o=event("cover", "otevreni", "2026-03-16", 6000, "prijem" if written else "vydaj", instrument, role),
            x=stock("prirazeni" if written else "uplatneni", "2026-07-14", 98000 if written else 104000, "prijem"))

    def test_selling(self):
        for written in (True, False):
            self.sale(written)
            result = self.compare()
            record = receipt(result, result["vetve"][-1])
            lot, = record["pouziteVyklady"][0]["akcie"]
            self.assertEqual(lot["prodej"]["trzba"], 104000)
            self.assertEqual(lot["prodej"]["vydaje"], 0 if written else 6000)
            self.assertEqual(result["vetve"][-1]["hodnota"], 67260 if written else 66360)
            self.assertEqual(result["vetve"][0]["hodnota"], 59160 if written else 67260)
        self.sale(True, "2023-05-01")
        with self.assertRaisesRegex(ValueError, "budouciPrevod"):
            self.compare()
        self.broker["kontrakty"]["x"]["budouciPrevod"] = False
        self.assertEqual(self.compare()["vetve"][-1]["hodnota"], 59160)

    def test_partial_snapshot(self):
        del self.events["nabyti"]
        snap = snapshots.create(self.plan, {}, "dan", views=True)
        result = snap["vysledek"]
        self.assertIsNone(result["celkem"])
        self.assertFalse(result["kontrola"]["uplne"])
        self.assertIn("Vynecháno putA", render(result))
        self.assertTrue(snapshots.compare(snap)["shodaVysledku"])
        self.assertFalse(result["vetve"])

    def test_linked_lot(self):
        sale = self.events.pop("odprodej")
        del self.broker["vsechnyProdeje"]
        self.events["premie"]["puvodniZdaneni"] = "osvobozeno"
        for key in ("den", "vyporadani", "obchod", "narok"):
            sale[key] = sale[key].replace("2026", "2027")
        later = dict(zamestnani=600000, broker=dict(statement(dict(prodej=sale)), vsechnyProdeje=True,
                                                     dalsiZbytkove=dict(prijmy=0, vydaje=0)))
        result = calculate(dict(roky=[dict(rok=2026, varianta=self.who), dict(rok=2027, varianta=later)]),
                           False, "dan", True)
        a, b = result["vetve"][-2:]
        self.assertEqual((a["hodnota"], b["hodnota"]), (59160, 66660))
        self.assertEqual((a["tokKontraktu"], b["tokKontraktu"]), (-190000, 240000))
        for branch in [a, b]:
            lot, = receipt(result, branch)["pouziteVyklady"][0]["akcie"]
            self.assertEqual((lot["akcie"], lot["porizovaciCena"]), ("davkaA", 190000))

    def test_anniversary(self):
        self.plan["rok"] = 2027
        for key in ("premie", "nabyti"):
            for name in ("obchod", "den", "narok", "vyporadani"):
                e = self.events[key]
                e[name] = e[name].replace("2026-", "2024-")
        self.events["premie"]["puvodniZdaneni"] = "osvobozeno"
        for day, tax in (("2027-04-17", 66660), ("2027-04-18", 59160)):
            self.events["odprodej"].update(obchod=day, narok=day, den=day, vyporadani=day)
            result = self.compare()
            self.assertEqual(result["vetve"][-1]["hodnota"], tax)
            self.assertEqual(receipt(result, result["vetve"][-1])["broker"]["kontrakty"]["celkem"], 240000)

    def test_incomplete(self):
        with self.assertRaisesRegex(ValueError, "ostatni.akcie"):
            self.who["ostatni"] = {"akcie": []}
            self.compare()
        del self.who["ostatni"], self.broker["vsechnyProdeje"]
        with self.assertRaisesRegex(ValueError, "vsechnyProdeje"):
            self.compare()
        self.events["odprodej"]["akcie"] = "jina"
        with self.assertRaisesRegex(ValueError, "nesouhlasí ID"):
            self.compare()
        self.events["odprodej"]["akcie"] = "davkaA"
        self.events.update({"kopie" + k: dict(v, kontrakt="dalsi") for k, v in self.events.items()})
        with self.assertRaisesRegex(ValueError, "opakovaná dávka"):
            self.compare()


if __name__ == "__main__":
    unittest.main()
