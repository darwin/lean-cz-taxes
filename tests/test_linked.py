#!/usr/bin/env python3
"""Propojeni overujeme proti jednotlivym priznanim, stavajicim prikladum a kontrolnim souctum."""

from copy import deepcopy
import json
import unittest

from fixtures.scenario import EXAMPLES, UNSIGNED_DPP, ScenarioCase

import household
import linked
import linked_report
import linked_years
from linked_sources import derived_sources
from model_cli import run_model, money_json
from scenarios import compile_document, ScenarioError


def example(name, **kwargs):
    return compile_document(EXAMPLES / (name + ".md"), **kwargs).data


def compute(data):
    return run_model(data, "propojene")


def payout_plan(**stakes):
    subjects = dict(ja=dict(druh="osoba", nazev="Společník"))
    fields = dict(ja={})
    for key, (share, retained) in stakes.items():
        subjects[key] = dict(druh="firma", nazev=key.upper())
        fields[key] = dict(ucast=dict(ja=dict(podilNaZisku=share)), starsiZisk=retained, vyplataZisku=0)
    return dict(druh="propojeny", rok=2026, subjekty=subjects, varianty=[dict(nazev="Základ", udaje=fields)])


class LinkedTests(ScenarioCase):
    def test_2020_dividend(self):
        dividend = dict(stat="DE", prijem=40000, dan=6000, sazbaSmlouvy=15)
        employee = dict(zamestnani=400000, kapital=dict(ostatni=7000))
        data = dict(druh="propojeny", rok=2020, subjekty=dict(ja=dict(druh="osoba", nazev="Společník")),
                    varianty=[dict(nazev="Podíl", udaje=dict(ja=dict(employee, zahranicniDividenda=dict(dividend, zahrnout=True))))])
        result = compute(data)
        proof = result["doklady"][result["varianty"][0]["osoby"]["ja"]["doklad"]]
        variant = dict(employee, kapital=dict(ostatni=47000), zapocetZahranicniDane=[dict(dividend, zaklad="obecny")])
        direct, = run_model(dict(rok=2020, varianty=[variant]))["varianty"]
        self.assertEqual(proof["castky"], direct["castky"])
        self.assertEqual(proof["radky"], direct["radky"])

    def test_named_taxpayer(self):
        path = EXAMPLES / "osvc.md"
        text = path.read_text().replace("rok 2026", 'rok 2026\nosoba ja "Já"')
        named = self.root / "ja.md"
        named.write_text(text)
        direct = run_model(compile_document(path).data)
        result = compute(compile_document(named).data)
        for old, new in zip(direct["varianty"], result["varianty"]):
            proof = result["doklady"][new["osoby"]["ja"]["doklad"]]
            for k in ("castky", "radky", "korekce", "platby", "hranice"):
                self.assertEqual(proof[k], old[k])
            if "zaklad" in old:
                delta = new["rozdily"]["osoby"]["ja"]
                self.assertEqual({k: delta[k] for k in old["rozdilProtiZakladu"]}, old["rozdilProtiZakladu"])
        self.assertNotIn("subjekty", compile_document(path).data)

    def test_agreement(self):
        source = self.write(f'rok 2026\nosoba ja "Já"\nvarianta "Dohoda"\n{UNSIGNED_DPP}\n'
                            'tok.prijato = 10000\ntok.zaplaceno = 0')
        data = compile_document(source).data
        result = linked.calculate(data, "tok", ["ja"], True)
        self.assertEqual(result["varianty"][0]["osoby"]["ja"]["tokPoOdvodech"], 8500)
        self.assertIn("dan-celkem", self.cli("over", source, "--ucel", "dan", "--striktni"))
        personal = data["varianty"][0]["udaje"]["ja"]
        personal["dpp"][0]["odmeny"] = [15000]
        personal["tok"]["prijato"] = 15000
        with self.assertRaisesRegex(ValueError, "minimum u DPP"):
            linked.calculate(data, "tok", ["ja"], True)

    def test_include_scope_pending_and_source(self):
        self.write('zamestnani = ? zdroj "Banka"', "mzda.md")
        self.write('osoba a "Jan"\npouzij "mzda.md"\nosoba b "Jan"', "lidi.md")
        path = self.write('rok 2026\npouzij "lidi.md"\nvarianta "A"\nb.zamestnani = ~400000\n'
                          'varianta "B" z "A"\na.zamestnani = 250000\nodeber b.zamestnani')
        first, second = json.loads(self.cli("otazky", path, "--json"))["oddily"]
        self.assertEqual((first["chybi"][0]["pole"], first["chybi"][0]["soubor"]), ("a.zamestnani", "mzda.md"))
        self.assertFalse(second["chybi"] or second["odhady"])
        result = json.loads(self.cli("ukaz", path, "--pripravene", "--json"))
        self.assertEqual(result["oddeleno"], {"B": "A"})
        self.assertEqual(result["varianty"][0]["osoby"]["a"]["danPoBonusu"], 6660)
        self.assertNotIn("zdroj", result["puvod"]["B"]["a.zamestnani"])
        self.assertNotIn("b.zamestnani", result["puvod"]["B"])
        self.assertIn("nelze určit", self.cli("porovnej", path, "--pripravene"))
        self.write('verze 2\nzamestnani = 3', "mzda.md")
        with self.assertRaisesRegex(ScenarioError, "migrací"):
            compile_document(path)
        self.write('pouzij "lidi.md"', "mzda.md")
        with self.assertRaisesRegex(ScenarioError, "Cyklus"):
            compile_document(path)
        self.write('osoba c "C"', "mzda.md")
        with self.assertRaisesRegex(ScenarioError, "úvodu"):
            compile_document(path)

    def test_diagnostics(self):
        self.write('mzda.neznamy = 987654 zdroj "Poznámka"', "spatne.md")
        path = self.write('rok 2026\nfirma firmaA "A"\npouzij "spatne.md"\nstarsiZisk = 0\n'
                          'vyplataZisku = 0\nosoba clovek "A"\nvarianta "V"')
        error = self.cli("over", path, "--json", error=True)
        issue = json.loads(error)["chyby"][0]
        self.assertEqual((issue["soubor"], issue["radek"]), ("spatne.md", 4))
        self.assertIn("firmaA.mzda.neznamy", issue["pole"])
        self.assertNotIn("987654", error)
        self.assertNotIn("Poznámka", error)
        bad = self.write('rok 2026\nosoba a "Jan"\nvarianta "V"\na.zamestnani = 120000\n'
                         'prozkoumej "Mzdy" z "V"\nsubjekt = "a"\ncil = "nejnizsiDan"\na.zamestnani = [1, 1]')
        issue = json.loads(self.cli("over", bad, "--json", error=True))["chyby"][0]
        self.assertEqual(issue["radek"], bad.read_text().splitlines().index("a.zamestnani = [1, 1]") + 1)
        for code in ('osoba a "A"\nfirma a "B"', 'osoba a "A"\nosoba b "B"\nvarianta "V"\nzamestnani = 1',
                     'osoba a "A"\nvarianta "V"\nzamestnani = 20 %',
                     'osoba a "A"\nvarianta "V"\na.zamestnani = 1\na.zamestnani = 2',
                     'zamestnani = 2\nosoba a "A"\nvarianta "V"'):
            with self.subTest(code=code), self.assertRaises(ScenarioError):
                compile_document(self.write("rok 2026\n" + code))
        self.assertIn("EPO", self.cli("epo", "navod", EXAMPLES / "dite.md", error=True))
        self.assertIn("DPH", self.cli("dph", EXAMPLES / "holding.md", error=True))

    def test_family(self):
        f = EXAMPLES / "dite.md"
        data = json.loads(self.cli("preloz", f))
        self.assertEqual(data, example("dite"))
        result = compute(data)
        self.assertEqual(result["varianty"][0]["domacnosti"]["rodina"]["hrubaMzda"], 720000)
        invalid = deepcopy(data)
        invalid["varianty"][0]["udaje"]["jan"]["osobni"] = 1
        with self.assertRaisesRegex(ValueError, "osobni"):
            compute(invalid)
        self.assertEqual([v["domacnosti"]["rodina"]["danPoBonusu"] for v in result["varianty"]],
                         [43956, 59160, 43956, 43956])
        self.assertTrue(all(v["domacnosti"]["rodina"]["tokPoOdvodech"] is None for v in result["varianty"]))
        diff = json.loads(self.cli("porovnej", f, "--subjekt", "rodina", "--ucel", "dan", "--striktni", "--json"))
        self.assertEqual(diff[-1]["rozdily"]["domacnosti"]["rodina"]["danPoBonusu"], 0)
        self.assertEqual(diff[-1]["rozdily"]["osoby"]["eva"]["danPoBonusu"], -15204)
        self.assertIn("pojistné", self.cli("over", f, "--subjekt", "rodina", "--ucel", "tok", "--striktni", error=True))
        for wage, change in [(134399, 15204), (134400, 0)]:
            data["varianty"][0]["udaje"]["eva"]["zamestnani"] = wage
            self.assertEqual(compute(data)["varianty"][1]["rozdily"]["domacnosti"]["rodina"]["danPoBonusu"], change)
        for key in ["a", "b"]:
            data["subjekty"][key] = {"druh": "osoba", "nazev": "Jan"}
            data["varianty"][0]["udaje"][key] = {"zamestnani": 134400}
        self.assertEqual(set(compute(data)["varianty"][0]["osoby"]), {"jan", "eva", "a", "b"})

    def test_split_claim_below_bonus_threshold(self):
        data = example("dite", names=["Klárku uplatňuje Jan"])
        base, = data["varianty"]
        base["udaje"]["jan"]["zamestnani"] = 720000
        base["udaje"]["eva"]["zamestnani"] = 114000
        months = dict(jan=list(range(1, 7)), eva=list(range(7, 13)))
        data["varianty"].append(dict(nazev="Střídání", zaklad=base["nazev"],
                                     udaje=dict(rodina=dict(deti=dict(klara=dict(uplatnuje=months))))))
        rows = compute(data)["varianty"]
        self.assertEqual([v["osoby"]["eva"]["danPoBonusu"] for v in rows], [0, 0])
        self.assertEqual([v["osoby"]["jan"]["danPoBonusu"] for v in rows], [61956, 69558])

    def test_children_order(self):
        data = example("dite")
        data["varianty"] = data["varianty"][:1]
        fields = data["varianty"][0]["udaje"]
        data["subjekty"]["adam"] = dict(druh="osoba", nazev="Adam")
        fields["adam"] = dict(pouzeEvidence=True)
        fields["rodina"]["clenove"].append("adam")
        kids = fields["rodina"]["deti"]
        kids["adam"] = dict(rodice=["jan", "eva"], poradi=1, uplatnuje="eva", mesice=[1], ztpp=True)
        kids["klara"].update(poradi=2, mesice=[1])
        compute(data)
        kids["klara"]["poradi"] = 1
        with self.assertRaisesRegex(ValueError, "pořadí"):
            compute(data)
        kids["klara"]["mesice"] = [2]
        compute(data)

    def test_shared_contracts_and_months(self):
        plan = example("stehovani")
        result = compute(plan)
        first, pair = result["varianty"]
        self.assertEqual(first["hypoteky"]["dum"]["poLimitu"], 220000)
        self.assertEqual(first["hypoteky"]["byt"]["podily"], {"jan": 40000, "eva": 40000})
        single = {}
        for person, start in [("jan", 1), ("eva", 7)]:
            single[person] = result["doklady"][first["osoby"][person]["doklad"]]["vstup"]
            self.assertEqual(single[person]["osobni"]["deti"][0]["mesice"], list(range(start, start + 6)))
        ref = dict(single["jan"], spoluprace=dict(manzel=single["eva"], mesicu=12, podilProcent=20))
        checks = run_model(dict(rok=2026, varianty=[ref]))["varianty"]
        for person, check in zip(["jan", "eva"], checks):
            self.assertEqual(pair["osoby"][person]["danPoBonusu"], check["castky"]["danPoBonusu"])
        self.assertEqual(pair["domacnosti"]["rodina"]["danPoBonusu"],
                         sum(v["castky"]["danPoBonusu"] for v in checks))
        plan["varianty"][0]["udaje"]["rodina"]["deti"]["klara"]["uplatnuje"]["eva"].append(6)
        with self.assertRaisesRegex(ValueError, "překryv"):
            compute(plan)

    def test_interest_after_older_loan(self):
        plan = example("stehovani", names=["Červenec"])
        first, = plan["varianty"]
        fields = first["udaje"]
        fields["rodina"].pop("deti")
        fields["jan"] = dict(zamestnani=900000)
        fields["eva"] = dict(zamestnani=216000)
        fields["dum"]["uroky"] = 210000
        fields["byt"]["uroky"] = 170000
        plan["varianty"].append(dict(nazev="Odpočet uplatní jen Jan", zaklad=first["nazev"],
                                     udaje=dict(byt=dict(uplatnuje="jan"))))
        before, after = compute(plan)["varianty"]
        for row in before, after:
            flat = row["hypoteky"]["byt"]
            self.assertEqual((row["hypoteky"]["dum"]["poLimitu"], flat["poLimitu"], flat["neuplatneno"]),
                             (210000, 90000, 0))
        self.assertEqual(before["hypoteky"]["byt"]["podily"], {"jan": 45000, "eva": 45000})
        self.assertEqual(after["hypoteky"]["byt"]["podily"], {"jan": 90000})
        self.assertEqual(before["domacnosti"]["rodina"]["danPoBonusu"] - after["domacnosti"]["rodina"]["danPoBonusu"],
                         5190)

    def test_membership(self):
        plan = example("dite", names=["Klárku uplatňuje Jan"])
        plan["subjekty"].update(druha=dict(druh="domacnost", nazev="Druhá domácnost"))
        home = plan["varianty"][0]["udaje"]
        home["rodina"]["clenstvi"] = {"eva": list(range(1, 7))}
        home["druha"] = dict(clenove=["eva"], clenstvi=dict(eva=list(range(7, 13))))
        row = compute(plan)["varianty"][0]
        self.assertIsNone(row["domacnosti"]["rodina"]["danPoBonusu"])
        home["jan"]["osobni"] = dict(manzelSDitetemDo3=True, mesiceManzela=[7], prijemManzela=120000)
        with self.assertRaisesRegex(ValueError, "členství"):
            compute(plan)
        home["jan"]["osobni"]["mesiceManzela"] = [5]
        home["druha"]["clenstvi"]["eva"].append(6)
        with self.assertRaisesRegex(ValueError, "souběžné"):
            compute(plan)

    def test_notice_positions(self):
        """Vynechana varianta ma oddil ve vstupu, ale neposouva poradi vypoctenych polozek."""
        plain = dict(udaje={}, hypoteky={})
        first = dict(plain, nazev="Spolu", osoby=dict(jan=dict(danPoBonusu=0)), prevody=[],
                     domacnosti=dict(doma=dict(clenove=["jan", "eva"], danPoBonusu=0)))
        last = dict(plain, nazev="Zvlášť", osoby=dict(jan=dict(danPoBonusu=None)),
                    domacnosti=dict(doma=dict(clenove=["eva"], danPoBonusu=0)),
                    prevody=[dict(platce="firma", prijemce="eva", id="a", rezim="zahranicniPodil",
                                  kPosouzeni=True, statZdroje="DE")])
        result = dict(rok=2026, subjekty=dict(jan=dict(druh="osoba"), doma=dict(druh="domacnost")),
                      pruzkumy=[], varianty=[first, dict(chyba="Vynecháno"), last])
        control = linked.check(result, "dan", ["jan", "doma"])
        self.assertEqual([(i["oddil"], i["uplne"], i["srovnatelne"]) for i in control["polozky"]],
                         [(0, True, True), (0, True, True), (2, False, False), (2, True, False)])
        self.assertEqual([(n["index"], n["id"]) for n in control["upozorneni"]],
                         [(2, "subjekt.chybi"), (3, "domacnost.clenove"), (3, "zahranici.chybi")])

    def test_interest(self):
        data = example("uroky", survey="Rozdělení v rodině")
        result = linked.calculate(data, "dan", ["rodina"], True)
        self.assertEqual(len(result["varianty"]), 18)
        self.assertEqual(len(result["skupiny"]), 3)
        for group in result["skupiny"]:
            wage = group["podle"]["eva.zamestnani"]
            if wage == 144000:
                self.assertEqual(len(group["nejlepsi"]), 2)
                self.assertEqual(group["hodnota"], 25956)
            hand = household.read_household(dict(rok=2026, osoby=[dict(zamestnani=600000), dict(zamestnani=wage)],
                                                 deti=[dict(poradi=1)], uroky=dict(uroky=120000, urokyMesicu=12)))
            limit = household.allowed_interest(hand)
            for choice in household.allocations(hand):
                people = household.scenario(hand, choice, limit)
                answer = run_model(dict(rok=2026, varianty=people))["varianty"]
                row, = [r for r in result["varianty"] if r["volby"] == {
                    "eva.zamestnani": wage, "rodina.deti.klara.uplatnuje": ("jan", "eva")[choice["deti"][0]],
                    "dum.uplatnuje": {0: "jan", 1: "eva", household.EQUAL: "rovnymDilem"}[choice["uroky"]]}]
                for person, annual in zip(["jan", "eva"], answer):
                    self.assertEqual(row["osoby"][person]["danPoBonusu"], annual["castky"]["danPoBonusu"])
        data = example("uroky")
        common = data["varianty"][0]["udaje"]
        for amount, months, half, left in [(300000, 6, 37500, 0), (119999, 12, 59999, 1)]:
            common["dum"].update(uroky=amount, urokyMesicu=months)
            row = compute(data)["varianty"][1]["hypoteky"]["dum"]
            self.assertEqual((row["podily"], row["neuplatneno"]), (dict(jan=half, eva=half), left))
        common["eva"]["odpocty"] = {"uroky": 1}
        with self.assertRaisesRegex(ValueError, "úroky"):
            compute(data)

    def test_effective_sources(self):
        source = EXAMPLES / "uroky.md"
        result = json.loads(self.cli("ukaz", source, "--json"))
        row = result["varianty"][1]
        for person in row["osoby"].values():
            path = f"doklady[{person['doklad']}].vstup.odpocty.urokyPodilPoLimitu"
            self.assertTrue({"dum.uroky", "dum.uplatnuje"} <= set(row["odvozeno"][path]))
        sites = result["puvod"][row["nazev"]]
        self.assertEqual(sites["dum.uroky"]["zdroj"], "Potvrzení banky")
        self.assertNotEqual(sites["dum.uroky"]["radek"], sites["dum.uplatnuje"]["radek"])
        data = example("uroky", survey="Rozdělení v rodině")
        notes = [{"eva.zamestnani": {"stav": "odhad"}, "jan.zamestnani": {"stav": "odhad"}}]
        trial = linked.calculate(data, "dan", ["rodina"], True, notes)
        self.assertEqual({(w["id"], w["pole"]) for w in trial["kontrola"]["upozorneni"]},
                         {("vstup.odhad", "jan.zamestnani"), ("rok.cely", "rodina.deti.klara.mesice")})
        first = json.loads(self.cli("ukaz", EXAMPLES / "fond.md", "--json"))["varianty"][0]["odvozeno"]
        self.assertNotIn("studium.plneni.listopad.den", first["prevody[0]"])
        self.assertIn("studium.plneni.zari.castka", first["prevody[1]"])
        plan = linked.calculate(example("holding"), "auto", ["most"], False)
        self.assertEqual({v["ucel"] for v in plan["kontrola"]["polozky"]}, {"dppo"})
        self.assertFalse(plan["kontrola"]["srovnatelne"])

    def test_owner(self):
        data = example("spolecnik")
        results = compute(data)
        rows = results["varianty"]
        self.assertEqual([r["osoby"]["jan"]["tokPoOdvodech"] for r in rows],
                         [823560, 951060, 951060, 955680, 1083180, 1096700, 1134510])
        self.assertEqual([v["osoby"]["jan"]["vyplaty"] for v in rows[1:3]], [127500, 127500])
        self.assertEqual([sum(f["ostatnimHrube"] for f in v["firmy"].values()) for v in rows[1:3]],
                         [350000, 150000])
        self.assertEqual(rows[3]["rozdily"]["firmy"]["atelier"]["dan"], -50610)
        self.assertEqual(rows[4]["rozdily"]["firmy"]["atelier"]["naklad"], 0)
        self.assertEqual(rows[4]["rozdily"]["osoby"]["jan"]["tokPoOdvodech"], 127500)
        self.assertEqual(rows[5]["firmy"], rows[6]["firmy"])
        for row in rows:
            person = row["osoby"]["jan"]
            annual = results["doklady"][person["doklad"]]
            self.assertEqual(annual["castky"], run_model({"rok": 2026, "varianty": [annual["vstup"]]})["varianty"][0]["castky"])
        data["subjekty"] = dict(reversed(list(data["subjekty"].items())))
        self.assertEqual(compute(data), results)

    def test_separate_commands(self):
        """Castky ukazek daji i samostatne vypocty domacnosti, vyplaty, dane firmy a zivnosti."""
        claims = compute(example("dite"))["varianty"]
        for wage, rows in ((120000, claims[:2]), (144000, claims[2:])):
            alone = household.split(household.read_household(dict(
                rok=2026, osoby=[dict(nazev="jan", zamestnani=600000), dict(nazev="eva", zamestnani=wage)], deti=[dict(poradi=1)])))
            expected = {row["deti"][0]: row["osoby"] for row in alone["rozdeleni"]}
            self.assertEqual(expected, {parent: [row["osoby"][k]["danPoBonusu"] for k in ("jan", "eva")]
                                        for parent, row in zip(("jan", "eva"), rows)})

        plans = {name: compute(example(name))["varianty"] for name in ("spolecnik", "rodinna-firma", "holding")}
        payouts = [p for rows in plans.values() for v in rows for p in v["prevody"] if p["rezim"] == "srazka" and p["hrube"]]
        self.assertTrue({150000, 200000, 350000} <= {p["hrube"] for p in payouts})
        alone = run_model([dict(rok=2026, vyplacenyPodil=p["hrube"]) for p in payouts], "sro")
        self.assertEqual([p["srazka"] for p in payouts], [row["srazka"] for row in alone])

        company = plans["holding"][-1]["firmy"]["most"]
        alone = run_model(dict(druh="sro", rezident=True, od="2026-01-01", do="2026-12-31", vysledek=850000, polozky=[
            dict(id="atelier", duvod="osvobozeno", castka=350000), dict(id="dilna", duvod="osvobozeno", castka=300000),
            dict(id="rezieA", duvod="souvisejici", vynos="atelier", castka=17500),
            dict(id="rezieD", duvod="souvisejici", vynos="dilna", castka=15000)]), "dppo")
        self.assertEqual((alone["zaklad"], alone["zaokrouhleno"], alone["dan"]), (232500, 232000, 48720))
        self.assertEqual((company["poUpravach"], company["dan"]), (alone["zaklad"], alone["dan"]))

        flat = dict(nazev="Paušál", zamestnani=1080000, pojistne=dict(zdravotniMinimumMesicu=0, duchodoveVedlejsiMesicu=12),
                    osvc=dict(zivnost=1500000, vydaje="pausal", skutecneVydaje=1000000))
        actual = dict(nazev="Skutečné výdaje", zaklad="Paušál", osvc=dict(vydaje="skutecne"))
        alone = [v["castky"] for v in run_model(dict(rok=2026, varianty=[flat, actual]))["varianty"]]
        linked_rows = [v["osoby"]["jan"] for v in plans["spolecnik"][5:]]
        for key, change in (("danPoBonusu", -15000), ("duchodove", -16060), ("zdravotni", -6750)):
            self.assertEqual([row[key] for row in linked_rows], [row[key] for row in alone])
            self.assertEqual(alone[1][key] - alone[0][key], change)
        self.assertEqual(linked_rows[1]["tokPoOdvodech"] - linked_rows[0]["tokPoOdvodech"], 15000 + 16060 + 6750)

    def test_payout_survey(self):
        """Soucty pres 288 kombinaci potvrdil v d68f605 i samostatny nastroj, ktery pruzkum nahradil."""
        output = compute(example("spolecnik", survey="Výplaty"))
        rows = output["varianty"]
        self.assertEqual((len(rows), len(output["doklady"])), (288, 32))
        people = [v["osoby"]["jan"] for v in rows]
        firms = [f for v in rows for f in v["firmy"].values()]
        self.assertEqual([sum(p[k] for p in people) for k in ("tokPoOdvodech", "danPoBonusu", "srazka")],
                         [388774656, 52781184, 12960000])
        self.assertEqual([sum(f[k] for f in firms) for k in ("naklad", "dan")], [537554880, 116877600])
        for v, j in zip(rows, people):
            outside = output["doklady"][j["doklad"]]["castky"]["danMzdyMimoPriznani"] or 0
            self.assertEqual(j["tokPoOdvodech"], j["hrubaMzda"] + j["vyplaty"] + j["zahraniciPoSrazce"] - j["danPoBonusu"]
                             - outside - j["socialniZamestnance"] - j["zdravotniZamestnance"])
            for key, profit, retained in (("atelier", 2400000, 1000000), ("dilna", 1400000, 600000)):
                firm = v["firmy"][key]
                self.assertEqual(firm["naklad"] + firm["dan"] + firm["poDani"], profit)
                self.assertEqual(firm["prijemci"]["jan"]["hrube"] + firm["ostatnimHrube"] + firm["nerozdeleno"], retained)
                if v["volby"][key + ".mzda.jan"] == 0:
                    self.assertEqual(firm["naklad"], 0)
        abroad = {**rows[0]["volby"], "jan.zahranicniDividenda.zahrnout": True}
        foreign, = [j for v, j in zip(rows, people) if v["volby"] == abroad]
        self.assertEqual((foreign["zapocet"], foreign["tokPoOdvodech"]), (10000, 908560))

    def test_limits(self):
        data = example("rodinna-firma")
        family = compute(data)["varianty"][-1]
        self.assertEqual(family["domacnosti"]["rodina"]["vyplaty"], 425000)
        self.assertEqual(family["domacnosti"]["rodina"]["danCelkem"], 43956 + 75000)
        self.assertEqual(family["firmy"]["atelier"]["ostatnimHrube"], 0)
        data["varianty"][0]["udaje"]["atelier"]["ucast"]["eva"]["podilNaZisku"] = 69
        data["varianty"][1]["udaje"]["atelier"]["vyplataZisku"] = 1000000
        self.assertEqual(compute(data)["varianty"][1]["firmy"]["atelier"]["ostatnimHrube"], 10000)
        data = example("spolecnik", names=["Současný stav"])
        data.pop("pruzkumy")
        fields = data["varianty"][0]["udaje"]
        fields["atelier"]["vysledekPredMzdou"] = -100000
        fields["dilna"]["mzda"]["jan"] = 0
        row = compute(data)["varianty"][0]
        self.assertEqual(row["firmy"]["dilna"]["naklad"], 0)
        f = row["firmy"]["atelier"]
        self.assertEqual(f["naklad"] + f["dan"] + f["poDani"], -100000)

    def test_monthly_staff(self):
        plan = example("atelier")
        a, b = compute(plan)["varianty"]
        self.assertEqual(len(a["osoby"]), 2)
        firm = a["firmy"]["atelier"]
        march = firm["mzdoveMesice"][2]
        self.assertEqual(march["mzdy"], {"jan": 40001, "eva": 36001})
        self.assertEqual(march["socialniFirmy"], 18849)  # oddelene 9921 + 8929
        self.assertEqual(sum(m["naklad"] for m in firm["mzdoveMesice"]), firm["naklad"])
        self.assertEqual(a["osoby"]["jan"]["hrubaMzda"], 12 * 70001)
        self.assertEqual([v["osoby"]["jan"]["tokPoOdvodech"] for v in (a, b)], [647388, 691428])
        self.assertEqual([v["osoby"]["eva"]["tokPoOdvodech"] for v in (a, b)], [295596, 295596])
        self.assertEqual(b["firmy"]["atelier"]["naklad"] - firm["naklad"], 80280)
        self.assertEqual(b["domacnosti"]["rodina"]["tokPoOdvodech"] - a["domacnosti"]["rodina"]["tokPoOdvodech"], 44040)
        values = plan["varianty"][0]["udaje"]
        values["atelier"].update(zauctovaneMzdy=firm["naklad"], vysledekPredMzdou=firm["vysledek"])
        booked = compute(plan)["varianty"][1]["firmy"]["atelier"]
        self.assertEqual(booked["dan"], b["firmy"]["atelier"]["dan"])
        values["jan"]["prohlaseniU"]["dilna"].append(6)
        with self.assertRaisesRegex(ValueError, "souběžné"):
            compute(plan)

    def test_unknown_group_payment(self):
        """Neznama srazka u vnitrniho prevodu neovlivni prijmy a vydaje vuci okoli."""
        row = dict(firmy=dict(a=dict(ostatnimHrube=0), b=dict(ostatnimHrube=0)), prevody=[
            dict(platce="a", prijemce="b", hrube=10, srazka=None, ciste=None),
            dict(platce="b", prijemce="c", hrube=5, srazka=1, ciste=4),
            dict(platce="c", prijemce="a", hrube=3, srazka=0, ciste=3),
        ])
        self.assertEqual(linked.consolidated(row, ["a", "b"]),
                         dict(vnitrniHrube=10, prijatoCiste=3, vyplacenoCiste=4,
                              srazkyZnamychPrijemcu=None, ostatnimHrube=0))
        self.assertIsNone(linked.consolidated(row, ["a"])["vyplacenoCiste"])
        self.assertIsNone(linked.consolidated(row, ["b"])["prijatoCiste"])

    def test_holdings(self):
        data = example("holding")
        a, b, full = linked.calculate(data, "vyplaty", [], True)["varianty"]
        self.assertEqual([v["osoby"]["hana"]["vyplaty"] for v in (a, b)], [127500, 297500])
        self.assertEqual([v["skupinaFirem"]["vnitrniHrube"] for v in (a, b)], [650000, 650000])
        self.assertEqual(b["skupinaFirem"]["srazkyZnamychPrijemcu"], 52500)
        self.assertEqual(b["skupinaFirem"]["vyplacenoCiste"], 297500)
        self.assertEqual(a["skupinaFirem"]["prijatoCiste"], 0)
        self.assertEqual(a["firmy"]["most"]["vyplaty"], 650000)
        self.assertIsNone(a["firmy"]["most"]["dan"])
        self.assertIsNone(b["osoby"]["hana"]["danPoBonusu"])
        self.assertEqual(full["firmy"]["most"]["dan"], 48720)
        self.assertEqual(full["firmy"]["most"]["souvisejici"], 32500)
        data["varianty"][-1]["udaje"]["most"]["prokazanaRezie"] = 15000
        self.assertEqual(compute(data)["varianty"][-1]["firmy"]["most"]["souvisejici"], 15000)
        parent = data["varianty"][-1]["udaje"]["most"]
        del parent["primeNaklady"]
        reason = compute(data)["varianty"][-1]["firmy"]["most"]["duvod"]
        self.assertIn("primeNaklady", reason)
        self.assertNotIn("vynosyZahrnuty", reason)
        parent["primeNaklady"] = 0
        inputs = data["varianty"][0]["udaje"]
        stake = inputs["dilna"]["ucast"]["most"]
        del stake["podminkyOsvobozeni"]
        self.assertIsNone(compute(data)["varianty"][0]["firmy"]["most"]["vyplaty"])
        with self.assertRaisesRegex(ValueError, "Nelze určit"):
            linked.calculate(data, "vyplaty", ["most"], True)
        linked.calculate(data, "vyplaty", ["hana"], True)
        stake.update(podminkyOsvobozeni=True, podilNaKapitalu=9)
        def payment():
            return compute(data)["varianty"][0]["firmy"]["dilna"]["prijemci"]["most"]
        self.assertEqual(payment()["srazka"], 45000)
        stake.update(podilNaKapitalu=10, drzbaOd="2025-08-11")
        self.assertEqual(payment()["srazka"], 0)
        stake.update(drzbaOd="2025-08-12")
        self.assertEqual(payment()["srazka"], 45000)
        stake.update(uplatnitPredem=True)
        self.assertEqual((payment()["rezim"], payment()["overitDne"]), ("podminene", "2026-08-12"))
        stake.update(drzbaSplnena=True)
        self.assertEqual(payment()["rezim"], "osvobozeno")
        stake.update(drzbaSplnena=False)
        self.assertIn("§ 38s", payment()["postup"])
        stake.update(dodatecneSrazeno=False)
        failed = payment()
        self.assertEqual((failed["zaklad38s"], failed["danPlatce"], failed["ciste"]), (352941, 52941, 300000))
        self.assertEqual(failed["odvodDo"], "2026-09-30")
        stake.update(dodatecneSrazeno=True)
        self.assertEqual(payment()["srazka"], 45000)
        inputs["most"]["ucast"] = {"dilna": {"podilNaZisku": 100}}
        with self.assertRaisesRegex(ValueError, "cyklus"):
            compute(data)
        combined = compute(example("fond-a-holding"))["varianty"][1]
        self.assertEqual(combined["osoby"]["hana"]["vyplaty"], 127500)
        self.assertEqual(combined["fondy"]["studium"]["vyplaty"], 200000)
        self.assertEqual(combined["fondy"]["studium"]["vyplaceno"], 0)

    def test_trust(self):
        data = example("fond")
        a, b = compute(data)["varianty"]
        self.assertEqual((a["osoby"]["hana"]["vyplaty"], b["osoby"]["hana"]["vyplaty"]), (85000, 97000))
        self.assertEqual(b["rozdily"]["osoby"]["hana"]["vyplaty"], 12000)
        self.assertNotIn("petra", b["osoby"])
        self.assertEqual(b["fondy"]["studium"]["zbyvaMajetek"], 420000)
        self.assertEqual(b["fondy"]["studium"]["zustatky"], {"vklad": 420000})
        self.assertEqual([(p["zeZisku"], p["zMajetku"], p["srazka"]) for p in b["prevody"]],
                         [(100000, 0, 15000), (20000, 80000, 3000)])
        f = data["varianty"][0]["udaje"]["studium"]
        f["plneni"]["zari"]["den"] = "2026-12-01"
        self.assertEqual(compute(data)["varianty"][0]["osoby"]["hana"]["vyplaty"], 97000)
        f["plneni"]["zari"]["den"] = "2026-11-10"
        with self.assertRaisesRegex(ValueError, "pořadí"):
            compute(data)
        f["plneni"]["zari"]["den"] = "2026-09-10"
        for amount in (119999, 120000, 120001):
            f["plneni"]["zari"]["castka"] = amount
            first = compute(data)["varianty"][0]["prevody"][0]
            self.assertEqual(first["zMajetku"], max(amount - 120000, 0))
            self.assertEqual(first["zeZisku"] + first["zMajetku"], amount)
        del f["majetek"]["vklad"]["vyclenil"]
        self.assertTrue(compute(data)["varianty"][0]["prevody"][0]["kPosouzeni"])
        f["spravci"] = ["hana"]
        with self.assertRaisesRegex(ValueError, "1454"):
            compute(data)
        f.update(spravci=["petra", "hana"], jednajiSpolecne=True)
        compute(data)
        f["plneni"]["zari"]["prijemce"] = "petra"
        with self.assertRaisesRegex(ValueError, "obmyšlený"):
            compute(data)

    def test_decisions(self):
        plan = example("ucasti")
        row, = compute(plan)["varianty"]
        parent, firm = row["firmy"]["most"], row["firmy"]["dcera"]
        self.assertEqual((parent["osvobozeno"], parent["odecetZtrat"], parent["dan"]), (180000, 40000, 58590))
        self.assertEqual([x["hrube"] for x in firm["prijemci"]["most"]["platby"]], [80000, 100000])
        for pay in firm["platby"]:
            gross = sum(item["hrube"] for item in pay["prijemci"])
            self.assertEqual(pay["castka"], gross + pay["zbytek"] + pay["ostatnimHrube"])
        self.assertEqual(firm["platby"][1]["zbytek"], 1)
        self.assertEqual(firm["nerozdeleno"], 200000)
        values = plan["varianty"][0]["udaje"]
        values["dcera"]["ucast"]["most"][1]["podminkyOsvobozeni"] = False
        parent = compute(plan)["varianty"][0]["firmy"]["most"]
        self.assertEqual((parent["zdanenoSrazkou"], parent["srazka"]), (100000, 15000))
        self.assertEqual(parent["poDani"], parent["vysledek"] - parent["dan"] - 15000)
        values["dcera"]["ucast"]["most"][1]["platnostOd"] = "2026-06-30"
        with self.assertRaisesRegex(ValueError, "překryv"):
            compute(plan)

    def test_trust_sources(self):
        plan = example("vklady")
        fund = plan["varianty"][0]["udaje"]["studium"]
        result = compute(plan)
        row, = result["varianty"]
        sources = derived_sources(row, result["doklady"])
        self.assertIn("studium.plneni.b.castka", sources["prevody[0]"])
        self.assertNotIn("studium.plneni.a.castka", sources["prevody[0]"])
        self.assertIn("studium.plneni.b.castka", sources["prevody[1]"])
        self.assertIn("studium.plneni.a.castka", sources["prevody[1]"])
        self.assertEqual(row["fondy"]["studium"]["zustatky"], dict(prvni=0, druhy=50000))
        one, two = row["prevody"]
        self.assertEqual((one["id"], two["zeZisku"], two["osvobozenyMajetek"]), ("b", 100000, 80000))
        self.assertEqual(two["hrube"], two["zeZisku"] + sum(x["castka"] for x in two["rozpis"].values()))
        fund["plneni"] = dict(reversed(list(fund["plneni"].items())))
        self.assertEqual(compute(plan)["varianty"][0]["prevody"], [one, two])
        fund["majetek"]["druhy"]["zpusob"] = "neznamy"
        self.assertEqual(compute(plan)["varianty"][0]["prevody"][1]["majetekKPosouzeni"], 30000)
        fund["majetek"]["druhy"]["zustatek"] = 29999
        with self.assertRaisesRegex(ValueError, "zůstatek"):
            compute(plan)
        fund["platnost"]["obmysleni"]["filip"]["od"] = "2026-10-01"
        with self.assertRaisesRegex(ValueError, "obmyšlený"):
            compute(plan)

    def test_trust_tax(self):
        plan = example("fond-a-holding", names=["Vyplácí také Most"])
        fund = plan["varianty"][0]["udaje"]["studium"]
        fund.update(ceskyFond=True, vynosy=150000, naklady=50000, primeNaklady=0, vynosyZahrnuty=False)
        def yearly():
            return compute(plan)["varianty"][0]
        empty = yearly()
        self.assertEqual(empty["fondy"]["studium"]["dan"], 23100)
        self.assertEqual(empty["osoby"]["filip"]["vyplaty"], 0)
        fund["plneni"] = dict(pred=dict(den="2026-08-08", castka=50000, prijemce="filip", ziskPred=120000),
                              po=dict(den="2026-10-10", castka=80000, prijemce="filip", ziskPred=70000))
        both = yearly()
        self.assertEqual(both["osoby"]["hana"], empty["osoby"]["hana"])
        self.assertEqual(both["osoby"]["filip"]["vyplaty"], 112000)
        result = both["fondy"]["studium"]
        self.assertEqual((result["dan"], result["zbyvaZisk"], result["zbyvaMajetek"]), (23100, 0, 490000))
        del fund["plneni"]["po"]["ziskPred"]
        self.assertIsNone(yearly()["fondy"]["studium"]["zustatky"])
        self.assertIsNone(yearly()["osoby"]["filip"]["vyplaty"])

    def test_credited_tax_in_person_summary(self):
        general = dict(stat="A", prijem=100000, dan=20000, sazbaSmlouvy=15, zaklad="obecny")
        separate = dict(stat="B", prijem=40000, dan=4000, sazbaSmlouvy=10, zaklad="samostatny")
        person = dict(zamestnani=600000, kapital=dict(ostatni=100000),
                      samostatnyZaklad=dict(zahranicniDividendy=40000))
        variants = [dict(nazev=str(i), udaje=dict(ja=dict(person, zapocetZahranicniDane=items)))
                    for i, items in enumerate(([], [general], [separate], [general, separate]))]
        result = compute(dict(druh="propojeny", rok=2026, korekce="zadne", varianty=variants,
                              subjekty=dict(ja=dict(druh="osoba", nazev="Já"))))
        self.assertEqual([v["osoby"]["ja"]["zapocet"] for v in result["varianty"]], [0, 15000, 4000, 19000])

    def test_comparison_notices(self):
        pair, = json.loads(self.cli("porovnej", EXAMPLES / "zahranici.md", "--json"))
        notices = [(n["nazev"], n["subjekt"], n["id"]) for n in pair["upozorneni"]]
        self.assertEqual(notices, [(pair["zaklad"], "hana", "dan.mimo"),
                                   (pair["nazev"], "hana", "subjekt.chybi"),
                                   (pair["nazev"], "hana", "zahranici.chybi")])

    def test_cross_border(self):
        plan = example("zahranici")
        a, b = linked.calculate(plan, "auto", [], False, detailed=True)["varianty"]
        parent = a["firmy"]["most"]
        self.assertEqual((parent["zaklad"], parent["danObecna"], parent["danSamostatna"]), (300000, 63000, 5000))
        self.assertEqual((parent["srazka"], parent["zapocet"], parent["nerozdeleno"]), (20000, 10000, 80000))
        self.assertEqual(parent["poDani"], 300000 + 100000 - 20000 - 68000)
        self.assertEqual(parent["prijemci"]["matka"]["ciste"], 108000)
        self.assertEqual((a["osoby"]["hana"]["zapocet"], a["osoby"]["hana"]["danPoBonusu"]), (2500, 64160))
        self.assertEqual(a["firmy"], b["firmy"])
        self.assertEqual(b["osoby"]["hana"]["vyplaty"], 132500)
        self.assertIsNone(b["osoby"]["hana"]["danPoBonusu"])
        with self.assertRaises(ValueError):
            linked.calculate(plan, "dan", ["hana"], True)
        plan["pruzkumy"] = [dict(nazev="Test", zaklad="Podklad od správce", subjekt="hana", cil="nejnizsiDan",
                                  volby=[dict(pole="fond.klasifikace", hodnoty=["neurcena", "podilNaZisku"])])]
        plan["pruzkum"] = "Test"
        group, = linked.calculate(plan, "dan", ["hana"], False)["skupiny"]
        self.assertEqual((group["platne"], group["nepripustne"], group["nejlepsi"]), (1, 1, ["Test 2"]))

    def test_withholding_to_foreign_parent(self):
        """Srazka pod smluvni sazbou i nad ni ceka na overeni, pokud platba neni osvobozena."""
        plan = example("zahranici")
        payment = plan["varianty"][0]["udaje"]["matka"]["platby"]["leto"]
        for withheld, exempt, open_ in ((12000, False, False), (11999, False, False), (0, False, True), (11998, False, True),
                                        (12001, False, True), (0, True, False), (12000, True, True)):
            with self.subTest(withheld=withheld, exempt=exempt):
                payment.update(srazka=withheld, osvobozeno=exempt)
                transfer = compute(plan)["varianty"][0]["firmy"]["most"]["prijemci"]["matka"]
                self.assertEqual(transfer["kPosouzeni"], open_)
                self.assertEqual("Srážka neodpovídá" in transfer.get("postup", ""), open_)

    def test_foreign_withholding_outside_czech_levies(self):
        """Zahranicni podil zadany zkratkou i skutecnou platbou ma stejne odvody a stejny tok."""
        short = dict(zahrnout=True, stat="XX", prijem=100000, dan=20000, sazbaSmlouvy=10)
        payment = dict(protistrana="ja", skutecnyPrijemce="ja", statZdroje="XX", mena="CZK", kurz=1, castka=100000,
                       srazka=20000, den="2026-03-20", smlouva="XX", sazbaSmlouvy=10)
        abroad = dict(rezidence="XX", forma="Ltd", role="dcera", platby=dict(a=payment))
        people = []
        for person, others in ((dict(zahranicniDividenda=short), {}), ({}, dict(dcera=abroad))):
            subjects = dict(ja=dict(druh="osoba", nazev="Já"), **{k: dict(druh="zahranicniSubjekt", nazev=k) for k in others})
            row, = compute(dict(druh="propojeny", rok=2026, subjekty=subjects,
                                varianty=[dict(nazev="A", udaje=dict(ja=dict(zamestnani=0, **person), **others))]))["varianty"]
            people.append([row["osoby"]["ja"][k] for k in ("danCelkem", "odvody", "tokPoOdvodech")])
        self.assertEqual(people, [[5000, 5000, 75000]] * 2)

    def test_summary(self):
        args = ("spocitej", EXAMPLES / "dite.md", "--subjekt", "rodina", "--json")
        result = json.loads(self.cli(*args, "--souhrn"))
        self.assertEqual(result["kontrola"], json.loads(self.cli(*args))["kontrola"])
        self.assertNotIn("doklady", result)
        rows = result["vysledky"]
        self.assertEqual([r["subjekt"] for r in rows], ["rodina"] * 4)
        self.assertEqual([r["rozdil"] for r in rows[1:]], [15204, 0, 0])
        survey = json.loads(self.cli("spocitej", EXAMPLES / "uroky.md", "--pruzkum", "Rozdělení v rodině",
                                     "--json", "--souhrn"))
        self.assertTrue(survey["skupiny"][0]["nejlepsi"])
        self.assertTrue(survey["vysledky"][0]["volby"])
        # Zaklad pruzkumu mezi jeho radky neni, rozdil proti nemu ale patri i ke kombinacim hodnot poli.
        base = json.loads(self.cli("spocitej", EXAMPLES / "uroky.md", "--subjekt", "rodina", "--json", "--souhrn"))["vysledky"][0]
        family = [r for r in survey["vysledky"] if r["subjekt"] == "rodina"]
        self.assertEqual({r["zaklad"] for r in family}, {base["nazev"]})
        self.assertEqual([r["rozdil"] for r in family], [r["castky"]["danPoBonusu"] - base["castky"]["danPoBonusu"] for r in family])
        self.assertTrue(any(r["rozdil"] for r in family))
        payout = ("spocitej", EXAMPLES / "vyplata.md", "--pruzkum", "Výplata", "--json")
        short, full = json.loads(self.cli(*payout, "--souhrn")), json.loads(self.cli(*payout))
        self.assertEqual(short["pruzkum"], dict(nazev="Výplata", subjekt="ja", cil="nejnizsiVyplata"))
        self.assertEqual((short["rozhodnuti"], short["rozhodnuti"]["vitezove"]), (full["rozhodnuti"], ["Výplata C"]))
        self.assertNotIn("skupiny", short)

    def test_missing_treaty(self):
        code = """rok 2026
firma a A
    vysledekPredMzdou = 510000
    vynosyZahrnuty = ne
    starsiZisk = 0
    vyplataZisku = 0
zahranicniSubjekt b B
    rezidence = XY
    forma = Ltd
    role = dcera
    platby.p:
        protistrana = a
        skutecnyPrijemce = a
        statZdroje = XY
        den = 11.3.2026
        mena = EUR
        kurz = 25
        castka = 5000
        srazka = 750
        osvobozeno = ne
varianta Bez smlouvy
varianta Smlouva z Bez smlouvy
    b.platby.p.smlouva = "XY, článek 10, prostý zápočet"
    b.platby.p.sazbaSmlouvy = 10 %"""
        path = self.write(code)
        args = (path, "--subjekt", "a", "--ucel", "dppo", "--json")
        self.assertEqual([x["chybi"] for x in json.loads(self.cli("otazky", path, "--json"))["oddily"]], [[], []])
        before, after = json.loads(self.cli("spocitej", *args))["kontrola"]["polozky"]
        self.assertIsNone(before["hodnota"])
        self.assertFalse(before["srovnatelne"])
        errors = json.loads(self.cli("over", *args, "--striktni", error=True))["chyby"]
        self.assertEqual({e["nazev"] for e in errors}, {before["nazev"]})
        self.assertCountEqual([e["id"] for e in errors], ["subjekt.chybi", "zahranici.chybi"])
        self.assertNotIn("náklady držby", str(errors))
        self.assertNotIn("vynosyZahrnuty", str(errors))
        self.assertIn("smlouva, sazbaSmlouvy", str(errors))
        selected = (*args, "--striktni", "--varianta", after["nazev"])
        check = json.loads(self.cli("over", *selected))["kontrola"]
        self.assertTrue(check["uplne"] and check["srovnatelne"])
        valid = json.loads(self.cli("spocitej", *selected))
        firm = valid["varianty"][0]["firmy"]["a"]
        self.assertEqual((firm["zapocet"], firm["dan"]), (12500, 113350))

        # Pri dolozene smlouve muze samostatne chybet potvrzeni o zauctovani.
        self.write(code.replace("    vynosyZahrnuty = ne\n", ""))
        issue, = json.loads(self.cli("over", *selected, error=True))["chyby"]
        self.assertEqual(issue["id"], "subjekt.chybi")
        self.assertIn("vynosyZahrnuty", issue["zprava"])
        self.assertNotIn("sazbaSmlouvy", issue["zprava"])
        self.assertNotIn("primeNaklady", issue["zprava"])

    def test_individual_vat(self):
        plan = example("obchod")
        jan, dec = compute(plan)["varianty"]
        via_cli = json.loads(self.cli("dph", EXAMPLES / "obchod.md", "--subjekt", "atelier", "--json"))
        self.assertEqual(via_cli["varianty"][0]["platci"], {"atelier": jan["firmy"]["atelier"]["dph"]})
        for key, profit, movement in [("atelier", 310000, 12100), ("dilna", 190000, -12100)]:
            first, second = jan["firmy"][key], dec["firmy"][key]
            self.assertEqual((first["tokDph"], second["tokDph"]), (0, movement))
            self.assertEqual((first["vysledek"], second["vysledek"]), (profit, profit))
            self.assertEqual(first["dph"]["priznani"], second["dph"]["priznani"])
            raw = {k: v for k, v in jan["udaje"][key]["dph"].items() if k not in ("vazby", "zahrnuto")}
            self.assertEqual(first["dph"], run_model(dict(raw, rok=2026, pravnickaOsoba=True), "dph"))
        plan["rok"] = 2027
        plan["varianty"].pop()
        values = plan["varianty"][0]["udaje"]
        item = values["dilna"]["dph"]["nakupy"][0]
        item["uplatneni"][0]["ctvrtletne"] = False
        next_year = compute(plan)["varianty"][0]["firmy"]
        self.assertEqual(next_year["atelier"]["tokDph"], 12100 - 2100)
        self.assertEqual(next_year["dilna"]["tokDph"], -12100)
        item["zaplaceno"] = "2027-01-06"
        with self.assertRaisesRegex(ValueError, "úhradu"):
            compute(plan)

    def test_control_statement(self):
        """Pravni formu platce urci plan. Obe strany musi mit na spolecnem dokladu stejne cislo."""
        plan = example("obchod")
        plan["varianty"].pop()
        values = plan["varianty"][0]["udaje"]
        quarterly = dict(platceOd="2023-01-01", ctvrtletne=True, minulyObrat=900000, pokracovani=True)
        for key in ("atelier", "dilna"):
            values[key]["dph"].update(quarterly)
        sold, bought = values["atelier"]["dph"]["prodeje"][0], values["dilna"]["dph"]["nakupy"][0]
        sold.update(cisloDokladu="F1", dic="CZ12345678")
        bought.update(cisloDokladu="F1", dic="CZ87654321")
        firms = compute(plan)["varianty"][0]["firmy"]
        for key, part in (("atelier", "A4"), ("dilna", "B2")):
            report, = firms[key]["dph"]["kontrolniHlaseni"]
            self.assertEqual((report["od"], report["do"], report["priznani"]["od"]), ("2026-12-01", "2026-12-31", "2026-10-01"))
            self.assertEqual([r["cisloDokladu"] for r in report["casti"][part]], ["F1"])
            self.assertNotIn("predpoklad", report)
        bought["cisloDokladu"] = "F2"
        with self.assertRaisesRegex(ValueError, "číslo dokladu musí u obou stran souhlasit"):
            compute(plan)
        values["atelier"]["dph"]["pravnickaOsoba"] = False
        with self.assertRaisesRegex(ValueError, "pravnickaOsoba"):
            compute(plan)

    def test_unpaid_between_partners(self):
        """§ 46 odst. 4: opravu dane mezi propojenymi doklady plan odmitne u dodavatele i odberatele."""
        plan = example("obchod")
        plan["varianty"].pop()
        values = plan["varianty"][0]["udaje"]
        sold, bought = values["atelier"]["dph"]["prodeje"][0], values["dilna"]["dph"]["nakupy"][0]
        sold.pop("platby"), bought.pop("zaplaceno")
        sold.update(cisloDokladu="F1", dic="CZ12345678")
        self.assertEqual(compute(plan)["varianty"][0]["firmy"]["dilna"]["dph"]["nakupy"][0]["zaplaceno"], None)
        for row, step in ((sold, dict(duvod="insolvence", datum="2026-12-28", doruceno="2026-12-28")), (bought, dict(datum="2026-12-28"))):
            row["nedobytnost"] = [step]
            with self.subTest(step=step), self.assertRaisesRegex(ValueError, "mezi propojenými doklady nepočítáme"):
                compute(plan)
            del row["nedobytnost"]

    def test_reverse_charge(self):
        """Obe strany stavebni zakazky: hodnota u dodavatele, dan u odberatele. Podklady o rezimu musi souhlasit."""
        plan = example("dph-stavba")
        offices, surgery, outsider = (v["firmy"] for v in compute(plan)["varianty"])

        def june(firms, who):
            row, = [p for p in firms[who]["dph"]["priznani"] if p["od"] == "2026-06-01"]
            return row["vlastniDan"], sorted(k for k, x in row["radky"].items() if isinstance(x, dict) and x["doklady"])

        self.assertEqual([june(offices, k) for k in ("stavby", "dum")], [(0, ["25"]), (0, ["10", "43"])])
        self.assertEqual([june(surgery, k) for k in ("stavby", "dum")], [(0, ["25"]), (42000, ["10"])])
        self.assertEqual(june(outsider, "stavby"), (42000, ["1"]))
        self.assertEqual(outsider["dum"]["dph"]["priznani"], [])
        for firms, cost in ((offices, 200000), (surgery, 242000), (outsider, 242000)):
            self.assertEqual((firms["dum"]["vysledek"], firms["dum"]["tokDph"]), (900000 - cost, -cost))
            self.assertEqual((firms["stavby"]["vysledek"], firms["stavby"]["tokDph"]), (700000, 200000))
        supplier, buyer = (offices[k]["dph"]["kontrolniHlaseni"][0]["casti"] for k in ("stavby", "dum"))
        for key in ("cisloDokladu", "den", "kodPredmetu"):
            self.assertEqual(supplier["A1"][0][key], buyer["B1"][0][key])
        sold = plan["varianty"][0]["udaje"]["stavby"]["dph"]["prodeje"][0]
        plan["varianty"] = plan["varianty"][:1]
        for change in ({"preneseni": "pracovnici"}, {"odberatelPlatce": False}):
            broken = deepcopy(plan)
            broken["varianty"][0]["udaje"]["stavby"]["dph"]["prodeje"][0].update(change)
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "ke stejnému výsledku"):
                compute(broken)
        for key in ("preneseni", "odberatelPlatce", "ekonomickaCinnost"):
            del sold[key]
        with self.assertRaisesRegex(ValueError, "ke stejnému výsledku"):
            compute(plan)

    def test_partial_deduction(self):
        """Osvobozeny najem zkrati odpocet z oprav a neodectena dan snizi vysledek firmy. Koeficient patri jen odberateli."""
        plan = example("dph-stavba")
        plan["varianty"] = plan["varianty"][:1]
        full, = (v["firmy"] for v in compute(plan)["varianty"])
        house = plan["varianty"][0]["udaje"]["dum"]["dph"]
        rent = dict(datum="2026-12-31", druh="sluzba", sDani=False, zarazeni="Nájem", puvod="Smlouva")
        house["prodeje"] = [dict(rent, id="kancelare", cena=300000, sazba=21), dict(rent, id="ordinace", cena=700000, rezim="osvobozenoObrat")]
        before, = (v["firmy"] for v in compute(plan)["varianty"])
        house["zalohovyKoeficient"] = 50
        house["nakupy"][0]["ucel"] = "kraceny"
        after, = (v["firmy"] for v in compute(plan)["varianty"])
        self.assertEqual(before["dum"]["vysledek"], full["dum"]["vysledek"] + 1000000)
        self.assertEqual(after["dum"]["vysledek"], before["dum"]["vysledek"] - 42000 * 70 // 100)
        self.assertEqual(after["stavby"], full["stavby"])
        returns = {p["od"]: p for p in after["dum"]["dph"]["priznani"]}
        self.assertEqual((returns["2026-06-01"]["vlastniDan"], returns["2026-06-01"]["radky"]["52"]["odpocet"]), (21000, 21000))
        self.assertEqual(returns["2026-12-01"]["radky"]["53"], dict(koeficient=30, zmena=-8400))

    def test_foreign_services(self):
        """Zahranicni sluzba firmy vstoupi do jejiho vysledku i s dani, ktere se nezbavi odpoctem."""
        plan = example("obchod")
        plan["varianty"].pop()
        buyer = plan["varianty"][0]["udaje"]["dilna"]
        buyer["dph"]["zahrnuto"] = False
        before = compute(plan)["varianty"][0]["firmy"]["dilna"]
        software = dict(id="licence", dodavatel="ostatniNeusazeny", plneni="sluzbaPodleOdberatele", datum="2026-11-20",
                        zaplaceno="2026-11-20", zaklad=1000, sazba=21, ucel="bezNaroku")
        buyer["dph"]["nakupy"].append(software)
        after = compute(plan)["varianty"][0]["firmy"]["dilna"]
        self.assertEqual((after["vysledek"], after["tokDph"]), (before["vysledek"] - 1210, before["tokDph"] - 1000))
        shared = deepcopy(plan)
        shared["varianty"][0]["udaje"]["dilna"]["dph"]["nakupy"][0].update(
            dodavatel="registrovanyVEu", plneni="sluzbaPodleOdberatele", dan=0)
        with self.assertRaisesRegex(ValueError, "nelze propojit s tuzemským prodejem"):
            compute(shared)
        def assumed():
            control = linked.calculate(plan, "auto", ["dilna"], False)["kontrola"]
            return [n["pole"] for n in control["upozorneni"] if n["id"] == "dph.dodavatel"]
        self.assertEqual(assumed(), [])
        buyer["dph"]["nakupy"][1] = dict(id="nejasny", datum="2026-11-20", zaklad=1000, dan=0, sazba=21, ucel="bezNaroku")
        self.assertEqual(assumed(), ["dilna.dph.nakupy.nejasny.dodavatel"])
        family = example("dite", names=["Klárku uplatňuje Jan"])
        family["varianty"][0]["udaje"]["eva"].update(
            osvc=dict(zivnost=5000, vydaje="skutecne", skutecneVydaje=0), dph=dict(zahrnuto=False, nakupy=[dict(software, zaklad=10000)]))
        result = linked.calculate(family, "auto", ["eva"], False)
        self.assertEqual(result["varianty"][0]["osoby"]["eva"]["dph"]["identifikovanaOsoba"]["prihlaskaDo"], "2026-12-07")
        self.assertIn("eva · Identifikovaná osoba od 2026-11-20, přihláška do 2026-12-07",
                      list(linked_report.transfers(result["varianty"][0])))

    def test_exported_services(self):
        """Sluzba firmy pro zakaznika z EU zvysi jeji vysledek bez dane a do hlaseni. Zakaznik neni v planu."""
        plan = example("obchod")
        plan["varianty"].pop()
        seller = plan["varianty"][0]["udaje"]["atelier"]
        seller["dph"]["zahrnuto"] = False
        before = compute(plan)["varianty"][0]["firmy"]["atelier"]
        shared = deepcopy(plan)
        study = dict(id="studie", druh="sluzba", odberatel="registrovanyVEu", dic="DE123456789", plneni="sluzbaPodleOdberatele",
                     datum="2026-11-20", cena=5000, platby=[dict(datum="2026-12-10", castka=5000)])
        seller["dph"]["prodeje"].append(study)
        row, = compute(plan)["varianty"]
        after = row["firmy"]["atelier"]
        self.assertEqual((after["vysledek"], after["tokDph"]), (before["vysledek"] + 5000, before["tokDph"] + 5000))
        self.assertIn("atelier · Souhrnné hlášení 2026-11-01 až 2026-11-30  DE123456789  kód 3  počet 1  hodnota 5 000 Kč  "
                      "lhůta 2026-12-28", [line.replace("\u00a0", " ") for line in linked_report.transfers(row)])
        sold = shared["varianty"][0]["udaje"]["atelier"]["dph"]["prodeje"][0]
        sold.update(odberatel="registrovanyVEu", plneni="nemovitost", misto="tuzemsko")
        with self.assertRaisesRegex(ValueError, "zahraničnímu odběrateli nelze propojit"):
            compute(shared)

    def test_goods_across_borders(self):
        """Dovoz zatizi firmu cenou a clem, platce ne dani. Dodani do EU zvysi vysledek bez dane a patri do hlaseni."""
        plan = example("obchod")
        plan["varianty"].pop()
        buyer, seller = (plan["varianty"][0]["udaje"][who]["dph"] for who in ("dilna", "atelier"))
        buyer["zahrnuto"] = seller["zahrnuto"] = False
        before = compute(plan)["varianty"][0]["firmy"]
        buyer["nakupy"].append(dict(id="kovani", plneni="zbozi", dodavatel="ostatniNeusazeny", odkud="tretiZeme", datum="2026-11-20",
                                    zaplaceno="2026-11-20", zaklad=1000, celniHodnota=1000, clo=100, vedlejsi=50, sazba=21, ucel="plny",
                                    uplatneni=[dict(obdobi="2026-11-20", castka=241.5)]))
        seller["prodeje"].append(dict(id="stul", druh="zbozi", odberatel="registrovanyVEu", dic="DE123456789", kam="jinyStatEU",
                                      prepravaDolozena=True, datum="2026-11-20", vystaveno="2026-11-20", cena=5000,
                                      platby=[dict(datum="2026-12-10", castka=5000)]))
        row, = compute(plan)["varianty"]
        change = [[row["firmy"][who][k] - before[who][k] for k in ("vysledek", "tokDph")] for who in ("dilna", "atelier")]
        self.assertEqual(change, [[-1100, -1100], [5000, 5000]])
        lines = [line.replace("\u00a0", " ") for line in linked_report.transfers(row)]
        self.assertIn("atelier · Souhrnné hlášení 2026-11-01 až 2026-11-30  DE123456789  kód 0  počet 1  hodnota 5 000 Kč  lhůta 2026-12-28", lines)

    def test_vat_self_employed(self):
        plan = example("dite", names=["Klárku uplatňuje Jan"])
        values = plan["varianty"][0]["udaje"]
        self.assertIsNone(compute(plan)["varianty"][0]["osoby"]["jan"]["dph"])
        values["jan"]["dph"] = {"potvrzenaNula": True}
        with self.assertRaisesRegex(ValueError, "obrat2023"):
            compute(dict(plan, rok=2024))
        values["jan"]["dph"]["obrat2023"] = []
        old = compute(dict(plan, rok=2024))["varianty"][0]["osoby"]["jan"]["dph"]
        self.assertEqual((old["rok"], old["priznani"], old["penize"]["tok"]), (2024, [], 0))
        del values["jan"]["dph"]["obrat2023"]
        with self.assertRaisesRegex(ValueError, "obrat2022"):
            compute(dict(plan, rok=2023))
        values["jan"]["dph"]["obrat2022"] = []
        self.assertEqual(compute(dict(plan, rok=2023))["varianty"][0]["osoby"]["jan"]["dph"]["rok"], 2023)
        del values["jan"]["dph"]["obrat2022"]
        values["eva"].update(osvc=dict(zivnost=5000, vydaje="skutecne", skutecneVydaje=0),
                             dph=dict(example("dph")["varianty"][0]["dph"], zahrnuto=False))
        result = compute(plan)
        row = result["varianty"][0]["osoby"]
        self.assertEqual(row["jan"]["tokDph"], 0)
        osvc = result["doklady"][row["eva"]["doklad"]]["vstup"]["osvc"]
        self.assertEqual((osvc["zivnost"], osvc["skutecneVydaje"]), (15000, 4000))

    def test_survey_requires_confirmed_income(self):
        plan = payout_plan(a=(50, 120000), b=(50, 120000))
        base, = plan["varianty"]
        choices = [dict(pole=f"{k}.vyplataZisku", hodnoty=[0, 60000, 180000]) for k in ("a", "b")]
        plan["pruzkumy"] = [dict(nazev="Podíly", zaklad=base["nazev"], subjekt="ja",
                                  cil="nejvyssiCistyPrijem", volby=choices)]
        plan["pruzkum"] = "Podíly"

        def survey(purpose):
            result = linked.calculate(plan, purpose, ["ja"], True)
            group, = result["skupiny"]
            self.assertEqual((group["platne"], group["nepripustne"]), (4, 5))
            self.assertEqual(sorted(r["hodnota"] for r in result["kontrola"]["polozky"]), [0, 25500, 25500, 51000])
            return group, result["varianty"]

        incomplete, variants = survey("vyplaty")
        self.assertIsNone(variants[0]["osoby"]["ja"]["tokPoOdvodech"])
        self.assertEqual(incomplete["nejlepsi"], [])
        self.assertTrue(incomplete["duvod"])
        # Bez vyslovneho ucelu se kontroluje velicina cile, prehled s chybejicim tokem proto prisne neprojde.
        with self.assertRaisesRegex(ValueError, "Nelze určit, kolik zbude"):
            linked.calculate(plan, "auto", ["ja"], True)
        base["udaje"]["ja"]["zamestnani"] = 0
        self.assertEqual({r["ucel"] for r in linked.calculate(plan, "auto", ["ja"], True)["kontrola"]["polozky"]}, {"tok"})
        plan["pruzkumy"][0]["cil"] = "nejnizsiDan"
        self.assertEqual({r["ucel"] for r in linked.calculate(plan, "auto", ["ja"], True)["kontrola"]["polozky"]}, {"dan"})
        plan["pruzkumy"][0]["cil"] = "nejvyssiCistyPrijem"
        complete, variants = survey("tok")
        self.assertEqual(complete["hodnota"], 51000)
        best, = [v for v in variants if v["nazev"] in complete["nejlepsi"]]
        self.assertEqual(best["volby"], {"a.vyplataZisku": 60000, "b.vyplataZisku": 60000})

    def test_equal_net_payouts(self):
        data = payout_plan(a=(30, 1400000), b=(50, 800000), c=(100, 310000))
        for name, changes in (("A", dict(a=1200000)), ("B", dict(b=720000)), ("C", dict(c=300000)),
                              ("Obě", dict(b=120000, c=300000))):
            data["varianty"].append(dict(nazev=name, zaklad="Základ",
                                         udaje={k: dict(vyplataZisku=v) for k, v in changes.items()}))
        rows = linked.calculate(data, "vyplaty", ["ja"], True)["varianty"]
        self.assertEqual([v["osoby"]["ja"]["vyplaty"] for v in rows], [0, 306000, 306000, 255000, 306000])
        self.assertEqual([sum(f["ostatnimHrube"] for f in v["firmy"].values()) for v in rows],
                         [0, 840000, 360000, 0, 60000])
        self.assertEqual([v["firmy"]["c"]["nerozdeleno"] for v in rows], [310000, 310000, 310000, 10000, 10000])
        self.assertEqual(rows[-1]["firmy"]["b"]["nerozdeleno"], 680000)
        self.assertTrue(all(v["osoby"]["ja"]["tokPoOdvodech"] is None for v in rows))
        with self.assertRaisesRegex(ValueError, r"subjekt\.chybi"):
            linked.calculate(data, "tok", ["ja"], True)

    def test_survey_limits(self):
        data = example("spolecnik", survey="Výplaty")
        plan, = data["pruzkumy"]
        plan["volby"] = [dict(pole="atelier.vyplataZisku", hodnoty=[500000, 1])]
        plan["seskupitPodle"] = []
        output = linked.calculate(data, "tok", ["jan"], True)
        self.assertEqual(len(output["skupiny"][0]["nejlepsi"]), 1)
        self.assertIn("chyba", output["varianty"][1])
        plan["volby"][0]["hodnoty"] = [1]
        with self.assertRaisesRegex(ValueError, "Žádná přípustná"):
            linked.calculate(data, "tok", ["jan"], False)
        plan["volby"][0]["hodnoty"] = [i * 10 for i in range(1024)]
        self.assertEqual(len(compute(data)["varianty"]), 1024)
        family = example("uroky", survey="Rozdělení v rodině")
        family["pruzkumy"][0]["cil"] = "nejvyssiCistyPrijem"
        self.assertFalse(any(g["nejlepsi"] for g in linked.calculate(family, "auto", [], False)["skupiny"]))

    def test_linked_years(self):
        source = EXAMPLES / "roky-holdingu.md"
        result = json.loads(self.cli("roky", source, "--json", "--striktni"))
        first, second, third = result["roky"]
        rows = [r["vysledek"]["varianty"][0] for r in result["roky"]]
        for r, row in zip(result["roky"], rows):
            separate = compute(example("holding/" + str(r["rok"]), names=[row["nazev"]]))["varianty"][0]
            self.assertEqual(row["prevody"], separate["prevody"])
            repeated = compute(r["vstup"])["varianty"][0]
            for group in ("firmy", "osoby", "prevody"):
                self.assertEqual(row[group], repeated[group])
        self.assertEqual([x["firmy"]["dilna"]["vyplaceno"] for x in rows], [0, 500000, 0])
        self.assertEqual([x["firmy"]["dilna"]["nerozdeleno"] for x in rows], [400000]*3)
        self.assertEqual([x["osoby"]["hana"]["vyplaty"] for x in rows], [0, 85000, 0])
        self.assertEqual([x["firmy"]["most"]["vyplaty"] for x in rows], [0, 400000, 0])
        self.assertEqual([x["firmy"]["most"]["osvobozeno"] for x in rows], [400000, 0, 0])
        self.assertEqual([x["firmy"]["dilna"]["odecetZtrat"] for x in rows], [0, 40000, 20000])
        self.assertEqual([r["firmy"]["dilna"]["evidenceZtrat"]["drivejsi"][0]["dalsi"] for r in rows[1:]], [20000, 0])
        self.assertEqual(rows[1]["udaje"]["most"]["dppo"]["predchoziDan"], 46200)
        self.assertEqual(rows[1]["firmy"]["most"]["vyuctovani"]["zapocteneZalohy"], 0)
        self.assertEqual(rows[2]["udaje"]["hana"]["drivejsiZtraty"][0]["zustatek"], 30000)
        self.assertEqual(rows[2]["firmy"]["dilna"]["kontrolyDrzby"][0]["rezim"], "osvobozeno")
        self.assertEqual({t["stav"] for t in second["prenosy"]},
                         {"automaticky", "zadano", "potvrzeno", "kPotvrzeni"})
        self.assertTrue(all(y["prevzato"]["typ"] == "scenar" for y in (first, second, third)))
        self.assertIn("Dílna [dilna]", self.cli("roky", source, "--subjekt", "dilna", "--ucel", "dppo"))
        self.assertIn("holding/2025.md", self.cli("ukaz", source))
        self.assertEqual(json.loads(self.cli("preloz", source)), example("roky-holdingu"))
        self.assertIn("roky", self.cli("spocitej", source, error=True))

    def test_companies_from_2023(self):
        def entry(year, profit, loss):
            plan = payout_plan(dilna=(100, 0), most=(100, 900000))
            variant, = plan["varianty"]
            fields = variant["udaje"]
            fields["dilna"].update(vysledekPredMzdou=loss)
            fields["most"].update(vysledekPredMzdou=profit)
            if year == start:
                fields["most"]["vyplataZisku"] = 500000
                fields["dilna"]["dppo"] = {"stanovenaZtrata": -loss}
            else:
                for key in ("dilna", "most"):
                    del fields[key]["starsiZisk"]
            return dict(rok=year, varianta=dict(variant, subjekty=plan["subjekty"]))

        for start, tax in [(2023, 190000), (2024, 210000)]:
            data = dict(druh="propojeny", roky=[entry(start, 1000000, -60000), entry(start + 1, 0, 40000)])
            first, second = linked_years.calculate(data, "dppo", ["dilna"], True)["roky"]
            firm = first["vysledek"]["varianty"][0]["firmy"]["most"]
            self.assertEqual((firm["dan"], firm["poDani"], firm["nerozdeleno"]), (tax, 1000000 - tax, 400000))
            row, = second["vysledek"]["varianty"]
            previous = row["udaje"]["most"]
            self.assertEqual((previous["starsiZisk"], previous["dppo"]["predchoziDan"]), (400000, tax))
            losses = row["firmy"]["dilna"]["evidenceZtrat"]["drivejsi"]
            self.assertEqual([(r["uplatneno"], r["dalsi"]) for r in losses], [(40000, 20000)])
            self.assertEqual(compute(second["vstup"])["varianty"][0]["firmy"], row["firmy"])

    def test_asset_register_only_when_supplied(self):
        for data in ({}, {"majetek": []}):
            with self.subTest(data=data):
                plan = payout_plan(dilna=(100, 0))
                plan["varianty"][0]["udaje"]["dilna"].update(vysledekPredMzdou=10000000, dppo=data)
                company = linked.calculate(plan, "dppo", ["dilna"], False)["varianty"][0]["firmy"]["dilna"]
                self.assertEqual(company.get("evidenceMajetku"), data.get("majetek"))
                self.assertEqual("evidenceMajetku" in company, "majetek" in data)

    def test_retired_asset(self):
        """Plan ukaze kartu majetku se stavem pro dalsi rok. U vyrazene stavby pripomene, kdy zustatkovou cenu uplatnit nelze."""
        card = dict(id="hala", druh="stavba", zarazeno="2020-01-01", skupina=5, zatrideni="CZ-CC 1251", nadRok=True,
                    metoda="rovnomerna", cena=10000000, ucetniOdpis=0, odepsano=1840000, let=6)

        def result(**fields):
            plan = payout_plan(dilna=(100, 0))
            plan["varianty"][0]["udaje"]["dilna"].update(vysledekPredMzdou=10000000, dppo=dict(majetek=[dict(card, **fields)]))
            row = linked.calculate(plan, "dppo", ["dilna"], False)
            asset, = row["varianty"][0]["firmy"]["dilna"]["evidenceMajetku"]
            return asset, [(n["id"], n["pole"]) for n in row["kontrola"]["upozorneni"]]

        kept, notes = result()
        self.assertEqual((kept["dalsi"]["odepsano"], kept["dalsi"]["let"], notes), (1840000 + kept["odpis"], 7, []))
        retired, notes = result(vyrazeni="2026-06-30")
        alone = run_model(dict(druh="sro", rezident=True, od="2026-01-01", do="2026-12-31", vysledek=10000000,
                               majetek=[dict(card, vyrazeni="2026-06-30")]), "dppo")
        self.assertEqual(alone["majetek"], [retired])
        self.assertEqual(notes, [("majetek.vyrazeni", "dilna.dppo.majetek")])

    def test_company_founded_during_year(self):
        """Dan za osm mesicu od vzniku se do zaloh dalsiho roku prenese prepoctena na cely rok."""
        plan = payout_plan(dilna=(100, 0))
        first = dict(plan["varianty"][0], subjekty=plan["subjekty"])
        first["udaje"]["dilna"].update(vysledekPredMzdou=1000000)
        second = deepcopy(first)
        del second["udaje"]["dilna"]["starsiZisk"]
        first["udaje"]["dilna"]["dppo"] = dict(mesicuPrijmu=8)
        data = dict(druh="propojeny", roky=[dict(rok=2026, varianta=first), dict(rok=2027, varianta=second)])
        rows = [r["vysledek"]["varianty"][0] for r in linked_years.calculate(data, "dppo", ["dilna"], True)["roky"]]
        self.assertEqual(rows[0]["firmy"]["dilna"]["vyuctovani"]["posledniZnamaDan"], 315000)
        self.assertEqual(rows[1]["udaje"]["dilna"]["dppo"], dict(predchoziDan=315000))

    def test_retained_profit_from_previous_year(self):
        data = example("roky-holdingu")
        _, second, third = data["roky"]
        for entry in second, third:
            del entry["varianta"]["udaje"]["dilna"]["starsiZisk"]
        annual = second["varianta"]
        with self.assertRaisesRegex(ValueError, "starsiZisk"):
            compute(dict(druh="propojeny", rok=2026, subjekty=annual["subjekty"],
                         varianty=[dict(nazev="Rok", udaje=annual["udaje"])]))
        result = linked_years.calculate(data, "dppo", ["dilna"], True)
        for year in result["roky"][1:]:
            carry, = [c for c in year["prenosy"] if c["pole"] == "dilna.starsiZisk"]
            self.assertEqual(carry["stav"], "kPotvrzeni")
            replay, = compute(year["vstup"])["varianty"]
            self.assertEqual(replay["firmy"], year["vysledek"]["varianty"][0]["firmy"])

    def test_transfers_follow_subject_id(self):
        data = example("roky-holdingu")
        last = data["roky"][-1]["varianta"]
        last["subjekty"]["hana"]["nazev"] = "Nové jméno"
        third = linked_years.calculate(data, "auto", [], False)["roky"][-1]
        self.assertTrue(any(t["subjekt"] == "hana" for t in third["prenosy"]))
        last["udaje"]["hana"] = dict(pouzeEvidence=True)
        third = linked_years.calculate(data, "auto", [], False)["roky"][-1]
        self.assertFalse(any(t["subjekt"] == "hana" for t in third["prenosy"]))
        self.assertTrue(any("hana je pouze v evidenci" in n for n in third["poznamky"]))

    def test_year_boundaries(self):
        data = example("roky-holdingu")
        annual = data["roky"][1]["varianta"]
        del annual["udaje"]["dilna"]["rozhodnuti"]
        annual["udaje"]["dilna"]["vyplataZisku"] = 0
        last = data["roky"][2]["varianta"]
        del last["udaje"]["dilna"]["kontrolyDrzby"]
        last["subjekty"]["nova"] = last["subjekty"].pop("hana")
        last["udaje"]["nova"] = last["udaje"].pop("hana")
        result = linked_years.calculate(data, "auto", [], False)
        _, second, third = result["roky"]
        self.assertEqual(second["vysledek"]["varianty"][0]["firmy"]["most"]["vyplaty"], 400000)
        trial = third["vysledek"]["varianty"][0]
        self.assertNotIn("drivejsiZtraty", trial["udaje"]["nova"])
        self.assertTrue(any("hana v roce 2027 chybí" in n for n in third["poznamky"]))
        self.assertEqual(trial["firmy"]["dilna"]["kontrolyDrzby"][0]["rezim"], "podminene")
        last["udaje"]["dilna"]["kontrolyDrzby"] = {"leden": {"most": {
            "drzbaSplnena": False, "dodatecneSrazeno": True}}}
        result = linked_years.calculate(data, "auto", [], False)
        trial = result["roky"][2]["vysledek"]["varianty"][0]
        self.assertEqual(trial["firmy"]["dilna"]["kontrolyDrzby"][0]["srazka"], 60000)
        self.assertFalse(trial["prevody"])
        last["subjekty"]["most"]["druh"] = "osoba"
        with self.assertRaisesRegex(ValueError, "mění druh"):
            linked_years.calculate(data, "auto", [], False)
        data = example("roky-holdingu")
        data["roky"][1]["varianta"]["udaje"]["dilna"]["rozhodnuti"]["zima"]["platby"]["leden"]["castka"] += 1
        with self.assertRaisesRegex(ValueError, "mění dosud"):
            linked_years.calculate(data, "auto", [], False)
        data = example("roky-holdingu")
        for entry in data["roky"][:2]:
            entry["varianta"]["udaje"]["dilna"]["rozhodnuti"]["zima"]["ucast"]["most"]["drzbaSplnena"] = False
        last = data["roky"][2]["varianta"]["udaje"]["dilna"]
        last["kontrolyDrzby"] = {"leden": {"most": {"dodatecneSrazeno": False}}}
        result = linked_years.calculate(data, "auto", [], False)
        check, = result["roky"][2]["vysledek"]["varianty"][0]["firmy"]["dilna"]["kontrolyDrzby"]
        self.assertEqual((check["danPlatce"], check["srazka"]), (70588, 0))

    def test_trust_years(self):
        plan = example("vklady")
        first = dict(plan["varianty"][0], subjekty=plan["subjekty"])
        second = deepcopy(first)
        fund = second["udaje"]["studium"]
        for key in ("majetek", "plneni", "ziskKPlneni"):
            del fund[key]
        data = dict(druh="propojeny", roky=[dict(rok=2026, varianta=first), dict(rok=2027, varianta=second)])
        after = linked_years.calculate(data, "auto", [], False)["roky"][1]
        result = after["vysledek"]["varianty"][0]["fondy"]["studium"]
        self.assertEqual((result["zbyvaZisk"], result["zustatky"]), (0, {"druhy": 50000}))
        self.assertTrue(any(t["pole"] == "studium.majetek.druhy.zustatek" and t["stav"] == "kPotvrzeni"
                            for t in after["prenosy"]))
        fund["majetek"] = {"druhy": {"vyclenil": "hana"}}
        with self.assertRaisesRegex(ValueError, "původ"):
            linked_years.calculate(data, "auto", [], False)

    def test_year_snapshot(self):
        from shutil import copytree, rmtree
        copytree(EXAMPLES / "holding", self.root / "holding")
        path = self.root / "holding/2027.md"
        path.write_text(path.read_text().replace("rok 2027", "rok 2027\nodhad.pravidlaRoku = 2026\n"
                                                 "odhad.rustPrumerneMzdy = 3\nodhad.rustMinimalniMzdy = 2"))
        annual = self.root / "2026.json"
        self.cli("snimek", "vytvor", self.root / "holding/2026.md", "--vystup", annual)
        (self.root / "holding/2026.md").unlink()
        series = self.root / "roky.md"
        series.write_text((EXAMPLES / "roky-holdingu.md").read_text().replace('"holding/2026.md" variantu "Výplata"',
                                                                              '"2026.json" variantu "Vyšší tržby"'))
        proof = self.root / "roky.json"
        rows = json.loads(self.cli("roky", series, "--json"))["roky"]
        self.assertEqual(rows[1]["prevzato"]["typ"], "snimek")
        self.assertEqual(rows[1]["vstup"]["varianty"][0]["udaje"]["hana"]["osvc"]["zivnost"], 1800000)
        last = rows[2]["vysledek"]["varianty"][0]
        for group, key in [("osoby", "hana"), ("firmy", "most")]:
            self.assertEqual(last[group][key]["odhad"]["pravidlaRoku"], 2026)
        self.assertGreater(last["udaje"]["hana"]["platbyDane"]["ostatniDanoveZalohy"], 0)
        self.cli("snimek", "vytvor", series, "--vystup", proof)
        annual.unlink()
        series.unlink()
        rmtree(self.root / "holding")
        replay = json.loads(self.cli("snimek", "porovnej", proof, "--json"))
        self.assertTrue(replay["shodaVysledku"])
        self.assertFalse(replay["prenosy"])

    def test_vat_snapshot_units(self):
        from snapshots import create, compare, details
        text = (EXAMPLES / "obchod.md").read_text()
        reduced = text.replace("21 %", "12 %").replace("12 100 Kč", "11 200 Kč").replace("2 100 Kč", "1 200 Kč")
        path = self.root / "snizena.md"
        path.write_text(reduced)
        change = compare(create(example("obchod"), {}), create(compile_document(path).data, {}))
        seller = next(v for v in change["vysledky"] if v["nazev"] == "Úhrada v lednu / firmy.atelier")
        self.assertIn({"pole": "dph.prodeje[0].sazba", "pred": 21, "po": 12}, seller["radky"])
        self.assertIn({"pole": "dph.penize.fakturace", "pred": 12100, "po": 11200}, seller["castky"])
        self.assertFalse(any("(-9 Kč)" in line for line in details(change)))

    def test_missing_linked_citation(self):
        """Prazdny osobni doklad nezbavuje spolecny vypocet povinnosti dolozit vlastni pravidla."""
        result = dict(rok=2026, doklady=[], varianty=[dict(hypoteky={"uver": {}})])
        with self.assertRaisesRegex(ValueError, r"Chybí časově příslušné citace pro .*CzLaw\.Zdp\.Dpfo\.legacyHousing"):
            linked.attach_receipts(result, dict(quotes=[], vety=[]))

    def test_snapshot(self):
        from snapshots import create, compare
        path = self.root / "plan.md"
        path.write_text((EXAMPLES / "spolecnik.md").read_text().replace('jan "Jan"', 'jan "Jan </script>"'))
        page = self.cli("zprava", path, "--html")
        self.assertIn("podklady a výpočty ostatních subjektů", page.split("</header>")[0])
        self.assertNotIn("Jan </script>", page)
        self.assertIn(r"Jan \u003c/script>", page)
        self.assertEqual(self.cli("zprava", path, "--html"), page)
        rules = json.loads(self.cli("spocitej", EXAMPLES / "holding.md", "--json"))["pravidla"]
        self.assertEqual(list(rules), sorted(rules))
        snapshot = self.root / "private.json"
        args = ["snimek", "vytvor", path, "--vystup", snapshot, "--subjekt", "jan", "--pruzkum", "Výplaty"]
        self.cli(*args)
        self.cli(*args, error=True)
        self.assertEqual(snapshot.stat().st_mode & 0o777, 0o600)
        path.unlink()
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", snapshot, "--json"))["shodaVysledku"])
        changed = json.loads(snapshot.read_text())
        changed["vstup"]["rok"] = 2027
        snapshot.write_text(money_json(changed))
        self.assertIn("Otisk", self.cli("snimek", "porovnej", snapshot, error=True))
        data = example("dite")
        old = create(data, {})
        renamed = deepcopy(data)
        renamed["subjekty"]["jan"]["nazev"] = "Honza"
        change = compare(old, create(renamed, {}))
        self.assertTrue(change["popisky"])
        self.assertFalse(change["vysledky"])
        renamed["varianty"][0]["udaje"]["rodina"]["deti"]["klara"]["uplatnuje"] = "eva"
        diff = compare(old, create(renamed, {}))
        self.assertTrue(diff["vazby"])
        self.assertTrue(diff["vysledky"])


if __name__ == "__main__":
    unittest.main()
