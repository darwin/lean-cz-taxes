#!/usr/bin/env python3
"""Dve hypotezy nad tymiz rocnimi podklady. Ocekavane castky pochazeji z kontrolnich vypoctu A1."""

from copy import deepcopy
from decimal import Decimal
import json
import unittest

from fixtures.scenario import EXAMPLES, ScenarioCase
from epo_fields import FULL, from_scenario
from epo_transfer import compare
from epo_xml import read
from interpretations import calculate, render
from model_cli import build_receipt, run_model, with_quotes
from scenarios import compile_document
import snapshots
from years import read_years


EXAMPLE = EXAMPLES / "vyklady.md"
JOINT, SEPARATE = ("derivatives.grouping." + s for s in ("joint", "separate"))
OPTIONS = ("--ucel", "dan", "--strict", "--obe-korekce")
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
        single = json.loads(self.cli("run", EXAMPLE, "--ucel", "dan", "--strict", "--json"))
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
            self.assertIn("240 000 Kč", render(result, "html"))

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
        part, = json.loads(self.cli("pending", path, "--json"))["oddily"]
        self.assertEqual(part["chybi"], [])
        self.assertEqual(part["otevreneVyklady"][0]["pole"], "volbaVykladu.seskupeni")
        self.assertIn("vyklady", self.cli("pending", path))
        for command in ("check", "run", "diff"):
            self.assertIn("vyklady", self.cli(command, path, error=True))
        result = json.loads(self.cli("vyklady", path, "--ready", "--ucel", "dan", "--strict", "--json"))
        self.assertEqual([v["ulozeno"] for v in result["vetve"]], [False, False])
        path = self.write(SAVED + '\nvarianta B z A\nostatni.skupinyDerivatu.b.vydaje = 70000 zdroj "Oprava"'
                          '\nvarianta C z B\nodeber volbaVykladu')
        data = json.loads(self.cli("vyklady", path, "--ucel", "dan", "--json"))
        self.assertEqual([v["ulozeno"] for v in data["vetve"]], [True, True, False, False, False, False])
        a, b, c = data["doklady"][0]["varianty"]
        self.assertEqual([v["radky"]["derivaty: zaklad § 10"] for v in (a, b, c)], [60000, 90000, 90000])
        self.assertEqual(b["pouziteVyklady"][0]["puvod"]["ostatni.skupinyDerivatu.b.vydaje"]["zdroj"], "Oprava")
        self.assertNotIn("volbaVykladu.seskupeni", c["pouziteVyklady"][0]["puvod"])
        chosen = json.loads(self.cli("run", path, "--varianta", "B", "--ucel", "dan", "--json"))
        self.assertEqual(chosen["varianty"][0]["pouziteVyklady"], b["pouziteVyklady"])
        self.assertIn("vyklady", self.cli("run", path, "--varianta", "C", error=True))
        removed = self.write(SAVED + "\nvarianta B z A\nodeber volbaVykladu.seskupeni")
        out = json.loads(self.cli("vyklady", removed, "--varianta", "B", "--ucel", "dan", "--json"))
        self.assertEqual([b["ulozeno"] for b in out["vetve"]], [False, False])
        self.assertIn("vyklady", self.cli("check", removed, "--varianta", "B", error=True))
        collision = '\nvarianta B z A\nostatni.derivaty.prijmy = 10\nostatni.derivaty.vydaje = 0'
        self.assertIn("ostatni.derivaty", self.cli("run", self.write(SAVED + collision), error=True))
        path = self.write(SAVED + collision + "\nodeber ostatni.skupinyDerivatu\nodeber volbaVykladu")
        manual, = json.loads(self.cli("run", path, "--varianta", "B", "--json"))["varianty"]
        self.assertNotIn("pouziteVyklady", manual)
        self.assertIn("derivatives.scope", manual["vyklady"])

    def test_ready(self):
        for field in ("volbaVykladu.seskupeni", "ostatni.skupinyDerivatu.b.vydaje"):
            path = self.write(OPEN + f'\nvarianta B z A\n{field} = ? zdroj "Chybí doklad"')
            part = json.loads(self.cli("pending", path, "--json"))["oddily"][1]
            self.assertEqual(part["chybi"][0]["pole"], field)
            self.assertEqual(part["chybi"][0]["zdroj"], "Chybí doklad")
            self.assertIn(field, self.cli("vyklady", path, error=True))
            self.assertIn("všechny", self.cli("vyklady", path, "--ready", "--strict", error=True))
            partial = json.loads(self.cli("vyklady", path, "--ready", "--ucel", "dan", "--json"))
            self.assertEqual([v["varianta"] for v in partial["vetve"]], ["A", "A"])
            self.assertFalse(partial["kontrola"]["srovnatelne"])
            self.assertEqual(partial["kontrola"]["vynechane"][0]["nazev"], "B")
        estimated = self.write(OPEN.replace("120000", "~120000"))
        self.assertIn("vstup.odhad", self.cli("vyklady", estimated, "--ucel", "dan"))
        failure = json.loads(self.cli("vyklady", estimated, "--ucel", "tok", "--strict", "--json", error=True))
        self.assertFalse(failure["kontrola"]["uplne"])

    def test_scope_and_id_compatibility(self):
        legacy = self.write('rok 2026\nosoba volbaVykladu "Já"\nvarianta A\nvolbaVykladu.zamestnani = 250000')
        self.cli("check", legacy, "--ucel", "dan")
        self.assertIn("jednotlivce", self.cli("vyklady", legacy, error=True))
        linked = 'rok 2026\nosoba ja "Já"\nvarianta A\n'
        for names in (["volbaVykladu.seskupeni = " + json.dumps(JOINT)], GROUPS.splitlines()):
            self.cli("check", self.write(linked + "\n".join("ja." + name for name in names)), error=True)
        survey = (linked + "ja.zamestnani = 250000\nprozkoumej Volby z A\n"
                  f'ja.volbaVykladu.seskupeni = ["{JOINT}", "{SEPARATE}"]\nsubjekt = "ja"\ncil = "nejnizsiDan"')
        self.assertIn("volbaVykladu", self.cli("run", self.write(survey), "--pruzkum", "Volby", error=True))
        with self.assertRaisesRegex(ValueError, "samostatný rok"):
            read_years(dict(roky=[dict(rok=2026, varianta=annual()["varianty"][0]), dict(rok=2027, varianta={})]))
        for options in ([], ["--vyklady"]):
            snap = self.root / ("oba.json" if options else "volba.json")
            self.cli("snapshot", self.write(SAVED), "--out", snap, *options)
            years = self.write(f"roky\nrok 2026\nprevezmi {snap.name} variantu A\nrok 2027\nzamestnani = 250000")
            self.assertIn("výklad", self.cli("years", years, error=True))
        for cmd in ("snapshot", "report"):
            self.assertIn("--vyklady", self.cli(cmd, EXAMPLE, "--obe-korekce", error=True))

    def test_reports(self):
        path = self.write(SAVED.replace('"X"', '"<X>"'))
        for command in (["run"], ["report"], ["report", "--html"]):
            text = self.cli(*command, path, "--ucel", "dan")
            self.assertIn(JOINT, text)
            self.assertNotIn(SEPARATE, text)
        for command in (["vyklady"], ["report", "--vyklady"], ["report", "--vyklady", "--html"]):
            text = self.cli(*command, path, *OPTIONS)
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
        self.cli("snapshot", path, "--vyklady", *OPTIONS, "--out", snap)
        path.unlink()
        self.assertTrue(json.loads(self.cli("compare", snap, "--json"))["shodaVysledku"])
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
        path = self.write(SAVED.replace('"Y"', '"Upřesnění"'))
        new = self.root / "zmena.json"
        self.cli("snapshot", path, "--vyklady", *OPTIONS, "--out", new)
        changes = json.loads(self.cli("compare", snap, new, "--json"))["vysledky"]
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
        html = render(states[-1]["vysledek"], "html")
        self.assertIn("Oprava", html)
        self.assertIn("80 000 Kč", html)

    def test_epo(self):
        path = self.root / "vstup.json"
        path.write_text(self.cli("compile", EXAMPLE))
        base = self.root / "start.xml"
        out = self.root / "vystup.xml"
        self.cli("epo", "export", self.write("rok 2026\nvarianta A\nzamestnani = 589000"), "--fu", "451", "--out", base)
        original = base.read_bytes()
        for source in (EXAMPLE, path):
            plan = from_scenario(source, None, None, FULL)
            self.assertEqual(plan.hypothesis, JOINT)
            guide = json.loads(self.cli("epo", "guide", source, "--json"))
            rows = {r["radek"]: r["scenar"] for r in guide["radky"]}
            self.assertEqual(rows["38"], 100000)
            for key in ("40", "42", "57", "60", "91"):
                self.assertIsNone(rows[key])
            checked = compare(plan, read(base))
            self.assertTrue(all(r["stav"] == "neovereno" for r in checked["radky"] if r["scenar"] is None))
            for options in [("--fu", "451"), ("--base", base)]:
                error = self.cli("epo", "export", source, *options, "--out", out, error=True)
                self.assertIn("hypotézu", error)
                self.assertFalse(out.exists())
                self.assertEqual(original, base.read_bytes())
        for command in (["vyklady"], ["snapshot", "--vyklady"]):
            path.write_text(self.cli(*command, EXAMPLE, "--ucel", "dan", "--json"))
            self.assertIn("Porovnání výkladů", self.cli("epo", "guide", path, error=True))


if __name__ == "__main__":
    unittest.main()
