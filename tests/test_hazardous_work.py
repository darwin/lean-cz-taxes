#!/usr/bin/env python3
"""Zvysena sazba socialniho pojistneho podle § 5a a povinny prispevek na sporeni podle zakona c. 324/2025 Sb."""

from fractions import Fraction
import json
from math import ceil
import unittest

from fixtures.scenario import ScenarioCase

import linked
import linked_years
from model_cli import ROOT, run_model
import years

BEFORE, FEW, NO_BASE = "pred prvnim mesicem naroku", "mene nez tri smeny", "bez zakladu pojistneho"
# Sazby v promile podle § 7 odst. 1 pism. a) az c). Do zavedeni zvysene sazby plati bezna.
RATES = {"zachranar": {2023: 268, 2024: 278, 2025: 288, 2026: 298, 2027: 298}, "kategorie4": {2025: 268, 2026: 278, 2027: 288}}


def up(base, thousandths):
    return ceil(Fraction(base * thousandths, 1000))


def exact(value):
    return Fraction(value["citatel"], value["jmenovatel"]) if isinstance(value, dict) else Fraction(str(value))


def job(month, amount=60000, shifts=3, work=None, contract=1, **fields):
    """Mesic pracovniho pomeru. Smeny jsou pocet celych osmihodinovych smen nebo jejich vlastni seznam."""
    row = dict(platce=1, vztah=contract, mesic=month, druh="pomer", sjednano=amount, castka=amount, prohlaseni=True, slevy=contract == 1)
    if shifts:
        row["rizikoveSmeny"] = [dict(pocet=shifts, delka=8)] if isinstance(shifts, int) else shifts
    if work:
        kind, *hours = work
        row["narocnaPrace"] = dict(druh=kind, **dict(zip(("hodiny", "odpracovano"), hours)))
    if "slozky" in fields:
        del row["castka"]
    return row | fields


def claim(notice="2026-01-05", payer=1, **fields):
    return dict(platce=payer, uplatneno=notice, produkt="doplnkovePenzijniSporeni", **fields)


def work(*jobs, claims=(), year=2026):
    data = {"prace": {"osoba": 1, "vztahy": list(jobs), "prispevekNaSporeni": list(claims)}}
    return run_model({"rok": year, "varianty": [data]})["varianty"][0]["prace"]["vyplaty"]


def saved(slips):
    return {s["mesic"]: s["prispevekNaSporeni"]["castka"] for s in slips if s["prispevekNaSporeni"]["castka"]}


def plan(wages, year=2026, claims=None, paid=None, **people):
    subjects = {"hut": {"druh": "firma", "nazev": "Huť"}}
    data = {"hut": {"mzda": wages, "rozpisOdvodu": True, "starsiZisk": 0, "vyplataZisku": 0}}
    if paid is not None:
        data["hut"]["uhrazeneOdvody"] = paid
    for who in wages:
        subjects[who] = {"druh": "osoba", "nazev": who}
        data[who] = {"prohlaseniU": {"hut": list(range(1, 13))}, "pojistovna": "vzp"} | people.get(who, {})
        if who in (claims or {}):
            data[who]["prispevekNaSporeni"] = [claim(claims[who], "hut")]
    return {"druh": "propojeny", "rok": year, "subjekty": subjects, "varianty": [{"nazev": "A", "udaje": data}]}


def month(amount=60000, shifts=3, hours=(80, 160)):
    row = dict(castka=amount)
    if shifts:
        row["rizikoveSmeny"] = [dict(pocet=shifts, delka=8)]
    if hours:
        row["narocnaPrace"] = dict(druh="kategorie4", hodiny=hours[0], odpracovano=hours[1])
    return row


class RateTests(unittest.TestCase):
    def test_split(self):
        """Podil hodin nahoru do zvysene sazby, zbytek do bezne. Kazda sazba se zaokrouhli zvlast."""
        for kind, rates in RATES.items():
            for year in range(2020, 2028):
                for amount in (40001, 40005, 40017):
                    with self.subTest(kind=kind, year=year, amount=amount):
                        slip, = work(job(1, amount, 0, (kind, 50, 150)), year=year)
                        part = ceil(Fraction(amount * 50, 150)) if year in rates else 0
                        self.assertEqual(slip["socialniZamestnavatele"], up(amount - part, 248) + up(part, rates.get(year, 248)))
                        name = "zachranari" if kind == "zachranar" else kind
                        self.assertEqual(slip["zakladyFirmy"], {"bezny": amount - part, "zachranari": 0, "kategorie4": 0} | {name: part})

    def test_before(self):
        """Pred ucinnosti se zaklad nedeli. Dvoji zaokrouhleni by pojistne zvysilo o korunu."""
        for kind, year in (("zachranar", 2022), ("kategorie4", 2024)):
            with self.subTest(kind=kind):
                plain, special = (work(job(1, 40005, 0, w), year=year)[0] for w in (None, (kind, 50, 150)))
                self.assertEqual(special["socialniZamestnavatele"], plain["socialniZamestnavatele"])
                self.assertEqual(up(40005 - 13335, 248) + up(13335, 248) - plain["socialniZamestnavatele"], 1)

    def test_employee_unchanged(self):
        plain, special = (work(job(1, shifts=0, work=w))[0] for w in (None, ("zachranar",)))
        self.assertEqual(special["socialniZamestnavatele"] - plain["socialniZamestnavatele"], 60000 * 5 // 100)
        for key in ("ciste", "socialniZamestnance", "zdravotniZamestnavatele", "zaloha"):
            self.assertEqual(special[key], plain[key])
        self.assertEqual(work(job(1, shifts=0, work=("podnikovyHasic",)))[0], special)

    def test_month_without_hours(self):
        """Rozhoduje nejblizsi predchozi mesic s praci, i pres vice mesicu."""
        slips = work(job(1, 40000, 0, ("kategorie4", 40, 160)), *(job(m, 40000, 0, ("kategorie4", 0, 0)) for m in (2, 3)))
        self.assertEqual([s["zakladyFirmy"]["kategorie4"] for s in slips], [10000] * 3)
        with self.assertRaisesRegex(ValueError, "bez odpracované hodiny rozhoduje poslední předchozí měsíc"):
            work(job(1, 40000, 0, ("kategorie4", 0, 0)))

    def test_contracts(self):
        """Kazdy vztah ma vlastni pomer hodin i cinnost."""
        slip, = work(job(1, 30000, 0, ("kategorie4", 40, 80)), job(1, 20000, 0, ("zachranar",), contract=2))
        self.assertEqual(slip["zakladyFirmy"], {"bezny": 15000, "kategorie4": 15000, "zachranari": 20000})
        self.assertEqual(slip["socialniZamestnavatele"], up(15000, 248) + up(15000, 278) + up(20000, 298))

    def test_maximum(self):
        slips = work(*(job(m, 400000, 0, ("kategorie4", 80, 160)) for m in range(1, 13)))
        self.assertEqual(sum(s["socialniZaklad"] for s in slips), 48 * 48967)
        for s in slips:
            self.assertEqual(sum(s["zakladyFirmy"].values()), s["socialniZaklad"])
            self.assertEqual(s["zakladyFirmy"]["kategorie4"], ceil(Fraction(s["socialniZaklad"], 2)))


class SavingsTests(unittest.TestCase):
    def test_shifts(self):
        """Smena se pocita, kdyz riziko zabere vic nez polovinu, a to celou delkou po zapocatych hodinach."""
        for shifts, credited in (
                ([dict(delka=8, pocet=3)], 3), ([dict(delka=8, pocet=2), dict(delka=7)], Fraction(23, 8)),
                ([dict(delka=8, pocet=2), dict(delka=7.01)], 3), ([dict(delka=10, rizikove=7)], Fraction(5, 4)),
                ([dict(delka=3.5)], Fraction(1, 2)), ([dict(delka=8, rizikove=3, pocet=5)], 0),
                ([dict(delka=8, rizikove=4, pocet=5)], 0), ([dict(delka=12, rizikove=6.01, pocet=2)], 3)):
            with self.subTest(shifts=shifts):
                detail = work(job(2, shifts=shifts), claims=[claim()])[0]["prispevekNaSporeni"]
                self.assertEqual(exact(detail["smeny"]), credited)
                self.assertEqual((detail["castka"], detail["prekazky"]), (2400, []) if credited >= 3 else (0, [FEW]))

    def test_entitlement(self):
        """Narok nejdriv za mesic po uplatneni prava, splatnost do konce dalsiho mesice."""
        slips = work(*(job(m) for m in range(3, 7)), claims=[claim("2026-03-31")])
        details = {s["mesic"]: s["prispevekNaSporeni"] for s in slips}
        self.assertEqual(details[3]["prekazky"], [BEFORE])
        self.assertEqual([details[m]["splatnost"] for m in (4, 5, 6)], ["2026-05-31", "2026-06-30", "2026-07-31"])
        self.assertEqual(saved(slips), {4: 2400, 5: 2400, 6: 2400})
        self.assertEqual(saved(work(job(12), claims=[claim("2026-11-30")])), {12: 2400})

    def test_no_double_burden(self):
        """§ 5a odst. 3: mesic s prispevkem ma beznou sazbu, mesic bez neho zvysenou."""
        rows = [job(m, shifts=n, work=("kategorie4",)) for m, n in ((2, 3), (3, 2), (4, 3))]
        slips = work(*rows, claims=[claim()])
        self.assertEqual([s["socialniZamestnavatele"] for s in slips], [up(60000, r) for r in (248, 278, 248)])
        self.assertEqual([s["naklad"] - 60000 - s["socialniZamestnavatele"] - s["zdravotniZamestnavatele"] for s in slips], [2400, 0, 2400])
        self.assertEqual({s["ciste"] for s in slips}, {46610})

    def test_rounding(self):
        self.assertEqual(saved(work(job(2, 40001), claims=[claim()])), {2: ceil(Fraction(40001 * 4, 100))})

    def test_contracts(self):
        """Smeny i zaklad se za vsechny vztahy u zamestnavatele sectou."""
        rows = job(2, 30000, 2), job(2, 20000, 1, contract=2)
        self.assertEqual(saved(work(*rows, claims=[claim()])), {2: 2000})
        self.assertEqual(saved(work(rows[0], claims=[claim()])), {})

    def test_limit(self):
        """Prispevek nad spolecny limit 50 000 Kc vstoupi do zakladu v mesici platby (priklad 2 b MPSV)."""
        parts = [dict(druh="mzda", castka=60000), dict(druh="sporeni", castka=48600, doklad="smlouva")]
        slips = work(job(1, shifts=0, slozky=parts), *(job(m, shifts=n) for m, n in ((4, 3), (5, 3), (6, 0))), claims=[claim("2026-03-10")])
        self.assertEqual([s["socialniZaklad"] for s in slips], [60000, 60000, 61000, 62440])
        self.assertEqual(saved(slips), {4: 2400, 5: 2440})
        self.assertLess(slips[2]["ciste"], slips[1]["ciste"])

    def test_after_employment(self):
        """Osvobozeny prispevek po skonceni nic nezmeni, zdanitelny potrebuje prijem po skonceni."""
        slips = work(job(4), claims=[claim()])
        self.assertEqual(([s["mesic"] for s in slips], saved(slips)), ([4], {4: 2400}))
        full = job(4, slozky=[dict(druh="mzda", castka=60000), dict(druh="sporeni", castka=50000, doklad="smlouva")])
        with self.assertRaisesRegex(ValueError, "zaplacený v měsíci 5 přesáhl limit.*poSkonceni a castka 0"):
            work(full, claims=[claim()])
        after = work(full, dict(platce=1, vztah=1, mesic=5, poSkonceni=4, druh="pomer", sjednano=60000, castka=0, prohlaseni=False), claims=[claim()])
        self.assertEqual([s["zdanitelne"] for s in after], [60000, 2400])

    def test_maximum(self):
        """Prispevek vychazi ze zakladu pred rocnim stropem."""
        slips = work(*(job(m, 400000) for m in range(1, 13)), claims=[claim()])
        self.assertEqual((slips[7]["socialniZaklad"], slips[7]["prispevekNaSporeni"]["prekazky"]), (0, []))
        self.assertGreater(saved(slips)[8], 16000)

    def test_december(self):
        """Prispevek za prosinec cerpa limit roku, ve kterem se zaplati."""
        rows = [job(1, shifts=0), job(2, shifts=0)]
        slips = work(*rows, claims=[claim("2026-10-01", zaProsinec=51000)], year=2027)
        self.assertEqual([s["zdanitelne"] for s in slips], [61000, 60000])
        self.assertEqual(slips[0]["naklad"] - slips[1]["naklad"], up(1000, 248) + up(1000, 90))

    def test_invalid(self):
        special = lambda **k: dict(job(2, shifts=0), narocnaPrace=dict(druh="kategorie4") | k)
        shift = lambda **k: job(2, shifts=[k])
        for message, row, claims in (
                ("druh musí být kategorie4, zachranar", special(druh="kategorie3"), []),
                ("odpracovano: chybí", special(hodiny=5), []),
                ("přesahují odpracovano", special(hodiny=9, odpracovano=8), []),
                ("hodin je víc než v zadaných dnech", special(hodiny=9, odpracovano=700), []),
                ("do 24 hodin", shift(delka=25), []), ("do 24 hodin", shift(delka=0), []),
                ("přesahují délku směny", shift(delka=8, rizikove=9), []),
                ("hodin je víc než v zadaných dnech", shift(delka=24, pocet=29), []),
                ("jiný produkt", job(2), [claim() | {"produkt": "dip"}]),
                ("lze uplatnit od 1. 1. 2026", job(2), [claim("2025-12-31")]),
                ("chybí vztah u tohoto plátce", job(2), [claim(payer=2)]),
                ("u téhož plátce zadejte jednou", job(2), [claim(), claim()]),
                ("za prosinec 2025 povinnost", job(1), [claim(zaProsinec=100)])):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                work(row, claims=claims)
        with self.assertRaisesRegex(ValueError, "doplňte lednový vztah"):
            work(job(2), claims=[claim(zaProsinec=100)], year=2027)


class CompanyTests(unittest.TestCase):
    def test_remittances(self):
        """Pojistne z uhrnu kazde sazby, prispevky zvlast penzijni spolecnosti, naklad souhlasi s odvody."""
        wages = {"jan": [month(40001)] * 12, "eva": [month(36001, 0)] * 12, "petr": [30001] * 12}
        firm = run_model(plan(wages, claims={"jan": "2026-05-04"}), "propojene")["varianty"][0]["firmy"]["hut"]
        report = firm["mzdoveOdvody"]
        rows = {(p["druh"], p["mesic"]): p for p in report["platby"]}
        half = {n: ceil(Fraction(n, 2)) for n in (40001, 36001)}
        self.assertEqual(rows["socialni", 5]["zaFirmu"], up(40001 + 36001 + 30001 - sum(half.values()), 248) + up(sum(half.values()), 278))
        self.assertEqual(rows["socialni", 6]["zaFirmu"], up(40001 + 36001 + 30001 - half[36001], 248) + up(half[36001], 278))
        for m in (5, 6):
            self.assertEqual(sum(map(exact, rows["socialni", m]["slozky"].values())), rows["socialni", m]["castka"])
        self.assertNotIn(("sporeni", 5), rows)
        self.assertEqual((rows["sporeni", 6]["castka"], rows["sporeni", 6]["zamestnanci"], rows["sporeni", 6]["splatnost"]["den"]),
                         (1601, {"jan": 1601}, "2026-07-31"))
        total = report["zaRok"]
        self.assertEqual(total["sporeni"], 7 * 1601)
        self.assertEqual(sum(p["castka"] for p in report["platby"]), total["celkem"])
        self.assertEqual(firm["naklad"], total["cisteMzdy"] + total["celkem"])
        self.assertEqual(sum(m["naklad"] for m in firm["mzdoveMesice"]), firm["naklad"])

    def test_paid(self):
        paid = [dict(druh="sporeni", mesic=6, castka=2000)]
        report = run_model(plan({"jan": month(hours=None)}, claims={"jan": "2026-01-05"}, paid=paid), "propojene")
        rows = {p["mesic"]: p for p in report["varianty"][0]["firmy"]["hut"]["mzdoveOdvody"]["platby"] if p["druh"] == "sporeni"}
        self.assertEqual((rows[6]["uhrazeno"], rows[6]["rozdil"]), (2000, -400))
        self.assertNotIn("rozdil", rows[7])

    def test_unchanged(self):
        """Firma bez rizikove prace o prispevcich nemluvi."""
        firm = run_model(plan({"jan": 60000}), "propojene")["varianty"][0]["firmy"]["hut"]
        self.assertNotIn("sporeni", firm["mzdoveOdvody"]["zaRok"])
        self.assertNotIn("prispevkyNaSporeni", firm["mzdoveMesice"][0])
        self.assertNotIn("zaklady", firm["mzdoveOdvody"]["platby"][0])

    def test_deadlines(self):
        days = run_model({"rok": 2026}, "terminy")["mzdoveOdvody"]["sporeni"]
        # Zakon lhutu na pracovni den neposouva, 31. ledna 2027 je nedele.
        self.assertEqual([d["den"] for d in days][::11], ["2026-02-28", "2027-01-31"])
        self.assertNotIn("sporeni", run_model({"rok": 2025}, "terminy")["mzdoveOdvody"])


class YearTests(unittest.TestCase):
    def test_personal(self):
        """Prosincovy prispevek prejde do ledna, rucni udaj ma prednost a chybejici platce se ohlasi."""
        def second(claims):
            rows = [dict(rok=y, varianta={"prace": {"osoba": 1, "vztahy": [job(m) for m in range(1, 13)], "prispevekNaSporeni": c}})
                    for y, c in ((2026, [claim()]), (2027, claims))]
            return years.compute(years.read_years({"roky": rows}))[1]
        kept = second([claim()])
        moved, = [c for c in kept["prenosy"] if "prispevekNaSporeni" in c["pole"]]
        self.assertEqual((moved["pole"], moved["hodnota"], moved["puvod"]), ("prace.prispevekNaSporeni.zaProsinec", 2400, 2026))
        self.assertEqual(kept["vstup"]["prace"]["prispevekNaSporeni"][0]["zaProsinec"], 2400)
        self.assertTrue(any("zadán ručně" in note for note in second([claim(zaProsinec=2000)])["poznamky"]))
        self.assertTrue(any("nemá v roce 2027 plátce 1" in note for note in second([])["poznamky"]))

    def test_linked(self):
        entries = []
        for year in (2026, 2027):
            data = plan({"jan": month(hours=None)}, year, {"jan": "2026-01-05"})
            entries.append({"rok": year, "varianta": data["varianty"][0] | {"subjekty": data["subjekty"]}})
        result = linked_years.calculate({"druh": "propojeny", "roky": entries}, "auto", [], False)["roky"][1]
        moved, = [c for c in result["prenosy"] if "prispevekNaSporeni" in c["pole"]]
        self.assertEqual((moved["pole"], moved["hodnota"]), ("jan.prispevekNaSporeni.zaProsinec", 2400))

        # Nova firma dostane ve vypoctu stejne poradove cislo, ale nema prevzit prosincovy prispevek puvodniho platce.
        second = entries[1]["varianta"]
        for fields in (second["subjekty"], second["udaje"], second["udaje"]["jan"]["prohlaseniU"]):
            fields["nova"] = fields.pop("hut")
        second["udaje"]["jan"]["prispevekNaSporeni"][0]["platce"] = "nova"
        changed = linked_years.calculate({"druh": "propojeny", "roky": entries}, "auto", [], False)["roky"][1]
        self.assertFalse(any("prispevekNaSporeni" in t["pole"] for t in changed["prenosy"]))
        self.assertTrue(any("nemá v roce 2027 plátce hut" in note for note in changed["poznamky"]))


class ToolTests(ScenarioCase):
    def test_receipt(self):
        data = {"rok": 2026, "varianty": [{"prace": {"osoba": 1, "vztahy": [job(2, work=("kategorie4",))], "prispevekNaSporeni": [claim()]}}]}
        result = run_model(data, "--json")
        self.assertIn("4 % z vyměřovacího základu", json.dumps(result["pravidla"], ensure_ascii=False))
        self.assertTrue({"activity.category", "savings.majority", "savings.payment"} <= result["vyklady"].keys())
        plain = run_model({"rok": 2026, "varianty": [{"prace": {"osoba": 1, "vztahy": [job(2, shifts=0)]}}]}, "--json")
        self.assertFalse(any(key.startswith(("activity.", "savings.")) for key in plain["vyklady"]))
        firm = linked.calculate(plan({"jan": month()}), "auto", [], False, detailed=True)
        self.assertIn("CzLaw.SocialniPojistne.Zamestnanec.employerPremium", firm["pravidla"])

    def test_example(self):
        path = ROOT / "examples/scenare/rizikova-prace.md"
        data = json.loads(self.cli("spocitej", path, "--json"))
        shown = [v["prace"]["zamestnavatele"][0] for v in data["varianty"]]
        self.assertEqual([(p["ciste"], p.get("prispevekNaSporeni", 0), p["naklad"]) for p in shown],
                         [(106800, 0, 180630), (106800, 0, 182231), (106800, 3600, 184770), (106800, 1800, 183539)])
        detail = self.cli("spocitej", path, "--detail")
        self.assertIn("5.: mene nez tri smeny", detail)
        page = self.cli("zprava", path, "--html")
        for text in ("Povinný příspěvek na spoření", "Zvýšená sazba pojistného", "méně než tři směny"):
            self.assertIn(text, page)


if __name__ == "__main__":
    unittest.main()
