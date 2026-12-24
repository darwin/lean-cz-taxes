"""Dan z nemovitych veci od rozdeleni na listy po vypis scenare."""

from decimal import Decimal
import json
import unittest

from fixtures import ROOT
from fixtures.scenario import ScenarioCase

from model_cli import run_model


TOWN = {"id": "obec", "koeficientObce": 2.5, "cenaPudy": 8.37}


def item(name, kind, **fields):
    return {"id": name, "uzemi": "obec", "druh": kind, **fields}


def flat(name="byt", area=80, **fields):
    return item(name, "byt", podlahovaPlocha=area, podilNaPozemku=True, **fields)


def house(name="dum", area=120, **fields):
    return item(name, "obytnyDum", zastavenaPlocha=area, **fields)


def field(name="pole", kind="ornaPuda", area=1000, **fields):
    return item(name, kind, vymera=area, **fields)


def tax(year=2026, areas=(TOWN,), **tables):
    return run_model({"rok": year, "uzemi": list(areas), **tables}, "nemovitosti", parse_float=Decimal)


def groups(result):
    return [(sheet["pismeno"], sheet["nemovitosti"]) for sheet in result["listy"]]


class SheetTests(unittest.TestCase):
    def test_shared_sheet(self):
        """Stejne nemovitosti patri na spolecny list, ktery se zaokrouhluje jen jednou."""
        areas = (37.3, 62.45, 41.1)
        together = tax(jednotky=[flat(f"b{i}", a) for i, a in enumerate(areas)])
        apart = sum(tax(jednotky=[flat(area=a)])["celkem"] for a in areas)
        self.assertEqual(groups(together), [("R", ["b0", "b1", "b2"])])
        self.assertLess(together["celkem"], apart)

    def test_share_minimum(self):
        """Kdo priznava podil, plati u kazdeho uradu aspon 90 Kc zvlast za pozemky a zvlast za stavby."""
        third = {"citatel": 1, "jmenovatel": 3}
        shared, own = field(podil=third), field(podil=None)
        del own["podil"]
        result = tax(pozemky=[shared], jednotky=[flat()])
        self.assertEqual(([s["dan"] for s in result["listy"]], result["pozemky"], result["celkem"]), ([38, 858], 90, 948))
        self.assertEqual(result["kraje"][0]["nejnizsiDan"], ["pozemky"])
        result = tax(pozemky=[own])
        self.assertEqual((result["celkem"], result["kraje"][0]["nejnizsiDan"]), (113, []))
        exempt = {"pismeno": "k"}
        self.assertEqual(tax(pozemky=[dict(shared, osvobozeni=exempt)])["celkem"], 0)
        self.assertEqual(tax(pozemky=[dict(shared, osvobozeni=dict(exempt, vymera=990))])["celkem"], 90)
        self.assertEqual(tax(pozemky=[dict(shared, osvobozeni=exempt), dict(own, id="zahon", vymera=20)])["celkem"], 3)
        areas = [dict(TOWN, kraj="Brno"), dict(TOWN, id="jinde", kraj="Praha")]
        result = tax(areas=areas, pozemky=[shared, dict(shared, id="druhe", uzemi="jinde")])
        self.assertEqual(([part["celkem"] for part in result["kraje"]], result["celkem"]), ([90, 90], 180))

    def test_order(self):
        rows = [flat("a", 37.3), item("g", "garaz", podlahovaPlocha=18.2, podilNaPozemku=True), flat("b", 62.45)]
        first, second = tax(jednotky=rows), tax(jednotky=rows[::-1])
        self.assertEqual(first["celkem"], second["celkem"])
        self.assertEqual(sorted(s["dan"] for s in first["listy"]), sorted(s["dan"] for s in second["listy"]))

    def test_split_reasons(self):
        """Jiny koeficient, podil, podlazi nebo osvobozeni vyzaduje vlastni list."""
        third = {"citatel": 1, "jmenovatel": 3}
        for change in (dict(mistniKoeficient=2), dict(koeficientObce=2), dict(podil=third), dict(dalsiPodlazi=1),
                       dict(osvobozeni={"pismeno": "k"})):
            with self.subTest(change=change):
                self.assertEqual(len(tax(stavby=[house("a"), house("b", **change)])["listy"]), 2)
        self.assertEqual(len(tax(stavby=[house("a"), house("b")])["listy"]), 1)
        # Dve osvobozene stavby se nescitaji ani pri stejnem duvodu.
        relief = {"osvobozeni": {"pismeno": "k", "podlahovaPlocha": 10, "celkovaPodlahovaPlocha": 100}}
        self.assertEqual(len(tax(stavby=[house("a", **relief), house("b", **relief)])["listy"]), 2)

    def test_buildings_until_2025(self):
        rows = [flat("a", budova="A"), flat("b", budova="B")]
        self.assertEqual(groups(tax(2025, jednotky=rows)), [("R", ["a"]), ("R", ["b"])])
        self.assertEqual(groups(tax(2026, jednotky=rows)), [("R", ["a", "b"])])

    def test_equal_share(self):
        half = [flat(podil={"citatel": a, "jmenovatel": 2 * a}) for a in (1, 5)]
        self.assertEqual(tax(jednotky=half[:1])["listy"], tax(jednotky=half[1:])["listy"])

    def test_years(self):
        rows = dict(jednotky=[flat()], stavby=[house()], pozemky=[field()])
        self.assertEqual(len({tax(year, **rows)["celkem"] for year in (2025, 2026, 2027)}), 1)
        with self.assertRaisesRegex(ValueError, "nepodporované období 2024"):
            tax(2024, **rows)


class RuleTests(unittest.TestCase):
    def refuse(self, message, **tables):
        with self.assertRaisesRegex(ValueError, message):
            tax(**tables)

    def test_local_factor(self):
        """Koeficient cele obce se na pudu nevztahuje, vlastni koeficient pudy ano."""
        areas = [dict(TOWN, mistniKoeficient=3)]
        self.assertEqual(tax(areas=areas, pozemky=[field()])["listy"][0]["radky"]["225"], 1)
        self.assertEqual(tax(areas=areas, pozemky=[field(mistniKoeficient=1.5)])["listy"][0]["radky"]["225"], Decimal("1.5"))
        self.assertEqual(tax(areas=areas, stavby=[house()])["listy"][0]["radky"]["327"], 3)
        self.refuse("očekávám 0,5 až 1,5", pozemky=[field(mistniKoeficient=2)])
        self.refuse("očekávám 0,5 až 5", stavby=[house(mistniKoeficient=5.1)])

    def test_town_factor(self):
        bare = [{"id": "obec"}]
        self.refuse("doplňte koeficientObce", areas=bare, stavby=[house()])
        self.assertEqual(tax(areas=bare, stavby=[house(koeficientObce=1.6)])["listy"][0]["radky"]["315"], Decimal("1.6"))
        self.assertGreater(tax(areas=bare, stavby=[item("g", "garaz", zastavenaPlocha=18)])["celkem"], 0)
        self.refuse("se u tohoto druhu nepoužije", stavby=[item("g", "garaz", zastavenaPlocha=18, koeficientObce=2)])
        self.refuse("koeficientObce: očekávám", stavby=[house(koeficientObce=3)])

    def test_price(self):
        self.refuse("doplňte cenaPudy", areas=[{"id": "obec"}], pozemky=[field()])
        self.assertGreater(tax(areas=[{"id": "obec"}], pozemky=[field(kind="lesniPozemek")])["celkem"], 0)

    def test_built_area(self):
        result = tax(pozemky=[field("dvur", "zastavenaPlocha", 400, zastaveno=400)])
        self.assertEqual((result["celkem"], result["listy"]), (0, []))
        self.assertIn("zastavěný", result["mimoListy"][0]["duvod"])
        self.refuse("převyšuje výměru", pozemky=[field(zastaveno=1001)])
        self.refuse("rovnou zdaňovanou výměru", pozemky=[field(kind="stavebniPozemek", zastaveno=10)])

    def test_outbuildings(self):
        """Prvnich 16 m2 se odecita od kazde budovy, ne od jejich souctu."""
        shed = lambda name, area: item(name, "prislusenstviDomu", zastavenaPlocha=area)
        self.assertEqual(tax(stavby=[shed("a", 16)])["celkem"], 0)
        both = tax(stavby=[shed("a", 20), shed("b", 20)])
        self.assertEqual(both["listy"][0]["radky"]["307"], 8)

    def test_kinds(self):
        self.refuse("vyuziti", pozemky=[field(kind="ostatniPlocha")])
        self.refuse("vyuziti patří jen", pozemky=[field(vyuziti="zelen")])
        self.refuse("podnikani", stavby=[item("s", "podnikani", zastavenaPlocha=10)])
        self.refuse("podnikani patří jen", stavby=[house(podnikani="ostatni")])
        self.refuse("chraneneUzemi patří jen", stavby=[house(chraneneUzemi=True)])
        self.refuse("podilNaPozemku", jednotky=[item("b", "byt", podlahovaPlocha=80)])
        self.refuse("území jinde v evidenci chybí", stavby=[dict(house(), uzemi="jinde")])
        self.refuse("převyšuje podlahovou plochu", jednotky=[flat(podnikaniPlocha=81)])
        self.refuse("větší než nula", jednotky=[flat(area=0)])
        self.refuse("alespoň jeden pozemek")
        self.refuse("podíl nejvýše 1", stavby=[house(podil={"citatel": 3, "jmenovatel": 2})])

    def test_ids(self):
        self.refuse("stejne", stavby=[house("stejne")], pozemky=[field("stejne")])

    def test_regions(self):
        areas = [dict(TOWN, kraj="Středočeský"), {"id": "praha", "koeficientObce": 4.5, "kraj": "Praha"}]
        result = tax(areas=areas, jednotky=[flat("a"), dict(flat("b"), uzemi="praha")], pozemky=[field()])
        self.assertEqual([part["kraj"] for part in result["kraje"]], ["Středočeský", "Praha"])
        self.assertEqual(sum(part["celkem"] for part in result["kraje"]), result["celkem"])
        self.assertEqual(result["kraje"][1]["pozemky"], 0)
        with self.assertRaisesRegex(ValueError, "u území praha doplňte kraj"):
            tax(areas=[areas[0], {"id": "praha", "koeficientObce": 4.5}], jednotky=[flat()])


class ReliefTests(unittest.TestCase):
    refuse = RuleTests.refuse

    def test_whole(self):
        """Osvobozeni uplatnovane v priznani zustava na listu s nulovou dani, ostatni do priznani nepatri."""
        claimed = tax(stavby=[house(osvobozeni={"pismeno": "k"})])
        self.assertEqual((claimed["celkem"], len(claimed["listy"])), (0, 1))
        self.assertTrue(claimed["osvobozeni"][0]["uplatnitVPriznani"])
        silent = tax(pozemky=[field(osvobozeni={"pismeno": "v"})])
        self.assertEqual((silent["celkem"], silent["listy"]), (0, []))
        self.assertIn("osvobozený", silent["mimoListy"][0]["duvod"])

    def test_heating(self):
        """Pet let od roku po zmene vytapeni."""
        taxed = []
        for event in range(2019, 2027):
            result = tax(jednotky=[flat(osvobozeni={"pismeno": "r", "rokUdalosti": event})])
            self.assertEqual(result["osvobozeni"][0]["posledniRok"], event + 5)
            taxed.append(result["celkem"] > 0)
        self.assertEqual(taxed, [True, True, False, False, False, False, False, True])

    def test_reclaimed(self):
        relief = {"pismeno": "m", "rokUdalosti": 2010}
        self.assertGreater(tax(pozemky=[field(osvobozeni=relief)])["celkem"], 0)
        self.assertEqual(tax(pozemky=[field(kind="lesniPozemek", osvobozeni=relief)])["celkem"], 0)

    def test_expired_joins_sheet(self):
        old = flat("a", osvobozeni={"pismeno": "r", "rokUdalosti": 2015})
        self.assertEqual(groups(tax(jednotky=[old, flat("b")])), [("R", ["a", "b"])])

    def test_limits(self):
        third = {"citatel": 1, "jmenovatel": 3}
        part = {"podlahovaPlocha": 10, "celkovaPodlahovaPlocha": 100}
        self.refuse("se tohoto druhu pozemku netýká", pozemky=[field(kind="zastavenaPlocha", osvobozeni={"pismeno": "v"})])
        self.refuse("se tohoto druhu netýká", stavby=[item("g", "garaz", zastavenaPlocha=18, osvobozeni={"pismeno": "n"})])
        self.refuse("se tohoto druhu netýká", jednotky=[flat(osvobozeni={"pismeno": "d"})])
        self.refuse("pismeno: očekávám", pozemky=[field(osvobozeni={"pismeno": "x"})])
        self.refuse("rokUdalosti", stavby=[house(osvobozeni={"pismeno": "r"})])
        self.refuse("jen k časově omezenému", stavby=[house(osvobozeni={"pismeno": "k", "rokUdalosti": 2020})])
        self.refuse("převyšuje zdaňovanou výměru", pozemky=[field(zastaveno=500, osvobozeni={"pismeno": "k", "vymera": 501})])
        self.refuse("u spoluvlastníka nepočítáme", stavby=[house(podil=third, osvobozeni={"pismeno": "n", **part})])
        self.refuse("osvobozená celá stavba", stavby=[house(osvobozeni={"pismeno": "j", **part})])
        self.refuse("plochu pro podnikání neuvádějte", stavby=[house(podnikaniPlocha=5, osvobozeni={"pismeno": "k"})])
        self.assertEqual(tax(stavby=[house(podil=third, osvobozeni={"pismeno": "n"})])["celkem"], 0)


class ScenarioTests(ScenarioCase):
    CODE = """rok 2026
varianta Dnes
    nemovitosti.uzemi.obec.koeficientObce = 2,5
    nemovitosti.jednotky.byt:
        uzemi = obec
        druh = byt
        podlahovaPlocha = 80
        podilNaPozemku = ano
varianta "Vyšší koeficient" z Dnes
    nemovitosti.uzemi.obec.mistniKoeficient = 3
    nemovitosti.jednotky.byt.osvobozeni.pismeno = r
    nemovitosti.jednotky.byt.osvobozeni.rokUdalosti = 2020"""

    def test_variants(self):
        path = self.write(self.CODE)
        first, second = json.loads(self.cli("nemovitosti", path, "--json"))["varianty"]
        self.assertEqual((first["celkem"], second["celkem"]), (858, 3 * 858))
        shown = self.cli("nemovitosti", path)
        self.assertIn("Daň 2 574 Kč", shown)
        self.assertIn("Osvobození byt podle písmene r), poslední rok 2025, letos neplatí", shown)
        self.assertIn("V pořádku", self.cli("over", path))
        self.assertEqual(json.loads(self.cli("nemovitosti", path, "--varianta", "Dnes", "--json"))["varianty"], [first])
        shown = json.loads(self.cli("ukaz", path, "--json"))["varianty"][1]
        self.assertEqual(shown["jmenaRadku"], {"nemovitosti.uzemi": ["obec"], "nemovitosti.jednotky": ["byt"]})

    def test_example(self):
        """Tabulka v doc/nemovitosti.md vychazi z ukazky."""
        result = json.loads(self.cli("nemovitosti", ROOT / "examples/scenare/nemovitosti.md", "--json"))
        taxes = [({name: sheet["dan"] for sheet in v["listy"] for name in sheet["nemovitosti"]}, v["celkem"])
                 for v in result["varianty"]]
        self.assertEqual(taxes, [({"zahrada": 35, "byt": 858, "garaz": 334}, 1282),
                                 ({"zahrada": 35, "byt": 2574, "garaz": 1002}, 3666)])
        self.assertEqual([v["pozemky"] for v in result["varianty"]], [90, 90])

    def test_diagnostics(self):
        path = self.write(self.CODE.replace("druh = byt", "druh = dum"))
        issue = json.loads(self.cli("nemovitosti", path, "--json", error=True))["chyby"][0]
        self.assertEqual((issue["radek"], issue["pole"]), (9, "$.varianty[0].nemovitosti.jednotky.byt.druh"))
        path = self.write(self.CODE)
        for command in ("spocitej", "dph", "zprava", "porovnej"):
            with self.subTest(command=command):
                self.assertIn("nemovitosti", self.cli(command, path, error=True))
        self.assertIn("příkaz dph", self.cli("nemovitosti", ROOT / "examples/scenare/dph.md", error=True))
        self.assertIn("patří do vlastního scénáře",
                      self.cli("nemovitosti", ROOT / "examples/scenare/rucne.md", error=True))
        mixed = self.write(self.CODE + "\n    dph.platceOd = 1.1.2024")
        for command in ("nemovitosti", "dph", "over"):
            self.assertIn("evidence DPH a evidence nemovitostí patří každá do vlastního scénáře",
                          self.cli(command, mixed, error=True))

    def test_snapshot(self):
        path, saved, later = self.write(self.CODE), self.root / "a.json", self.root / "b.json"
        self.cli("snimek", "vytvor", path, "--vystup", saved)
        self.assertTrue(json.loads(self.cli("snimek", "porovnej", saved, "--json"))["shodaVysledku"])
        self.cli("snimek", "vytvor", self.write(self.CODE.replace("= 80", "= 90"), "jiny.md"), "--vystup", later)
        changed = json.loads(self.cli("snimek", "porovnej", saved, later, "--json"))["vysledky"][0]
        self.assertIn("celkem", [change["pole"] for change in changed["castky"]])
        self.assertIn("nemá výklady", self.cli("snimek", "vytvor", path, "--vyklady", error=True))


if __name__ == "__main__":
    unittest.main()
