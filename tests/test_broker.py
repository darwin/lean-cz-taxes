#!/usr/bin/env python3
"""Vypis brokera od radku CSV po rocni dan, doklad a navod EPO."""

import csv
from decimal import Decimal
import hashlib
import json
import unittest
import xml.etree.ElementTree as ET

from fixtures import ROOT
from fixtures.markdown import blocks
from fixtures.scenario import EXAMPLES, ScenarioCase
from epo_fields import FULL, from_scenario
from model_cli import money_json, run_model
from scenarios import compile_document
from review import annual
from year_transfers import amount


def payment(day, value, currency="CZK", rate=1):
    return dict(den=day, mena=currency, kurz=rate, jednotek=1, castka=value)


def share(acquired, sold, proceeds, purchase, currency="CZK", rate=1):
    return dict(payment(sold, proceeds, currency, rate), druh="prodejAkcie", srazka=0,
                prodanaCast="Jedna akcie z nákupu N1", nakup=payment(acquired, purchase, currency, rate),
                primeNabyti=True, prirazeno=True, bezPoplatku=True)


def sales(**trades):
    return dict(broker=dict(metodaKurzu="jednotny", vsechnyProdeje=True, udalosti=trades))


def manual_variants():
    states = [dict(stat="A", prijem=100000, dan=15000, sazbaSmlouvy=15),
              dict(stat="B", prijem=40000, dan=4000, sazbaSmlouvy=10)]
    dividends = [
        dict(nazev="Obecný", zamestnani=600000, kapital=dict(ostatni=140000),
             zapocetZahranicniDane=[dict(s, zaklad="obecny") for s in states]),
        dict(nazev="Samostatný", zamestnani=600000, samostatnyZaklad=dict(zahranicniDividendy=140000),
             zapocetZahranicniDane=[dict(s, zaklad="samostatny") for s in states]),
    ]

    sale = dict(nabyti="2026-01-02", prevod="2026-07-08", trzba=200000, porizovaciCena=150000, vydaje=1000)
    return dividends + [dict(v, nazev=v["nazev"] + " s akciemi", ostatni=dict(akcie=[sale])) for v in dividends]


class BrokerTests(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.csv = self.root / "vypis.csv"
        self.original = (EXAMPLES / "broker/dividendy.csv").read_text()
        self.csv.write_text(self.original)
        self.code = ("rok 2026\nvarianta A\nzamestnani = 600000\nbroker.metodaKurzu = jednotny\n"
                     "broker.zaklad = obecny\nbroker.udalosti = csv vypis.csv")
        self.scenario = self.write(self.code)

    def equivalent(self, docs, manual, exact, forms):
        for path in docs:
            data = compile_document(path).data
            for mode, expected in (("zadne", exact), ("formulare", forms)):
                result = run_model(dict(data, korekce=mode))
                reference = run_model(dict(rok=2026, varianty=manual, korekce=mode))["varianty"]
                self.assertEqual(len(result["varianty"]), len(reference))
                for row, other in zip(result["varianty"], reference):
                    for key in ("castky", "radky", "hranice", "korekce", "platby"):
                        self.assertEqual(row[key], other[key], (path, key, mode))
                checks = annual(result, "dan")
                self.assertEqual([x["hodnota"] for x in checks["polozky"]], expected)

    def guides(self, path, manual):
        for year in (2025, 2026):
            def for_year(data):
                return money_json(data).replace("2026", str(year))

            for v in manual:
                own = self.root / "rucni.json"
                own.write_text(for_year(dict(rok=year, varianty=[v])))
                data = compile_document(path, names=[v["nazev"]]).data
                doc = self.root / "vypis.json"
                doc.write_text(for_year(data))
                plans = [from_scenario(p, None, v["nazev"], FULL) for p in (own, doc, path) if year == 2026 or p != path]
                for plan in plans[1:]:
                    self.assertEqual(plan.gaps, plans[0].gaps)
                    self.assertTrue(any("zápočty" in gap for gap in plan.gaps))
                    if "ostatni" in v:
                        self.assertTrue(any("příloze 2" in gap for gap in plan.gaps))
                    if "samostatnyZaklad" in v:
                        self.assertTrue(any("příloze 4" in gap for gap in plan.gaps))
                    self.assertEqual([(f.key, f.expected, f.action) for f in plan.fields],
                                     [(f.key, f.expected, f.action) for f in plans[0].fields])

    def test_derivative_totals_and_credit(self):
        # Druhy vstup kontroluje jen navazujici dan po omezeni vydaju.
        event = dict(payment("2026-04-15", 100000), druh="dividenda", statZdroje="A",
                     srazka=15000, sazbaSmlouvy=15, prostyZapocet=True)
        broker = dict(metodaKurzu="jednotny", zaklad="obecny", udalosti=dict(duben=event))
        variants = [dict(broker=broker, zamestnani=589000, ostatni=dict(derivaty=dict(prijmy=180000, vydaje=cost)))
                    for cost in (120000, 80000)]
        for mode, expected in (("zadne", [66510, 72510]), ("formulare", [66512, 72516])):
            result = run_model(dict(rok=2026, korekce=mode, varianty=variants))
            self.assertEqual([v["castky"]["danPoBonusu"] for v in result["varianty"]], expected)
            self.assertTrue(annual(result, "dan")["uplne"])
            self.assertFalse(annual(result, "auto")["uplne"])

    def test_manual_markdown_csv_and_epo(self):
        paths = [EXAMPLES / "broker.md", EXAMPLES / "broker-csv.md"]
        self.assertEqual(*[compile_document(p).data for p in paths])
        self.equivalent(paths, manual_variants(), [61160, 61160, 68510, 68510], [61164, 61160, 68516, 68510])
        for path in paths:
            self.guides(path, manual_variants())

    def test_sources_and_replay(self):
        path = self.write(self.code + "\nvarianta B z A\nbroker.udalosti.rijen.srazka = 200")
        result = json.loads(self.cli("spocitej", path, "--json"))
        a, b = [v["broker"] for v in result["varianty"]]
        self.assertEqual(a["soucty"][0]["danKc"], 15000)
        self.assertEqual(b["soucty"][0], dict(stat="A", prijemKc=100000, danKc=12500, udalosti=["duben", "rijen"]))
        self.assertEqual(b["puvod"]["broker.udalosti.rijen.srazka"]["soubor"], path.name)
        for i, key in enumerate(("duben", "rijen", "kveten"), 2):
            site = b["puvod"][f"broker.udalosti.{key}.castka"]
            self.assertEqual((site["soubor"], site["radek"]), ("vypis.csv", i))
        view = json.loads(self.cli("ukaz", path, "--json", "--varianta", "B"))["varianty"][0]
        self.assertEqual(view["broker"]["soucty"], b["soucty"])
        self.assertIn("duben, rijen", self.cli("ukaz", path))
        saved = self.root / "snimek.json"
        self.cli("snimek", "vytvor", path, "--vystup", saved, "--ucel", "dan", "--striktni")
        data = json.loads(saved.read_text())
        self.assertEqual(data["podklady"][self.csv.name], hashlib.sha256(self.csv.read_bytes()).hexdigest())
        self.assertEqual(data["vysledek"]["doklady"][0]["varianty"][1]["broker"], b)
        self.csv.unlink()
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", saved, "--json"))["shodaVysledku"])

    def test_rounding(self):
        # Dvakrat 1000,60 a 150,10 Kc. Soucet az po prepoctu, nikdy ne po zaokrouhleni na koruny.
        self.csv.write_text(self.original.replace("2000;300;25;1", "4002,4;600,4;25;100"))
        entry, = json.loads(self.cli("otazky", self.scenario, "--json"))["oddily"]
        self.assertEqual(entry["chybi"], [])
        problems = entry["otevreneVyklady"]
        self.assertEqual([(x["pole"], x["moznosti"]) for x in problems],
                         [("broker.potvrzeni.A.prijem", [2001, 2002]), ("broker.potvrzeni.A.dan", [300, 301])])
        self.assertIn("2001 nebo 2002", self.cli("otazky", self.scenario))
        self.assertIn("potvrzeni.A.dan", self.cli("spocitej", self.scenario, "--striktni", error=True))
        question = self.write(self.code + "\nbroker.potvrzeni.A.dan = ?", "otaznik.md")
        entry, = json.loads(self.cli("otazky", question, "--json"))["oddily"]
        self.assertEqual([x["pole"] for x in entry["chybi"]], ["broker.potvrzeni.A.dan"])
        self.assertEqual([x["pole"] for x in entry["otevreneVyklady"]], ["broker.potvrzeni.A.prijem"])
        self.assertIn("potvrzeni.A.dan", self.cli("vyklady", question, error=True))
        partial = self.write(self.code + '\nbroker.potvrzeni.A.dan = 301 zdroj "Potvrzení"', "srazka.md")
        compared = json.loads(self.cli("vyklady", partial, "--pripravene", "--ucel", "dan", "--json"))
        credits = [d["varianty"][0]["broker"]["vstup"]["zapocetZahranicniDane"][0] for d in compared["doklady"]]
        self.assertEqual([(v["prijem"], v["dan"]) for v in credits], [(2001, 301), (2002, 301)])
        path = self.write(self.code + '\nvarianta B z A\nbroker.potvrzeni.A.prijem = 2001 zdroj "Doklad"\n'
                          'broker.potvrzeni.A.dan = 301 zdroj "Doklad"')
        result = json.loads(self.cli("spocitej", path, "--json", "--pripravene"))
        b, = result["varianty"]
        audit = b["broker"]
        self.assertEqual(audit["soucty"][0]["prijemKc"], 2001.2)
        self.assertEqual(audit["vstup"]["kapital"]["ostatni"], 42001)
        self.assertEqual(audit["vstup"]["zapocetZahranicniDane"][0]["dan"], 301)
        self.assertEqual(audit["puvod"]["broker.potvrzeni.A.dan"]["zdroj"], "Doklad")
        self.assertIn("potvrďte 300 nebo 301", self.cli("over", self.write(
            self.code + "\nbroker.potvrzeni.A.dan = 302"), error=True))

    def test_credit_views_match_confirmed_runs(self):
        # Jen stat A. Dve stejne vyplaty, z nichz se nejdrive sectou halere.
        rows = self.original.replace("2000;300;25;1", "4002,4;600,4;25;100").splitlines()
        self.csv.write_text("\n".join(rows[:3]) + "\n")
        for base, field, key in [("obecny", "kapital", "ostatni"),
                                 ("samostatny", "samostatnyZaklad", "zahranicniDividendy")]:
            code = self.code.replace("obecny", base)
            path = self.write(code)
            result = json.loads(self.cli("vyklady", path, "--obe-korekce", "--ucel", "dan", "--striktni", "--json"))
            self.assertEqual(len(result["doklady"]), 4)
            self.assertEqual({v["id"] for v in result["vetve"]},
                             {"foreignCredit.rounding.down", "foreignCredit.rounding.up"})
            for b in result["vetve"]:
                lower = b["id"].endswith(".down")
                gross, tax = (2001, 300) if lower else (2002, 301)
                row, = result["doklady"][b["doklad"]]["varianty"]
                audit = row["broker"]
                self.assertEqual(audit["soucty"][0]["prijemKc"], 2001.2)
                self.assertEqual(audit["vstup"][field][key], gross)
                self.assertEqual(audit["vstup"]["zapocetZahranicniDane"][0]["dan"], tax)
                self.assertNotIn("potvrzeni", audit["podklady"])
                self.assertEqual(row["pouziteVyklady"][0]["puvod"]["broker.udalosti.duben.castka"]["radek"], 2)
                fixed = self.write(code + f'\nbroker.potvrzeni.A.prijem = {gross} zdroj "Doklad A"'
                                   f'\nbroker.potvrzeni.A.dan = {tax} zdroj "Doklad A"', "potvrzeno.md")
                data = compile_document(fixed).data
                reference, = run_model(dict(data, korekce=b["korekce"]), "--data")["varianty"]
                self.assertNotIn("pouziteVyklady", reference)
                for name in ("castky", "platby", "korekce", "hranice"):
                    self.assertEqual(row[name], reference[name])
            out = self.root / (base + ".xml")
            self.cli("epo", "export", fixed, "--fu", "451", "--vystup", out)
            self.assertTrue(out.exists())

    def test_holding_period_and_limits(self):
        for year in range(2020, 2028):
            def variant(proceeds, acquired=year, sold=2):
                return sales(s=share(f"{acquired}-01-02", f"{year}-01-0{sold}", proceeds, 80000))

            variants = [variant(100000), variant(100001), variant(100001, year - 3),
                        variant(100001, year - 3, 3), variant(50000000, year - 4, 3),
                        sales(a=share(f"{year}-01-01", f"{year}-02-01", 100001, 150000)),
                        sales(a=share(f"{year}-01-01", f"{year}-02-01", 80000, 50000),
                              b=share(f"{year - 4}-01-02", f"{year}-05-01", 30000, 25000))]
            rows = run_model(dict(rok=year, varianty=variants))["varianty"]
            self.assertEqual([amount(r["radky"]["dilci zaklad § 10"]) for r in rows],
                             [0, 20001, 20001, 0, 9984000 if year == 2025 else 0, 0, 30000])
            for row in rows:
                self.assertNotIn("zapocetZahranicniDane", row["broker"]["vstup"])
        valued = share("2018-01-02", "2025-01-03", 50000000, 10000000)
        row, = run_model(dict(rok=2025, varianty=[sales(a=dict(valued, trzniHodnota2024=30000000))]))["varianty"]
        self.assertEqual(amount(row["radky"]["dilci zaklad § 10"]), 4000000)

    def test_joint_cap_example(self):
        source = json.loads((ROOT / "validation/priklady/kdp-zkousky-2025-podzim.json").read_text())
        example, = [e for e in source["priklady"] if "akcie" in e["varianta"].get("ostatni", {})]
        other = dict(example["varianta"]["ostatni"])
        trades = {f"prodej{i}": share(row["nabyti"], row["prevod"], row["trzba"], row["porizovaciCena"])
                  for i, row in enumerate(other.pop("akcie"))}
        result, = run_model(dict(rok=2025, varianty=[dict(sales(**trades), ostatni=other)]))["varianty"]
        for key, value in example["hodnoty"].items():
            self.assertEqual(amount(result["radky"][source["radky"][key]["model"]]), value, key)

    def test_separate_base_before_2021(self):
        """Rok 2020 samostatny zaklad nemel. Chyba patri k volbe ve vypisu, ne k odvozenemu poli."""
        self.csv.write_text(self.original.replace("2026", "2020"))
        path = self.write(self.code.replace("2026", "2020").replace("zaklad = obecny", "zaklad = samostatny"))
        with self.assertRaisesRegex(ValueError, r"broker\.zaklad: samostatný základ je dostupný od roku 2021"):
            run_model(compile_document(path).data)

    def test_share_provenance(self):
        path = EXAMPLES / "broker-csv.md"
        report = json.loads(self.cli("spocitej", path, "--json", "--varianta", "Samostatný s akciemi"))
        item, = report["varianty"]
        self.assertEqual(item["radky"]["dilci zaklad § 10"], 49000)
        broker = item["broker"]
        self.assertEqual(broker["prodeje"], ["leto"])
        self.assertEqual(broker["prepocet"]["leto"]["poplatkyKc"], {"vstup": 600, "vystup": 400})
        for key, file, line in (("nakup.castka", "prodeje", 2), ("castka", "prodeje", 2),
                                ("poplatky.vstup.castka", "poplatky", 2), ("poplatky.vystup.castka", "poplatky", 3)):
            pos = broker["puvod"]["broker.udalosti.leto." + key]
            self.assertEqual((pos["soubor"], pos["radek"]), (f"broker/{file}.csv", line))
        self.assertIn("Prodej leto", self.cli("ukaz", path))

    def test_costs_and_rates(self):
        traded = share("2024-01-01", "2026-03-19", 200000, 0)
        traded.update(nakup=dict(payment("2024-01-01", 6000.01, "EUR", 25), metodaKurzu="denni"),
                      poplatky=dict(prvni=dict(payment("2024-02-01", 1.01, "EUR", 26), metodaKurzu="denni"),
                                    druhy=payment("2026-03-19", 2.02, "USD", 20)), bezPoplatku=False)
        row, = run_model(dict(rok=2026, varianty=[sales(a=traded)]))["varianty"]
        self.assertEqual(str(row["radky"]["dilci zaklad § 10"]), "49 933,09")
        for patch, key in [
                (dict(nakup=payment("2024-01-01", 6000, "EUR", 25)), "metodaKurzu"),
                (dict(nakup=dict(traded["nakup"], castkaKc=150000)), "castkaKc"),
                (dict(nakup=payment("2026-03-20", 6000)), "den"),
                (dict(poplatky=dict(fee=payment("2027-01-01", 100))), "den"),
                (dict(bezPoplatku=True), "poplatky"), (dict(bezPoplatku=False, poplatky={}), "poplatky"),
                (dict(primeNabyti=False), "primeNabyti"), (dict(prirazeno=False), "prirazeno"),
                (dict(srazka=1), "srazka"), (dict(trzniHodnota2024=1), "trzniHodnota2024")]:
            with self.subTest(field=key), self.assertRaisesRegex(ValueError, "broker.udalosti.a.*" + key):
                run_model(dict(rok=2026, varianty=[sales(a=dict(traded, **patch))]))

    def test_share_csv_errors(self):
        csv = (EXAMPLES / "broker/prodeje.csv").read_text()
        code = ("rok 2026\nvarianta A\nbroker.metodaKurzu = jednotny\nbroker.vsechnyProdeje = ano\n"
                "broker.udalosti = csv vypis.csv\nbroker.poplatky = csv vydaje.csv")
        fees = self.root / "vydaje.csv"
        fees.write_text((EXAMPLES / "broker/poplatky.csv").read_text())
        path = self.write(code)
        self.csv.write_text(csv.replace(";6000;", ";;"))
        error = self.cli("over", path, error=True)
        self.assertIn("vypis.csv:2:", error)
        self.assertIn("broker.udalosti.leto.nakup.castka", error)
        self.csv.write_text(csv)
        duplicate = self.write(code + "\nbroker.udalosti.leto.poplatky.vstup.castka = 0")
        self.assertIn("Stejné ID je už v CSV této varianty v vydaje.csv:2.", self.cli("over", duplicate, error=True))
        self.assertIn("vsechnyProdeje", self.cli("over", self.write(code.replace(" = ano", " = ne")), error=True))
        for key, value in [("akcie", "[]"), ("cpUhrn", 0), ("cpBezTestu", 1), ("cpNaklady", 50)]:
            derived = self.write(code + f"\nvarianta B z A\nostatni.{key} = {value}")
            self.assertIn("ostatni." + key, self.cli("over", derived, error=True))
        fees.write_text(fees.read_text().replace("leto;", "chyba;", 1))
        self.assertIn("vydaje.csv:2:", self.cli("over", self.write(code), error=True))

    def test_missing_and_fractional_cents(self):
        headers, first, *_ = self.original.splitlines()
        self.csv.write_text(headers + "\n" + first.replace(";2000;300;", ";2000,0001;0;"))
        self.assertIn("castkaKc", self.cli("over", self.scenario, error=True))
        self.csv.write_text(headers + ";castkaKc\n" + first.replace(";2000;300;", ";2000,0001;0;") + ";50000")
        item, = json.loads(self.cli("spocitej", self.scenario, "--json"))["varianty"]
        self.assertEqual(item["broker"]["vstup"]["kapital"]["ostatni"], 50000)
        self.assertEqual(item["broker"]["vstup"]["zapocetZahranicniDane"][0]["dan"], 0)
        self.csv.write_text(headers + "\n" + first.replace(";300;", ";?;"))
        missing, = json.loads(self.cli("otazky", self.scenario, "--json"))["oddily"][0]["chybi"]
        self.assertEqual((missing["soubor"], missing["radek"], missing["sloupec"]), ("vypis.csv", 2, 7))

    def test_statement_and_conversion_precision(self):
        event = dict(payment("2026-04-15", Decimal("10.00000000000000000001"), "EUR", Decimal("25.000001")),
                     druh="dividenda", statZdroje="A", srazka=Decimal("1.50000000000000000001"),
                     sazbaSmlouvy=15, prostyZapocet=True, castkaKc=250, srazkaKc=Decimal("37.50"))
        broker = dict(metodaKurzu="denni", zaklad="obecny", udalosti=dict(a=event),
                      potvrzeni=dict(A=dict(dan=37)), zustatky=dict(e=dict(mena="EUR", pocatek=0, konec=Decimal("8.5"))))
        data = dict(rok=2026, varianty=[dict(broker=broker)])
        row = run_model(data, parse_float=Decimal)["varianty"][0]["broker"]
        cash, = row["hotovost"]["ucty"]
        self.assertEqual((cash["prijmy"], cash["vydaje"], cash["rozdil"]), (event["castka"], event["srazka"], 0))
        self.assertEqual(row["vstup"]["kapital"]["ostatni"], 250)
        for field, value, reason in [
                ("castka", "10.000000000000000000001", "překročit 20"),
                ("srazka", "1.500000000000000000001", "překročit 20"),
                ("kurz", "25.0000001", "překročit 6"),
                ("castkaKc", "250.0011", "haléře"), ("srazkaKc", "37.5011", "haléře"),
                ("sazbaSmlouvy", "15.001", "překročit 2")]:
            with self.subTest(field=field):
                before = event[field]
                event[field] = Decimal(value)
                with self.assertRaisesRegex(ValueError, field + ".*" + reason):
                    run_model(data)
                event[field] = before

    def test_invalid_payments(self):
        for before, after, key in [
                (";300;25", ";;25", "srazka"), (";300;25", ";2001;25", "srazka"),
                (";25;1", ";0;1", "kurz"), (";25;1", ";25;0", "jednotek"),
                (";EUR;", ";CZK;", "kurz"), (";EUR;", ";Eur;", "mena"),
                ("2026-04", "2025-04", "den"), ("2026-04-15", "2026-02-31", "den"),
                (";ano", ";ne", "prostyZapocet"), (";dividenda", ";opce", "druh"),
                (";A;EUR", ";CZ;EUR", "statZdroje"), (";25;1", ";25.1234567;1", "kurz")]:
            with self.subTest(field=key, after=after):
                self.csv.write_text(self.original.replace(before, after, 1))
                error = self.cli("over", self.scenario, error=True)
                self.assertIn("vypis.csv:2:", error)
                self.assertIn("broker.udalosti.duben." + key, error)
        self.csv.write_text(self.original.replace("rijen;", "duben;"))
        self.assertIn("vypis.csv:3:", self.cli("over", self.scenario, error=True))
        self.csv.write_text(self.original)
        for patch in ("kapital.ostatni = 0", "samostatnyZaklad.zahranicniDividendy = 0",
                      "zapocetZahranicniDane = []", "broker.udalosti.rijen.sazbaSmlouvy = 10",
                      "broker.udalosti.rijen.kurz = 20", "broker.udalosti.duben.menaSrazky = USD",
                      "broker.udalosti.duben.castkaKc = 50001"):
            path = self.write(self.code + "\nvarianta B z A\n" + patch)
            self.assertIn(patch.split()[0], self.cli("over", path, error=True))


class LinkedBrokerTests(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.csv = self.root / "vypis.csv"
        self.original = (EXAMPLES / "broker/dividendy.csv").read_text()
        self.csv.write_text(self.original)
        self.code = ('rok 2026\nosoba ja "Já"\nbroker.metodaKurzu = jednotny\n'
                     'broker.zaklad = obecny\nbroker.udalosti = csv vypis.csv\n')
        self.flow = ("--subjekt", "ja", "--ucel", "tok", "--striktni")

    def test_statement_matches_manual_transfer(self):
        self.copy_csv("0023")
        path = self.write("""rok 2026
varianta Výpis
    broker.metodaKurzu = jednotny
    broker.zaklad = obecny
    broker.vsechnyProdeje = ano
    broker.udalosti = csv vypis.csv
    broker.poplatky = csv poplatky.csv
varianta Oprava z Výpis
    broker.udalosti.rijen.srazka = 100""")
        statement, correction = compile_document(path).data["varianty"]
        plan = compile_document(ROOT / "tests/fixtures/prenos.md").data
        previous = run_model(plan, "propojene")

        # Mzdy i firmy zustavaji stejne. Mimo vypis zbyvaji jen opce.
        base = plan["varianty"][0]["udaje"]
        base["ja"] = dict(prohlaseniU=base["ja"]["prohlaseniU"], broker=statement["broker"], tokBrokera="podleVypisu")
        change = plan["varianty"][3]["udaje"]["ja"]
        del change["zapocetZahranicniDane"]
        change.update(broker=correction["broker"], dalsiTok=dict(prijato=120000, zaplaceno=80000))
        current = run_model(plan, "propojene")
        self.assertEqual(len(previous["varianty"]), len(current["varianty"]))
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
        self.assertEqual(first["zapocet"], dict(citatel=1499873, jmenovatel=100))
        self.assertEqual(current["varianty"][3]["osoby"]["ja"]["zapocet"], 10000)

        rows = current["varianty"]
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

    def test_company_and_audit(self):
        path = EXAMPLES / "investor.md"
        result = json.loads(self.cli("spocitej", path, "--json", "--subjekt", "eva", "--ucel", "tok", "--striktni"))
        rows = result["varianty"]
        self.assertEqual([v["osoby"]["eva"]["tokPoOdvodech"] for v in rows], [631884, 801884, 801890])
        self.assertEqual([v["osoby"]["eva"]["doklad"] for v in rows], [0, 0, 1])
        self.assertEqual([v["osoby"]["eva"]["vyplaty"] for v in rows], [0, 170000, 170000])
        before, after = result["doklady"]
        self.assertEqual(before["broker"]["tokPodleVypisu"],
                         dict(dividendyPoSrazce=121000, trzby=200000, nakupy=150000, poplatky=1000, celkem=170000))
        self.assertEqual(before["vstup"]["kapital"]["ostatni"], 140000)
        self.assertEqual(before["vstup"]["ostatni"]["akcie"], manual_variants()[2]["ostatni"]["akcie"])
        self.assertNotIn("broker", before["vstup"])
        self.assertEqual(after["broker"]["soucty"][0]["danKc"], 12500)
        paths = rows[-1]["odvozeno"]
        field = "eva.broker.udalosti.rijen.srazka"
        self.assertIn(field, paths["doklady[1].vstup.zapocetZahranicniDane[0]"])
        self.assertNotIn(field, paths["doklady[1].vstup.zapocetZahranicniDane[1]"])
        self.assertIn("eva.broker.udalosti.leto.poplatky.vstup.castka", paths["doklady[1].vstup.ostatni.akcie[0]"])
        sources = [result["puvod"][v["nazev"]][field] for v in rows]
        self.assertEqual([p["soubor"] for p in sources], ["broker/dividendy.csv", "broker/dividendy.csv", path.name])
        self.assertEqual(rows[-1]["rozdily"]["osoby"]["eva"]["tokBrokera"], 2500)

    def test_confirmed_flow_and_snapshot(self):
        path = self.write(self.code + 'varianta A')
        self.cli("over", path, "--ucel", "dan", "--striktni")
        self.assertIn("tokZVypisu", self.cli("spocitej", path, *self.flow, error=True))
        path = self.write(self.code + 'varianta A\ntokBrokera.prijato = 120000,20\ntokBrokera.zaplaceno = 10,05\n'
                          'varianta B z A\ntokBrokera = podleVypisu\nvarianta C z B\nbroker.zaklad = samostatny')
        result = json.loads(self.cli("spocitej", path, *self.flow, "--json"))
        a, b, c = result["varianty"]
        self.assertEqual([v["osoby"]["ja"]["tokBrokera"] for v in (a, b, c)], [119990.15, 121000, 121000])
        self.assertEqual([v["osoby"]["ja"]["doklad"] for v in (a, b, c)], [0, 0, 1])
        self.assertEqual(b["rozdily"]["osoby"]["ja"]["tokPoOdvodech"], 1009.85)
        self.assertNotIn("kapital", result["doklady"][1]["vstup"])
        self.assertEqual(a["odvozeno"]["osoby.ja.tokBrokera"], ["ja.tokBrokera.prijato", "ja.tokBrokera.zaplaceno"])
        saved = self.root / "snimek.json"
        self.cli("snimek", "vytvor", path, "--vystup", saved, *self.flow)
        data = json.loads(saved.read_text())
        self.assertEqual(data["udaje"][0]["ja.broker.udalosti.duben.castka"]["radek"], 2)
        self.csv.unlink()
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", saved, "--json"))["shodaVysledku"])

    def test_pending_by_person_and_variant(self):
        self.csv.write_text(self.original.replace("2000;300;25;1", "4002,4;600,4;25;100"))
        path = self.write(self.code + 'tokBrokera = podleVypisu\nosoba eva "Eva"\nzamestnani = 0\n'
                          'varianta A\nvarianta B z A\nja.broker.potvrzeni.A.prijem = 2001\n'
                          'ja.broker.potvrzeni.A.dan = 301')
        a, b = json.loads(self.cli("otazky", path, "--json"))["oddily"]
        self.assertEqual(a["chybi"], [])
        self.assertEqual([(x["pole"], x["moznosti"]) for x in a["otevreneVyklady"]],
                         [("ja.broker.potvrzeni.A.prijem", [2001, 2002]), ("ja.broker.potvrzeni.A.dan", [300, 301])])
        self.assertEqual(b["chybi"], [])
        self.assertNotIn("otevreneVyklady", b)
        views = json.loads(self.cli("vyklady", path, "--json", *self.flow))
        self.assertEqual(views["subjekt"], "ja")
        self.assertEqual([v["hodnota"] for v in views["vetve"]], [37701] * 4)
        for doc in views["doklady"]:
            investor = doc["varianty"][0]["osoby"]["ja"]
            self.assertIn("ja.broker.udalosti.duben.castka", investor["puvodVykladu"])
            fixed = doc["varianty"][1]["osoby"]["ja"]["doklad"]
            self.assertEqual(doc["doklady"][fixed]["broker"]["vstup"]["kapital"]["ostatni"], 42001)
        row, = json.loads(self.cli("spocitej", path, "--json", "--pripravene", *self.flow))["varianty"]
        self.assertEqual((row["nazev"], row["osoby"]["ja"]["tokBrokera"]), ("B", 37701))

    def test_old_purchase_exempt_sale_and_household(self):
        trade = dict(share("2019-08-03", "2026-03-19", 200000.01, 150000),
                     poplatky=dict(tehdy=payment("2019-08-03", 400), letos=payment("2026-03-19", 200.08)),
                     bezPoplatku=False)
        person = dict(sales(stare=trade), tokBrokera="podleVypisu")
        other = dict(sales(stare=share("2026-01-01", "2026-01-15", 10, 90.15)), tokBrokera="podleVypisu")
        people = {k: dict(druh="osoba", nazev=k) for k in ("jan", "eva")}
        people["dum"] = dict(druh="domacnost", nazev="Domov")
        first = dict(jan=person, eva=other, dum=dict(clenove=["jan", "eva"]))
        fees = dict(letos=dict(castka=201.11))
        second = dict(jan=dict(broker=dict(udalosti=dict(stare=dict(poplatky=fees)))))
        result = run_model(dict(druh="propojeny", rok=2026, subjekty=people, varianty=[
            dict(nazev="A", udaje=first), dict(nazev="B", zaklad="A", udaje=second)]), "propojene")
        a, b = result["varianty"]
        self.assertEqual(a["osoby"]["jan"]["tokPoOdvodech"], 199799.93)
        self.assertEqual(a["osoby"]["eva"]["tokPoOdvodech"], -80.15)
        self.assertEqual(a["domacnosti"]["dum"]["tokPoOdvodech"], 199719.78)
        self.assertEqual(b["rozdily"]["domacnosti"]["dum"]["tokPoOdvodech"], -1.03)

    def test_distinct_statements_with_same_totals(self):
        path = self.write(self.code + 'varianta A\nvarianta B z A\nbroker.udalosti.duben.srazka = 200\n'
                          'broker.udalosti.rijen.srazka = 400')
        docs = json.loads(self.cli("ukaz", path, "--json"))["doklady"]
        a, b = docs
        self.assertEqual(a["vstup"], b["vstup"])
        self.assertEqual([d["broker"]["prepocet"]["rijen"]["srazkaKc"] for d in docs], [7500, 10000])

    def test_distinguish_annual_and_other_cash(self):
        path = self.write(self.code + 'tokBrokera = podleVypisu\nvarianta A\nostatni.derivaty.prijmy = 120000\n'
                          'ostatni.derivaty.vydaje = 80000')
        self.cli("over", path, "--ucel", "dan", "--striktni")
        self.assertIn("dalsiTok", self.cli("over", path, *self.flow, error=True))
        code = self.code + 'tokBrokera = podleVypisu\nvarianta A\ndalsiTok.prijato = 120000,05\ndalsiTok.zaplaceno = 80000,17'
        row, = json.loads(self.cli("spocitej", self.write(code), *self.flow, "--json"))["varianty"]
        self.assertEqual(row["osoby"]["ja"]["tokPoOdvodech"], 160999.88)
        path = self.write('rok 2026\nosoba ja Já\nvarianta A\ntokBrokera = podleVypisu')
        self.assertIn("tokBrokera", self.cli("over", path, error=True))

    def test_no_second_dividend_and_no_spouse(self):
        data = compile_document(self.write(self.code + 'varianta A')).data
        inputs = data["varianty"][0]["udaje"]
        shortcut = dict(stat="A", prijem=100000, dan=15000, sazbaSmlouvy=15, zahrnout=True)
        inputs["ja"]["zahranicniDividenda"] = shortcut
        with self.assertRaisesRegex(ValueError, "ja.zahranicniDividenda"):
            run_model(data, "propojene")
        del inputs["ja"]["zahranicniDividenda"]
        data["subjekty"].update(eva=dict(druh="osoba", nazev="Eva"), domov=dict(druh="domacnost", nazev="Domov"))
        inputs["domov"] = dict(clenove=["ja", "eva"], manzele=["ja", "eva"],
                               spoluprace=dict(podnikatel="eva", manzel="ja", podilProcent=20, mesicu=12))
        with self.assertRaisesRegex(ValueError, "ja.broker.*spoluprací"):
            run_model(data, "propojene")

    def test_linked_errors(self):
        for extra, field in [("tok.prijato = 0", "tok"), ("tokBrokera = ano", "tokBrokera"),
                             ("tokBrokera.prijato = 0", "zaplaceno"), ("kapital.ostatni = 0", "kapital.ostatni"),
                             ("zapocetZahranicniDane = []", "zapocetZahranicniDane"),
                             ("broker.udalosti.duben.castka = 0", "Stejné ID")]:
            with self.subTest(extra=extra):
                path = self.write(self.code + extra + "\nvarianta A")
                self.assertIn(field, self.cli("over", path, error=True))
        path = self.write(self.code + 'varianta A\nvarianta B z A\nbroker.udalosti.duben.castka = 900')
        self.csv.write_text(self.original.replace(";300;25;", ";;25;"))
        error = self.cli("over", path, "--varianta", "B", error=True)
        self.assertIn("vypis.csv:2:7", error)
        self.assertIn("ja.broker.udalosti.duben.srazka", error)


class StatementRecipeTests(ScenarioCase):
    def recipe_table(self, table, column):
        """Vyrez CSV z navodu projde stejnym prekladem jako soukromy vypis."""
        recipe = (ROOT / "skills/alenka-dane/references/vypisy.md").read_text(encoding="utf-8")
        snippet, = [body for _, lang, body in blocks(recipe)
                    if lang == "csv" and column in body.partition("\n")[0].split(";")]
        (self.root / "vyrez.csv").write_text(snippet, encoding="utf-8")
        path = self.write(f"verze 1\nrok 2026\nvarianta Výpis\nbroker.{table} = csv vyrez.csv")
        return compile_document(path).data["varianty"][0]["broker"][table]

    def test_dividend_with_return_of_capital(self):
        data = compile_document(EXAMPLES / "rekapitulace.md").data
        before, = run_model(data, parse_float=Decimal)["varianty"]
        totals = data["varianty"][0]["broker"]["mezisoucty"]
        capital = totals.pop("kapital")
        totals.update(self.recipe_table("mezisoucty", "druhy"))
        after, = run_model(data, parse_float=Decimal)["varianty"]
        cash = after["broker"]["hotovost"]
        rows = {r["id"]: r for r in cash["mezisoucty"]}
        self.assertEqual((cash["stav"], len(rows)), ("souhlasi", 13))
        self.assertEqual(rows["vyplaty"], dict(id="vyplaty", ucet="hlavni", mena="EUR",
                                               druhy=["dividenda", "vraceniKapitalu"],
                                               castka=104, vypocteno=104, pocet=2, rozdil=0))
        self.assertEqual(rows["nahrady"]["vypocteno"], 10)
        self.assertEqual(after["broker"]["vstup"], before["broker"]["vstup"])
        self.assertEqual(after["castky"], before["castky"])

        totals["vyplaty"]["castka"] = 103
        with self.assertRaisesRegex(ValueError, r"mezisoucty\.vyplaty\.castka: .*rozdíl 1"):
            run_model(data)
        totals["vyplaty"]["castka"] = 104
        totals["kapital"] = capital
        with self.assertRaisesRegex(ValueError, "opakovaný mezisoučet hlavni EUR vraceniKapitalu"):
            run_model(data)

    def test_purchase_split_across_sales(self):
        parts = self.recipe_table("udalosti", "nakup.castka")
        third, remainder = divmod(10**20, 3)
        self.assertEqual([p["nakup"]["castka"] * 10**20 for p in parts.values()], [third, third, third + remainder])
        trades = {}
        for i, (key, part) in enumerate(parts.items(), 1):
            trade = share("2026-01-02", f"2026-03-0{i}", 1, part["nakup"]["castka"], "EUR", 24)
            trade["prodanaCast"] = part["prodanaCast"]
            trade["nakup"]["castkaKc"] = part["nakup"]["castkaKc"]
            trades[key] = trade
        # Nezavisla rekapitulace uctu vychazi z jedineho nakupu za 1 EUR.
        balance = dict(mena="EUR", pocatek=1, konec=3, prijmy=3, vydaje=1)
        variant = sales(**trades)
        broker = variant["broker"]
        broker.update(zustatky=dict(eur=balance),
                      mezisoucty=dict(nakup=dict(mena="EUR", druh="nakupAkcie", castka=-1)))
        data = dict(rok=2026, varianty=[variant])
        result, = run_model(data, parse_float=Decimal)["varianty"]
        cash = result["broker"]["hotovost"]
        account, = cash["ucty"]
        purchase, = cash["mezisoucty"]
        self.assertEqual((cash["stav"], account["vypocteno"], account["pocet"]), ("souhlasi", 3, 6))
        self.assertEqual((purchase["vypocteno"], purchase["pocet"]), (-1, 3))
        self.assertEqual([s["porizovaciCena"] for s in result["broker"]["vstup"]["ostatni"]["akcie"]], [8, 8, 8])

        balance["pocet"] = 4
        with self.assertRaisesRegex(ValueError, r"zustatky\.eur\.pocet: .*vypočteno 6, výpis 4"):
            run_model(data)
        del balance["pocet"]
        last = trades["prodej3"]["nakup"]
        last["castka"] = trades["prodej1"]["nakup"]["castka"]
        cash = run_model(dict(rok=2026, broker=broker), "kontrakty", parse_float=Decimal)["hotovost"]
        self.assertEqual(cash["stav"], "nesouhlasi")
        self.assertEqual(cash["ucty"][0]["rozdil"], Decimal("1e-20"))
        self.assertEqual(cash["mezisoucty"][0]["rozdil"], Decimal("1e-20"))
        last["castka"] = Decimal("0.333333333333333333333")
        with self.assertRaisesRegex(ValueError, r"prodej3\.nakup\.castka: .*překročit 20"):
            run_model(data)


class StatementTests(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.source = EXAMPLES / "rekapitulace.md"
        self.data = compile_document(self.source).data
        self.broker = self.data["varianty"][0]["broker"]

    def cash(self):
        return run_model(dict(rok=2026, broker=self.broker), "kontrakty", parse_float=Decimal)["hotovost"]

    def test_source_rows(self):
        with (EXAMPLES / "rekapitulace/zdroj.csv").open(newline="", encoding="utf-8") as file:
            source = list(csv.DictReader(file, delimiter=";"))
        audit, = json.loads(self.cli("kontrakty", self.source, "--striktni", "--json"), parse_float=Decimal)["varianty"]
        cash = audit["hotovost"]
        self.assertEqual((cash["stav"], audit["celkem"]), ("souhlasi", 2000))
        rows = [(a["mena"], m) for a in cash["ucty"] for m in a["pohyby"]]
        self.assertEqual(len(rows), len(source))
        self.assertEqual(len(rows), 21)
        # Kazdemu puvodnimu ID odpovida prave jedna bunka, vcetne obou stran storna.
        mapped = {"C04": "udalosti.C04.castka", "C07": "udalosti.C04.srazka", "C19": "kontrakty.C19.castka"}
        expected = [("broker." + mapped.get(r["id"], f"pohyby.{r['id']}.castka"),
                     r["mena"], r["den"], Decimal(r["zmena"])) for r in source]
        self.assertCountEqual([(m["pole"].removeprefix("$."), currency, m["den"], m["castka"])
                               for currency, m in rows], expected)
        for field, *_ in expected:
            self.assertTrue(audit["puvod"][field]["soubor"].endswith(".csv"))
        trades = [r for r in source if r["vazba"] == "O7"]
        self.assertEqual([(r["obchod"], r["den"]) for r in trades], [("2025-12-30", "2026-01-02")] * 2)
        self.assertEqual({a["mena"]: a["vypocteno"] for a in cash["ucty"]},
                         dict(EUR=Decimal("1397.58"), USD=Decimal("258.0000000001"), CHF=Decimal("4.87999999999999999999")))
        totals = {s["id"]: s for s in cash["mezisoucty"]}
        self.assertEqual(len(totals), 14)
        self.assertEqual((totals["dan"]["vypocteno"], totals["dan"]["pocet"]), (-15, 3))
        self.assertEqual(totals["danNahrady"]["vypocteno"], Decimal("-1.5"))
        self.assertTrue(all(s["rozdil"] == 0 for s in totals.values()))
        receipt, = json.loads(self.cli("spocitej", self.source, "--ucel", "dan", "--striktni", "--json"),
                              parse_float=Decimal)["varianty"]
        broker = receipt["broker"]
        self.assertEqual(broker["prepocet"]["C04"], dict(castkaKc=2500, srazkaKc=375))
        self.assertEqual(broker["hotovost"]["mezisoucty"], cash["mezisoucty"])
        self.assertEqual(broker["puvod"]["broker.mezisoucty.dan.castka"]["radek"], 5)

    def test_statement_mistakes(self):
        movements = self.broker["pohyby"]
        # Duplicitni nakup a podruhe prepsana platna srazka z hotovosti.
        for key, price, group in [("C02", 60, "akcie"), ("C05", 15, "dan")]:
            with self.subTest(key=key):
                movements["kopie"] = dict(movements[key], castka=price)
                cash = self.cash()
                self.assertEqual(cash["stav"], "nesouhlasi")
                self.assertEqual([(r["id"], r["rozdil"]) for r in cash["mezisoucty"] if r["rozdil"]],
                                 [(group, -price)])
                del movements["kopie"]
        movements["C12"]["druh"] = "vraceniKapitalu"
        cash = self.cash()
        self.assertTrue(all(a["rozdil"] == 0 for a in cash["ucty"]))
        self.assertEqual({s["id"]: s["rozdil"] for s in cash["mezisoucty"] if s["rozdil"]},
                         {"uroky": Decimal("-0.5"), "kapital": Decimal("0.5")})
        with self.assertRaisesRegex(ValueError, "mezisoucty"):
            run_model(self.data)

    def test_grouped_withholding(self):
        source = EXAMPLES / "srazky.md"
        kinds = ["srazka", "srazkaNahrady", "srazkaUroku"]
        report, = json.loads(self.cli("kontrakty", source, "--striktni", "--json"), parse_float=Decimal)["varianty"]
        cash = report["hotovost"]
        totals = {s["id"]: s for s in cash["mezisoucty"]}
        self.assertEqual(totals["dan"], dict(id="dan", ucet="hlavni", mena="EUR", druhy=kinds,
                                             castka=Decimal("-16.8"), vypocteno=Decimal("-16.8"), rozdil=0, pocet=3))
        self.assertEqual((totals["dividendy"]["vypocteno"], totals["nahrady"]["vypocteno"]), (100, 10))
        self.assertEqual((cash["ucty"][0]["pocet"], cash["ucty"][0]["vypocteno"]), (6, Decimal("95.2")))
        self.assertIn(" + ".join(kinds), self.cli("kontrakty", source, "--striktni"))
        row, = json.loads(self.cli("spocitej", source, "--striktni", "--json"), parse_float=Decimal)["varianty"]
        self.assertEqual(row["broker"]["hotovost"]["mezisoucty"], cash["mezisoucty"])
        place = row["broker"]["puvod"]["broker.mezisoucty.dan.druhy"]
        self.assertEqual((place["radek"], place["sloupec"]), (4, 4))
        data = compile_document(source).data
        broker = data["varianty"][0]["broker"]
        del broker["mezisoucty"]
        self.assertEqual(run_model(data, "--json", parse_float=Decimal)["varianty"][0]["castky"], row["castky"])
        del broker["posouzeni"]["srazkaUroku"]
        with self.assertRaisesRegex(ValueError, "posouzeni.srazkaUroku"):
            run_model(data)

    def test_grouped_refund_and_precision(self):
        totals = self.broker["mezisoucty"]
        del totals["danNahrady"]
        totals["dan"] = dict(mena="EUR", druhy=["srazkaNahrady", "srazka", "srazkaUroku"], castka=Decimal("-16.5"))
        # C05 a C06 se rusi. Obe platby patri do poctu, srazka z uroku na vypisu neni.
        cash = self.cash()
        group, = [r for r in cash["mezisoucty"] if "druhy" in r]
        self.assertEqual((cash["stav"], group["pocet"], group["vypocteno"]), ("souhlasi", 4, Decimal("-16.5")))
        totals["dan"]["castka"] = Decimal("-16.50000000000000000001")
        cash = self.cash()
        self.assertTrue(all(a["rozdil"] == 0 for a in cash["ucty"]))
        self.assertEqual([r["rozdil"] for r in cash["mezisoucty"] if r["rozdil"]], [Decimal("1e-20")])
        self.assertIn("srazkaNahrady + srazka + srazkaUroku", cash["chyby"][0])
        with self.assertRaisesRegex(ValueError, "mezisoucty.dan.castka"):
            run_model(self.data)

    def test_subtotal_selection(self):
        totals = self.broker["mezisoucty"]
        for fields, reason in [
                ({}, "právě jedno"), (dict(druh="srazka", druhy=["urok"]), "právě jedno"),
                (dict(druhy=[]), "neprázdný"), (dict(druhy="srazka"), "seznam"),
                (dict(druhy=["srazka", 1]), r"druhy\[1\]"), (dict(druhy=["chyba"]), "neznámý"),
                (dict(druhy=["srazka", "srazka"]), "opakovaný"),
                (dict(druhy=["srazka", "srazkaNahrady"]), "opakovaný")]:
            with self.subTest(fields=fields), self.assertRaisesRegex(ValueError, reason):
                totals["dan"] = dict(mena="EUR", castka=0, **fields)
                self.cash()

    def test_fee_is_not_an_exchange_leg(self):
        movements = self.broker["pohyby"]
        movements["C18"]["castka"] = Decimal("0.12")
        cash = self.cash()
        self.assertEqual(next(r for r in cash["mezisoucty"] if r["id"] == "naklad")["rozdil"], Decimal("1e-20"))
        movements["C18"]["par"] = "chybi"
        with self.assertRaisesRegex(ValueError, "chybí směna"):
            self.cash()
        movements["C18"]["par"] = "fx"
        del movements["C16"]
        with self.assertRaisesRegex(ValueError, "oba pohyby"):
            self.cash()

    def test_december_trade_paid_in_january(self):
        events = self.broker["kontrakty"]
        events["C19"].update(obchod="2025-12-30", narok="2025-12-30", den="2026-01-02", vyporadani="2026-01-02")
        for year, income, count in [(2025, 0, 0), (2026, 100, 1)]:
            with self.subTest(year=year):
                broker = dict(metodaKurzu="denni", uplnyPocatek=True, kontrakty=events,
                              konecnePozice=dict(callA=dict(mnozstvi=1, doklad=f"Prosinec {year}")),
                              zustatky=dict(z=dict(mena="USD", pocatek=0, konec=income, pocet=count)))
                audit = run_model(dict(rok=year, broker=broker), "kontrakty")
                self.assertEqual(audit["pozice"][0]["zbyvaNaKonciRoku"], 1)
                self.assertEqual(audit["hotovost"]["stav"], "souhlasi")
                self.assertEqual(audit["celkem"], income * 20)


class CashTests(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.source = EXAMPLES / "hotovost.md"
        self.data = compile_document(self.source).data
        self.broker = self.data["varianty"][0]["broker"]

    def inspect(self):
        return run_model(dict(rok=2026, broker=self.broker), "kontrakty")

    def test_interim_positions(self):
        events = (EXAMPLES / "kontrakty/otevrene.csv").read_text()
        (self.root / "udalosti.csv").write_text(events)
        code = """broker.metodaKurzu = denni
broker.uplnyPocatek = ano
broker.vypisDo = 30.11.2026
broker.kontrakty = csv udalosti.csv
broker.konecnePozice.rijen.mnozstvi = 2
broker.konecnePozice.rijen.doklad = "Listopadový výpis"
broker.zustatky.usd.mena = USD
broker.zustatky.usd.pocatek = 5000
broker.zustatky.usd.konec = 8600"""
        path = self.write("rok 2026\nvarianta Listopad\n" + code)
        report, = json.loads(self.cli("kontrakty", path, "--striktni", "--json"))["varianty"]
        self.assertTrue(report["prubezny"])
        self.assertEqual((report["vypisDo"], report["dilciTok"], report["celkem"]), ("2026-11-30", 72000, None))
        self.assertEqual(report["vyklady"], [])
        self.assertEqual(report["hotovost"]["stav"], "souhlasi")
        position = report["pozice"][1]
        self.assertNotIn("zbyvaNaKonciRoku", position)
        self.assertEqual(position["zbyvaKVypisu"], 2)
        text = self.cli("kontrakty", path)
        self.assertIn("k 2026-11-30 zbývá 2", text)
        self.assertNotIn("31. 12.", text)
        for cmd in ("spocitej", "over", "vyklady"):
            self.assertIn("průběžný výpis", self.cli(cmd, path, "--striktni", error=True))
        partial = json.loads(self.cli("vyklady", path, "--json"))
        self.assertEqual(partial["doklady"], [])
        self.assertFalse(partial["kontrola"]["uplne"])
        self.assertEqual(partial["neuplneKontrakty"][0]["vypisDo"], "2026-11-30")
        saved = self.root / "stav.json"
        self.cli("snimek", "vytvor", path, "--vyklady", "--vystup", saved)
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", saved, "--json"))["shodaVysledku"])
        # Listopadovy stav nedoklada prevod dvou kusu do dalsiho roku.
        series = self.write("roky\nrok 2026\n" + code + "\nrok 2027\nzamestnani = 600000", "roky.md")
        audit, = json.loads(self.cli("kontrakty", series, "--striktni", "--json"))["varianty"]
        self.assertEqual(audit["vypisDo"], "2026-11-30")
        self.assertIn("průběžný výpis", self.cli("roky", series, error=True))
        self.broker = compile_document(path).data["varianty"][0]["broker"]
        del self.broker["konecnePozice"]
        self.assertIn("k 2026-11-30", self.inspect()["vynechane"][0]["duvod"])
        del self.broker["zustatky"]
        self.broker["vypisDo"] = "2026-10-13"
        self.assertIn("po konci výpisu", self.inspect()["vynechane"][0]["duvod"])

    def test_statement_period(self):
        original = run_model(self.data)["varianty"][0]["castky"]
        self.broker["vypisDo"] = "2026-12-31"
        self.assertFalse(self.inspect()["prubezny"])
        self.assertEqual(run_model(self.data)["varianty"][0]["castky"], original)
        for day in ("2025-12-31", "2026-02-29", "2026-1-1", None):
            self.broker["vypisDo"] = day
            with self.assertRaisesRegex(ValueError, "vypisDo"):
                self.inspect()
        self.broker["vypisDo"] = "2026-01-01"
        with self.assertRaisesRegex(ValueError, "po konci výpisu"):
            self.inspect()
        balance = dict(mena="EUR", pocatek=20, konec=10)
        payment = dict(den="2026-06-30", mena="EUR", castka=10, smer="vydaj", druh="vyber", doklad="P")
        self.broker = dict(metodaKurzu="denni", vypisDo="2026-06-30", zustatky=dict(z=balance), pohyby=dict(p=payment))
        self.assertEqual(self.inspect()["hotovost"]["stav"], "souhlasi")
        plan = dict(druh="propojeny", rok=2026, subjekty=dict(ja=dict(druh="osoba", nazev="Já")),
                    varianty=[dict(nazev="Výpis", udaje=dict(ja=dict(broker=self.broker)))])
        with self.assertRaisesRegex(ValueError, "průběžný výpis"):
            run_model(plan, "propojene")
        payment["den"] = "2026-07-01"
        with self.assertRaisesRegex(ValueError, "po konci výpisu"):
            self.inspect()

    def test_group_review_and_row_override(self):
        baseline = run_model(self.data)["varianty"][0]["castky"]
        deposit = dict(den="2026-03-26", mena="EUR", castka=2, smer="prijem", druh="urok")
        self.broker["pohyby"] = dict(a=dict(deposit, doklad="A"), b=dict(deposit, doklad="B"),
                                     c=dict(deposit, doklad="C", posouzeni="Výjimka C"))
        self.broker["zustatky"]["eura"].update(konec=5006, prijmy=4806, pocet=6)
        report = self.inspect()
        self.assertIsNone(report["celkem"])
        issue, = report["hotovost"]["kPosouzeni"]
        self.assertIn("posouzeni.urok", issue)
        self.assertTrue(issue.endswith("a, b"))
        with self.assertRaisesRegex(ValueError, "posouzeni.urok"):
            run_model(self.data)
        self.broker["posouzeni"] = dict(urok="Doloženo v soupisu U")
        result = run_model(self.data)["varianty"][0]
        self.assertEqual(result["castky"], baseline)
        rows = result["broker"]["hotovost"]["ucty"][0]["pohyby"]
        applied = {r["doklad"]: (r["posouzeni"], r["zdrojPosouzeni"].split(".broker.")[1])
                   for r in rows if "posouzeni" in r}
        self.assertEqual(applied, {"A": ("Doloženo v soupisu U", "posouzeni.urok"),
                                   "B": ("Doloženo v soupisu U", "posouzeni.urok"),
                                   "C": ("Výjimka C", "pohyby.c.posouzeni")})
        self.broker["pohyby"]["a"]["druh"] = "ostatni"
        with self.assertRaisesRegex(ValueError, "pohyby.a.posouzeni"):
            run_model(self.data)
        for reviews in (dict(ostatni="Vše"), dict(vklad="Vše"), dict(urok="?"), dict(urok=" ")):
            self.broker["posouzeni"] = reviews
            with self.assertRaisesRegex(ValueError, "posouzeni"):
                self.inspect()

    def test_subtotals_are_independent(self):
        self.broker["mezisoucty"] = dict(cena=dict(mena="EUR", druh="kontrakt", castka=4004),
                                         naklad=dict(mena="EUR", druh="poplatek", castka=-4))
        report = self.inspect()["hotovost"]
        self.assertEqual([(r["vypocteno"], r["pocet"]) for r in report["mezisoucty"]], [(4004, 2), (-4, 1)])
        self.assertEqual(report["stav"], "souhlasi")
        # Chybne prirazena cast poplatku nezmeni stav, hrube obraty ani pocty.
        purchase = self.broker["kontrakty"]["koupe"]
        purchase["castka"] += 1
        purchase["nakladyKontraktu"]["naklad"]["castka"] -= 1
        audit = self.inspect()
        self.assertIsNone(audit["celkem"])
        cash = audit["hotovost"]
        self.assertEqual(cash["stav"], "nesouhlasi")
        self.assertTrue(all(a["rozdil"] == 0 for a in cash["ucty"]))
        self.assertEqual([r["rozdil"] for r in cash["mezisoucty"]], [-1, 1])
        self.assertEqual(len(cash["chyby"]), 2)
        with self.assertRaisesRegex(ValueError, "mezisoucty.cena.castka"):
            run_model(self.data)
        for field, value, reason in [("ucet", "hlavni", "opakovaný"), ("mena", "USD", "chybí zůstatek"),
                                     ("druh", "chyba", "neznámý"), ("castka", Decimal("1e-21"), "překročit 20")]:
            with self.subTest(field=field):
                group = self.broker["mezisoucty"]
                group["dalsi"] = {**group["cena"], field: value}
                if field == "castka":
                    group["dalsi"]["druh"] = "urok"
                with self.assertRaisesRegex(ValueError, reason):
                    self.inspect()

    def test_subtotals_per_account_and_year(self):
        (self.root / "m.csv").write_text("id;ucet;mena;druh;castka\nprvni;a;EUR;urok;1\n"
                                         "druhy;b;EUR;urok;-1\nnula;b;EUR;poplatek;0\n")
        (self.root / "p.csv").write_text("id;ucet;den;mena;castka;smer;druh;doklad\n"
                                         "p;a;2026-01-03;EUR;1;prijem;urok;A\nq;b;2026-01-03;EUR;1;vydaj;urok;B\n")
        code = ("zamestnani = 589000\nbroker.metodaKurzu = denni\nbroker.posouzeni.urok = \"Soupis U\"\n"
                "broker.zustatky = {\"a\":{\"ucet\":\"a\",\"mena\":\"EUR\",\"pocatek\":0,\"konec\":1},"
                "\"b\":{\"ucet\":\"b\",\"mena\":\"EUR\",\"pocatek\":2,\"konec\":1}}\n"
                "broker.mezisoucty = csv m.csv\nbroker.pohyby = csv p.csv")
        series = self.write("roky\nrok 2026\n" + code + "\nrok 2027 z 2026")
        first, second = json.loads(self.cli("roky", series, "--json"))["roky"]
        self.assertEqual([r["pocet"] for r in first["broker"]["hotovost"]["mezisoucty"]], [1, 0, 1])
        self.assertNotIn("broker", second)
        derived = self.write("rok 2026\nvarianta A\n" + code + "\nvarianta B z A\nbroker.mezisoucty.prvni.castka = 0")
        self.cli("kontrakty", derived, "--varianta", "A", "--striktni")
        for command in ("kontrakty", "spocitej"):
            self.assertIn("a EUR urok", self.cli(command, derived, "--varianta", "B", "--striktni", error=True))

    def test_grouped_subtotals_in_markdown(self):
        path = self.write("""rok 2026
varianta Výpis
    broker.metodaKurzu = denni
    broker.zustatky.eur = {"mena":"EUR","pocatek":0,"konec":1}
    broker.zustatky.usd = {"mena":"USD","pocatek":0,"konec":0}
    broker.zustatky.jiny = {"ucet":"jiny","mena":"EUR","pocatek":0,"konec":0}
    broker.pohyby.a = {"den":"2026-02-01","mena":"EUR","smer":"prijem","castka":1,"druh":"vklad","doklad":"A"}
    broker.mezisoucty.a:
        mena = EUR
        druhy: vklad vyber
        castka = 1
    broker.mezisoucty.b = {"mena":"USD","druhy":["vklad","vyber"],"castka":0}
    broker.mezisoucty.c = {"ucet":"jiny","mena":"EUR","druhy":["vklad","vyber"],"castka":0}
varianta Chyba z Výpis
    broker.mezisoucty.a.castka = 2""")
        cmd = ("kontrakty", path)
        data, = json.loads(self.cli(*cmd, "--varianta", "Výpis", "--striktni", "--json"))["varianty"]
        self.assertEqual([r["pocet"] for r in data["hotovost"]["mezisoucty"]], [1, 0, 0])
        self.assertIn("hlavni EUR vklad + vyber", self.cli(*cmd, "--varianta", "Chyba", "--striktni", error=True))

    def test_multiple_statement_errors(self):
        for header, prefix in [("rok 2026\nvarianta A", "$.varianty[0]"), ("roky\nrok 2025\nrok 2026", "roky[1]")]:
            for group in ("broker", "investicniVypis"):
                with self.subTest(prefix=prefix, group=group):
                    path = self.write(header + f"\n{group}.zustatky = {{}}\n{group}.preklepA = 1\n{group}.preklepB = 2")
                    issues = json.loads(self.cli("kontrakty", path, "--json", error=True))["chyby"]
                    self.assertEqual(len(issues), 2)
                    for i, issue in enumerate(issues):
                        key = ("preklepA", "preklepB")[i]
                        self.assertEqual(issue["pole"], f"{prefix}.broker.{key}")
                        self.assertEqual(issue["radek"], len(header.splitlines()) + 5 + i)
                        self.assertEqual(issue.get("zadano"), None if group == "broker" else f"{group}.{key}")
        event = "investicniVypis.kontrakty.radek"
        path = self.write("rok 2026\nvarianta A\ninvesticniVypis.metodaKurzu = jednotny\n"
                          f"{event}.kontrakt = future\n{event}.preklepA = 1\n{event}.preklepB = 2")
        issues = json.loads(self.cli("kontrakty", path, "--striktni", "--json", error=True))["chyby"]
        self.assertEqual([(i["zadano"], i["radek"]) for i in issues], [(event + ".preklepA", 8), (event + ".preklepB", 9)])

    def test_contract_issues_point_to_csv_cells(self):
        table = self.root / "soucty.csv"
        header = "id;mena;druhy;castka\n"
        code = ('broker.metodaKurzu = denni\nbroker.zustatky.eur = {"mena":"EUR","pocatek":0,"konec":0}\n'
                'broker.mezisoucty = csv soucty.csv')
        # Prvni varianta ci rok nema vypis, index vysledku tedy neni indexem vstupu.
        for start, prefix in [
                ("rok 2026\nvarianta A\nzamestnani = 120000\nvarianta B\n", "$.varianty[1]"),
                ("roky\nrok 2025\nzamestnani = 120000\nrok 2026\n", "roky[1]"),
                ("rok 2026\nosoba ja Já\nvarianta B\n", "$.varianty[0].udaje.ja")]:
            path = self.write(start + code)
            for kind, field, column in [("chyba", "druhy[1]", 3), ("srazkaUroku", "castka", 4)]:
                with self.subTest(prefix=prefix, field=field):
                    table.write_text(header + f"dan;EUR;srazka {kind};-1\n")
                    error, = json.loads(self.cli("kontrakty", path, "--striktni", "--json", error=True))["chyby"]
                    self.assertEqual(error["pole"], f"{prefix}.broker.mezisoucty.dan.{field}")
                    self.assertEqual((error["soubor"], error["radek"], error["sloupec"]), ("soucty.csv", 2, column))

    def test_csv_precision_through_receipts_and_snapshot(self):
        # Vice nez 28 platnych cislic. Rozdil jedne platby nesmi zaniknout ani u velkeho zustatku.
        start = Decimal("-999999999.12345678901234567892")
        end = Decimal("-999999999.12345678901234567891")
        step = Decimal("1e-20")
        balances = self.root / "z.csv"
        balances.write_text("id;mena;pocatek;konec;prijmy;vydaje;pocet\n"
                            f"eur;EUR;{start};{end};0.00000000000000000001;0;1\n")
        (self.root / "p.csv").write_text("id;den;mena;castka;smer;druh;doklad\n"
                                         "a;2026-01-03;EUR;0,000000000000000000010;prijem;vklad;Vklad\n")
        code = ("zamestnani = 589000\nbroker.metodaKurzu = denni\nbroker.overitHotovost = ano\n"
                "broker.zustatky = csv z.csv\nbroker.pohyby = csv p.csv")
        path = self.write("rok 2026\nvarianta Test\n" + code)
        audit = json.loads(self.cli("kontrakty", path, "--striktni", "--json"), parse_float=Decimal)["varianty"][0]
        cash = audit["hotovost"]
        row, = cash["ucty"]
        self.assertEqual((row["pocatek"], row["prijmy"], row["konec"], row["vypocteno"]), (start, step, end, end))
        self.assertEqual(row["pohyby"][0]["castka"], step)
        self.assertIn(" + 0.00000000000000000001 ", self.cli("kontrakty", path))
        data = compile_document(path).data
        annual = json.loads(self.cli("spocitej", path, "--json"), parse_float=Decimal)
        direct = run_model(data, "--json", parse_float=Decimal)
        series = self.write("roky\nrok 2026\n" + code + "\nrok 2027 z 2026", "roky.md")
        years = json.loads(self.cli("roky", series, "--json"), parse_float=Decimal)
        saved = self.root / "snimek.json"
        self.cli("snimek", "vytvor", path, "--ucel", "dan", "--vystup", saved)
        snapshot = json.loads(saved.read_text(), parse_float=Decimal)["vysledek"]["doklady"][0]
        expected = annual["varianty"][0]["broker"]["hotovost"]
        self.assertEqual(expected["ucty"][0]["vypocteno"], end)
        for record in (direct["varianty"][0], years["roky"][0], snapshot["varianty"][0]):
            self.assertEqual(record["broker"]["hotovost"], expected)
        balances.write_text(balances.read_text().replace(str(end), str(start)))
        self.assertIn("rozdíl 0.00000000000000000001", self.cli("kontrakty", path, "--striktni", error=True))
        replay = json.loads(self.cli("snimek", "porovnej", saved, "--json"))
        self.assertTrue(replay["shodaVstupu"] and replay["shodaVysledku"])

    def test_last_decimal_place(self):
        fee = self.broker["kontrakty"]["koupe"]["nakladyKontraktu"]["naklad"]
        fee["castka"] = Decimal("4.00000000000000000001")
        cash = run_model(dict(rok=2026, broker=self.broker), "kontrakty", parse_float=Decimal)["hotovost"]
        self.assertEqual(cash["stav"], "nesouhlasi")
        self.assertEqual(cash["ucty"][0]["rozdil"], Decimal("-1e-20"))
        self.assertEqual(len(cash["chyby"]), 2)
        with self.assertRaisesRegex(ValueError, r"zustatky.eura.konec.*rozdíl -0\.00000000000000000001"):
            run_model(self.data)
        balance = self.broker["zustatky"]["eura"]
        balance.update(vydaje=Decimal("800.00000000000000000001"), konec=Decimal("4999.99999999999999999999"))
        with self.assertRaisesRegex(ValueError, "castkaKc"):
            run_model(self.data)
        fee["castkaKc"] = 100
        self.assertEqual(self.inspect()["celkem"], 60000)
        self.assertEqual(run_model(self.data)["varianty"][0]["broker"]["hotovost"]["stav"], "souhlasi")
        for key in ("pocatek", "konec", "prijmy", "vydaje"):
            with self.subTest(key=key):
                before = balance[key]
                balance[key] = Decimal("1e-21")
                with self.assertRaisesRegex(ValueError, key + ".*překročit 20"):
                    self.inspect()
                balance[key] = before

    def test_synthetic_statement(self):
        # Jen smysleny priklad pro navod. Kontrolni stavy nepocitame z obchodu.
        statement = ET.parse(EXAMPLES / "kontrakty/vypis.xml").getroot()
        self.assertEqual(statement.get("format"), "fictional-1")
        self.assertEqual(int(statement.get("year")), self.data["rok"])
        balances = {s["mena"]: s for s in self.broker["zustatky"].values()}
        self.assertEqual(set(balances), {r.get("currency") for r in statement.findall("cash")})
        for r in statement.findall("cash"):
            currency = r.get("currency")
            self.assertEqual(balances[currency], dict(mena=currency, pocatek=int(r.get("opening")),
                konec=int(r.get("closing")), prijmy=int(r.get("credits")), vydaje=int(r.get("debits")),
                pocet=int(r.get("entries"))))
        events = self.broker["kontrakty"]
        kinds = {"BUY_OPEN": ("koupe", "otevreni"), "TRANSFER": ("prodej", "prevod"),
                 "OPEN": ("start", "otevreni"), "DAILY": ("den", "denni"), "FINAL": ("konec", "konecne")}
        seen = []
        for group in statement.findall("position"):
            name = {"A": "opce", "B": "index"}[group.get("code")]
            currency = group.get("currency")
            for entry in group.findall("event"):
                key, action = kinds[entry.get("kind")]
                seen.append(key)
                row = events[key]
                self.assertEqual((row["kontrakt"], row["plneni"], row["pravidla"]),
                                 (name, action, "Doklad " + entry.get("ref")))
                self.assertEqual((row["nastroj"], row["mnozstvi"]), (group.get("instrument"), int(group.get("contracts"))))
                self.assertEqual((row["obchod"], row["den"]), (entry.get("trade"), entry.get("settled")))
                self.assertEqual((row["narok"], row["vyporadani"]), (row["obchod"], row["den"]))
                self.assertEqual((row["kurz"], row["jednotek"]), ({"EUR": 25, "CZK": 1}[currency], 1))
                sign = {"prijem": 1, "vydaj": -1, "zadny": 0}[row["smer"]]
                self.assertEqual((row["mena"], sign * row["castka"]), (currency, int(entry.get("gross"))))
                self.assertEqual(row["bezPoplatku"], entry.get("fee") == "0")
                fees = row.get("nakladyKontraktu", {}).values()
                self.assertEqual(sum(f["castka"] for f in fees), -int(entry.get("fee")))
                for fee in fees:
                    self.assertEqual((fee["den"], fee["mena"]), (row["den"], currency))
        self.assertCountEqual(seen, events)
        self.assertEqual(self.inspect()["celkem"], 60000)

    def test_missing_movements(self):
        report, = json.loads(self.cli("kontrakty", self.source, "--striktni", "--json"))["varianty"]
        cash = report["hotovost"]
        self.assertEqual(cash["stav"], "souhlasi")
        self.assertEqual({a["mena"]: a["vypocteno"] for a in cash["ucty"]}, dict(CZK=160000, EUR=5000))
        self.assertEqual(report["puvod"]["broker.zustatky.eura.konec"]["radek"], 3)
        events = self.broker["kontrakty"]
        for missing, currency, delta in [(("den",), "CZK", -60000), (("koupe", "prodej"), "EUR", -4000),
                                         (("prodej",), "EUR", -4800)]:
            with self.subTest(missing=missing):
                self.broker["kontrakty"] = {k: v for k, v in events.items() if k not in missing}
                failed = self.inspect()
                self.assertIsNone(failed["celkem"])
                self.assertEqual(failed["hotovost"]["stav"], "nesouhlasi")
                row, = [a for a in failed["hotovost"]["ucty"] if a["mena"] == currency]
                self.assertEqual(row["rozdil"], delta)
                with self.assertRaisesRegex(ValueError, "zustatky"):
                    run_model(self.data)
        self.broker["kontrakty"] = events
        del events["koupe"]["nakladyKontraktu"]
        self.assertEqual(self.inspect()["hotovost"]["ucty"][0]["rozdil"], 4)

    def test_inheritance(self):
        import shutil
        shutil.copytree(EXAMPLES / "kontrakty", self.root / "kontrakty")
        path = self.root / "kontrola.md"
        path.write_text(self.source.read_text().replace('\n```\n', '\nvarianta Chyba z Kontrola\n'
                        '    odeber broker.kontrakty.den\n```\n'))
        for command in ["kontrakty", "spocitej", "vyklady"]:
            error = self.cli(command, path, "--striktni", "--varianta", "Chyba", error=True)
            self.assertIn("rozdíl -60000", error)
        self.cli("vyklady", path, "--obe-korekce", "--ucel", "dan", "--varianta", "Kontrola", "--striktni")
        dest = self.root / "snimek.json"
        self.cli("snimek", "vytvor", path, "--varianta", "Kontrola", "--ucel", "dan", "--vystup", dest)
        cash = json.loads(dest.read_text())["vysledek"]["doklady"][0]["varianty"][0]["broker"]["hotovost"]
        self.assertEqual(cash["stav"], "souhlasi")

    def test_fee_currency_and_duplicate(self):
        fee = self.broker["kontrakty"]["koupe"]["nakladyKontraktu"]["naklad"]
        fee.update(mena="USD", kurz=20, castka=5)
        self.assertIn("USD", self.inspect()["hotovost"]["chyby"][-1])
        states = self.broker["zustatky"]
        states["dolary"] = dict(mena="USD", pocatek=10, konec=5, pocet=1, prijmy=0, vydaje=5)
        states["eura"].update(konec=5004, pocet=2, vydaje=796)
        self.assertEqual(self.inspect()["hotovost"]["stav"], "souhlasi")
        self.broker["kontrakty"]["znovu"] = dict(self.broker["kontrakty"]["den"])
        audit = self.inspect()
        self.assertIn("Duplicitní", audit["vynechane"][0]["duvod"])
        self.assertEqual({a["mena"]: a["rozdil"] for a in audit["hotovost"]["ucty"]},
                         dict(CZK=60000, EUR=0, USD=0))

    def test_own_accounts(self):
        # Vyber a vklad se navzajem zrusi jen v osobnim toku. Kazdy ucet musi sedet samostatne.
        movement = dict(den="2026-03-26", mena="CZK", castka=1000, doklad="Převod")
        self.broker = dict(metodaKurzu="denni", zustatky=dict(
            a=dict(ucet="prvni", mena="CZK", pocatek=1500, konec=500),
            b=dict(ucet="druhy", mena="CZK", pocatek=0, konec=1000)), pohyby=dict(
            ven=dict(movement, ucet="prvni", druh="vyber", smer="vydaj"),
            sem=dict(movement, ucet="druhy", druh="vklad", smer="prijem")))
        self.assertEqual(self.inspect()["hotovost"]["stav"], "souhlasi")
        person = dict(broker=self.broker, tokBrokera="podleVypisu")
        plan = dict(druh="propojeny", rok=2026, subjekty=dict(ja=dict(druh="osoba", nazev="Já")),
                    varianty=[dict(nazev="Výpis", udaje=dict(ja=person))])
        with self.assertRaisesRegex(ValueError, "tokBrokera"):
            run_model(plan, "propojene")
        person["tokBrokera"] = dict(prijato=1000, zaplaceno=1000)
        result = run_model(plan, "propojene")
        self.assertEqual(result["varianty"][0]["osoby"]["ja"]["tokBrokera"], 0)
        self.broker["pohyby"]["sem"]["ucet"] = "prvni"
        self.assertEqual({a["ucet"]: a["rozdil"] for a in self.inspect()["hotovost"]["ucty"]},
                         dict(prvni=1000, druhy=-1000))
        with self.assertRaisesRegex(ValueError, "zustatky"):
            run_model(plan, "propojene")

    def test_both_sides(self):
        self.broker["zustatky"]["dalsi"] = dict(ucet="druhy", mena="EUR", pocatek=-5, konec=-5, pocet=2,
                                                 prijmy=100.000001, vydaje=100.000001)
        line = dict(den="2026-03-03", mena="EUR", castka=100.000001, ucet="druhy", doklad="Platba")
        self.broker["pohyby"] = dict(a=dict(line, druh="vklad", smer="prijem"),
                                      b=dict(line, druh="vyber", smer="vydaj"))
        row = self.inspect()["hotovost"]["ucty"][0]
        self.assertEqual((row["prijmy"], row["vydaje"], row["rozdil"]), (100.000001, 100.000001, 0))
        del self.broker["pohyby"]
        self.assertEqual(len(self.inspect()["hotovost"]["chyby"]), 3)
        del self.broker["zustatky"]["dalsi"]
        self.broker["kontrakty"]["den"]["ucet"] = "druhy"
        self.assertIn("chybí zůstatek", self.inspect()["hotovost"]["chyby"][-1])
        del self.broker["zustatky"]
        with self.assertRaisesRegex(ValueError, "zustatky"):
            self.inspect()

    def test_other_payments(self):
        self.broker = sales(sale=share("2025-01-03", "2026-05-04", 5000, 4000))["broker"]
        self.broker.update(zaklad="obecny", zustatky=dict(
            eur=dict(mena="EUR", pocatek=0, konec=10), czk=dict(mena="CZK", pocatek=30, konec=4780)))
        self.broker["udalosti"]["div"] = dict(payment("2026-03-03", 10, "EUR", 25), druh="dividenda",
                                                statZdroje="A", srazka=2, prostyZapocet=True, sazbaSmlouvy=20)
        fx = dict(den="2026-03-05", druh="smena", par="x", doklad="Směna")
        self.broker["pohyby"] = dict(a=dict(fx, mena="CZK", castka=250, smer="vydaj"))
        with self.assertRaisesRegex(ValueError, "oba pohyby"):
            self.inspect()
        self.broker["pohyby"].update(b=dict(fx, mena="EUR", castka=10, smer="prijem"),
                                     c=dict(druh="ostatni", den="2026-04-04", doklad="Nákup", mena="EUR",
                                            castka=8, smer="vydaj"))
        cash = self.inspect()["hotovost"]
        self.assertEqual(cash["stav"], "souhlasi")
        self.assertTrue(cash["kPosouzeni"])
        annual = dict(rok=2026, varianty=[dict(broker=self.broker)])
        with self.assertRaisesRegex(ValueError, "posouzeni"):
            run_model(annual)
        self.broker["pohyby"]["c"]["posouzeni"] = "Nákup dosud držených akcií"
        self.assertEqual(run_model(annual)["varianty"][0]["broker"]["hotovost"]["stav"], "souhlasi")


if __name__ == "__main__":
    unittest.main()
