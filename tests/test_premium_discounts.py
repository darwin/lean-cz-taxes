#!/usr/bin/env python3
"""Slevy na socialnim pojistnem: vznik naroku, lhuty, limity a soubehy podle § 7a az § 7g."""

import json
import unittest

from fixtures.scenario import ScenarioCase

from model_cli import run_model

LATE, WHOLE, WEEKLY, WORKED = ("pozdni oznameni nebo zadost", "podminky netrvaly celou dobu", "tydenni doba mimo 8 az 30 hodin",
                               "odpracovana doba nad limitem")
WAGE, HOURLY = "mzda nad limitem", "hodinovy vydelek nad limitem"


def job(months, amount=20000, payer=1, contract=1, kind="pomer", hours=(20, 80), **fields):
    """Jeden vztah ve vice mesicich. Hodiny jsou tydne, odpracovano a volitelne vykon prace."""
    terms = {} if kind == "dpp" else {"sjednano": amount}
    if kind == "pomer" and hours:
        terms["hodiny"] = dict(zip(("tydne", "odpracovano", "vykonPrace"), hours))
    months = [months] if isinstance(months, int) else months
    return [dict(platce=payer, vztah=contract, mesic=m, druh=kind, castka=amount, prohlaseni=False, **(terms | fields))
            for m in months]


def employer(start, end=None, notice=None, reason="vek55", payer=1, contract=1):
    claim = dict(druh="zaZamestnance", duvod=reason, platce=payer, vztah=contract, od=start, oznameno=notice or start)
    return claim | ({"do": end} if end else {})


def pensioner(start, end=None, request=None, payer=1):
    return dict(druh="starobniDuchodce", platce=payer, od=start, zadost=request or start) | ({"do": end} if end else {})


def seasonal(start, end=None, payer=1, contract=1):
    return dict(druh="ovoceZelenina", platce=payer, vztah=contract, od=start) | ({"do": end} if end else {})


def work(*jobs, claims=(), year=2026):
    data = {"prace": {"osoba": 1, "vztahy": sum(jobs, []), "slevyPojistneho": list(claims)}}
    return run_model({"rok": year, "varianty": [data]})["varianty"][0]["prace"]


def slips(result, key):
    return [p[key] for p in result["vyplaty"]]


class DiscountTests(unittest.TestCase):
    def granted(self, months, *jobs, claims, year=2026, side="slevaZamestnavatele"):
        result = work(*jobs, claims=claims, year=year)
        self.assertEqual([p["mesic"] for p in result["vyplaty"] if p[side]], list(months))
        return result

    def refused(self, reasons, *jobs, claims, year=2026):
        """Prekazky jedineho posuzovaneho mesice, bez dopadu na pojistne."""
        result = work(*jobs, claims=claims, year=year)
        self.assertEqual([d["prekazky"] for d in result["slevyPojistneho"]], [reasons])
        self.assertEqual((sum(slips(result, "slevaZamestnavatele")), sum(slips(result, "slevaZamestnance"))), (0, 0))

    def test_amounts(self):
        months = range(1, 4)
        base, company, both = (work(job(months, 24001), claims=claims) for claims in (
            [], [employer("2026-01-01")], [employer("2026-01-01"), pensioner("2026-01-01")]))
        self.assertNotIn("slevyPojistneho", base)
        self.assertNotIn("slevaZamestnance", base["vyplaty"][0])
        # 5 % z 24 001 je 1 200,05 Kc a 6,5 % je 1 560,065 Kc, oboji nahoru.
        self.assertEqual(slips(both, "slevaZamestnavatele"), [1201] * 3)
        self.assertEqual(slips(both, "slevaZamestnance"), [1561] * 3)
        for key in ("ciste", "socialniZamestnance", "zaloha", "srazka", "zdravotniZamestnance"):
            self.assertEqual(slips(company, key), slips(base, key))
        self.assertEqual([a - b for a, b in zip(slips(base, "naklad"), slips(company, "naklad"))], [1201] * 3)
        self.assertEqual([a - b for a, b in zip(slips(both, "ciste"), slips(base, "ciste"))], [1561] * 3)
        for result in (company, both):
            for side in ("Zamestnance", "Zamestnavatele"):
                for before, off, after in zip(*(slips(result, k) for k in (
                        f"socialni{side}PredSlevou", f"sleva{side}", f"socialni{side}"))):
                    self.assertEqual(before - off, after)

    def test_start_and_end(self):
        february = range(2, 13)
        # Vek 55 let: v prubehu unora, prvniho unora a pred nastupem.
        self.granted(range(3, 13), job(february), claims=[employer("2023-02-10")], year=2023)
        self.granted(february, job(february), claims=[employer("2023-02-01")], year=2023)
        self.granted([2], job(2, 10000, od=13, hours=(20, 40)), claims=[employer("2023-02-10")], year=2023)
        # Vek 21 let dosazeny 31. 12.: posledni splneny den je 30. 12.
        under = employer("2023-02-01", "2023-12-30", reason="vekDo21")
        self.granted(range(2, 12), job(february, hours=(40, 160)), claims=[under], year=2023)
        self.granted(february, job(range(2, 12), hours=(40, 160)), job(12, do=30, hours=(40, 160)), claims=[under], year=2023)
        self.refused([WHOLE], job(2), claims=[employer("2023-02-10")], year=2023)

    def test_effective(self):
        early = work(job([1, 2]), claims=[employer("2023-01-01", notice="2023-01-05")], year=2023)
        self.assertEqual([d["prekazky"] for d in early["slevyPojistneho"]], [["pred ucinnosti slevy"], []])
        for claim, year in ((employer("2022-01-01"), 2022), (pensioner("2024-01-01"), 2024), (seasonal("2025-05-01"), 2025)):
            jobs = job(5, 5000, kind="dpp" if claim["druh"] == "ovoceZelenina" else "pomer")
            with self.subTest(claim=claim), self.assertRaisesRegex(ValueError, "sleva platí až od"):
                work(jobs, claims=[claim], year=year)

    def test_notice(self):
        # Pojistne za rijen je splatne v patek 20. 11., za listopad kvuli nedeli az 21. 12. 2026.
        for month, day, granted in ((10, "2026-11-20", True), (10, "2026-11-21", False),
                                    (11, "2026-12-21", True), (11, "2026-12-22", False)):
            with self.subTest(day=day):
                claim = employer("2026-10-01", notice=day)
                self.granted([month], job(month), claims=[claim]) if granted else self.refused([LATE], job(month), claims=[claim])
        # Nejdrive mesic predem.
        self.granted([3], job(3), claims=[employer("2026-03-01", notice="2026-02-01")])
        self.refused(["predcasne oznameni"], job(3), claims=[employer("2026-03-01", notice="2026-01-31")])
        # Duchodce muze pozadat jeste posledni den mesice.
        self.granted([4, 5], job([4, 5]), claims=[pensioner("2026-01-01", request="2026-04-30")], side="slevaZamestnance")
        late = self.granted([5], job([4, 5]), claims=[pensioner("2026-01-01", request="2026-05-01")], side="slevaZamestnance")
        self.assertEqual([d["prekazky"] for d in late["slevyPojistneho"]], [[LATE], []])

    def test_weekly_hours(self):
        for hours, reasons in ((7.99, [WEEKLY]), (8, []), (30, []), (30.01, [WEEKLY]), (40, [WEEKLY])):
            with self.subTest(hours=hours):
                result = work(job(3, hours=(hours, 80)), claims=[employer("2026-01-01")])
                self.assertEqual(result["slevyPojistneho"][0]["prekazky"], reasons)
        claim = employer("2026-01-01", contract=2)
        self.refused([WEEKLY], job(3, hours=(20, 80)), job(3, 9000, contract=2, hours=(15, 50)), claims=[claim])
        # Navazujici pomery se nescitaji, dohody se nepocitaji vubec.
        self.granted([3], job(3, 9000, hours=(40, 20), do=10), job(3, 9000, contract=2, hours=(30, 40), od=11), claims=[claim])
        self.granted([3], job(3, 9000, kind="dpc"), job(3, contract=2, hours=(30, 138)), claims=[claim])

    def test_wage_limits(self):
        for year, limit in ((2023, 60486), (2026, 73451)):
            for reason in ("vek55", "vekDo21"):
                with self.subTest(year=year, reason=reason):
                    claim = [employer("2023-02-01", reason=reason)]
                    self.granted([3], job(3, limit, hours=(30, 138)), claims=claim, year=year)
                    self.refused([WAGE], job(3, limit + 1, hours=(30, 138)), claims=claim, year=year)
        # Hodinovy limit je v roce 2023 presne 463,726 Kc, od roku 2024 se vydelek i limit zaokrouhluji nahoru.
        claim = [employer("2023-02-01")]
        for year, amount in ((2023, 46372), (2026, 56400), (2027, 59500)):
            with self.subTest(year=year, hours=100):
                self.granted([3], job(3, amount, hours=(25, 100)), claims=claim, year=year)
                self.refused([HOURLY], job(3, amount + 1, hours=(25, 100)), claims=claim, year=year)
        # Oba limity plati za vsechny pomery u platce dohromady. Bez odpracovane hodiny se hodinovy nesleduje.
        self.refused([WAGE], job(3, 40000, hours=(15, 80)), job(3, 33452, contract=2, hours=(15, 58)), claims=claim)
        self.granted([3], job(3, 60000, hours=(20, 0)), claims=claim)

    def test_worked_hours(self):
        claim = [employer("2023-02-01")]
        self.granted([3], job(3, hours=(30, 150, 138)), claims=claim)
        self.refused([WORKED], job(3, hours=(30, 138.01)), claims=claim)
        self.granted([3], job(3, hours=(40, 200)), claims=[employer("2023-02-01", reason="vekDo21")])
        # Skonceni v pulce mesice krati limit az od roku 2024, nastup uz v roce 2023.
        self.granted([6], job(6, do=15, hours=(30, 100)), claims=claim, year=2023)
        self.refused([WORKED], job(6, do=15, hours=(30, 100)), claims=claim, year=2024)
        self.granted([6], job(6, do=15, hours=(30, 69)), claims=claim, year=2024)
        self.refused([WORKED], job(6, od=16, hours=(30, 70)), claims=claim, year=2023)

    def test_one_discount(self):
        two = [employer("2026-01-01", reason="studium"), employer("2026-01-01", reason="diteDo10")]
        result = self.granted([3], job(3), claims=two)
        self.assertEqual([d["prekazky"] for d in result["slevyPojistneho"]], [[], ["sleva uz uplatnena"]])
        self.assertEqual(slips(result, "slevaZamestnavatele"), [1000])
        # Kdyz prvni duvod v mesici neplati, sleva se opre o druhy.
        two[0]["do"] = "2026-03-15"
        self.assertEqual(slips(work(job(3), claims=two), "slevaZamestnavatele"), [1000])
        # Mezi zamestnavateli rozhoduje drivejsi oznameni, ne poradi v zapisu.
        claims = [employer("2026-01-01", notice="2026-01-09"), employer("2026-01-01", notice="2026-01-08", payer=2)]
        both = work(job(1), job(1, 10000, payer=2), claims=claims)
        self.assertEqual({p["platce"]: p["slevaZamestnavatele"] for p in both["vyplaty"]}, {1: 0, 2: 500})
        self.assertEqual({d["platce"]: d["prekazky"] for d in both["slevyPojistneho"]},
                         {1: ["drivejsi oznameni jineho zamestnavatele"], 2: []})

    def test_pensioner(self):
        # Sleva se pocita z uhrnu prijmu u platce vcetne dohody, podminky musi trvat cely mesic.
        jobs = job([3, 4], 10000), job([3, 4], 15000, contract=2, kind="dpp")
        result = self.granted([4], *jobs, claims=[pensioner("2026-03-02")], side="slevaZamestnance")
        self.assertEqual(slips(result, "slevaZamestnance"), [0, 1625])
        self.assertEqual(result["slevyPojistneho"][0]["prekazky"], [WHOLE])
        self.refused(["bez zakladu pojistneho"], job(3, 5000, kind="dpp"), claims=[pensioner("2026-01-01")])

    def test_seasonal(self):
        claim = [seasonal("2026-04-01", "2026-11-30")]
        result = self.granted([4], job(4, 48500, kind="dpp"), claims=claim, side="slevaZamestnance")
        self.assertEqual(slips(result, "socialniZamestnance"), [0])
        self.assertEqual(slips(result, "socialniZamestnavatele"), slips(result, "socialniZamestnavatelePredSlevou"))
        self.refused(["sezonni odmena nad limitem"], job(4, 48501, kind="dpp"), claims=claim)
        pair = job(4, 30000, kind="dpp"), job(4, 18501, contract=2, kind="dpp")
        over = work(*pair, claims=[*claim, seasonal("2026-04-01", contract=2)])
        self.assertEqual([d["prekazky"] for d in over["slevyPojistneho"]], [["sezonni odmena nad limitem"]] * 2)
        # Do limitu vstupuji jen sezonni dohody. Sleva duchodce se k sezonni neprida.
        once = work(*pair, claims=[*claim, pensioner("2026-01-01")])
        self.assertEqual(slips(once, "slevaZamestnance"), [2130])
        self.assertEqual({d["druh"]: d["prekazky"] for d in once["slevyPojistneho"]},
                         {"ovoceZelenina": [], "starobniDuchodce": ["sleva uz uplatnena"]})
        self.refused([WHOLE], job(12, 20000, kind="dpp"), claims=[seasonal("2026-04-01", "2026-12-15")])
        # Nad limitem zbyva duchodci jeho vlastni sleva.
        other = work(job(4, 48501, kind="dpp"), claims=[*claim, pensioner("2026-01-01")])
        self.assertEqual(slips(other, "slevaZamestnance"), [3153])

    def test_after_end(self):
        jobs = job(3), job(4, 3000, hours=None, sjednano=20000, poSkonceni=3)
        claims = [employer("2026-01-01"), pensioner("2026-01-01", "2026-03-31")]
        result = work(*jobs, claims=claims)
        self.assertEqual(slips(result, "slevaZamestnavatele"), [1000, 0])
        self.assertEqual(slips(result, "slevaZamestnance"), [1300, 195])
        # Doplatek se zapocte do limitu mzdy u noveho pomeru tehoz platce.
        self.refused([WAGE], *jobs, job(4, 71000, contract=2, hours=(30, 138)), claims=[employer("2026-04-01", contract=2)])

    def test_annual_maximum(self):
        # Od ledna do listopadu zbyva do maxima 2 350 416 Kc jen 416 Kc, z nichz se pojistne v prosinci jeste plati.
        jobs = job(range(1, 12), 213636, hours=(20, 120)), job(12, 20000)
        result = work(*jobs, claims=[employer("2026-01-01")])
        last = result["vyplaty"][-1]
        self.assertEqual(last["socialniZaklad"], 2350416 - 11 * 213636)
        self.assertEqual(last["slevaZamestnavatele"], -(-last["socialniZaklad"] * 5 // 100))

    def test_errors(self):
        march = job(3)
        for message, jobs, claims in (
                ("neznámý důvod", march, [employer("2026-01-01", reason="vek60")]),
                ("druh musí být", march, [dict(pensioner("2026-01-01"), druh="duchodce")]),
                ("k tomuto druhu slevy nepatří", march, [dict(pensioner("2026-01-01"), vztah=1)]),
                ("chybí vztah u tohoto plátce", march, [employer("2026-01-01", payer=2)]),
                ("jen k pracovnímu poměru", job(3, 15000, kind="dpp"), [employer("2026-01-01")]),
                ("jen k dohodě o provedení práce", march, [seasonal("2026-04-01")]),
                ("do předchází od", march, [pensioner("2026-03-02", "2026-03-01")]),
                ("se překrývají", march, [pensioner("2026-01-01", "2026-03-01"), pensioner("2026-03-01")]),
                ("doplňte hodiny u všech", march + job(3, contract=2, hours=None), [employer("2026-01-01")]),
                ("hodin je víc", job(3, hours=(20, 745)), [employer("2026-01-01")]),
                ("hodiny patří k", [dict(job(3, 15000, kind="dpp")[0], hodiny={"tydne": 20, "odpracovano": 10})], [])):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                work(jobs, claims=claims)
        for key in ("od", "oznameno", "duvod", "vztah"):
            claim = employer("2026-01-01")
            del claim[key]
            with self.subTest(missing=key), self.assertRaisesRegex(ValueError, key):
                work(march, claims=[claim])


class ToolTests(ScenarioCase):
    def test_linked_company(self):
        lines = ["rok 2026", 'firma sad "Sad"', 'osoba eva "Eva"', 'osoba petr "Petr"', "varianta A",
                 '  sad.mzda.eva = {"castka":24001,"hodiny":{"tydne":20,"odpracovano":80}}',
                 '  sad.mzda.petr = {"castka":24001,"hodiny":{"tydne":20,"odpracovano":80}}',
                 "  sad.starsiZisk = 0", "  sad.vyplataZisku = 0", "  eva.prohlaseniU = sad", "  petr.prohlaseniU = sad"]
        claim = '{"druh":"zaZamestnance","duvod":"vek55","platce":"sad","od":"2026-01-01","oznameno":"2026-01-05"}'
        retired = '{"druh":"starobniDuchodce","platce":"sad","od":"2026-01-01","zadost":"2026-01-05"}'
        lines += ["varianta B z A", f"  eva.slevyPojistneho = [{claim}]", f"  petr.slevyPojistneho = [{claim},{retired}]"]
        data = json.loads(self.cli("spocitej", self.write("\n".join(lines)), "--json"))
        plain, reduced = (v["firmy"]["sad"]["mzdoveMesice"][0] for v in data["varianty"])
        # Jedna sleva z uhrnu 48 002 Kc, ne dve zaokrouhlene zvlast.
        self.assertNotIn("slevaFirmy", plain)
        self.assertEqual((reduced["slevaFirmy"], plain["socialniFirmy"] - reduced["socialniFirmy"]), (2401, 2401))
        self.assertEqual(plain["socialniLidi"] - reduced["socialniLidi"], 1561)
        net = [{who: v["osoby"][who]["tokPoOdvodech"] for who in ("eva", "petr")} for v in data["varianty"]]
        self.assertEqual((net[1]["eva"] - net[0]["eva"], net[1]["petr"] - net[0]["petr"]), (0, 12 * 1561))
        missing = "\n".join(lines).replace('"platce":"sad"', '"platce":"jina"')
        self.assertIn("nevyplácí mzdu", self.cli("spocitej", self.write(missing, "jina.md"), error=True))

    def test_years(self):
        row = ('{"platce":1,"vztah":1,"mesic":%d,"druh":"pomer","sjednano":20000,"castka":20000,"prohlaseni":false,'
               '"hodiny":{"tydne":20,"odpracovano":80}}')
        claims = '[{"druh":"starobniDuchodce","platce":1,"od":"2025-06-01","do":"2026-02-28","zadost":"2025-06-02"}]'
        jobs = ",".join(row % m for m in (1, 2, 3))
        series = "\n".join(["roky", "rok 2025", "  prace.osoba = 1", f"  prace.vztahy = [{jobs}]",
                            f"  prace.slevyPojistneho = {claims}", "rok 2026 z 2025", "  kapital.ostatni = 1"])
        years = json.loads(self.cli("roky", self.write(series, "roky.md"), "--json"))["roky"]
        # Tri mzdy po 20 000 Kc, v dalsim roce se sleva 6,5 % vztahuje na leden a unor.
        self.assertEqual([year["castky"]["socialniZamestnance"] for year in years], [3 * 1420, 3 * 1420 - 2 * 1300])

    def test_report(self):
        lines = ["rok 2026", "varianta A", "  prace.osoba = 1", "  prace.vztahy = " + json.dumps(job([3, 4])),
                 "  prace.slevyPojistneho = " + json.dumps([employer("2026-03-02", notice="2026-03-02")])]
        shown = self.cli("zprava", self.write("\n".join(lines)), "--html")
        for text in ("Slevy na pojistném", "4.", "za zaměstnance u plátce 1 (3.): podmínky netrvaly celou dobu"):
            self.assertIn(text, shown)


if __name__ == "__main__":
    unittest.main()
