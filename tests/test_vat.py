"""DPH od zarazeni plneni po radky priznani a inkaso, vcetne sluzeb pres hranice."""

from datetime import date, timedelta
from decimal import Decimal
import json
import subprocess
import unittest

from fixtures import ROOT

from legal_form import compare, read_business
from model_cli import run_model


def vat(**fields):
    return run_model({"rok": 2026, **fields}, "dph", parse_float=Decimal)


def item(price=1000, rate=21, gross=False, **fields):
    return {"sazba": rate, "zarazeni": "Test sazby", "puvod": "Objednávka", "cena": price, "sDani": gross, **fields}


def sale(name="a", date="2026-03-05", price=1000, **fields):
    return {"id": name, "datum": date, "druh": "sluzba", **item(price, **fields)}


def payer(**fields):
    return vat(**{"platceOd": "2023-01-01", **fields})


def purchase(**fields):
    return {"id": "n", "sazba": 21, "zaklad": 4000, "dan": 840, "ucel": "plny",
            "datum": "2025-12-19", "doruceno": "2026-01-05", **fields}


def service(**fields):
    """Sluzba od dodavatele z jineho clenskeho statu, dan z ni priznava prijemce."""
    return {"id": "sw", "dodavatel": "registrovanyVEu", "plneni": "sluzbaPodleOdberatele", "datum": "2026-05-12",
            "zaklad": 10000, "sazba": 21, "ucel": "plny", **fields}


def export(**fields):
    """Sluzba pro firmu s DIC jineho clenskeho statu, dan z ni priznava odberatel."""
    return {"id": "k", "druh": "sluzba", "odberatel": "registrovanyVEu", "dic": "DE123456789",
            "plneni": "sluzbaPodleOdberatele", "datum": "2026-05-12", "cena": 50000, **fields}


def without(row, *keys):
    return {k: v for k, v in row.items() if k not in keys}


def declared(result, table="nakupy"):
    """Dny, ke kterym se prvni doklad priznava."""
    return [entry["datum"] for entry in result[table][0]["udalosti"]]


def valued(result):
    """Hodnoty sluzeb s mistem plneni mimo tuzemsko podle priznani a radku."""
    return [(p["do"], int(k), row["hodnota"]) for p in result["priznani"] for k, row in p["radky"].items()
            if isinstance(row, dict) and row.get("doklady") and "hodnota" in row]


def reported(result):
    """Souhrnna hlaseni jako konec obdobi, podavajici, lhuta a radky."""
    return [(h["do"], h["podava"], h["lhuta"]["den"], [(r["dic"], r["pocet"], r["hodnota"]) for r in h["radky"]])
            for h in result.get("souhrnnaHlaseni", [])]


def filed(result):
    """Priznani, ve kterych je dan nebo odpocet, s cisly pouzitych radku."""
    return [(p["od"], p["do"], p.get("podava", "platce"), p["vystup"], p["odpocet"],
             sorted(int(k) for k, row in p["radky"].items() if isinstance(row, dict) and row.get("doklady")))
            for p in result["priznani"] if p["vystup"] or p["odpocet"]]


def claim(day, value=840, **fields):
    return {"obdobi": day, "castka": value, **fields}


def correction(name, reason, date="2026-04-30", **fields):
    return {"id": name, "puvodni": "a", "duvod": reason, "datum": date, "usili": "2026-05-01",
            "vystaveno": date, "zjisteno": date, "doruceno": "2026-05-04", **fields}


class VatTests(unittest.TestCase):
    def test_lost_deposit(self):
        """§ 74 odst. 2: propadla zaloha snizi odpocet v obdobi, kdy se o ni platce dozvedel, bez pohybu penez."""
        def deposit(year, learned):
            paid = purchase(datum=f"{year}-02-10", doruceno=f"{year}-02-12", zaplaceno=f"{year}-02-10",
                            uplatneni=[claim(f"{year}-02-28", ctvrtletne=False)], puvodneCtvrtletne=False)
            lost = correction("o", "storno", learned, puvodni="n", usili=learned, doruceno=learned, protistranaCtvrtletne=False)
            before = dict(obrat2022=[]) if learned.startswith("2023") else {}
            return payer(rok=int(learned[:4]), platceOd="2020-01-01", nakupy=[paid], opravy=[lost], **before)
        for year, learned in ((2025, "2026-06-10"), (2025, "2027-12-10"), (2020, "2023-02-28")):
            result = deposit(year, learned)
            fix, = result["opravy"]
            self.assertEqual((fix["zaklad"], fix["dan"], fix["obdobi"]["od"]), (-4000, -840, learned[:8] + "01"))
            self.assertEqual(result["penize"]["tok"], 0)
        with self.assertRaisesRegex(ValueError, "po lhůtě"):
            deposit(2020, "2023-03-01")

    def test_2023_registration(self):
        before = [dict(mesic=2, obrat=1700000)]
        jan = sale(date="2023-01-31", price=300001)
        state = vat(rok=2023, obrat2022=before, prodeje=[jan])["registrace"]
        self.assertEqual((state["prihlaskaDo"], state["platceOd"]), ("2023-02-15", "2023-03-01"))
        feb = dict(jan, datum="2023-02-01")
        self.assertIsNone(vat(rok=2023, obrat2022=before, prodeje=[feb])["registrace"]["platceOd"])
        dec = sale(date="2023-12-30", price=2000001)
        later = vat(rok=2024, obrat2022=[], prodeje=[dec, sale("b", "2024-02-01", rate=12)])
        self.assertEqual(later["registrace2023"]["prihlaskaDo"], "2024-01-15")
        self.assertEqual(later["registrace"]["platceOd"], "2024-02-01")
        self.assertEqual(later["priznani"][0]["vystup"], 120)
        for extra in [{}, dict(obrat2023=[]), dict(obrat2022=[], obrat2023=[])]:
            with self.assertRaisesRegex(ValueError, "obrat202"):
                vat(rok=2023, **extra)

    def test_2023_rates(self):
        lines = [item(rate=rate) for rate in (21, 15, 10)]
        bill = vat(rok=2023, doklad=dict(polozky=lines))
        self.assertEqual([g["dan"] for g in bill["sazby"]], [210, 150, 100])
        sales = [sale(str(i), "2023-02-10", rate=line["sazba"],
                      platby=[dict(datum="2023-02-10", castka=1000 + 10 * line["sazba"])])
                 for i, line in enumerate(lines)]
        data = dict(platceOd="2020-01-01", prodeje=sales)
        for quarter in (True, False):
            out = vat(rok=2023, **data, ctvrtletne=quarter, pokracovani=quarter, minulyObrat=10000000)
            self.assertEqual(out["priznani"][0 if quarter else 1]["radky"]["2"]["dan"], 250)
        self.assertEqual(compare(read_business(dict(rok=2023, dph=data)))["prijmy"], 3000)
        for year, rate in ((2023, 12), (2024, 10), (2024, 15)):
            with self.assertRaisesRegex(ValueError, "sazba"):
                vat(rok=year, doklad=dict(polozky=[item(rate=rate)]))
        paid = dict(datum="2023-12-20", castka=575, urcite=True)
        s = sale(date="2024-02-01", rate=12, platby=[paid])
        with self.assertRaisesRegex(ValueError, "sazba"):
            payer(rok=2024, prodeje=[s])
        paid["sazba"] = 15
        result = payer(rok=2024, prodeje=[s])
        self.assertEqual([p["dan"] for p in result["prodeje"][0]["udalosti"]], [75, 60])
        self.assertEqual(result["priznani"][1]["vystup"], 60)
        bought = purchase(datum="2023-02-01", doruceno="2023-02-02", sazba=10, dan=400,
                          puvodneCtvrtletne=False, uplatneni=[claim("2024-01-01", 400)])
        change = correction("o", "sleva", "2024-01-03", vystaveno="2024-01-03", zjisteno="2024-01-03",
                            usili="2024-01-03", doruceno="2024-01-04", zaklad=100, puvodneCtvrtletne=False)
        records = payer(rok=2024, nakupy=[bought], prodeje=[sale(date="2023-02-01", rate=15)], opravy=[change])
        self.assertEqual(records["priznani"][0]["radky"]["2"]["dan"], -15)
        self.assertEqual(records["priznani"][0]["radky"]["41"]["dan"], 400)

    def test_price(self):
        for rate, total in [(21, 1210), (12, 1120)]:
            for price, gross in [(1000, False), (total, True)]:
                r = vat(doklad={"polozky": [item(price, rate, gross)]})
                self.assertEqual((r["zaklad"], r["dan"], r["celkem"]), (1000, total - 1000, total))
        r = vat(doklad={"polozky": [item(100, gross=True), item(1, 12, vedlejsi=1, sleva=1),
                                     item(sleva=1000)], "hotove": True})
        self.assertEqual(r["polozky"][0]["dan"], Decimal("17.36"))
        self.assertEqual(r["polozky"][2]["celkem"], 0)
        self.assertEqual((len(r["sazby"]), r["uhrada"], r["zaokrouhleni"]), (2, 101, Decimal("-0.12")))
        for key in ["sazba", "zarazeni", "puvod", "sDani"]:
            row = item()
            del row[key]
            with self.assertRaises(ValueError):
                vat(doklad={"polozky": [row]})

    def test_registration(self):
        for limit, exact, above in [(2000000, None, "2027-01-01"), (2536500, "2027-01-01", "2026-03-06")]:
            sales = [sale(price=limit)]
            self.assertEqual(vat(prodeje=sales)["registrace"]["platceOd"], exact)
            sales.append(sale("b", price=Decimal("0.01")))
            self.assertEqual(vat(prodeje=sales)["registrace"]["platceOd"], above)
        rows = [sale(price=2000001), sale("b", "2026-04-07", 1000000)]
        result = vat(prodeje=rows, keDni="2026-03-05", volba="2026-03-19")
        self.assertEqual((result["registrace"]["prihlaskaDo"], result["konecRoku"]["platceOd"]),
                         ("2026-03-19", "2026-03-06"))
        self.assertFalse(result["registrace"]["platce"])
        self.assertFalse(vat(prodeje=rows[:1])["pausalMoznyDleDph"])
        late = vat(prodeje=rows, volba="2026-03-20")["registrace"]
        self.assertEqual((late["platceOd"], late["druhaPrihlaskaDo"]), ("2026-04-08", "2026-04-21"))
        today = vat(prodeje=[sale(date="2025-12-30", price=2000001), sale("b", price=1210, gross=True)])
        self.assertEqual((today["registrace"]["platceOd"], today["registrace"]["obrat"]), ("2026-01-01", 1000))
        for mode, amount in [("osvobozenoObrat", 3000000), ("osvobozenoOstatni", 0), ("prilezitostneDoplnkove", 0)]:
            x = sale(rezim=mode, price=3000000)
            del x["sazba"]
            state = vat(prodeje=[x])["registrace"]
            self.assertEqual((state["obrat"], state["platceOd"]), (amount, None))
            if amount:
                self.assertEqual(vat(prodeje=[x, sale("b", "2026-04-01")])["registrace"]["platceOd"], "2026-04-02")
        self.assertEqual(payer(prodeje=[sale(mimoradnyProdejMajetku=True)])["registrace"]["obrat"], 0)

    def test_fs(self):
        cases = json.loads((ROOT / "validation/priklady/fs-dph-platcovstvi-2025.json").read_text())
        for case in cases["priklady"]:
            data = case["vstup"]
            rows = [sale(str(i), x["datum"], x["uplata"]) for i, x in enumerate(data["plneni"])]
            early = {"volba": rows[0]["datum"]} if data["drivejsiPlatcovstvi"] else {}
            if "obrat2023" in data:
                early["obrat2023"] = data["obrat2023"]
            state = vat(rok=data["rok"], prodeje=rows, **early)["registrace"]
            expected = case["hodnoty"]
            self.assertEqual(state["platceOd"] or "nevzniká", expected["platce"])
            if "prihlaska" in expected:
                self.assertEqual(state["prihlaskaDo"], expected["prihlaska"])
            if "obrat" in expected:
                self.assertEqual(state["obrat"], expected["obrat"])

    def test_rolling_transition(self):
        def start(month, amount):
            sold = sale(date=f"2022-{month:02}-01", price=amount)
            return vat(rok=2022, obrat2021=[], prodeje=[sold])["registrace"]["platceOd"]

        self.assertIsNone(start(10, 1000000))
        self.assertEqual(start(10, 1000001), "2022-12-01")
        for month in (11, 12):
            self.assertIsNone(start(month, 2000000))
            self.assertEqual(start(month, 2000001), f"2023-0{month - 10}-01")
        for year in [2020, 2021, 2022]:
            prior = {f"obrat{year-1}": [dict(mesic=2, obrat=1000000)]}
            for month in [1, 2]:
                sold = sale(date=f"{year}-0{month}-01", price=1)
                state = vat(rok=year, prodeje=[sold], **prior)["registrace"]
                self.assertEqual(state["platceOd"], f"{year}-03-01" if month == 1 else None)

    def test_leap_year_2020(self):
        sold = sale(date="2020-02-29", price=1000001, rate=15)
        result = vat(rok=2020, obrat2019=[], prodeje=[sold])
        self.assertEqual(result["registrace"]["platceOd"], "2020-04-01")
        with self.assertRaisesRegex(ValueError, "datum"):
            vat(rok=2021, obrat2020=[], prodeje=[dict(sold, datum="2021-02-29")])

    def test_rolling(self):
        prior = [dict(mesic=2, obrat=1500000), dict(mesic=11, obrat=200000)]
        first = sale(date="2024-01-03", price=300000)
        second = sale("b", "2024-02-01", 1)
        batch = dict(rok=2024, obrat2023=prior, prodeje=[second, first])
        jan = vat(**batch, keDni="2024-01-31")
        self.assertEqual(jan["registrace"]["obratZa12Mesicu"], 2000000)
        self.assertIsNone(jan["konecRoku"]["platceOd"])
        feb = vat(**batch, keDni="2024-02-29")["registrace"]
        self.assertEqual((feb["obrat"], feb["obratZa12Mesicu"]), (300001, 500001))
        first["cena"] += Decimal("0.01")
        state = vat(**batch)["registrace"]
        self.assertEqual((state["nizsi"], state["prihlaskaDo"], state["platceOd"]),
                         ("2024-01-03", "2024-02-15", "2024-03-01"))
        self.assertIsNone(state["vyssi"])
        self.assertFalse(vat(**batch)["pausalMoznyDleDph"])
        for bad in [None, prior * 2, [dict(mesic=1, obrat=3)], [dict(mesic=2, obrat=2000001)]]:
            with self.assertRaisesRegex(ValueError, "obrat2023"):
                vat(**dict(batch, obrat2023=bad))
        with self.assertRaisesRegex(ValueError, "volba"):
            vat(**batch, volba="2024-01-05")

    def test_rolling_exempt(self):
        sale24 = sale(date="2024-01-03", price=500001, rezim="osvobozenoObrat")
        del sale24["sazba"]
        for only in (False, True):
            prior = [dict(mesic=2, obrat=1500000, jenBezNaroku=only)]
            state = vat(rok=2024, obrat2023=prior, prodeje=[sale24])["registrace"]
            self.assertEqual((state["jenBezNaroku"], state["platceOd"]),
                             (only, None if only else "2024-03-01"))

    def test_exempt_with_supply_outside_turnover(self):
        """§ 6: sluzba do ciziny ani mimoradny prodej majetku do obratu nepatri. Kdo je uskutecni, ale uz nema
        jen osvobozena plneni bez naroku, a najem nad limit z nej udela platce."""
        def rent(year, month="03"):
            return without(sale("najem", f"{year}-{month}-05", 3000000, rezim="osvobozenoObrat"), "sazba")
        def status(year, *sold):
            history = {"obrat2023": []} if year == 2024 else {}
            end = vat(rok=year, prodeje=[rent(year), *sold], **history)["konecRoku"]
            return end["platceOd"], end["prihlaskaDo"], end["obrat"], end["jenBezNaroku"]
        for year, outside, expected in (
                (2024, None, (None, None)), (2024, "2024-01-05", ("2024-05-01", "2024-04-15")),
                (2024, "2024-05-05", ("2024-07-01", "2024-06-17")), (2026, None, (None, None)),
                (2026, "2026-01-05", ("2026-03-06", "2026-03-19")), (2026, "2026-05-05", (None, None))):
            kinds = [[]] if outside is None else [
                [export(datum=outside, cena=10000)], [without(export(datum=outside, cena=10000, odberatel="mimoEu"), "dic")],
                [sale("stroj", outside, 10000, mimoradnyProdejMajetku=True)]]
            for sold in kinds:
                with self.subTest(year=year, outside=outside, sold=sold):
                    self.assertEqual(status(year, *sold), (*expected, 3000000, expected[0] is None))
        # Osvobozena sluzba ani sluzba zdarma nic nemeni.
        for sold in (without(export(datum="2026-01-05", plneni="osvobozenaSluzba"), "dic"), export(datum="2026-01-05", cena=0)):
            self.assertIsNone(status(2026, sold)[0])
        # Obrat prekrocil uz lonsky najem. Letos rozhodne nove prekroceni po sluzbe do ciziny, ne sluzba sama.
        lease = dict(rent(2025), id="lonsky")
        self.assertIsNone(status(2026, lease)[0])
        self.assertEqual(status(2026, lease, export(datum="2026-01-05"))[0], "2026-03-06")
        self.assertEqual(status(2026, lease, sale("k", "2026-02-02"))[0], "2026-02-03")

    def test_transition(self):
        for date, due, start in [("2024-05-04", "2024-06-17", "2024-07-01"),
                                 ("2024-11-05", "2024-12-16", "2025-01-01"),
                                 ("2024-12-10", "2025-01-15", "2025-02-01")]:
            state = vat(rok=2024, obrat2023=[], prodeje=[sale(date=date, price=3000000)])["registrace"]
            self.assertEqual((state["prihlaskaDo"], state["platceOd"], state["vyssi"]), (due, start, None))
        dec = sale(date="2024-12-10", price=2000001)
        jan = sale("b", "2025-01-15", 2536501)
        after = sale("c", "2025-01-16", 1210, gross=True)
        result = vat(rok=2025, obrat2023=[], prodeje=[dec, jan, after])
        self.assertEqual(result["registrace2024"]["platceOd"], "2025-02-01")
        self.assertEqual(result["registrace2024"]["prihlaskaDo"], "2025-01-15")
        self.assertEqual(result["registrace"]["prihlaskaDo"], "2025-01-29")
        self.assertEqual(result["registrace"]["obrat"], 2537501)
        self.assertEqual([r["dan"] for r in result["prodeje"]], [0, 0, 210])
        self.assertEqual(result["priznani"][0]["od"], "2025-01-16")
        exempt = dict(dec, rezim="osvobozenoObrat")
        del exempt["sazba"]
        self.assertIsNone(vat(rok=2025, obrat2023=[], prodeje=[exempt, after])["konecRoku"]["platceOd"])
        with self.assertRaisesRegex(ValueError, "obrat2023"):
            vat(rok=2025, prodeje=[dec, jan])

    def test_2024_returns(self):
        sold = sale(date="2024-02-29", price=10000, platby=[dict(datum="2024-03-01", castka=12100)])
        bought = purchase(datum="2024-02-21", doruceno="2024-02-28", zaplaceno="2024-02-28",
                          uplatneni=[claim("2024-02-29")])
        data = dict(platceOd="2022-01-01", prodeje=[sold], nakupy=[bought],
                    vyporadani=[dict(obdobi="2024-02-01", datum="2024-03-25", odvod=1260)])
        r = vat(rok=2024, **data)
        feb = r["priznani"][1]
        self.assertEqual((feb["do"], feb["vystup"], feb["odpocet"], feb["vlastniDan"], feb["odvedeno"]),
                         ("2024-02-29", 2100, 840, 1260, 1260))
        form = compare(read_business(dict(rok=2024, dph=data)))
        self.assertEqual((form["prijmy"], form["vydaje"], r["penize"]["tok"]), (10000, 4000, 6000))
        quarter = dict(data, ctvrtletne=True, pokracovani=True, minulyObrat=10000000)
        q = vat(rok=2024, **quarter)
        self.assertEqual((len(q["priznani"]), q["priznani"][0]["vlastniDan"]), (4, 1260))
        self.assertEqual(q["nakupy"][0]["lhuta"], "2027-04-01")
        with self.assertRaisesRegex(ValueError, "ctvrtletne"):
            vat(rok=2024, **dict(quarter, minulyObrat=10000001))
        self.assertEqual(len(payer(rok=2025, ctvrtletne=True, pokracovani=True,
                                   minulyObrat=15000000)["priznani"]), 4)
        later = dict(bought, puvodneCtvrtletne=False, uplatneni=[claim("2024-12-20", 400, ctvrtletne=False),
                                                                claim("2025-01-03", 440)])
        self.assertEqual(payer(rok=2025, nakupy=[later])["priznani"][0]["odpocet"], 440)

    def test_2024_price_limit(self):
        def run(date, **flags):
            sale24 = sale(date="2024-01-11")
            change = correction("o", "sleva", date, vystaveno=date, zjisteno=date,
                                usili=date, doruceno=date, zaklad=100, **flags)
            return payer(rok=2027, prodeje=[sale24], opravy=[change])["priznani"]
        with self.assertRaisesRegex(ValueError, "puvodneCtvrtletne"):
            run("2027-01-31")
        self.assertEqual(run("2027-01-31", puvodneCtvrtletne=False)[0]["vystup"], -21)
        with self.assertRaisesRegex(ValueError, "2027-01-31"):
            run("2027-02-01", puvodneCtvrtletne=False)
        self.assertEqual(run("2027-03-31", puvodneCtvrtletne=True)[2]["vystup"], -21)
        with self.assertRaisesRegex(ValueError, "2027-03-31"):
            run("2027-04-01", puvodneCtvrtletne=True)

    def test_advances(self):
        payments = [{"datum": "2026-01-09", "castka": 605, "urcite": True},
                    {"datum": "2026-02-11", "castka": 242, "urcite": True}]
        r = payer(prodeje=[sale(platby=payments)])
        self.assertEqual([p["vystup"] for p in r["priznani"][:3]], [105, 42, 63])
        self.assertEqual(r["prodeje"][0]["zbyvaUhradit"], 363)
        self.assertEqual(r["registrace"]["obrat"], 1000)
        r = payer(prodeje=[sale(platby=payments, price=400)])
        self.assertEqual([p["vystup"] for p in r["priznani"][:3]], [105, 42, -63])
        self.assertEqual(r["prodeje"][0]["zbyvaUhradit"], -363)
        payments[1].update(sazba=12, castka=224)
        r = payer(prodeje=[sale(platby=payments[::-1], price=400)])
        self.assertEqual([(x["sazba"], x["dan"]) for x in r["prodeje"][0]["udalosti"]],
                         [(21, 105), (12, 24), (12, -24), (21, -21)])
        r = vat(rozhodnuti="2026-01-31", prodeje=[sale(platby=payments)])
        self.assertEqual([x["dan"] for x in r["prodeje"][0]["udalosti"]], [24, 168])
        uncertain = [dict(payments[0], urcite=False)]
        r = payer(prodeje=[sale(platby=uncertain, vystaveno="2026-02-24")])
        self.assertEqual([p["vystup"] for p in r["priznani"][:3]], [0, 210, 0])
        r = payer(prodeje=[sale(druh="dilo", smluvniDen="2026-02-28", vystaveno="2026-01-12")])
        self.assertEqual(r["prodeje"][0]["uskutecneni"], "2026-02-28")

    def test_deduction(self):
        r = payer(nakupy=[purchase(uplatneni=[claim("2026-01-01", 210), claim("2026-05-01", 420)])])
        n = r["nakupy"][0]
        self.assertEqual((n["nejdrive"]["od"], n["zbyva"], n["lhuta"]), ("2026-01-01", 210, "2027-12-31"))
        self.assertEqual(r["priznani"][4]["radky"]["40"]["zaklad"], 2000)
        self.assertEqual(n["posledniMesic"]["do"], "2027-11-30")
        self.assertEqual(n["posledniCtvrtleti"]["do"], "2027-09-30")
        old = payer(nakupy=[purchase(datum="2024-02-27", puvodneCtvrtletne=False)])["nakupy"][0]
        self.assertEqual(old["lhuta"], "2027-03-01")
        pending = purchase()
        del pending["doruceno"]
        self.assertEqual(payer(nakupy=[pending])["nakupy"][0]["stav"], "chybiDoklad")
        excluded = payer(nakupy=[purchase(ucel="reprezentace")])["nakupy"][0]
        self.assertEqual((excluded["narok"], excluded["stav"]), (0, "bezNaroku"))
        # Darek do 500 Kc bez dane je z vylouceni reprezentace vynaty (§ 13 odst. 7 pism. c).
        gift = payer(nakupy=[purchase(zaklad=400, dan=84)])["nakupy"][0]
        self.assertEqual((gift["narok"], gift["stav"]), (84, "kUplatneni"))
        for claims in [[claim("2025-12-31", ctvrtletne=False)], [claim("2026-01-31"), claim("2026-03-01")],
                       [claim("2026-01-31", 1), claim("2026-01-31", 1)]]:
            with self.assertRaises(ValueError):
                payer(nakupy=[purchase(uplatneni=claims)])
        with self.assertRaises(ValueError):
            payer(nakupy=[purchase(ucel="smiseny")])
        for quarter, ok, wrong in [(False, "2027-11-01", "2027-12-01"), (True, "2027-09-30", "2027-10-01")]:
            q = dict(rok=2027, ctvrtletne=quarter, minulyObrat=15000000, pokracovani=True)
            self.assertEqual(payer(**q, nakupy=[purchase(uplatneni=[claim(ok)])])["nakupy"][0]["zbyva"], 0)
            for x in [claim(wrong), claim(ok, podano="2028-01-01")]:
                with self.assertRaises(ValueError):
                    payer(**q, nakupy=[purchase(uplatneni=[x])])

    def test_frequency_and_refund(self):
        q = dict(ctvrtletne=True, minulyObrat=15000000, oznameno="2026-01-30")
        r = payer(**q, nespolehlivyOd="2026-04-10")
        self.assertEqual([x["do"] for x in r["priznani"][:3]], ["2026-03-31", "2026-06-30", "2026-07-31"])
        self.assertEqual(r["priznani"][0]["lhuta"]["den"], "2026-04-27")
        for invalid in [dict(platceOd="2025-05-01"), dict(minulyObrat=15000001), dict(skupina=True),
                        dict(oznameno="2026-02-03")]:
            with self.assertRaises(ValueError):
                payer(**{**q, **invalid})
        r = payer(nakupy=[purchase(uplatneni=[claim("2026-01-01")])],
                  vyporadani=[{"obdobi": "2026-01-01", "datum": "2026-03-07", "vratka": 400}])
        p = r["priznani"][0]
        self.assertEqual((p["nadmernyOdpocet"], p["vraceno"], r["penize"]["tok"]), (840, 400, 400))

    def test_settlement_period(self):
        """Platbu, ktera nepatri k zadnemu priznani, vypocet neprejde mlcenim."""
        paid = [{"obdobi": "2026-05-01", "datum": "2026-06-25", "odvod": 2100}]
        self.assertEqual(vat(nakupy=[service()], vyporadani=paid)["priznani"][0]["odvedeno"], 2100)
        for rows in (dict(nakupy=[service(datum="2026-06-12")]), dict(platceOd="2026-05-15"), {}):
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, r"vyporadani\[0\]\.obdobi: k 2026-05-01"):
                vat(vyporadani=paid, **rows)
        # Priznani za jiny rok evidence nesestavuje, platbu ale zapocte do toku.
        self.assertEqual(vat(vyporadani=[dict(paid[0], obdobi="2025-12-01", datum="2026-01-26")])["penize"]["odvedeno"], 2100)

    def test_correction_refusals(self):
        """Odmitnuta oprava rekne, proc ji evidence neumi a co s tim."""
        fix = correction("o", "sleva", zaklad=100)
        partly = purchase(datum="2026-02-10", doruceno="2026-02-12", uplatneni=[claim("2026-02-28", 400)])
        rated = sale(date="2024-01-10", rate=12, platby=[{"datum": "2023-12-20", "castka": 500, "urcite": True, "sazba": 15}])
        for rows, original, message in (
                (dict(prodeje=[sale()]), "chybi", "mezi prodeji ani nákupy není"),
                (dict(prodeje=[sale()], platceOd="2026-04-01"), "a", "nebyl zdaněný"),
                (dict(nakupy=[partly]), "n", "celý odpočet v jediném období"),
                (dict(prodeje=[rated]), "a", "jinou sazbu"),
                (dict(prodeje=[sale(date="2026-06-30", platby=[{"datum": "2026-03-10", "castka": 1210, "urcite": True}])]),
                 "a", "zapište jako původní doklad jen tuto zálohu")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                payer(**dict(rows, opravy=[dict(fix, puvodni=original)]))
        # Zalohu zapsanou jako samostatny doklad uz stornovat jde.
        deposit = sale(date="2026-03-10", price=1210, gross=True)
        cancelled = payer(prodeje=[deposit], opravy=[correction("o", "storno")])
        self.assertEqual([p["vystup"] for p in cancelled["priznani"]][2:5], [210, 0, -210])

    def test_corrections(self):
        rows = [correction("b", "vraceni", zaklad=250), correction("c", "storno")]
        r = payer(prodeje=[sale()], opravy=rows)
        self.assertEqual((r["registrace"]["obrat"], sum(x["vystup"] for x in r["priznani"])), (0, 0))
        self.assertEqual([x["vystup"] for x in r["priznani"][2:5]], [210, 0, -210])
        with self.assertRaises(ValueError):
            payer(prodeje=[sale()], opravy=rows + [correction("d", "sleva", zaklad=50)])
        change = correction("b", "sleva", zaklad=100)
        r = payer(prodeje=[sale(rate=12), sale("x", date="2026-05-04")], opravy=[change])
        adj = r["opravy"][0]
        self.assertEqual((adj["dan"], adj["dodavatel"]), (-12, "2026-05-01"))
        self.assertEqual((adj["obdobiDodavatele"]["od"], adj["obdobiOdberatele"]["od"]),
                         ("2026-05-01", "2026-04-01"))
        r = payer(nakupy=[purchase(datum="2026-01-02", uplatneni=[claim("2026-01-15")])],
                  opravy=[dict(change, puvodni="n")])
        self.assertEqual(r["priznani"][3]["odpocet"], -21)
        r = payer(prodeje=[sale()], opravy=[correction("b", "chyba", spravnaSazba=12)])
        p = r["priznani"][2]
        self.assertEqual((p["predOpravouChyb"], p["zmenaDodatecnym"], p["vystup"]), (210, -90, 120))
        self.assertEqual((p["radky"]["1"]["dan"], p["radky"]["2"]["dan"]), (0, 120))

    def test_untaxed_purchase_correction(self):
        """Sleva na nakup bez dane snizi naklad jen o cenu, dan na dokladu nebyla."""
        bought = purchase(datum="2026-02-10", doruceno="2026-02-12", zaplaceno="2026-02-12", zaklad=1000, dan=0,
                          dodavatel="tuzemsky")
        for reason, sign in (("sleva", -1), ("zvyseni", 1), ("storno", -10)):
            value = {} if reason == "storno" else {"zaklad": 100}
            fix = correction("o", reason, puvodni="n", zaplaceno="2026-05-04", **value)
            result = payer(nakupy=[bought], opravy=[fix])
            self.assertEqual([result["opravy"][0][k] for k in ("zaklad", "dan")], [100 * sign, 0])
            self.assertEqual([result["penize"][k] for k in ("naklady", "vydaje", "tok")],
                             [1000 + 100 * sign, 1000 + 100 * sign, -1000 - 100 * sign])

    def test_examples_and_cents(self):
        record = json.loads((ROOT / "validation/priklady/fs-dph-odpocet-2025.json").read_text())
        data = record["priklady"][0]["vstup"]
        for q, end in [(False, "2025-07-31"), (True, "2025-09-30")]:
            result = vat(**data, ctvrtletne=q, pokracovani=q, minulyObrat=100000)["nakupy"][0]
            self.assertEqual((result["nejdrive"]["do"], result["lhuta"]), (end, "2027-12-31"))
        p = sale(gross=True, platby=[{"datum": "2026-03-05", "castka": 1000}])
        r = compare(read_business({"rok": 2026, "dph": {"platceOd": "2026-03-01", "prodeje": [p]}}))
        self.assertEqual((r["dph"]["penize"]["prijmy"], r["prijmy"]), (Decimal("826.45"), 826))
        self.assertTrue(any("haléřích" in s for s in r["predpoklady"]))
        r = payer(nakupy=[purchase(datum="2026-02-01", doruceno="2026-02-17", majetek=True,
                                  zaplaceno="2026-03-01")])
        self.assertEqual((r["penize"]["porizovaciCena"], r["penize"]["naklady"], r["penize"]["tok"]),
                         (4000, 0, -4840))
        sale_at_year_end = sale(date="2026-12-31", vystaveno="2027-01-03")
        r = payer(prodeje=[sale_at_year_end])
        self.assertEqual((r["penize"]["fakturace"], r["penize"]["vynosy"]), (0, 1000))

    def test_cash_and_comparison(self):
        s = sale(date="2026-12-19", platby=[{"datum": "2027-01-05", "castka": 1210}])
        evidence = {"platceOd": "2026-12-01", "prodeje": [s],
                    "vyporadani": [{"obdobi": "2026-12-01", "datum": "2027-01-25", "odvod": 210}]}
        first, second = [compare(read_business({"rok": y, "dph": evidence})) for y in (2026, 2027)]
        self.assertEqual((first["prijmy"], first["ziskSro"], first["dph"]["penize"]["tok"]), (0, 1000, 0))
        self.assertEqual((second["prijmy"], second["ziskSro"], second["dph"]["penize"]["tok"]), (1000, 0, 1000))
        rows = json.loads(subprocess.check_output([ROOT / "berne", "dph", ROOT / "examples/scenare/dph.md",
                                                   "--json", "--formy"]))["varianty"]
        self.assertEqual([x["penize"]["tok"] for x in rows], [6000, 8100])
        for row in rows:
            self.assertFalse(any("paušální režim" in x["forma"] for x in row["srovnani"]["formy"]))
            p = row["penize"]
            self.assertEqual(p["tok"], p["inkaso"] - p["uhrazenoDodavatelum"] - p["odvedeno"] + p["vraceno"])

    def test_foreign_software(self):
        """Stejna sluzba u neplatce a platce, vcetne radku, lhut a penez."""
        settled = [{"obdobi": "2026-05-01", "datum": "2026-06-25", "odvod": 2100}]
        for supplier, line in (("registrovanyVEu", 5), ("ostatniNeusazeny", 12)):
            for rate, tax, shift in ((21, 2100, 0), (12, 1200, 1)):
                with self.subTest(supplier=supplier, rate=rate):
                    bought = service(dodavatel=supplier, sazba=rate, zaplaceno="2026-05-20")
                    person = vat(nakupy=[bought], vyporadani=[dict(settled[0], odvod=tax)])
                    self.assertEqual(person["identifikovanaOsoba"],
                                     {"od": "2026-05-12", "do": None, "prihlaskaDo": "2026-05-27"})
                    self.assertEqual(filed(person), [("2026-05-01", "2026-05-31", "identifikovanaOsoba", tax, 0, [line + shift])])
                    self.assertEqual(len(person["priznani"]), 1)
                    self.assertEqual((person["priznani"][0]["lhuta"]["den"], person["priznani"][0]["odvedeno"]), ("2026-06-25", tax))
                    self.assertTrue(person["pausalMoznyDleDph"])
                    self.assertFalse(person["konecRoku"]["platce"])
                    cash = person["penize"]
                    self.assertEqual([cash[k] for k in ("uhrazenoDodavatelum", "odvedeno", "vydaje", "naklady", "tok")],
                                     [10000, tax, 10000 + tax, 10000 + tax, -10000 - tax])
                    payed = payer(nakupy=[dict(bought, uplatneni=[claim("2026-05-31", tax)])])
                    self.assertNotIn("identifikovanaOsoba", payed)
                    self.assertEqual(filed(payed), [("2026-05-01", "2026-05-31", "platce", tax, tax, [line + shift, 43 + shift])])
                    self.assertEqual(len(payed["priznani"]), 12)
                    self.assertFalse(payed["pausalMoznyDleDph"])
                    cash = payed["penize"]
                    self.assertEqual([cash[k] for k in ("uhrazenoDodavatelum", "odvedeno", "vydaje", "naklady", "tok")],
                                     [10000, 0, 10000, 10000, -10000])

    def test_foreign_prepayment(self):
        """§ 6h a § 24: uplata predem a zmena od roku 2025. Den vystaveni dokladu nerozhoduje."""
        first = service(datum="2024-03-10", zaplaceno="2024-02-20", urcite=True, vystaveno="2024-02-20", doruceno="2024-02-20")
        for known, taxed, since, due in ((None, "2024-03-10", "2024-03-10", "2024-03-25"),
                                         ("2024-01-05", "2024-02-20", "2024-01-05", None)):
            history = {"identifikovanaOd": known} if known else {}
            result = vat(rok=2024, obrat2023=[], nakupy=[first], **history)
            self.assertEqual(declared(result), [taxed])
            self.assertEqual(result["identifikovanaOsoba"], {"od": since, "do": None, "prihlaskaDo": due})
        for day, paid, expected in [("2025-01-10", "2024-12-20", "2025-01-10"), ("2025-01-10", "2025-01-02", "2025-01-02"),
                                    ("2026-01-10", "2025-12-20", "2025-12-20")]:
            with self.subTest(day=day, paid=paid):
                bought = service(datum=day, zaplaceno=paid, urcite=True)
                result = vat(rok=int(day[:4]), nakupy=[bought])
                self.assertEqual((declared(result), result["identifikovanaOsoba"]["od"]), ([expected], expected))
                self.assertEqual(len(result["priznani"]), int(expected[:4] == day[:4]))
        # Neurcite plneni a uplata po poskytnuti den nemeni.
        for changes in ({"zaplaceno": "2026-05-01", "urcite": False}, {"zaplaceno": "2026-06-30"}, {}):
            self.assertEqual(declared(vat(nakupy=[service(**changes)])), ["2026-05-12"])
        # U platce rozhoduje uplata i pred rokem 2025.
        early = payer(rok=2024, nakupy=[service(datum="2024-03-10", zaplaceno="2024-02-20", urcite=True)])
        self.assertEqual((declared(early), early["nakupy"][0]["udalosti"][0]["obdobi"]["do"]), (["2024-02-20"], "2024-02-29"))
        # Sazba se ridi dnem dane, ne dnem poskytnuti.
        old = payer(rok=2023, nakupy=[service(datum="2024-01-10", zaplaceno="2023-12-20", urcite=True, sazba=15)])
        self.assertEqual(filed(old), [("2023-12-01", "2023-12-31", "platce", 1500, 0, [6])])
        with self.assertRaisesRegex(ValueError, "sazba"):
            payer(nakupy=[service(sazba=15)])

    def test_identified_becomes_payer(self):
        """Dan pred platcovstvim nema odpocet a patri do vlastniho priznani. Lhuta bezi od konce mesice."""
        early, late = service(id="a", datum="2026-05-10"), service(id="b", datum="2026-05-20", uplatneni=[claim("2026-05-31", 2100)])
        paid = [{"obdobi": "2026-05-14", "datum": "2026-06-25", "odvod": 2100}]
        result = vat(platceOd="2026-05-15", nakupy=[early, late], vyporadani=paid)
        self.assertEqual(result["identifikovanaOsoba"], {"od": "2026-05-10", "do": "2026-05-14", "prihlaskaDo": "2026-05-25"})
        self.assertEqual(filed(result), [("2026-05-01", "2026-05-14", "identifikovanaOsoba", 2100, 0, [5]),
                                         ("2026-05-15", "2026-05-31", "platce", 2100, 2100, [5, 43])])
        self.assertEqual([(p["lhuta"]["den"], p["odvedeno"]) for p in result["priznani"][:2]], [("2026-06-25", 2100), ("2026-06-25", 0)])
        self.assertEqual([p["neodpoctenaDan"] for p in result["nakupy"]], [2100, 0])
        self.assertNotIn("identifikovanaOsoba", vat(platceOd="2026-05-15", nakupy=[late]))
        # Prekroceni obratu podle prodeju ma prednost pred identifikovanou osobou.
        over = vat(prodeje=[sale("c", "2026-05-14", 2600000)], nakupy=[early, late])
        self.assertEqual((over["konecRoku"]["platceOd"], over["identifikovanaOsoba"]["do"]), ("2026-05-15", "2026-05-14"))

    def test_identified_months(self):
        """Dve sluzby v jednom mesici tvori jedno priznani, mesice bez dane se nepodavaji."""
        rows = [service(id=f"n{i}", datum=d, zaklad=v) for i, (d, v) in enumerate(
            [("2026-02-03", 100.02), ("2026-02-27", 100.03), ("2026-11-30", 1000)])]
        result = vat(identifikovanaOd="2023-04-01", nakupy=rows)
        self.assertEqual(result["identifikovanaOsoba"], {"od": "2023-04-01", "do": None, "prihlaskaDo": None})
        self.assertEqual([(p[1], p[3]) for p in filed(result)], [("2026-02-28", 42), ("2026-11-30", 210)])
        self.assertEqual(result["priznani"][1]["lhuta"]["den"], "2026-12-28")
        self.assertEqual(vat(identifikovanaOd="2023-04-01")["priznani"], [])

    def test_foreign_claims(self):
        """§ 73 odst. 1 pism. b) a odst. 3: bez doruceneho dokladu a po uplynuti obecne lhuty."""
        old = service(datum="2020-03-10", uplatneni=[claim("2026-01-31", 2100)])
        result = payer(platceOd="2020-01-01", nakupy=[old])
        self.assertEqual(filed(result), [("2026-01-01", "2026-01-31", "platce", 0, 2100, [43])])
        open_claim, = payer(nakupy=[service()])["nakupy"]
        self.assertEqual([open_claim[k] for k in ("stav", "narok", "kUplatneni", "lhuta", "posledniMesic")],
                         ["kUplatneni", 2100, 2100, None, None])
        self.assertEqual(open_claim["nejdrive"], {"od": "2026-05-01", "do": "2026-05-31"})
        parts = payer(nakupy=[service(uplatneni=[claim("2026-05-31", 2000), claim("2026-07-31", 100)])])
        self.assertEqual([p[3:5] for p in filed(parts)], [(2100, 2000), (0, 100)])
        for changes in ([claim("2026-04-30", 2100)], [claim("2026-05-31", 2100, podano="2026-05-31")]):
            with self.assertRaisesRegex(ValueError, "období končí před vznikem daně"):
                payer(nakupy=[service(uplatneni=changes)])
        with self.assertRaisesRegex(ValueError, "nárok na odpočet nemá"):
            vat(nakupy=[service(uplatneni=[claim("2026-05-31", 2100)])])

    def test_undeducted_tax_in_costs(self):
        """V ucetnictvi rozhoduje sluzba, v danove evidenci platba dodavateli a pozdeji platba dane."""
        bought = service(datum="2026-12-10", zaplaceno="2026-12-15")
        paid = [{"obdobi": "2026-12-31", "datum": "2027-01-25", "odvod": 2100}]
        costs = [vat(rok=y, nakupy=[bought], vyporadani=paid)["penize"] for y in (2026, 2027)]
        self.assertEqual([[c[k] for k in ("vydaje", "naklady", "tok")] for c in costs], [[10000, 12100, -10000], [2100, 0, -2100]])
        unpaid = vat(nakupy=[bought])["penize"]
        self.assertEqual((unpaid["vydaje"], unpaid["naklady"], unpaid["odvedeno"]), (10000, 12100, 0))
        asset = vat(nakupy=[dict(bought, majetek=True)], vyporadani=paid)["penize"]
        self.assertEqual([asset[k] for k in ("vydaje", "naklady", "porizovaciCena")], [0, 0, 12100])
        blocked = payer(nakupy=[service(ucel="bezNaroku", zaplaceno="2026-05-12")],
                        vyporadani=[{"obdobi": "2026-05-31", "datum": "2026-06-25", "odvod": 2100}])
        self.assertEqual((blocked["nakupy"][0]["stav"], blocked["penize"]["vydaje"], blocked["penize"]["tok"]),
                         ("bezNaroku", 12100, -12100))

    def test_identified_keeps_flat_regime(self):
        """§ 2a odst. 1 a § 7a odst. 1 ZDP: registrace identifikovane osoby pausalni rezim nevylucuje."""
        evidence = {"prodeje": [sale(price=900000, platby=[{"datum": "2026-03-05", "castka": 900000}])],
                    "nakupy": [service(zaplaceno="2026-05-12")],
                    "vyporadani": [{"obdobi": "2026-05-31", "datum": "2026-06-25", "odvod": 2100}]}
        forms = {r["forma"]: r["cistaCastka"] for r in compare(read_business({"rok": 2026, "dph": evidence}))["formy"]}
        plain = {**evidence, "nakupy": [purchase(datum="2026-05-12", zaklad=12100, dan=0, zaplaceno="2026-05-12")], "vyporadani": []}
        same = {r["forma"]: r["cistaCastka"] for r in compare(read_business({"rok": 2026, "dph": plain}))["formy"]}
        self.assertTrue(any("paušální režim" in name for name in forms))
        self.assertEqual(forms, same)

    def test_foreign_rejections(self):
        """Rozporne udaje a pripady mimo model vypocet odmitne s duvodem."""
        eur = dict(mena="EUR", kurz=25, denKurzu="2026-05-12")
        cases = [({"nakupy": [service(plneni="zbozi")]}, "odkud: uveďte"),
                 ({"nakupy": [service(odkud="jinyStatEU")]}, "doplňte plneni = zbozi"),
                 ({"nakupy": [without(service(), "plneni")]}, "plneni"),
                 ({"nakupy": [service(dan=2300)]}, "opravený doklad"),
                 ({"nakupy": [service(zaplaceno="2026-05-11")]}, "urcite je povinné"),
                 ({"nakupy": [service(dodavatel="irsky")]}, "registrovanyVEu"),
                 ({"nakupy": [purchase(plneni="sluzbaPodleOdberatele")]}, "neusazenému v tuzemsku"),
                 ({"nakupy": [purchase(dodavatel="tuzemsky", urcite=True)]}, "neusazenému v tuzemsku"),
                 ({"nakupy": [service()], "identifikovanaOd": "2026-05-13"}, "už od 2026-05-12"),
                 ({"nakupy": [service()], "identifikovanaOd": "2026-05-01", "platceOd": "2026-05-01"}, "už jde o plátce"),
                 ({"nakupy": [service(misto="tuzemsko")]}, "plyne ze sídla"),
                 ({"nakupy": [service(plneni="nemovitost")]}, "misto"),
                 ({"nakupy": [service(plneni="nemovitost", misto="tretiZeme")]}, "sazbu nemá"),
                 ({"nakupy": [without(service(), "sazba")]}, "sazba je povinné"),
                 ({"nakupy": [service(zaplaceno="2026-05-12", platby=[])]}, "jen zaplaceno"),
                 ({"nakupy": [service(platby=[{"datum": "2026-06-01", "castka": 10001}])]}, "platby převyšují cenu"),
                 ({"nakupy": [service(kurz=25)]}, "polem mena"),
                 ({"nakupy": [service(mena="CZK")]}, "cizí měny"),
                 ({"nakupy": [service(mena="EUR")]}, "kurz ke dni 2026-05-12"),
                 ({"nakupy": [service(**dict(eur, denKurzu="2026-05-13"))]}, "poslední kurz vyhlášený"),
                 ({"prodeje": [without(export(), "dic")]}, "dic"),
                 ({"prodeje": [export(dic="CZ12345678")]}, "jiného členského státu"),
                 ({"prodeje": [export(dic="DE12345678")]}, "má 9 znaků"),
                 ({"prodeje": [export(odberatel="mimoEu")]}, "DIČ patří jen"),
                 ({"prodeje": [export(sazba=21)]}, "česká daň neurčuje"),
                 ({"prodeje": [export(druh="zbozi")]}, "zadejte kam"),
                 ({"prodeje": [sale(druh="zbozi", odberatel="spotrebitel")]}, "kam: uveďte"),
                 ({"prodeje": [sale(druh="zbozi", plneni="nemovitost", misto="tuzemsko")]}, "zadejte kam"),
                 ({"prodeje": [export(kam="jinyStatEU")]}, "patří jen ke zboží"),
                 ({"prodeje": [export(druh="dilo")]}, "jen služby"),
                 ({"prodeje": [sale(zahajeni="2025-01-01")]}, "samostatné doklady ke konci každého roku"),
                 ({"nakupy": [service(plneni="nemovitost", misto="tuzemsko", rocniCasti=[])]}, "samostatné doklady ke konci každého roku"),
                 ({"prodeje": [export(plneni="zbozi")]}, "zapište jako druh = zbozi"),
                 ({"prodeje": [export(datum="2024-05-12", zahajeni="2024-05-13")]}, "začíná až po dokončení"),
                 ({"prodeje": [sale(mena="EUR")]}, "Doklad s českou daní zadejte v Kč"),
                 ({"prodeje": [sale(plneni="osvobozenaSluzba")]}, "do pole rezim")]
        for fields, message in cases:
            with self.subTest(message=message, fields=fields), self.assertRaisesRegex(ValueError, message):
                vat(**fields)
        with self.assertRaisesRegex(ValueError, r"prodeje\[0\]\.rezim: u osvobozené služby plátce zadejte"):
            payer(prodeje=[without(export(plneni="osvobozenaSluzba"), "dic")])
        with self.assertRaisesRegex(ValueError, "služba je podle pole plneni osvobozená"):
            payer(prodeje=[without(export(plneni="osvobozenaSluzba", rezim="zdanitelne"), "dic")])
        self.assertEqual(vat(nakupy=[service(dan=0)]), vat(nakupy=[service()]))

    def test_exported_service(self):
        """§ 9 odst. 1, § 6i a § 102: o radku, hlaseni i registraci rozhoduje postaveni odberatele."""
        for customer, line in (("registrovanyVEu", 21), ("neregistrovanyVEu", 26), ("mimoEu", 26)):
            with self.subTest(customer=customer):
                sold = export(odberatel=customer) if line == 21 else without(export(odberatel=customer), "dic")
                person, business = vat(prodeje=[sold]), payer(prodeje=[sold])
                self.assertEqual(valued(business), [("2026-05-31", line, 50000)])
                self.assertEqual([(p["vystup"], p["odpocet"]) for p in business["priznani"] if p["vystup"]], [])
                # Neplatce kvuli takove sluzbe priznani nepodava, jen pripadne hlaseni. Identifikovanou osobou
                # je podle § 6i i se sluzbou pro podnikatele z EU, ktery tam registrovany neni.
                self.assertEqual(person["priznani"], [])
                for result, role in ((person, "identifikovanaOsoba"), (business, "platce")):
                    self.assertEqual(reported(result), [("2026-05-31", role, "2026-06-25", [("DE123456789", 1, 50000)])]
                                     if line == 21 else [])
                    self.assertEqual((result["konecRoku"]["obrat"], result["prodeje"][0]["doObratu"]), (0, 0))
                    self.assertEqual((result["prodeje"][0]["dan"], result["penize"]["fakturace"]), (0, 50000))
                self.assertEqual(person.get("identifikovanaOsoba"),
                                 {"od": "2026-05-12", "do": None, "prihlaskaDo": "2026-05-27"} if customer != "mimoEu" else None)

    def test_unregistered_customer(self):
        """§ 6i: rozhoduje den sluzby nebo drivejsi uplaty, ne den, kdy podnikatel vystavil doklad."""
        sold = without(export(odberatel="neregistrovanyVEu", vystaveno="2026-05-04"), "dic")
        for payments, since in (([], "2026-05-12"), ([("2026-05-08", {})], "2026-05-08"), ([("2026-05-20", {})], "2026-05-12"),
                                ([("2026-04-20", {"urcite": True})], "2026-04-20"), ([("2026-04-20", {"urcite": False})], "2026-05-12")):
            with self.subTest(payments=payments):
                person = vat(prodeje=[dict(sold, platby=[{"datum": day, "castka": 100, **more} for day, more in payments])])
                self.assertEqual(person["identifikovanaOsoba"]["od"], since)
        # Radek 26 platce se dal ridi drivejsim vystavenim dokladu.
        self.assertEqual(declared(payer(prodeje=[sold]), "prodeje"), ["2026-05-04"])

    def test_free_service(self):
        """Sluzba zdarma identifikovanou osobu nezalozi."""
        for rows in ({"nakupy": [service(zaklad=0)]}, {"prodeje": [export(cena=0)]}):
            self.assertNotIn("identifikovanaOsoba", vat(**rows))
        self.assertEqual(vat(nakupy=[service(id="zkusebni", datum="2026-03-01", zaklad=0), service()])["identifikovanaOsoba"]["od"],
                         "2026-05-12")

    def test_place_exceptions(self):
        """§ 10: sluzba k nemovitosti se ridi jeji polohou, at je odberatel odkudkoli."""
        house = without(export(plneni="nemovitost", misto="jinyStatEU"), "dic")
        # Sluzba spotrebiteli je vybrane plneni, i kdyz se z ni dan neodvadi pres OSS.
        for customer, line in (("registrovanyVEu", 26), ("tuzemsky", 26), ("spotrebitel", 24)):
            with self.subTest(customer=customer):
                sold = dict(house, odberatel=customer)
                self.assertEqual(valued(payer(prodeje=[sold])), [("2026-05-31", line, 50000)])
                person = vat(prodeje=[sold])
                self.assertEqual((person["konecRoku"]["obrat"], person["priznani"], reported(person)), (0, [], []))
                self.assertNotIn("identifikovanaOsoba", person)
        self.assertIn("tamní registraci", vat(prodeje=[house])["prodeje"][0]["predpoklad"])
        # Ceska nemovitost zahranicniho zakaznika je bezny tuzemsky prodej.
        local = sale("k", "2026-05-12", 50000, odberatel="registrovanyVEu", plneni="nemovitost", misto="tuzemsko")
        self.assertEqual(vat(prodeje=[local])["konecRoku"]["obrat"], 50000)
        self.assertEqual(filed(payer(prodeje=[local])), [("2026-05-01", "2026-05-31", "platce", 10500, 0, [1])])
        self.assertEqual(reported(payer(prodeje=[local])), [])
        # Sluzba spotrebiteli z jineho statu ma podle § 9 odst. 2 misto plneni v sidle poskytovatele.
        # Na vyjimky § 10e az 10i vystup upozorni.
        consumer = vat(prodeje=[sale(odberatel="spotrebitel", plneni="sluzbaPodleOdberatele")])
        self.assertEqual(consumer["konecRoku"]["obrat"], 1000)
        self.assertIn("§ 10e až 10i", consumer["prodeje"][0]["predpoklad"])
        self.assertNotIn("predpoklad", vat(prodeje=[local])["prodeje"][0])

    def test_export_prepayment(self):
        """§ 24a: platce priznava uplatu predem i pred rokem 2025, identifikovana osoba az od nej."""
        first = export(datum="2025-01-10", cena=1000, platby=[{"datum": "2024-12-20", "castka": 400, "urcite": True}])
        later = dict(first, datum="2026-01-10", platby=[dict(first["platby"][0], datum="2025-12-20")])
        for sold, year, by_payer, by_person, since in (
                (first, 2024, 400, None, "2025-01-10"), (first, 2025, 600, 1000, "2025-01-10"),
                (later, 2025, 400, 400, "2025-12-20"), (later, 2026, 600, 600, "2025-12-20")):
            with self.subTest(year=year, since=since):
                history = {"obrat2023": []} if year == 2024 else {}
                person, business = vat(rok=year, prodeje=[sold], **history), payer(rok=year, prodeje=[sold])
                self.assertEqual(person["identifikovanaOsoba"]["od"], since)
                self.assertEqual([h[3][0][2] for h in reported(person)], [by_person] if by_person else [])
                self.assertEqual([h[3][0][2] for h in reported(business)], [by_payer])
                self.assertEqual([v[2] for v in valued(business)], [by_payer])

    def test_report_periods(self):
        """§ 102: ctvrtletni platce podava hlaseni ctvrtletne, identifikovana osoba mesicne."""
        sold = [export(id="a", datum="2026-04-10", cena=100.10), export(id="b", datum="2026-06-10", cena=200.20),
                export(id="c", datum="2026-06-11", cena=10, dic="SK1234567890")]
        fix = {"id": "o", "puvodni": "b", "duvod": "sleva", "datum": "2026-07-01", "vystaveno": "2026-07-02",
               "usili": "2026-07-03", "zaklad": 50.05}
        german, slovak = "DE123456789", "SK1234567890"
        quarterly = payer(prodeje=sold, opravy=[fix], ctvrtletne=True, pokracovani=True, minulyObrat=1000)
        self.assertEqual(reported(quarterly), [("2026-06-30", "platce", "2026-07-27", [(german, 2, 301), (slovak, 1, 10)]),
                                               ("2026-09-30", "platce", "2026-10-26", [(german, 1, -50)])])
        self.assertEqual(valued(quarterly), [("2026-06-30", 21, 310), ("2026-09-30", 21, -50)])
        person = vat(prodeje=sold, opravy=[fix])
        self.assertEqual([(h[0], h[3]) for h in reported(person)],
                         [("2026-04-30", [(german, 1, 101)]), ("2026-06-30", [(german, 1, 201), (slovak, 1, 10)]),
                          ("2026-07-31", [(german, 1, -50)])])
        # Mesic, ve kterem se z identifikovane osoby stane platce, ma jedine hlaseni.
        switched = vat(platceOd="2026-05-15", prodeje=[export(id="a", datum="2026-05-10"), export(id="b", datum="2026-05-20")])
        self.assertEqual(reported(switched), [("2026-05-31", "platce", "2026-06-25", [(german, 2, 100000)])])

    def test_identified_return_shows_export(self):
        """Radek 21 patri do priznani identifikovane osoby, jen kdyz ho podava kvuli prijate sluzbe."""
        both = vat(prodeje=[export(datum="2026-05-20"), export(id="z", datum="2026-08-20")], nakupy=[service()])
        self.assertEqual(filed(both), [("2026-05-01", "2026-05-31", "identifikovanaOsoba", 2100, 0, [5, 21])])
        self.assertEqual([h[0] for h in reported(both)], ["2026-05-31", "2026-08-31"])

    def test_export_currency(self):
        """§ 4 odst. 8: hodnotu urci kurz ke dni uskutecneni, prijem skutecne koruny."""
        sold = export(cena=2000, mena="EUR", kurz=25, denKurzu="2026-05-12",
                      platby=[{"datum": "2026-06-01", "castka": 1500, "castkaKc": 37000}])
        result = payer(prodeje=[sold])
        self.assertEqual(valued(result), [("2026-05-31", 21, 50000)])
        row = result["prodeje"][0]
        self.assertEqual([row[k] for k in ("mena", "cenaVMene", "celkem", "prijato", "zbyvaUhradit")],
                         ["EUR", 2000, 50000, 37000, 12500])
        self.assertEqual((result["penize"]["prijmy"], result["penize"]["vynosy"]), (37000, 50000))
        hundred = payer(prodeje=[dict(without(sold, "platby"), mena="HUF", cena=100000, jednotek=100, kurz=6.5)])
        self.assertEqual(valued(hundred), [("2026-05-31", 21, 6500)])

    def test_received_places(self):
        """Zvlastni misto v tuzemsku ma radek 12 a den podle § 21, misto v cizine a osvobozeni zadnou ceskou dan."""
        local = service(plneni="nemovitost", misto="tuzemsko", vystaveno="2026-04-28", zaplaceno="2026-05-20")
        self.assertEqual(filed(vat(nakupy=[local])), [("2026-04-01", "2026-04-30", "identifikovanaOsoba", 2100, 0, [12])])
        business = payer(nakupy=[dict(local, uplatneni=[claim("2026-04-30", 2100)])])
        self.assertEqual(filed(business), [("2026-04-01", "2026-04-30", "platce", 2100, 2100, [12, 43])])
        for kind in (dict(plneni="nemovitost", misto="jinyStatEU"), dict(plneni="vstupNaAkci", misto="tretiZeme"),
                     dict(plneni="osvobozenaSluzba")):
            with self.subTest(kind=kind):
                bought = without(service(zaplaceno="2026-05-12", **kind), "sazba")
                person = vat(nakupy=[bought])
                self.assertEqual((person["priznani"], person["nakupy"][0]["stav"], person["nakupy"][0]["dan"]), ([], "bezDane", 0))
                self.assertNotIn("identifikovanaOsoba", person)
                self.assertEqual([person["penize"][k] for k in ("vydaje", "naklady", "tok")], [10000, 10000, -10000])
                with self.assertRaisesRegex(ValueError, "není co odečíst"):
                    payer(nakupy=[dict(bought, uplatneni=[claim("2026-05-31", 1)])])

    def test_service_instalments(self):
        """Kazda uplata predem ma vlastni den, kurz a dan. Odpocet se cerpa v poradi jejich vzniku."""
        bought = service(zaklad=1000, mena="EUR", kurz=25, denKurzu="2026-05-12", platby=[
            {"datum": "2026-03-10", "castka": 400, "urcite": True, "kurz": 24, "denKurzu": "2026-03-10", "castkaKc": 9700},
            {"datum": "2026-04-10", "castka": 300, "urcite": True, "kurz": 26, "denKurzu": "2026-04-10"},
            {"datum": "2026-06-01", "castka": 300, "castkaKc": 7400}])
        person = vat(nakupy=[bought])
        self.assertEqual(person["identifikovanaOsoba"]["od"], "2026-03-10")
        # 400 x 24 x 21 %, 300 x 26 x 21 % a zbytek 300 x 25 x 21 %.
        self.assertEqual([(p[1], p[3]) for p in filed(person)], [("2026-03-31", 2016), ("2026-04-30", 1638), ("2026-05-31", 1575)])
        self.assertEqual((person["nakupy"][0]["zaklad"], person["penize"]["vydaje"], person["penize"]["naklady"]), (24900, 24900, 30129))
        split = payer(nakupy=[dict(bought, uplatneni=[claim("2026-03-31", 1000), claim("2026-05-31", 4229)])])
        self.assertEqual([(p[1], p[3], p[4]) for p in filed(split)],
                         [("2026-03-31", 2016, 1000), ("2026-04-30", 1638, 0), ("2026-05-31", 1575, 4229)])
        self.assertEqual((split["nakupy"][0]["stav"], sum(x["zaklad"] for x in split["nakupy"][0]["uplatneni"])), ("vycerpano", 24900))
        with self.assertRaisesRegex(ValueError, "převyšuje zbývající nárok"):
            payer(nakupy=[dict(bought, uplatneni=[claim("2026-03-31", 2017)])])
        # Vyssi sazba zalohy a doplatek podle sazby v den uskutecneni.
        old = service(datum="2024-01-10", sazba=12, platby=[{"datum": "2023-12-20", "castka": 4000, "urcite": True, "sazba": 15}])
        self.assertEqual([filed(payer(rok=y, nakupy=[old]))[0][3] for y in (2023, 2024)], [600, 720])

    def test_long_service(self):
        """§ 24 odst. 4: sluzba delsi nez 12 mesicu ma cast zakladu ke konci kazdeho dalsiho roku."""
        bought = service(datum="2027-03-31", zahajeni="2025-06-01", zaklad=30000, rocniCasti=[{"rok": 2026, "zaklad": 15000}])
        years = [filed(vat(rok=y, nakupy=[bought])) for y in (2025, 2026, 2027)]
        self.assertEqual([[(p[1], p[3]) for p in y] for y in years], [[], [("2026-12-31", 3150)], [("2027-03-31", 3150)]])
        self.assertEqual(vat(rok=2027, nakupy=[bought])["penize"]["naklady"], 36300)
        for changes, message in (({"rocniCasti": []}, "delší než 12 měsíců"),
                                 ({"rocniCasti": [{"rok": 2025, "zaklad": 1}, {"rok": 2026, "zaklad": 15000}]}, "nepovažuje"),
                                 ({"rocniCasti": [{"rok": 2026, "zaklad": 30001}]}, "převyšují cenu")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                vat(rok=2027, nakupy=[dict(bought, **changes)])
        # Uplata predem v danem roce konec roku nahradi.
        paid = dict(without(bought, "rocniCasti"), platby=[{"datum": "2026-10-01", "castka": 15000, "urcite": True}])
        self.assertEqual([p[1] for p in filed(vat(rok=2026, nakupy=[paid]))], ["2026-10-31"])

    def test_long_service_paid_later(self):
        """Uplata nejdriv zaplati cast priznanou ke konci roku. Dan vznikne jen ze zbytku, ne podruhe."""
        long = dict(datum="2027-03-31", zahajeni="2025-06-01", rocniCasti=[{"rok": 2026, "zaklad": 60000}])
        for paid, events in ((40000, [60000, 60000]), (60000, [60000, 60000]), (90000, [60000, 30000, 30000]),
                             (120000, [60000, 60000])):
            payment = [{"datum": "2027-01-15", "castka": paid, "urcite": True}]
            with self.subTest(paid=paid):
                bought = vat(rok=2027, nakupy=[service(zaklad=120000, platby=payment, **long)])["nakupy"][0]
                sold = payer(rok=2027, prodeje=[export(cena=120000, platby=payment, **long)])["prodeje"][0]
                for entry in (bought, sold):
                    self.assertEqual([e["zaklad"] for e in entry["udalosti"]], events)
                self.assertEqual((bought["dan"], bought["platby"]), (25200, [{"datum": "2027-01-15", "castka": paid}]))
        self.assertEqual(declared(vat(rok=2027, nakupy=[service(zaklad=120000, platby=payment, **long)])),
                         ["2026-12-31", "2027-01-15"])
        # Uplata jen za priznanou cast konec dalsiho roku nenahradi.
        longer = service(zaklad=180000, platby=[{"datum": "2026-01-15", "castka": 60000, "urcite": True}],
                         **dict(long, zahajeni="2024-06-01", rocniCasti=[{"rok": 2024, "zaklad": 20000}, {"rok": 2025, "zaklad": 40000}]))
        with self.assertRaisesRegex(ValueError, "část základu k 2026-12-31"):
            vat(nakupy=[longer])
        longer["rocniCasti"].append({"rok": 2026, "zaklad": 60000})
        self.assertEqual([e["zaklad"] for e in vat(nakupy=[longer])["nakupy"][0]["udalosti"]], [20000, 40000, 60000, 60000])

    def test_quote_day(self):
        """Pouzije se posledni kurz vyhlaseny do dne povinnosti. Kurz podle vnitrniho predpisu ma vlastni den."""
        def bought(day, **fields):
            return service(datum="2026-05-10", zaklad=400, mena="EUR", kurz=25, denKurzu=day, **fields)
        for day, ok in (("2026-05-10", True), ("2026-05-07", True), ("2026-05-11", False), ("2026-04-30", False)):
            with self.subTest(day=day):
                if ok:
                    self.assertEqual(vat(nakupy=[bought(day)])["nakupy"][0]["dan"], 2100)
                else:
                    with self.assertRaisesRegex(ValueError, "kurzPodlePredpisu"):
                        vat(nakupy=[bought(day)])
        self.assertEqual(vat(nakupy=[bought("2026-04-30", kurzPodlePredpisu=True)])["nakupy"][0]["dan"], 2100)
        # Dve uplaty v jednom dni maji kazda svuj kurz, chyba ukaze na tu spravnou. Sazbu hledame u platby.
        paid = [{"datum": "2026-03-10", "castka": 100, "urcite": True, "kurz": 24, "denKurzu": day}
                for day in ("2026-03-10", "2026-03-02")]
        for payments in (paid, paid[::-1]):
            wrong = [p["denKurzu"] for p in payments].index("2026-03-02")
            with self.assertRaisesRegex(ValueError, rf"platby\[{wrong}\]\.denKurzu"):
                vat(nakupy=[bought("2026-05-10", platby=payments)])
        early = service(datum="2024-01-10", sazba=12, platby=[{"datum": "2023-12-20", "castka": 4000, "urcite": True}])
        with self.assertRaisesRegex(ValueError, r"platby\[0\]\.sazba: očekávám 21 nebo 15 nebo 10"):
            payer(rok=2023, nakupy=[early])

    def test_service_corrections(self):
        """§ 42: prijemce opravi dan ke dni zmeny, odpocet az podle zjisteni nebo doruceni."""
        bought = service(zaplaceno="2026-05-12")
        claimed = dict(bought, uplatneni=[claim("2026-05-31", 2100)])
        less = {"id": "o", "puvodni": "sw", "duvod": "sleva", "datum": "2026-06-30", "zaklad": 1000, "zaplaceno": "2026-07-10"}
        more = dict(less, duvod="zvyseni", doruceno="2026-08-02")
        settled = [{"obdobi": "2026-05-31", "datum": "2026-06-25", "odvod": 2100},
                   {"obdobi": "2026-06-30", "datum": "2026-07-25", "vratka": 210}]
        person = vat(nakupy=[bought], opravy=[less], vyporadani=settled)
        self.assertEqual([(p[1], p[3], p[5]) for p in filed(person)], [("2026-05-31", 2100, [5]), ("2026-06-30", -210, [5])])
        self.assertEqual([person["penize"][k] for k in ("uhrazenoDodavatelum", "tok", "vydaje", "naklady")], [9000, -10890, 10890, 10890])
        for fix, months, cost in ((dict(less, zjisteno="2026-07-02"), [("2026-06-30", -210, 0), ("2026-07-31", 0, -210)], 9000),
                                  (more, [("2026-06-30", 210, 0), ("2026-08-31", 0, 210)], 11000)):
            with self.subTest(reason=fix["duvod"]):
                result = payer(nakupy=[claimed], opravy=[fix])
                self.assertEqual([(p[1], p[3], p[4]) for p in filed(result)], [("2026-05-31", 2100, 2100), *months])
                self.assertEqual([result["penize"][k] for k in ("vydaje", "naklady")], [cost, cost])
        cancelled = vat(nakupy=[bought], opravy=[dict(without(less, "zaklad"), duvod="storno")])
        self.assertEqual((filed(cancelled)[1][3], cancelled["penize"]["naklady"], cancelled["penize"]["tok"]), (-2100, 0, 0))
        # Nakup bez ceske dane meni jen cenu, sluzba mimo tuzemsko jen hodnotu.
        plain = without(service(plneni="nemovitost", misto="jinyStatEU"), "sazba")
        untaxed = vat(nakupy=[plain], opravy=[less])
        self.assertEqual((untaxed["opravy"][0]["dan"], untaxed["penize"]["naklady"], untaxed["priznani"]), (0, 9000, []))
        for changes, message in (({"duvod": "chyba"}, "přímo u původního dokladu"), ({"zaklad": 10001}, "neplatná výše"),
                                 ({"datum": "2026-05-11"}, "předchází dni plnění 2026-05-12"),
                                 ({"vystaveno": "2026-06-29"}, "nesouhlasí pořadí dnů"), ({"spravnaSazba": 12}, "přes hranice")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                vat(nakupy=[bought], opravy=[dict(less, **changes)])
        with self.assertRaisesRegex(ValueError, "celý uplatněný odpočet"):
            payer(nakupy=[bought], opravy=[dict(less, zjisteno="2026-07-02")])
        # Zaloha identifikovane osoby odpocet nemela, doplatek platce ano.
        split = service(datum="2026-05-20", platby=[{"datum": "2026-05-10", "castka": 4000, "urcite": True}],
                        uplatneni=[claim("2026-05-31", 1260)])
        with self.assertRaisesRegex(ValueError, "jen z části daně"):
            vat(platceOd="2026-05-15", nakupy=[split], opravy=[dict(less, zjisteno="2026-07-02")])
        # Oprava v cizi mene pouzije puvodni kurz, ruzne kurzy jen pri stornu celku.
        euro = service(zaklad=1000, mena="EUR", kurz=25, denKurzu="2026-05-12")
        self.assertEqual(vat(nakupy=[euro], opravy=[dict(less, zaklad=100)])["opravy"][0]["zaklad"], -2500)
        mixed = dict(euro, platby=[{"datum": "2026-05-04", "castka": 400, "urcite": True, "kurz": 24, "denKurzu": "2026-05-04"}])
        with self.assertRaisesRegex(ValueError, "jen celé storno"):
            vat(nakupy=[mixed], opravy=[dict(less, zaklad=100)])
        void = vat(nakupy=[mixed], opravy=[dict(without(less, "zaklad"), duvod="storno")])
        self.assertEqual((void["opravy"][0]["zaklad"], void["opravy"][0]["dan"]), (-24600, -5166))

    def test_export_corrections(self):
        """Oprava vlastni sluzby jde do obdobi, kdy poskytovatel vyvinul usili o doruceni dokladu."""
        fix = {"id": "o", "puvodni": "k", "duvod": "sleva", "datum": "2026-06-30", "vystaveno": "2026-07-01",
               "usili": "2026-07-02", "zaklad": 1000, "zaplaceno": "2026-07-05"}
        result = payer(prodeje=[export(platby=[{"datum": "2026-05-20", "castka": 50000}])], opravy=[fix])
        self.assertEqual(valued(result), [("2026-05-31", 21, 50000), ("2026-07-31", 21, -1000)])
        self.assertEqual([h[3][0][2] for h in reported(result)], [50000, -1000])
        self.assertEqual([result["penize"][k] for k in ("prijmy", "vynosy", "inkaso")], [49000, 49000, 49000])
        with self.assertRaisesRegex(ValueError, "usili"):
            payer(prodeje=[export()], opravy=[without(fix, "usili")])

    def test_export_forms(self):
        """Sluzba mimo tuzemsko vstupuje do srovnani forem stejne jako jiny prijem bez dane."""
        def forms(sold):
            evidence = {"prodeje": [dict(sold, platby=[{"datum": "2026-05-20", "castka": 900000}])]}
            return {r["forma"]: r["cistaCastka"] for r in compare(read_business({"rok": 2026, "dph": evidence}))["formy"]}
        self.assertEqual(forms(export(cena=900000)), forms(sale("k", "2026-05-12", 900000)))

    def test_unknown_supplier(self):
        """Nakup bez dane i dodavatele nesmi tise projit jako tuzemsky."""
        silent, = vat(nakupy=[purchase(dan=0)])["nakupy"]
        self.assertIn("Ověřte dodavatele", silent["predpoklad"])
        for known in (purchase(dan=0, dodavatel="tuzemsky"), purchase(), purchase(dan=0, zaklad=0), service()):
            self.assertNotIn("predpoklad", vat(nakupy=[known])["nakupy"][0])


OURS, THEIRS = "CZ12345678", "CZ87654321"
QUARTERLY = {"ctvrtletne": True, "minulyObrat": 900000, "pokracovani": True}


def invoice(name, date, price, **fields):
    """Tuzemsky prodej s cenou vcetne dane, cislem dokladu a DIC odberatele."""
    return sale(name, date, price, **{"sDani": True, "dic": OURS, "cisloDokladu": name, **fields})


def bill(name, date, base, used=None, **fields):
    """Tuzemsky nakup s odpoctem uplatnenym k zadanemu dni."""
    return purchase(**{"id": name, "datum": date, "doruceno": date, "zaklad": base, "dan": base * 21 // 100, "dic": THEIRS,
                       "cisloDokladu": name, "uplatneni": [claim(used or date, base * 21 // 100)], **fields})


def work(name="prace", price=200000, date="2026-07-10", **fields):
    """Stavebni prace pro platce, dan priznava odberatel."""
    return sale(name, date, price, **{"dic": OURS, "cisloDokladu": "F1", "preneseni": "stavebniPrace", "odberatelPlatce": True,
                                      "ekonomickaCinnost": True, **fields})


def phones(name="telefony", price=100000, date="2026-07-10", **fields):
    """Zbozi, u ktereho rozhoduje hranice 100 000 Kc na celem dokladu."""
    return work(name, price, date, **{"druh": "zbozi", "preneseni": "mobilniTelefony", **fields})


def received(name="nakup", base=200000, date="2026-07-10", **fields):
    """Protejsek prodeje u odberatele, dan na dokladu chybi."""
    return {"id": name, "datum": date, "zaklad": base, "sazba": 21, "ucel": "plny", "dic": THEIRS, "cisloDokladu": "F1",
            "preneseni": "stavebniPrace", "dodavatelPlatce": True, "ekonomickaCinnost": True, **fields}


def lines(result):
    """Neprazdne radky priznani jako mesic, radek, zaklad nebo hodnota a dan."""
    return [(p["od"][5:7], int(k), row.get("hodnota", row.get("zaklad")), row.get("dan"))
            for p in result["priznani"] for k, row in p["radky"].items() if isinstance(row, dict) and row["doklady"]]


def listed(content):
    """Casti hlaseni: u jednotlivych radku cislo, den a castka vcetne dane, u souhrnu jen castka."""
    return {part: [(r["cisloDokladu"], r["den"], r["celkem"]) for r in rows] if isinstance(rows, list) else rows["celkem"]
            for part, rows in content["casti"].items()}


def gaps(content):
    return [gap["pole"] for gap in content["chybi"]]


class StatementCase(unittest.TestCase):
    def matched(self, result):
        """Radky priznani se rovnaji souctu hlaseni, ktera do nej patri, podle posledniho znameho stavu."""
        for period in result["priznani"]:
            found = {}
            for report in result.get("kontrolniHlaseni", []):
                if report["priznani"] == {k: period[k] for k in ("od", "do")}:
                    for line, x in report.get("nasledna", [report])[-1]["kontrolniRadky"].items():
                        base, tax = found.get(line, (0, 0))
                        found[line] = base + x["zaklad"], tax + x.get("dan", 0)
            self.assertEqual(found.pop("25", (0, 0))[0], sum(r["zaklad"] for r in period["radky"].get("25", {"doklady": []})["doklady"]), period["od"])
            for line in ("1", "2", "3", "4", "5", "6", "10", "11", "12", "13", "40", "41"):
                rows = period["radky"].get(line, {"doklady": []})["doklady"]
                own = [sum(r[k] for r in rows if r.get("podava") is None) for k in ("zaklad", "dan")]
                self.assertEqual(list(found.get(line, (0, 0))), own, (period["od"], line))
        return result.get("kontrolniHlaseni", [])


class StatementTests(StatementCase):
    def test_quarterly_payer(self):
        """§ 101e: firma hlasi za kazdy mesic, clovek za ctvrtleti. Mesic odpoctu urci zadany den a doruceni dokladu."""
        evidence = dict(QUARTERLY, prodeje=[invoice(str(m), f"2026-0{m}-10", 20000) for m in (4, 5, 6)],
                        nakupy=[bill("n", "2026-04-30", 10000, "2026-04-30", doruceno="2026-05-06")])
        company = self.matched(payer(**evidence, pravnickaOsoba=True))
        self.assertEqual([(r["od"], r["do"], r["lhuta"]["den"], list(listed(r))) for r in company], [
            ("2026-04-01", "2026-04-30", "2026-05-25", ["A4"]), ("2026-05-01", "2026-05-31", "2026-06-25", ["A4", "B2"]),
            ("2026-06-01", "2026-06-30", "2026-07-27", ["A4"])])
        self.assertEqual(listed(company[1])["B2"], [("n", "2026-04-30", 12100)])
        person, = self.matched(payer(**evidence, pravnickaOsoba=False))
        self.assertEqual((person["od"], person["do"], person["lhuta"]["den"]), ("2026-04-01", "2026-06-30", "2026-07-27"))
        self.assertEqual(len(listed(person)["A4"]), 3)
        self.assertNotIn("predpoklad", person)
        unknown, = payer(**evidence)["kontrolniHlaseni"]
        self.assertIn("pravnickaOsoba", unknown.pop("predpoklad"))
        self.assertEqual(unknown, person)
        self.assertNotIn("predpoklad", payer(prodeje=[invoice("a", "2026-04-10", 20000)])["kontrolniHlaseni"][0])

    def test_separate_rows(self):
        """Hranice plati pro cely doklad. Chybejici udaje jsou neco jineho nez odberatel bez DIC."""
        exempt = {"id": "najem", "datum": "2026-01-14", "druh": "sluzba", "rezim": "osvobozenoObrat", "zarazeni": "Nájem",
                  "puvod": "Smlouva", "cena": 9000, "sDani": False, "dic": OURS, "cisloDokladu": "spolu"}
        report, = self.matched(payer(prodeje=[
            invoice("rovno", "2026-01-10", 10000), invoice("nad", "2026-01-11", Decimal("10000.01")),
            without(invoice("spolek", "2026-01-12", 50000, bezDic=True), "dic"),
            without(invoice("neuplny", "2026-01-13", 50000), "dic", "cisloDokladu"),
            invoice("poplatek", "2026-01-14", 3000, cisloDokladu="spolu"), exempt,
            invoice("kniha", "2026-01-15", 6000, sazba=12, cisloDokladu="dve"),
            invoice("obal", "2026-01-16", 6000, cisloDokladu="dve")]))
        self.assertEqual(listed(report), {"A5": 60000, "A4": [
            ("nad", "2026-01-11", Decimal("10000.01")), (None, "2026-01-13", 50000), ("spolu", "2026-01-14", 3000),
            ("dve", "2026-01-16", 12000)]})
        self.assertEqual(sorted(report["casti"]["A4"][3]["sazby"]), ["1", "2"])
        self.assertEqual((report["uplne"], gaps(report)), (False, ["prodeje.neuplny.dic", "prodeje.neuplny.cisloDokladu"]))

    def test_suppliers(self):
        """Stejne cislo od jineho dodavatele je jiny doklad. O hranici rozhoduje i cast bez odpoctu."""
        report, = self.matched(payer(nakupy=[
            bill("a", "2026-01-10", 5000, cisloDokladu="1"), bill("b", "2026-01-10", 5000, cisloDokladu="1", dic=OURS),
            bill("c", "2026-01-11", 5000, cisloDokladu="2"),
            bill("d", "2026-01-11", 5000, cisloDokladu="2", ucel="bezNaroku", uplatneni=[])]))
        self.assertEqual(listed(report), {"B3": 12100, "B2": [("2", "2026-01-11", 6050)]})

    def test_advances(self):
        """Zaloha ma vlastni doklad. Jeji chybejici cislo se hlasi zvlast a cislo vyuctovani ho nenahradi."""
        def paid(**fields):
            return payer(prodeje=[invoice("v", "2026-02-10", 36000,
                                          platby=[{"datum": "2026-01-15", "castka": 15000, "urcite": True, **fields}])])
        first, second = self.matched(paid(cisloDokladu="z"))
        self.assertEqual((listed(first), listed(second)), ({"A4": [("z", "2026-01-15", 15000)]}, {"A4": [("v", "2026-02-10", 21000)]}))
        first, second = paid()["kontrolniHlaseni"]
        self.assertEqual((gaps(first), gaps(second)), (["prodeje.v.platby.cisloDokladu"], []))
        with self.assertRaisesRegex(ValueError, "číslo dokladu patří jen k určité záloze"):
            paid(urcite=False, cisloDokladu="z")

    def test_wrong_rate(self):
        """§ 43 a § 101f: spravne hodnoty nahradi radek puvodniho hlaseni, po lhute v naslednem hlaseni s uplnym obsahem."""
        def fixed(day, **fields):
            fix = correction("o", "chyba", day, usili=day, doruceno=day, spravnaSazba=12, cisloDokladu="nova")
            return self.matched(payer(prodeje=[invoice("a", "2026-01-10", 24200, **fields), invoice("b", "2026-01-20", 5000)],
                                      opravy=[fix]))
        report = fixed("2026-04-01")[0]
        self.assertEqual(listed(report), {"A4": [("a", "2026-01-10", 24200)], "A5": 5000})
        later, = report["nasledna"]
        self.assertEqual((later["zjisteno"], later["podatDo"]), ("2026-04-01", "2026-04-10"))
        self.assertEqual(listed(later), {"A4": [("nova", "2026-01-10", 22400)], "A5": 5000})
        self.assertEqual(list(later["casti"]["A4"][0]["sazby"]), ["2"])
        soon = fixed("2026-02-25")[0]
        self.assertNotIn("nasledna", soon)
        self.assertEqual(listed(soon), listed(later))
        # Jedinou opravu nelze samo rozdelit mezi doklad k zaloze a vyuctovani.
        advance = [{"datum": "2026-01-05", "castka": 12100, "urcite": True, "cisloDokladu": "z"}]
        split, = fixed("2026-04-01", platby=advance)[0]["nasledna"]
        self.assertEqual((split["uplne"], gaps(split)), (False, ["opravy.o"]))
        items = [invoice(k, "2026-01-10", 12100, cisloDokladu="f") for k in "ab"]
        fixes = [correction(k + "o", "chyba", "2026-04-01", puvodni=k, usili="2026-04-01", spravnaSazba=12, cisloDokladu=k) for k in "ab"]
        twice, = self.matched(payer(prodeje=items, opravy=fixes))[0]["nasledna"]
        self.assertEqual(gaps(twice), ["opravy.ao", "opravy.bo"])

    def test_price_change(self):
        """§ 42 a § 74: dodavatel hlasi rozdil, odberatel do doruceni dokladu interni cislo a den zjisteni."""
        def reduced(received):
            fix = correction("i8", "sleva", "2026-02-20", puvodni="n", zaklad=10000, zjisteno="2026-02-23", usili="2026-02-23",
                             doruceno=received, cisloDokladu="dobropis")
            return self.matched(payer(nakupy=[bill("n", "2026-01-10", 30000)], opravy=[fix]))[1]
        waiting = reduced("2026-04-12")
        self.assertEqual(listed(waiting), {"B2": [("i8", "2026-02-23", -12100)]})
        self.assertTrue(waiting["casti"]["B2"][0]["interniCislo"])
        later, = waiting["nasledna"]
        self.assertEqual((later["podatDo"], listed(later)), ("2026-04-17", {"B2": [("dobropis", "2026-02-20", -12100)]}))
        arrived = reduced("2026-03-25")
        self.assertNotIn("nasledna", arrived)
        self.assertEqual(listed(arrived), listed(later))
        less = correction("o", "sleva", "2026-02-27", zaklad=5000, usili="2026-03-02", vystaveno="2026-03-02", doruceno="2026-03-02")
        sold = self.matched(payer(prodeje=[invoice("a", "2026-01-10", 60500)], opravy=[less]))
        self.assertEqual([(r["od"], listed(r)) for r in sold], [
            ("2026-01-01", {"A4": [("a", "2026-01-10", 60500)]}), ("2026-03-01", {"A5": -6050})])

    def test_foreign_suppliers(self):
        """Dan priznana prijemcem patri do casti A.2, jeji odpocet a vlastni sluzba do zahranici do hlaseni ne."""
        def bought(**fields):
            return payer(nakupy=[service(uplatneni=[claim("2026-05-31", 2100)], **fields)], prodeje=[export()])
        report, = self.matched(bought(dic="DE123456789"))
        self.assertEqual(listed(report), {"A2": [(None, "2026-05-12", 12100)]})
        self.assertEqual((report["uplne"], [(r["id"], r["radek"]) for r in report["mimoHlaseni"]]), (True, [("k", 21), ("sw", 43)]))
        self.assertEqual(gaps(bought()["kontrolniHlaseni"][0]), ["nakupy.sw.dic"])
        report, = bought(dodavatel="ostatniNeusazeny")["kontrolniHlaseni"]
        self.assertTrue(report["uplne"])
        with self.assertRaisesRegex(ValueError, "dic: pole patří jen k dodavateli registrovanému"):
            bought(dodavatel="ostatniNeusazeny", dic="DE123456789")
        # Identifikovana osoba kontrolni hlaseni nepodava, ani za dny pred vznikem platcovstvi.
        self.assertNotIn("kontrolniHlaseni", vat(nakupy=[service()]))
        mixed = vat(platceOd="2026-05-15", nakupy=[service(), service(id="po", datum="2026-05-20", dic="DE123456789")])
        self.assertEqual([r["doklady"] for r in mixed["kontrolniHlaseni"][0]["casti"]["A2"]], [["po"]])
        self.assertNotIn("kontrolniHlaseni", payer(prodeje=[export()]))

    def test_identity(self):
        for wrong in ("CZ1234567", "CZ12345678901", "DE123456789", "CZ1234567a", "12345678"):
            with self.assertRaisesRegex(ValueError, "české DIČ"):
                payer(prodeje=[invoice("a", "2026-01-10", 1000, dic=wrong)])
        with self.assertRaisesRegex(ValueError, "bezDic"):
            payer(prodeje=[invoice("a", "2026-01-10", 1000, bezDic=True)])
        with self.assertRaisesRegex(ValueError, "jiné dic"):
            payer(prodeje=[invoice("a", "2026-01-10", 1000), invoice("b", "2026-01-10", 1000, cisloDokladu="a", dic=THEIRS)])
        with self.assertRaisesRegex(ValueError, "60 znaků"):
            payer(prodeje=[invoice("a", "2026-01-10", 1000, cisloDokladu="1" * 61)])
        shown, = payer(prodeje=[invoice("a", "2026-01-10", 1000)])["prodeje"]
        self.assertEqual((shown["cisloDokladu"], shown["dic"]), ("a", OURS))


class ReverseChargeTests(StatementCase):
    """Tuzemske preneseni danove povinnosti podle § 92a az 92f."""

    def used(self, result, table="prodeje"):
        return [entry["preneseni"]["pouzito"] for entry in result[table]]

    def test_both_sides(self):
        """Dodavatel uvede hodnotu, odberatel dan. Odpocet je samostatny a do kontrolniho hlaseni nepatri."""
        paid = {"platby": [{"datum": "2026-06-01", "castka": 80000}, {"datum": "2026-07-20", "castka": 120000}]}
        supplier = payer(prodeje=[work(**paid)])
        self.assertEqual(lines(supplier), [("07", 25, 200000, None)])
        report, = self.matched(supplier)
        row, = report["casti"]["A1"]
        self.assertEqual((row["zaklad"], row["kodPredmetu"], row["den"], row["dic"]), (200000, "4", "2026-07-10", OURS))
        self.assertEqual((supplier["registrace"]["obrat"], supplier["penize"]["tok"]), (200000, 200000))
        july = claim("2026-07-31", 42000)
        full = payer(nakupy=[received(uplatneni=[july], zaplaceno="2026-07-20")])
        self.assertEqual(lines(full), [("07", 10, 200000, 42000), ("07", 43, 200000, 42000)])
        report, = self.matched(full)
        row, = report["casti"]["B1"]
        self.assertEqual((row["sazby"], row["kodPredmetu"]), ({"1": {"zaklad": 200000, "dan": 42000}}, "4"))
        self.assertEqual([x["radek"] for x in report["mimoHlaseni"]], [43])
        later = payer(nakupy=[received(uplatneni=[claim("2026-09-30", 42000)])])
        self.assertEqual(lines(later), [("07", 10, 200000, 42000), ("09", 43, 200000, 42000)])
        none = payer(nakupy=[received(ucel="bezNaroku", zaplaceno="2026-07-20")],
                     vyporadani=[{"obdobi": "2026-07-31", "datum": "2026-08-25", "odvod": 42000}])
        self.assertEqual(lines(none), [("07", 10, 200000, 42000)])
        self.assertEqual([full["penize"][k] for k in ("tok", "naklady")], [-200000, 200000])
        self.assertEqual([none["penize"][k] for k in ("tok", "naklady")], [-242000, 242000])
        reduced = payer(prodeje=[work(sazba=12)], nakupy=[received(sazba=12, uplatneni=[claim("2026-07-31", 24000)])])
        self.assertEqual(lines(reduced), [("07", 11, 200000, 24000), ("07", 25, 200000, None), ("07", 44, 200000, 24000)])

    def test_status_and_use(self):
        """Oba musi byt platci ke dni plneni a odberatel plneni pouzije pro ekonomickou cinnost."""
        private = without(work(odberatelPlatce=False, bezDic=True), "dic", "ekonomickaCinnost")
        for sold in (private, work(ekonomickaCinnost=False)):
            result = payer(prodeje=[sold])
            self.assertEqual((self.used(result), lines(result)), ([False], [("07", 1, 200000, 42000)]))
            self.assertNotIn("kod", {k for k, v in result["prodeje"][0]["preneseni"].items() if v is not None})
        for start, expected in (("2026-07-10", True), ("2026-07-11", False)):
            result = vat(platceOd=start, prodeje=[work()])
            self.assertEqual(self.used(result), [expected])
        buyer = vat(nakupy=[received(dan=42000, ucel="bezNaroku")])
        self.assertEqual((self.used(buyer, "nakupy"), buyer["priznani"]), ([False], []))
        self.assertIn("plátci", buyer["nakupy"][0]["preneseni"]["duvod"])

    def test_limit(self):
        """O hranici rozhoduje vsechno vybrane zbozi na dokladu. Dohoda ji nahradi, stavebnich praci se netyka."""
        consoles = {"preneseni": "herniKonzole"}
        for sold, expected in [
                ([phones()], [False]), ([phones(price=Decimal("100000.01"))], [True]), ([phones(price=1, dohodaPreneseni=True)], [True]),
                ([phones(price=80000), phones("k", 90000, **consoles)], [True, True]),
                ([phones(price=80000), phones("k", 90000, cisloDokladu="F2", **consoles)], [False, False]),
                ([phones(price=80000), work(price=90000)], [False, True]), ([work(price=1)], [True])]:
            with self.subTest(sold=[(s["id"], s["cena"]) for s in sold]):
                self.assertEqual(self.used(payer(prodeje=sold)), expected)
        both = payer(prodeje=[phones(price=80000), phones("k", 90000, **consoles)])
        report, = self.matched(both)
        self.assertEqual([(r["kodPredmetu"], r["zaklad"]) for r in report["casti"]["A1"]], [("14", 80000), ("17", 90000)])
        bought = [received("a", 80000, preneseni="mobilniTelefony"), received("b", 90000, **consoles)]
        self.assertEqual(self.used(payer(nakupy=bought), "nakupy"), [True, True])
        bought[1]["dic"] = OURS
        with self.assertRaisesRegex(ValueError, "daň měl účtovat dodavatel"):
            payer(nakupy=bought)

    def test_advances(self):
        """Zaloha v preneseni dan nezaklada. Uz zdanena zaloha zustane zdanena a prenese se jen zbytek."""
        def advance(price, **fields):
            return payer(prodeje=[phones(price=price, platby=[{"datum": "2026-05-10", "castka": 60500, **fields}])])
        self.assertEqual(lines(advance(200000)), [("07", 25, 200000, None)])
        ordinary = {"ocekavanoPreneseni": False, "urcite": True, "cisloDokladu": "Z1"}
        mixed = advance(200000, **ordinary)
        self.assertEqual(lines(mixed), [("05", 1, 50000, 10500), ("07", 25, 150000, None)])
        self.matched(mixed)
        self.assertEqual(lines(advance(90000, ocekavanoPreneseni=True)), [("07", 1, 90000, 18900)])
        self.assertEqual(lines(advance(90000, **ordinary)), [("05", 1, 50000, 10500), ("07", 1, 40000, 8400)])
        rest = received(base=150000, preneseni="mobilniTelefony", zdanenyZaklad=50000)
        self.assertEqual(lines(payer(nakupy=[rest])), [("07", 10, 150000, 31500)])

    def test_statement_limit(self):
        """Do hranice 10 000 Kc se pocita cely doklad vcetne casti, u ktere dan priznava odberatel."""
        usual = invoice("zbozi", "2026-07-10", 6050, cisloDokladu="F1")
        for price, part in ((3950, "A5"), (Decimal("3950.01"), "A4")):
            report, = self.matched(payer(prodeje=[work(price=price), usual]))
            self.assertEqual(sorted(report["casti"]), sorted(["A1", part]))
        unnamed, = payer(prodeje=[without(work(), "dic", "cisloDokladu")])["kontrolniHlaseni"]
        self.assertEqual((unnamed["uplne"], gaps(unnamed)), (False, ["prodeje.prace.dic", "prodeje.prace.cisloDokladu"]))

    def test_corrections(self):
        """Oprava zustava v rezimu puvodniho dokladu, i kdyz cena klesne pod hranici."""
        def changed(reason, base, **fields):
            row = correction("o", reason, "2026-08-10", zaklad=base, vystaveno="2026-08-10", usili="2026-09-01", cisloDokladu="D1")
            return {**row, "zjisteno": "2026-09-02", "doruceno": "2026-10-05", **fields}
        sold = payer(prodeje=[phones(price=120000)], opravy=[changed("sleva", 30000, puvodni="telefony")])
        self.assertEqual(lines(sold), [("07", 25, 120000, None), ("09", 25, -30000, None)])
        self.assertEqual([r["casti"]["A1"][0]["zaklad"] for r in self.matched(sold)], [120000, -30000])
        bought = received(uplatneni=[claim("2026-07-31", 42000)])
        for reason, base, expected in (("sleva", 30000, [("08", 10, -30000, -6300), ("09", 43, -30000, -6300)]),
                                       ("zvyseni", 10000, [("08", 10, 10000, 2100), ("10", 43, 10000, 2100)])):
            result = payer(nakupy=[bought], opravy=[changed(reason, base, puvodni="nakup")])
            self.assertEqual(lines(result)[2:], expected)
            self.matched(result)
        raised = changed("zvyseni", 10000, puvodni="telefony", zjisteno="2026-08-10")
        self.assertEqual(lines(payer(prodeje=[phones(price=90000)], opravy=[raised]))[-1][2:], (10000, 2100))
        with self.assertRaisesRegex(ValueError, "zdanenyZaklad"):
            payer(prodeje=[phones(price=90000)], opravy=[{**raised, "zaklad": Decimal("10000.01")}])
        separate = payer(prodeje=[phones(price=90000), phones("dalsi", 60000, "2026-08-10", cisloDokladu="D1", zdanenyZaklad=90000)])
        self.assertEqual(lines(separate), [("07", 1, 90000, 18900), ("08", 25, 60000, None)])

    def test_forced_sale(self):
        """Od roku 2025 nuceny prodej do preneseni nepatri, do konce roku 2024 mela nemovitost vlastni kod."""
        house = {"preneseni": "nemovitaVec", "druh": "zbozi", "nucenyProdej": True}
        old = vat(rok=2024, platceOd="2023-01-01", prodeje=[work(date="2024-07-10", **house)])
        self.assertEqual(old["prodeje"][0]["preneseni"]["kod"], "3a")
        self.assertEqual(self.used(payer(prodeje=[work(**house)])), [False])

    def test_subjects(self):
        """Kazdy druh ma kod predmetu plneni z pokynu ke kontrolnimu hlaseni."""
        codes = {"zlato": "1", "zprostredkovaniZlata": "1a", "nemovitaVec": "3", "stavebniPrace": "4", "pracovnici": "4a", "odpad": "5",
                 "zaruka": "6", "vyhradaVlastnictvi": "7", "povolenky": "11", "plodiny": "12", "kovy": "13", "mobilniTelefony": "14",
                 "integrovaneObvody": "15", "prenosnePocitace": "16", "herniKonzole": "17", "certifikaty": "18", "elektrina": "19",
                 "plyn": "20", "telekomunikace": "21"}
        result = payer(prodeje=[work(kind, preneseni=kind, cisloDokladu=kind) for kind in codes])
        self.assertEqual({x["id"]: x["preneseni"]["kod"] for x in result["prodeje"]}, codes)

    def test_rejections(self):
        for fields, message in [
                ({"prodeje": [work(sDani=True)]}, "sDani"), ({"prodeje": [without(work(bezDic=True), "dic")]}, "bezDic"),
                ({"prodeje": [without(work(), "odberatelPlatce")]}, "odberatelPlatce"),
                ({"prodeje": [without(work(), "ekonomickaCinnost")]}, "ekonomickaCinnost"),
                ({"prodeje": [work(dohodaPreneseni=True)]}, "hranice 100 000 Kč se týká jen vybraného zboží"),
                ({"prodeje": [without(work(), "preneseni")]}, "patří jen k dokladu s polem preneseni"),
                ({"prodeje": [work(preneseni="nabytek")]}, "preneseni"),
                ({"nakupy": [received(dan=42000)]}, "daň přiznává odběratel a dodavatel ji účtovat neměl"),
                ({"nakupy": [received(base=90000, preneseni="mobilniTelefony")]}, "daň měl účtovat dodavatel"),
                ({"nakupy": [received(dodavatelPlatce=False, dan=42000, doruceno="2026-07-10")]}, "neplátce daň účtovat nemůže"),
                ({"nakupy": [service(preneseni="stavebniPrace", dodavatelPlatce=True)]}, "jen tuzemského dodavatele")]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                payer(**fields)


def shared(name="spolecny", day="2026-02-10", base=100000, **fields):
    """Nakup pro zdanitelna i osvobozena plneni. Odpocet se uplatni hned a cely."""
    tax = base * 21 // 100
    claimed = claim(day, fields.pop("castka", tax))
    return {"id": name, "datum": day, "doruceno": day, "sazba": 21, "zaklad": base, "dan": tax, "ucel": "kraceny",
            "uplatneni": [claimed], **fields}


def exempt(name="ordinace", day="2026-03-31", price=3000000, **fields):
    return without(sale(name, day, price, **{"rezim": "osvobozenoObrat", **fields}), "sazba")


def forms(result):
    """Vyplnene radky priznani podle konce obdobi, bez jednotlivych dokladu a bez souctu."""
    found = {}
    for period in result["priznani"]:
        rows = {int(k): {a: b for a, b in row.items() if a != "doklady"} for k, row in period["radky"].items()
                if isinstance(row, dict) and row.get("doklady", True)}
        if rows:
            found[period["do"]] = rows
    return found


def deducted(result):
    return sum(p["odpocet"] for p in result["priznani"])


class PartialDeductionTests(StatementCase):
    """§ 75 a § 76: odpocet z nakupu, ktere neslouzi jen zdanitelnym plnenim."""
    MIXED = {"prodeje": [sale("kancelare", "2026-03-31", 1000000), exempt()]}

    def test_annual_settlement(self):
        """Behem roku se krati zalohovym koeficientem, v prosinci se vsechno prepocte podle skutecnych plneni."""
        result = payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[shared(), shared("cista", "2026-05-10", 10000, ucel="plny")])
        self.assertEqual(forms(result), {
            "2026-02-28": {40: {"zaklad": 100000, "dan": 0, "kraceny": 21000},
                           52: {"kraceny": 21000, "koeficient": 40, "odpocet": 8400}},
            "2026-03-31": {1: {"zaklad": 1000000, "dan": 210000}, 50: {"hodnota": 3000000}},
            "2026-05-31": {40: {"zaklad": 10000, "dan": 2100}},
            "2026-12-31": {53: {"koeficient": 25, "zmena": -3150}}})
        self.assertEqual(result["kraceni"], {"zalohovyKoeficient": 40, "vyporadaciKoeficient": 25, "sNarokem": 1000000,
                                             "bezNaroku": 3000000, "vyporadani": -3150})
        last = result["priznani"][-1]
        self.assertEqual((last["odpocet"], last["vlastniDan"], last["radky"]["46"], last["radky"]["63"]), (-3150, 3150, 0, -3150))
        # Do hlaseni patri cely doklad, kraceni a vyporadani se v nem neprojevi.
        report = result["kontrolniHlaseni"][0]
        self.assertEqual(listed(report)["B2"], [(None, "2026-02-10", 121000)])
        self.assertNotIn("pouzitPomer", report["casti"]["B2"][0])

    def test_estimate_moves_only_time(self):
        """Prvni rok bez minuleho koeficientu: odhad urci, kdy odpocet prijde, za cely rok vyjde stejne."""
        with self.assertRaisesRegex(ValueError, r"zalohovyKoeficient: chybí\. .*vlastní odhad"):
            payer(**self.MIXED, nakupy=[shared()])
        self.assertEqual({deducted(payer(**self.MIXED, zalohovyKoeficient=n, nakupy=[shared()])) for n in (0, 25, 40, 95, 100)}, {5250})
        lifted = payer(**self.MIXED, zalohovyKoeficient=95, nakupy=[shared()])
        self.assertEqual(forms(lifted)["2026-02-28"][52]["odpocet"], 21000)

    def test_full_use(self):
        """Bez osvobozenych plneni da kraceni i pomer 100 % stejnou dan, penize i hlaseni jako plny odpocet."""
        for sales in ([], [sale("kancelare", "2026-03-31", 1000000)]):
            full = payer(prodeje=sales, nakupy=[shared(ucel="plny", zaplaceno="2026-02-11")])
            cut = payer(prodeje=sales, zalohovyKoeficient=100, nakupy=[shared(zaplaceno="2026-02-11")])
            whole = payer(prodeje=sales, nakupy=[shared(ucel="plny", zaplaceno="2026-02-11", pomer=100)])
            self.assertEqual(whole, full)
            for key in ("vystup", "odpocet", "vlastniDan", "nadmernyOdpocet"):
                self.assertEqual([p[key] for p in cut["priznani"]], [p[key] for p in full["priznani"]])
            self.assertEqual(cut["penize"], full["penize"])
            self.assertEqual(cut.get("kontrolniHlaseni"), full.get("kontrolniHlaseni"))

    def test_coefficient(self):
        """§ 76 odst. 3 az 5: co je v citateli, co ve jmenovateli, co se nepocita a kdy se koeficient zvedne na 100 %."""
        def cut(*sales, **fields):
            return payer(prodeje=list(sales), zalohovyKoeficient=0, nakupy=[shared()], **fields)["kraceni"]
        financial = without(export(id="uver", plneni="osvobozenaSluzba", cena=300), "dic")
        cases = [
            ([sale(price=9400), exempt(price=600)], 94), ([sale(price=Decimal("9400.01")), exempt(price=600)], 100),
            ([sale(price=1), exempt(price=2)], 34), ([exempt()], 0), ([], 100),
            ([export(cena=300), exempt(price=700)], 30),
            ([without(export(cena=300, odberatel="mimoEu"), "dic"), exempt(price=700)], 30),
            ([{**financial, "odberatel": "mimoEu", "rezim": "osvobozenoSNarokem"}, exempt(price=700)], 30),
            ([{**financial, "odberatel": "neregistrovanyVEu", "rezim": "osvobozenoOstatni"}, sale(price=700)], 70),
            ([exempt("kniha", price=300, rezim="osvobozenoSNarokem"), exempt(price=700)], 30),
            ([exempt("skoleni", price=300, rezim="osvobozenoOstatni"), sale(price=700)], 70),
            ([sale(price=500), exempt(price=500), sale("stroj", price=90000, mimoradnyProdejMajetku=True),
              exempt("vklad", price=90000, rezim="prilezitostneDoplnkove"),
              exempt("dum", price=90000, mimoradnyProdejMajetku=True)], 50)]
        for sales, expected in cases:
            with self.subTest(expected=expected, sales=[s["id"] for s in sales]):
                self.assertEqual(cut(*sales)["vyporadaciKoeficient"], expected)
        aside = payer(prodeje=cases[-1][0])
        self.assertEqual(forms(aside)["2026-03-31"], {1: {"zaklad": 90500, "dan": 19005}, 50: {"hodnota": 180500},
                                                      51: {"sNarokem": 90000, "bezNaroku": 180000}})
        self.assertIsNone(aside["kraceni"]["zalohovyKoeficient"])
        # Dobropis snizuje citatel, cisty dobropis ho dostane pod nulu.
        refund = correction("d", "storno", vystaveno="2026-04-30")
        self.assertEqual(cut(sale(price=500), exempt(price=500), opravy=[refund])["vyporadaciKoeficient"], 0)

    def test_house_example(self):
        """Tabulka v prikladu domu: odpocet ze strechy v cervnu, prosincove vyporadani a soucet za rok."""
        path = ROOT / "examples/scenare/dph-najem.md"
        found = json.loads(subprocess.check_output([ROOT / "berne", "dph", path, "--json"], text=True))["varianty"]
        rows = []
        for v in found:
            returns = {p["od"]: p["odpocet"] for p in v["priznani"]}
            june, december = returns["2026-06-01"], returns["2026-12-01"]
            roof = next(n for n in v["nakupy"] if n["id"] == "strecha")
            self.assertEqual(june + december, roof.get("kraceni", {}).get("odpocet", roof["narok"]))
            rows.append((june, december, june + december))
        self.assertEqual(rows, [(25200, -4200, 21000), (42000, 0, 42000), (31500, 0, 31500), (18900, -3150, 15750)])
        text = path.read_text()
        for row in rows:
            for value in row:
                if value:
                    self.assertIn(f"{value:,} Kč".replace(",", " ").replace("-", "−"), text)
        self.assertEqual([r["chybi"] for v in found for r in v["kontrolniHlaseni"]], [[]] * 12)

    def test_exempt_advances(self):
        """§ 51 odst. 2 a § 63 odst. 2: urcitou zalohu priznava plneni bez naroku, plneni s narokem az pri uskutecneni."""
        def rent(**fields):
            return exempt(day="2026-06-30", price=50000, platby=[{"datum": "2026-03-05", "castka": 20000, **fields}])
        self.assertEqual(valued(payer(prodeje=[rent(urcite=True)])), [("2026-03-31", 50, 20000), ("2026-06-30", 50, 30000)])
        self.assertEqual(valued(payer(prodeje=[rent(urcite=False)])), [("2026-06-30", 50, 50000)])
        self.assertEqual(valued(payer(prodeje=[{**rent(), "rezim": "osvobozenoSNarokem"}])), [("2026-06-30", 26, 50000)])
        with self.assertRaisesRegex(ValueError, r"platby\[0\]\.urcite je povinné"):
            payer(prodeje=[rent()])
        with self.assertRaisesRegex(ValueError, "osvobozené plnění je bez sazby"):
            payer(prodeje=[rent(urcite=True, sazba=21)])
        self.assertEqual(vat(prodeje=[rent()])["priznani"], [])

    def test_before_registration(self):
        """§ 79 odst. 7: novy platce uvede od roku 2025 i letosni plneni z doby pred registraci."""
        def opened(year, *sales, **fields):
            history = {"obrat2023": []} if year == 2024 else {}
            return vat(rok=year, platceOd=f"{year}-03-01", **history, **fields, prodeje=[
                exempt("najem", f"{year}-01-15", 100000), sale("oprava", f"{year}-02-15", 200000),
                sale("dalsi", f"{year}-03-15", 700000), *sales])
        new = opened(2026)
        self.assertEqual(forms(new)["2026-03-31"], {1: {"zaklad": 700000, "dan": 147000}, 50: {"hodnota": 300000},
                                                    51: {"sNarokem": 0, "bezNaroku": 300000}})
        # Koeficient tvori jen plneni platce, starsi osvobozeny najem ani sluzby ho nesnizi.
        self.assertNotIn("kraceni", new)
        later = opened(2026, exempt("byt", "2026-04-10", 300000), zalohovyKoeficient=50, nakupy=[shared(day="2026-05-10")])
        self.assertEqual((later["kraceni"]["vyporadaciKoeficient"], later["kraceni"]["vyporadani"]), (70, 4200))
        abroad = dict(id="pojisteni", datum="2026-02-20", druh="sluzba", odberatel="registrovanyVEu", plneni="osvobozenaSluzba", cena=50000)
        with self.assertRaisesRegex(ValueError, "pojisteni.*rezim|rezim: u osvobozené služby"):
            opened(2026, abroad)
        self.assertEqual(forms(opened(2026, dict(abroad, rezim="osvobozenoOstatni")))["2026-03-31"][51], {"sNarokem": 0, "bezNaroku": 350000})
        self.assertNotIn(26, forms(opened(2026, dict(abroad, rezim="osvobozenoSNarokem")))["2026-03-31"])
        self.assertEqual({x["druh"] for x in new["prodeje"][0]["udalosti"]}, {"predRegistraci"})
        self.assertNotIn(50, forms(opened(2024))["2024-03-31"])

    def test_private_use(self):
        """§ 75: do priznani i hlaseni patri jen pomerna cast. Bezny nakup se opravi az pri rozdilu nad 10 bodu."""
        def used(actual=None, estimate=80, **fields):
            change = {} if actual is None else {"skutecnyPomer": actual}
            whole = {"pomer": estimate} if estimate != 100 else {}
            return payer(nakupy=[shared(ucel="plny", base=40000, castka=8400 * estimate // 100, **whole, **change, **fields)])
        self.assertEqual(forms(used()), {"2026-02-28": {40: {"zaklad": 32000, "dan": 6720}}})
        for actual, change in ((70, 0), (90, 0), (92, 1008), (65, -1260)):
            with self.subTest(actual=actual):
                result = used(actual)
                self.assertEqual(forms(result).get("2026-12-31", {}).get(45, {"dan": 0})["dan"], change)
                self.assertEqual(result["nakupy"][0]["pomer"], {"uplatneny": 80, "skutecny": actual, "oprava": change})
        self.assertEqual(forms(used(90, majetek=True))["2026-12-31"], {45: {"dan": 840}})
        self.assertEqual(forms(used(60, estimate=100))["2026-12-31"], {45: {"dan": -3360}})
        self.assertEqual(used(Decimal("79.01"))["nakupy"][0]["pomer"]["skutecny"], 80)
        # Neuplatneny odpocet neni co opravovat.
        self.assertEqual(used(60, uplatneni=[])["priznani"][-1]["odpocet"], 0)
        with self.assertRaisesRegex(ValueError, "až z celého uplatněného odpočtu"):
            used(60, uplatneni=[claim("2026-02-10", 1000)])

    def test_statement_share(self):
        """O hranici 10 000 Kc rozhoduje cely doklad, vykazuje se jen pomerna cast."""
        def bought(price, **fields):
            return self.matched(payer(nakupy=[shared(ucel="plny", base=price, castka=price * 21 // 200, pomer=50, dic=OURS,
                                                     cisloDokladu="t", **fields)]))[0]
        row, = bought(10000)["casti"]["B2"]
        self.assertEqual((row["celkem"], row["pouzitPomer"], row["sazby"]), (6050, True, {"1": {"zaklad": 5000, "dan": 1050}}))
        self.assertEqual(listed(bought(8000)), {"B3": 4840})
        later = payer(nakupy=[shared(ucel="plny", base=10000, castka=1050, pomer=50, skutecnyPomer=80)], prodeje=[
            invoice("a", "2026-12-10", 20000)])["kontrolniHlaseni"][-1]
        self.assertEqual([(x["radek"], x["duvod"]) for x in later["mimoHlaseni"]], [(45, "Roční oprava poměrného odpočtu")])

    def test_both_reductions(self):
        """§ 76 odst. 2: koeficient se pouzije az na pomernou cast, a to i u rocni opravy."""
        private = payer(**self.MIXED, nakupy=[shared(ucel="plny", pomer=80, castka=16800, skutecnyPomer=65)])
        business = payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[shared()])
        both = payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[shared(pomer=80, castka=16800, skutecnyPomer=65)])
        self.assertEqual([deducted(x) for x in (private, business, both)], [13650, 5250, 3413])
        self.assertEqual(forms(both)["2026-12-31"], {
            45: {"dan": 0, "kraceny": -3150}, 52: {"kraceny": -3150, "koeficient": 40, "odpocet": -1260},
            53: {"koeficient": 25, "zmena": -2047}})
        self.assertEqual(forms(both)["2026-02-28"][40], {"zaklad": 80000, "dan": 0, "kraceny": 16800})

    def test_recipient(self):
        """Prijemce prizna celou dan, i kdyz si odecte jen cast. Plati v tuzemskem preneseni i u sluzby z ciziny."""
        building = without(shared(preneseni="stavebniPrace", dodavatelPlatce=True, ekonomickaCinnost=True), "dan")
        software = without(shared(dodavatel="registrovanyVEu", plneni="sluzbaPodleOdberatele"), "dan")
        for bought, output in ((building, 10), (software, 5)):
            with self.subTest(output=output):
                result = payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[bought])
                self.assertEqual(forms(result)["2026-02-28"], {
                    output: {"zaklad": 100000, "dan": 21000}, 43: {"zaklad": 100000, "dan": 0, "kraceny": 21000},
                    52: {"kraceny": 21000, "koeficient": 40, "odpocet": 8400}})
                self.assertEqual((deducted(result), result["penize"]["naklady"]), (5250, 115750))
                self.assertEqual(result["nakupy"][0]["neodpoctenaDan"], 15750)
                half = payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[{**bought, "pomer": 50, "uplatneni": [claim("2026-02-10", 10500)]}])
                self.assertEqual([forms(half)["2026-02-28"][k] for k in (output, 43)], [
                    {"zaklad": 100000, "dan": 21000}, {"zaklad": 50000, "dan": 0, "kraceny": 10500}])
                self.assertEqual(half["nakupy"][0]["posledniMesic"], {"od": "2026-12-01", "do": "2026-12-31"})

    def test_costs(self):
        """Neodectena dan je naklad nebo soucast porizovaci ceny. Rocni oprava bezneho nakupu patri do roku opravy."""
        paid = {"zaplaceno": "2026-02-11"}
        for fields, result in (({}, (115750, 0, 115750)), ({"majetek": True}, (0, 115750, 0))):
            cash = payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[shared(**paid, **fields)])["penize"]
            self.assertEqual(tuple(cash[k] for k in ("naklady", "porizovaciCena", "vydaje")), result)
        old = shared(ucel="plny", day="2025-11-10", pomer=80, castka=16800, skutecnyPomer=50, rokPouziti=2026, zaplaceno="2025-11-11",
                     uplatneni=[claim("2025-11-10", 16800, ctvrtletne=False)])
        cash = payer(nakupy=[old])["penize"]
        self.assertEqual((cash["naklady"], cash["vydaje"], cash["tok"]), (6300, 6300, 0))
        reported = payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[shared(majetek=True)])["nakupy"][0]
        self.assertEqual((reported["porizovaciCena"], reported["kraceni"]), (115750, {"koeficient": 25, "odpocet": 5250}))

    def test_year_of_claim(self):
        """§ 73 odst. 4: castecny odpocet se do dalsiho roku neprenasi, rozhoduje rok, kdy sel uplatnit poprve."""
        late = shared(day="2025-12-20", doruceno="2026-01-10", uplatneni=[claim("2026-12-05", 21000)])
        accepted = payer(**self.MIXED, zalohovyKoeficient=25, nakupy=[late])
        self.assertEqual(accepted["nakupy"][0]["posledniMesic"], {"od": "2026-12-01", "do": "2026-12-31"})
        for fields in ({"doruceno": "2025-12-31"}, {"doruceno": "2025-12-31", "ucel": "plny", "pomer": 50}):
            with self.assertRaisesRegex(ValueError, r"nejpozději za poslední období roku 2025 \(§ 73 odst\. 4\)"):
                payer(**self.MIXED, zalohovyKoeficient=25, nakupy=[{**late, **fields}])
        whole = {**late, "doruceno": "2025-12-31", "ucel": "plny"}
        self.assertEqual(deducted(payer(nakupy=[whole])), 21000)

    def test_corrections(self):
        """Sleva na kracenem nakupu ve stejnem roce projde vyporadanim. Pozdejsi a pomernou opravu evidence odmitne."""
        discount = correction("sleva", "sleva", puvodni="spolecny", zaklad=20000)
        result = payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[shared()], opravy=[discount])
        self.assertEqual(forms(result)["2026-04-30"], {40: {"zaklad": -20000, "dan": 0, "kraceny": -4200},
                                                       52: {"kraceny": -4200, "koeficient": 40, "odpocet": -1680}})
        self.assertEqual((deducted(result), result["penize"]["naklady"]), (4200, 92600))
        old = shared(day="2025-11-10", uplatneni=[claim("2025-11-10", 21000, ctvrtletne=False)])
        with self.assertRaisesRegex(ValueError, "se krátil už v roce 2025"):
            payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[old], opravy=[discount])
        with self.assertRaisesRegex(ValueError, "opravu poměrného odpočtu z nákupu spolecny evidence neumí"):
            payer(nakupy=[shared(ucel="plny", pomer=50, castka=10500)], opravy=[discount])

    def test_mistake_after_settlement(self):
        """Oprava sazby zmeni citatel, a tim i vyporadani. Dodatecne priznani za prosinec ukaze jen rozdil."""
        fix = correction("o", "chyba", "2026-04-30", puvodni="kancelare", spravnaSazba=12)
        result = payer(prodeje=[sale("kancelare", "2026-03-31", 1000000, sDani=False), exempt()], zalohovyKoeficient=40,
                       nakupy=[shared()], opravy=[fix])
        self.assertEqual(result["kraceni"]["vyporadaciKoeficient"], 25)
        self.assertEqual([p["zmenaDodatecnym"] for p in result["priznani"] if p["zmenaDodatecnym"]], [-90000])

    def test_rejections(self):
        """Rozporny nebo neuplny udaj dostane duvod a navod."""
        asset = dict(majetek=True, day="2025-06-10", uplatneni=[claim("2025-06-10", 21000, ctvrtletne=False)])
        cases = [(shared(ucel="smiseny"), "společný nákup pro zdanitelná i osvobozená plnění má ucel kraceny"),
                 (shared(ucel="bezNaroku", pomer=50, uplatneni=[]), "jen k nákupu s nárokem na odpočet"),
                 (shared(pomer=0), "zapište s účelem bezNaroku"), (shared(pomer=101), "očekávám 0 až 100 %"),
                 (shared(rokPouziti=2026), "samo nic nemění"),
                 (shared(ucel="plny", koeficientUplatneni=50, majetek=True, rokPouziti=2026), "jen k účelu kraceny"),
                 (shared(koeficientUplatneni=50, rokPouziti=2026), "jen k dlouhodobému majetku"),
                 (shared(koeficientUplatneni=50, majetek=True), "chybí rok, ve kterém jste majetek pořídili"),
                 (shared(koeficientUplatneni=50, majetek=True, rokPouziti=2026), "v některém z minulých let"),
                 (shared(**asset, skutecnyPomer=80, rokPouziti=2026), "chybí vypořádací koeficient roku 2025"),
                 (shared(skutecnyPomer=50, rokPouziti=2025), "nesmí předcházet uplatnění"),
                 (shared(skutecnyPomer=50, rokPouziti=2019), "očekávám rok 2020 až 2027")]
        for bought, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, "(?i)" + message):
                payer(**self.MIXED, zalohovyKoeficient=40, nakupy=[bought])


def stock(name="zasoby", day="2025-11-10", base=100000, left=None, **fields):
    """Nakup neplatce, ktery ma ke dni registrace cely nebo zcasti v obchodnim majetku."""
    return {"id": name, "datum": day, "doruceno": day, "sazba": 21, "zaklad": base, "dan": base * 21 // 100, "ucel": "plny",
            "zbyvaKRegistraci": base if left is None else left, **fields}


class RegistrationTests(StatementCase):
    """§ 79: odpocet z nakupu pred vznikem platcovstvi."""

    def opened(self, *purchases, start="2026-03-01", **fields):
        return vat(**{"rok": int(start[:4]), "platceOd": start, "nakupy": list(purchases), **fields})

    def claimed(self, *purchases, **fields):
        return [entry["registrace"]["odpocet"] for entry in self.opened(*purchases, **fields)["nakupy"]]

    def test_first_return(self):
        """Zasoby celou dani, majetek za zbyvajici roky. Vse na radku 45 prvniho priznani, do hlaseni nic."""
        result = self.opened(stock(left=50000), stock("stroj", majetek=True),
                             stock("dum", majetek=True, nemovitost=True), stock("letos", "2026-01-15", majetek=True))
        self.assertEqual([x["registrace"]["odpocet"] for x in result["nakupy"]], [10500, 16800, 18900, 21000])
        self.assertEqual([(x["registrace"].get("zbyvaLet"), x["registrace"].get("lhutaLet")) for x in result["nakupy"]],
                         [(None, None), (4, 5), (9, 10), (5, 5)])
        self.assertEqual(forms(result), {"2026-03-31": {45: {"dan": 67200}}})
        first = result["priznani"][0]
        self.assertEqual((first["odpocet"], first["nadmernyOdpocet"], first["radky"]["46"]), (67200, 67200, 67200))
        self.assertNotIn("kontrolniHlaseni", result)
        self.assertEqual({x["stav"] for x in result["nakupy"]}, {"priRegistraci"})

    def test_twelve_months(self):
        """Prvni den obdobi patri do dvanacti mesicu, den registrace uz je bezny nakup."""
        start = "2026-05-01"
        self.assertEqual(self.claimed(stock(day="2025-05-01"), stock("b", "2025-04-30"), stock("c", "2026-04-30"), start=start),
                         [21000, 0, 21000])
        old = self.opened(stock(day="2025-04-30"), start=start)["nakupy"][0]
        self.assertEqual((old["stav"], old["vydaj"]), ("bezNaroku", 121000))
        self.assertEqual(old["registrace"], {"datum": start, "zbyva": 100000, "odpocet": 0, "duvod": "Nákup je starší než 12 měsíců"})
        with self.assertRaisesRegex(ValueError, "zbyvaKRegistraci: nákup následuje po registraci"):
            self.opened(stock(day=start), start=start)

    def test_unfinished_asset(self):
        """§ 79 odst. 2: casti majetku do 60 mesicu. Uvedeni do uzivani az po registraci staci od roku 2025."""
        def part(day, used, start, **fields):
            return self.claimed(stock(day=day, majetek=True, uvedenoDoUzivani=used, **fields), start=start,
                                **({"obrat2023": []} if start < "2025" else {}))[0]
        self.assertEqual(part("2023-02-10", "2026-02-20", "2026-03-01"), 21000)
        self.assertEqual(part("2023-02-10", "2025-06-20", "2026-03-01"), 16800)
        self.assertEqual(part("2023-02-10", "2025-02-20", "2026-03-01"), 0)
        self.assertEqual(part("2021-02-28", "2026-01-20", "2026-03-01"), 0)
        self.assertEqual(part("2021-03-01", "2026-01-20", "2026-03-01"), 21000)
        self.assertEqual(part("2023-02-10", "2026-09-20", "2026-03-01", nemovitost=True), 21000)
        self.assertEqual(part("2022-02-10", "2024-09-20", "2024-03-01"), 0)
        self.assertEqual(part("2022-02-10", "2024-02-20", "2024-03-01"), 21000)
        reasons = [x["registrace"]["duvod"] for x in self.opened(
            stock(day="2023-02-10", majetek=True), stock("stary", "2021-02-28", majetek=True))["nakupy"]]
        self.assertEqual(reasons, ["Nákup je starší než 12 měsíců a majetek nezačal sloužit v posledních 12 měsících před registrací",
                                   "Nákup je starší než 60 měsíců"])

    def test_document(self):
        """Doklad musi dojit do konce prvniho obdobi, jindy uz odpocet uplatnit nejde."""
        self.assertEqual(self.claimed(stock(doruceno="2026-03-31"), stock("b", doruceno="2026-04-01")), [21000, 0])
        self.assertEqual(self.claimed(without(stock(), "doruceno")), [0])

    def test_partial_use(self):
        """Pomer i koeficient plati take pri registraci, vyporadani ji zahrne."""
        result = self.opened(stock(majetek=True, pomer=80, ucel="kraceny"), zalohovyKoeficient=50,
                             prodeje=[sale("dan", "2026-04-10", 100000), exempt("byt", "2026-04-15", 300000)])
        self.assertEqual(result["nakupy"][0]["registrace"]["odpocet"], 13440)
        rows = forms(result)
        self.assertEqual(rows["2026-03-31"][45], {"dan": 0, "kraceny": 13440})
        self.assertEqual(result["priznani"][0]["radky"]["52"], {"kraceny": 13440, "koeficient": 50, "odpocet": 6720})
        self.assertEqual(result["priznani"][-1]["radky"]["53"], {"koeficient": 25, "zmena": -3360})
        self.assertEqual(result["nakupy"][0]["kraceni"]["odpocet"], 3360)
        self.assertEqual(result["penize"]["porizovaciCena"], -3360)

    def test_costs(self):
        """Loni stal nakup 121 000 Kc. Odpocet snizi vydaje az v roce registrace a dalsi rok uz nic nemeni."""
        paid = stock(zaplaceno="2025-11-20")
        def flow(year, **fields):
            return vat(rok=year, platceOd="2026-03-01", nakupy=[paid], **fields)["penize"]
        self.assertEqual([(flow(y)["vydaje"], flow(y)["naklady"]) for y in (2025, 2026, 2027)],
                         [(121000, 121000), (-21000, -21000), (0, 0)])
        late = vat(rok=2026, platceOd="2026-03-01", nakupy=[stock(day="2026-01-10", zaplaceno="2026-01-10")])
        self.assertEqual((late["penize"]["vydaje"], late["nakupy"][0]["vydaj"]), (100000, 100000))
        # Faktura zaplacena az po roce registrace je vydajem bez odectene dane.
        later = dict(rok=2027, platceOd="2026-03-01", nakupy=[stock(zaplaceno="2027-01-05")])
        self.assertEqual(vat(**later)["penize"]["vydaje"], 100000)
        self.assertEqual(vat(**{**later, "rok": 2026})["penize"]["vydaje"], 0)

    def test_workshop_example(self):
        """Tabulka v prikladu truhlare: odpocet z kazdeho nakupu pri registraci v breznu a v cervenci."""
        path = ROOT / "examples/scenare/dph-registrace.md"
        found = json.loads(subprocess.check_output([ROOT / "berne", "dph", path, "--json"], text=True))["varianty"]
        rows = [[x["registrace"]["odpocet"] for x in v["nakupy"]] for v in found]
        self.assertEqual(rows, [[8400, 50400, 37800], [0, 0, 37800]])
        totals = [v["priznani"][0]["radky"]["45"]["dan"] for v in found]
        self.assertEqual(totals, [sum(row) for row in rows])
        text = path.read_text()
        for value in [*rows[0], *totals, totals[0] - totals[1]]:
            self.assertIn(f"{value:,} Kč".replace(",", " "), text)

    def test_never_registered(self):
        """Kdo se platcem nestal, plati nakup vcetne dane a na zadani se nic nemeni."""
        result = vat(nakupy=[stock(day="2026-01-10")])
        self.assertEqual((result["nakupy"][0]["stav"], result["nakupy"][0]["vydaj"]), ("bezNaroku", 121000))
        self.assertNotIn("registrace", result["nakupy"][0])

    def test_inputs(self):
        for bad, message in (
                (stock(left=100001), "zbytek převyšuje základ"),
                (stock(uplatneni=[claim("2026-03-31", 21000)]), "patří celý do prvního přiznání"),
                (stock(skutecnyPomer=50), "patří celý do prvního přiznání"),
                (stock(nemovitost=True), "majetek = ano"),
                (stock(majetek=True, uvedenoDoUzivani="2025-11-09"), "předchází nákupu"),
                (service(datum="2025-11-10", zbyvaKRegistraci=1), "daň účtoval dodavatel")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.opened(bad)
        with self.assertRaisesRegex(ValueError, "odpočtu uplatněného při registraci"):
            self.opened(stock(), opravy=[correction("d", "sleva", puvodni="zasoby")])

class CarTests(StatementCase):
    """§ 72 odst. 3 a 4: limit dane u vybraneho osobniho automobilu pro nakupy z let 2024 az 2026."""

    def car(self, base, day="2026-02-10", used=None, **fields):
        tax = base * 21 // 100
        return {"id": "auto", "datum": day, "doruceno": day, "sazba": 21, "zaklad": base, "dan": tax, "ucel": "plny",
                "majetek": True, "vybranyAutomobil": True, "uplatneni": [claim(day, tax if used is None else used)], **fields}

    def bought(self, purchase):
        result = payer(rok=int(purchase["datum"][:4]), nakupy=[purchase], **({"obrat2023": []} if purchase["datum"] < "2025" else {}))
        self.matched(result)
        return result

    def test_limit(self):
        """Zaklad zustane cely, dan se omezi na 420 000 Kc a zbytek zvysi porizovaci cenu."""
        result = self.bought(self.car(4500000, used=420000))
        self.assertEqual(forms(result)["2026-02-28"], {40: {"zaklad": 4500000, "dan": 420000}})
        self.assertEqual((result["nakupy"][0]["narok"], result["nakupy"][0]["stav"], result["penize"]["porizovaciCena"]),
                         (420000, "vycerpano", 4500000 + 945000 - 420000))
        with self.assertRaisesRegex(ValueError, "převyšuje zbývající nárok"):
            self.bought(self.car(4500000))
        self.assertEqual(self.bought(self.car(2000000))["nakupy"][0]["narok"], 420000)
        self.assertEqual(self.bought(self.car(1000000))["nakupy"][0]["narok"], 210000)

    def test_years(self):
        """Limit plati pro nakupy z let 2024 az 2026."""
        for year, value in ((2023, 630000), (2024, 420000), (2025, 420000), (2026, 420000), (2027, 630000)):
            with self.subTest(year=year):
                old = {"obrat2022": []} if year == 2023 else {}
                bought = self.car(3000000, f"{year}-02-10", value)
                result = vat(rok=year, platceOd="2022-01-01", nakupy=[bought], **old)
                self.assertEqual(result["nakupy"][0]["narok"], value)

    def test_first_use(self):
        """Auto koupene v roce 2026, ktere zacne slouzit az v roce 2027, limit podle prechodnych ustanoveni nema."""
        for ready, value in (("2026-12-31", 420000), ("2027-01-01", 630000)):
            with self.subTest(ready=ready):
                self.assertEqual(self.bought(self.car(3000000, "2026-12-01", value, uvedenoDoUzivani=ready))["nakupy"][0]["narok"], value)

    def test_partial(self):
        """Pomer se pocita az z omezene dane a zaklad v priznani jen pomerne."""
        result = self.bought(self.car(3000000, used=168000, pomer=40))
        self.assertEqual(forms(result)["2026-02-28"], {40: {"zaklad": 1200000, "dan": 168000}})

    def test_improvement(self):
        """Technicke zhodnoceni cerpa jen zbytek limitu."""
        for base, earlier, value in ((400000, 420000, 0), (400000, 210000, 84000), (500000, 294000, 105000), (700000, 315000, 105000)):
            with self.subTest(earlier=earlier):
                change = self.car(base, used=value, drivejsiDanAutomobilu=earlier)
                if not value:
                    del change["uplatneni"]
                self.assertEqual(self.bought(change)["nakupy"][0]["narok"], value)

    def test_registration(self):
        """Limit plati i pro odpocet pri registraci, teprve potom se pocitaji zbyvajici roky."""
        opened = vat(platceOd="2026-03-01", nakupy=[without(self.car(3000000, "2025-06-10", zbyvaKRegistraci=3000000), "uplatneni")])
        self.assertEqual(opened["nakupy"][0]["registrace"]["odpocet"], 336000)

    def test_inputs(self):
        for bad, message in ((self.car(1000000, majetek=False), "jen pro dlouhodobý majetek"),
                             (without(self.car(1000000, drivejsiDanAutomobilu=1), "vybranyAutomobil"), "doplňuje vybranyAutomobil"),
                             (self.car(1000000, uvedenoDoUzivani="2026-02-09"), "předchází nákupu"),
                             (service(vybranyAutomobil=True, majetek=True), "daň účtoval dodavatel")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                payer(nakupy=[bad])

class AssetCase(StatementCase):
    """Nakup s odpoctem a priznani, ve kterem se odpocet meni."""

    def asset(self, day="2022-05-10", used=21000, **fields):
        year = int(day[:4])
        old = {"puvodneCtvrtletne": False} if year < 2025 else {}
        row = {"id": "stroj", "datum": day, "doruceno": day, "sazba": 21, "zaklad": 100000, "dan": 21000, "ucel": "plny",
               "majetek": True, "uplatneni": [claim(day, used, ctvrtletne=False)] if used else [], **old, **fields}
        return row

    def adjusted(self, *purchases, year=2026, **fields):
        result = vat(rok=year, platceOd="2020-01-01", nakupy=list(purchases), **fields)
        self.matched(result)
        return result

    def line(self, result):
        """Radek 60 podle konce obdobi a kontrola, ze vstupuje do radku 63."""
        found = {}
        for period in result["priznani"]:
            rows = period["radky"]
            change = rows.get("60", {"uprava": 0})["uprava"]
            self.assertEqual(rows["63"], rows["46"] + rows.get("52", {"odpocet": 0})["odpocet"] + rows.get("53", {"zmena": 0})["zmena"] + change)
            if change:
                found[period["do"]] = change
        return found

    def used(self, *rows):
        return [dict(od=day, ucel=purpose, **({"pomer": share} if share else {})) for day, purpose, share in rows]


class AssetTests(AssetCase):
    """§ 78 az § 78e: uprava odpoctu pri zmene pouziti, prodeji a nedolozene ztrate majetku, radek 60."""

    def test_yearly(self):
        """Kazdy rok se porovnava s puvodnim odpoctem samostatne. Rozdil do deseti bodu vcetne nic nemeni."""
        changes = self.used(("2023-01-01", "plny", 50), ("2024-01-01", "plny", 80), ("2025-01-01", "plny", 90), ("2026-01-01", "plny", 89))
        for year, change in ((2023, -2100), (2024, -840), (2025, 0), (2026, -462), (2027, 0)):
            with self.subTest(year=year):
                fields = {"obrat2022": []} if year == 2023 else {}
                result = self.adjusted(self.asset(vyuziti=changes), year=year, **fields)
                self.assertEqual(self.line(result), {f"{year}-12-31": change} if change else {})
                self.assertEqual(result["penize"]["naklady"], -change)

    def test_part_of_year(self):
        """Zmena od rijna plati tri mesice z dvanacti, dalsi rok uz cely."""
        machine = self.asset(vyuziti=self.used(("2025-10-15", "bezNaroku", None)))
        for year, change in ((2025, -1050), (2026, -4200)):
            with self.subTest(year=year):
                self.assertEqual(self.line(self.adjusted(machine, year=year)), {f"{year}-12-31": change})

    def test_unchanged(self):
        """Pri stejnem plnem pouziti ani zdanenem prodeji zadna uprava nevznikne."""
        for year in range(2023, 2028):
            result = self.adjusted(self.asset(), year=year, **({"obrat2022": []} if year == 2023 else {}))
            self.assertNotIn("uprava", result["nakupy"][0])
            self.assertEqual(self.line(result), {})
        sold = self.adjusted(self.asset(vyrazeno="2026-04-10", duvodVyrazeni="prodejSNarokem"))
        self.assertEqual((sold["nakupy"][0]["uprava"]["castka"], self.line(sold)), (0, {}))

    def test_sale(self):
        """Osvobozeny prodej v roce nakupu vrati vse, v poslednim sledovanem roce petinu, potom nic."""
        for day, change in (("2026-01-10", -21000), ("2023-05-10", -8400), ("2022-05-10", -4200), ("2021-05-10", 0)):
            with self.subTest(day=day):
                result = self.adjusted(self.asset(day, vyrazeno="2026-06-20", duvodVyrazeni="prodejBezNaroku"))
                self.assertEqual(self.line(result), {"2026-06-30": change} if change else {})
        later = self.adjusted(self.asset(vyrazeno="2025-06-20", duvodVyrazeni="prodejBezNaroku"))
        self.assertNotIn("uprava", later["nakupy"][0])

    def test_sale_after_change(self):
        """V roce prodeje nahradi jednorazova uprava rocni. Zdaneny prodej vrati neodectenou cast za zbyvajici roky."""
        machine = self.asset("2024-05-10", 12600, pomer=60, vyuziti=self.used(("2025-01-01", "bezNaroku", None)))
        self.assertEqual(self.line(self.adjusted(machine, year=2025)), {"2025-12-31": -2520})
        sold = {**machine, "vyrazeno": "2026-03-20", "duvodVyrazeni": "prodejSNarokem"}
        self.assertEqual(self.line(self.adjusted(sold)), {"2026-03-31": 21000 * 40 * 3 // 500})
        lost = {**machine, "vyrazeno": "2026-03-20", "duvodVyrazeni": "nedolozenaZtrata"}
        self.assertEqual(self.line(self.adjusted(lost)), {"2026-03-31": -21000 * 60 * 3 // 500})

    def test_without_deduction(self):
        """Majetek porizeny pro osvobozena plneni ziska odpocet, kdyz zacne slouzit zdanenym. Nemovitost ma lhutu deset let."""
        machine = self.asset(used=None, ucel="bezNaroku", vyuziti=self.used(("2026-01-01", "plny", None)))
        self.assertEqual(self.line(self.adjusted(machine)), {"2026-12-31": 4200})
        self.assertEqual(self.line(self.adjusted({**machine, "nemovitost": True})), {"2026-12-31": 2100})

    def test_coefficient(self):
        """Kraceny odpocet se porovnava s vyporadacim koeficientem roku, ve kterem ho platce uplatnil."""
        sales = [sale("dane", "2026-03-10", 300000), sale("byty", "2026-03-10", 700000, rezim="osvobozenoObrat")]
        for row in sales:
            if row["id"] == "byty":
                row.pop("sazba", None)
        old = self.asset(ucel="kraceny", rokPouziti=2022, koeficientUplatneni=60)
        self.assertEqual(self.line(self.adjusted(old, prodeje=sales, zalohovyKoeficient=50)), {"2026-12-31": -1260})
        recent = self.asset("2025-05-10", ucel="kraceny")
        self.assertEqual(self.line(self.adjusted(recent, prodeje=sales, zalohovyKoeficient=60)), {"2026-12-31": -1260})
        with self.assertRaisesRegex(ValueError, "vypořádací koeficient roku 2022"):
            self.adjusted(self.asset(ucel="kraceny"), prodeje=sales, zalohovyKoeficient=50)

    def test_repair(self):
        """Vyznamna oprava nemovite veci se vraci jen pri jejim prodeji a nad 200 000 Kc."""
        def repair(value, **fields):
            row = {**self.asset("2025-05-10", 11550, pomer=55), "hodnotaOpravy": value, **fields}
            return without(row, "majetek")
        sold = dict(vyrazeno="2026-04-10", duvodVyrazeni="prodejBezNaroku")
        self.assertEqual(self.line(self.adjusted(repair(200001, **sold))), {"2026-04-30": -10395})
        self.assertEqual(self.line(self.adjusted(repair(200000, **sold))), {})
        self.assertEqual(self.line(self.adjusted(repair(200001))), {})

    def test_after_registration(self):
        """Majetek s odpoctem pri registraci se porovnava s rokem registrace. Lhuta bezi od porizeni."""
        machine = {"id": "stroj", "datum": "2024-11-10", "doruceno": "2024-11-10", "sazba": 21, "zaklad": 100000, "dan": 21000,
                   "ucel": "plny", "majetek": True, "zbyvaKRegistraci": 100000}
        changed = vat(platceOd="2025-03-01", nakupy=[{**machine, "vyuziti": self.used(("2026-01-01", "plny", 50))}])
        self.assertEqual(self.line(changed), {"2026-12-31": -2100})
        sold = vat(platceOd="2025-03-01", nakupy=[{**machine, "vyrazeno": "2026-02-10", "duvodVyrazeni": "prodejBezNaroku"}])
        self.assertEqual(self.line(sold), {"2026-02-28": -21000 * 3 // 5})

    def test_studio_example(self):
        """Tabulka v prikladu fotografky: uprava odpoctu a priznani, do ktereho patri."""
        path = ROOT / "examples/scenare/dph-majetek.md"
        found = json.loads(subprocess.check_output([ROOT / "berne", "dph", path, "--json"], text=True))["varianty"]
        self.assertEqual([self.line(v) for v in found], [{}, {"2026-12-31": -15750}, {"2026-10-31": -504000}, {}])
        self.assertEqual(found[3]["priznani"][9]["vystup"], 840000)
        text = path.read_text()
        for value in ("−15 750 Kč", "−504 000 Kč", "840 000 Kč"):
            self.assertIn(value, text)

    def test_car_limit(self):
        """I po zruseni limitu se uprava auta z drivejska pocita z omezene dane."""
        car = {**self.asset("2025-05-10", 420000), "zaklad": 3000000, "dan": 630000, "vybranyAutomobil": True,
               "vyuziti": self.used(("2027-01-01", "plny", 50))}
        self.assertEqual(self.line(self.adjusted(car, year=2027)), {"2027-12-31": -42000})

    def test_inputs(self):
        changed = self.used(("2026-01-01", "plny", 50))
        gone = dict(vyrazeno="2026-04-10", duvodVyrazeni="prodejBezNaroku")
        for bad, message in (
                (self.asset(majetek=False, vyuziti=changed), "pomer: pole patří jen k dlouhodobému majetku"),
                (self.asset(vyuziti=self.used(("2022-05-10", "plny", 50))), "následovat po nákupu"),
                (self.asset(vyuziti=changed + changed), "seřaďte podle dne"),
                (self.asset(vyuziti=self.used(("2026-01-01", "bezNaroku", 50))), "s nárokem na odpočet"),
                (self.asset(vyrazeno="2022-05-09", duvodVyrazeni="prodejBezNaroku"), "předchází nákupu"),
                (self.asset(duvodVyrazeni="prodejBezNaroku"), "den vyrazeno"),
                (self.asset(vyrazeno="2026-04-10"), "duvodVyrazeni"),
                (self.asset(vyuziti=self.used(("2026-05-01", "plny", 50)), **gone), "předcházet dni vyrazeno"),
                (self.asset(used=None, **gone), "až z uplatněného odpočtu"),
                (self.asset(used=20000, **gone), "až z celého uplatněného odpočtu"),
                (self.asset("2019-12-31", **gone), "podporujeme nároky"),
                (self.asset(hodnotaOpravy=300000), "vynechte majetek"),
                (without(self.asset(hodnotaOpravy=300000, vyrazeno="2026-04-10", duvodVyrazeni="nedolozenaZtrata"), "majetek"), "jen při prodeji")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.adjusted(bad)
        with self.assertRaisesRegex(ValueError, "pořízeného plátcem"):
            vat(platceOd="2023-01-01", nakupy=[self.asset(used=None, **gone)])


class LevellingTests(AssetCase):
    """§ 77: vyrovnani odpoctu z nespotrebovaneho zbozi, radek 45."""

    def goods(self, day="2026-02-10", used=21000, **fields):
        return without(self.asset(day, used, id="zbozi", **fields), "majetek")

    def change(self, purpose="bezNaroku", day="2026-04-20", base=None):
        return {"od": day, "ucel": purpose, **({"zaklad": base} if base else {})}

    def row(self, result, month=4):
        row = result["priznani"][month - 1]["radky"].get("45", {})
        return row.get("dan", 0), row.get("kraceny", 0)

    def test_parts(self):
        """Cast zbozi se vrati v obdobi jineho pouziti, zbytek odpoctu zustane. Vracena dan je nakladem."""
        result = self.adjusted(self.goods(vyuziti=[self.change(base=30000), self.change(day="2026-06-01", base=10000)]))
        self.assertEqual((self.row(result), self.row(result, 5), self.row(result, 6)), ((-6300, 0), (0, 0), (-2100, 0)))
        self.assertEqual(result["penize"]["naklady"], 100000 + 6300 + 2100)
        self.assertEqual([x["castka"] for x in result["nakupy"][0]["vyrovnani"]], [-6300, -2100])

    def test_statement(self):
        """Vyrovnani ani odpocet pri registraci do hlaseni nepatri a hlaseni rekne, o co jde."""
        def reasons(result):
            return [x["duvod"] for report in result["kontrolniHlaseni"] for x in report["mimoHlaseni"]]
        sold = invoice("prodej", "2026-04-10", 20000)
        self.assertEqual(reasons(self.adjusted(self.goods(vyuziti=[self.change()]), prodeje=[sold])), ["Vyrovnání odpočtu"])
        opened = vat(platceOd="2026-04-01", nakupy=[stock()], prodeje=[sold])
        self.assertEqual(reasons(opened), ["Odpočet při registraci"])

    def test_share(self):
        """Z pomerneho odpoctu se vraci jen uplatnena cast podle skutecneho podilu."""
        self.assertEqual(self.row(self.adjusted(self.goods(used=8400, pomer=40, vyuziti=[self.change()]))), (-8400, 0))
        old = self.goods("2025-02-10", 8400, pomer=40, skutecnyPomer=60, vyuziti=[self.change()])
        self.assertEqual(self.row(self.adjusted(old)), (-12600, 0))

    def test_reduced(self):
        """Prechod mezi plnym a kracenym odpoctem presune dan mezi sloupci. Rok skonci stejne, jako by ucel platil od zacatku."""
        sales = [sale("dane", "2026-03-10", 300000), without(sale("byty", "2026-03-10", 700000, rezim="osvobozenoObrat"), "sazba")]
        def run(first, second=None, **fields):
            goods = self.goods(ucel=first, **({"vyuziti": [self.change(second)]} if second else {}), **fields)
            return self.adjusted(goods, prodeje=sales, zalohovyKoeficient=50)
        def total(result):
            return sum(x["odpocet"] for x in result["priznani"]), result["penize"]["naklady"]
        cut = run("plny", "kraceny")
        self.assertEqual(self.row(cut), (-21000, 21000))
        self.assertEqual(self.row(run("kraceny", "bezNaroku")), (0, -21000))
        self.assertEqual(self.row(run("kraceny", "plny")), (21000, -21000))
        for first, second in (("plny", "kraceny"), ("kraceny", "bezNaroku"), ("kraceny", "plny")):
            with self.subTest(first=first, second=second):
                other = run(second, **({"uplatneni": []} if second == "bezNaroku" else {}))
                self.assertEqual(total(run(first, second)), total(other))

    def test_reduced_earlier(self):
        """Odpocet kraceny v minulych letech ma uz konecnou vysi."""
        def run(purpose):
            old = self.goods("2025-02-10", ucel="kraceny", koeficientUplatneni=60, vyuziti=[self.change(purpose)])
            return self.row(self.adjusted(old, zalohovyKoeficient=60))
        self.assertEqual((run("bezNaroku"), run("plny")), ((-12600, 0), (8400, 0)))
        with self.assertRaisesRegex(ValueError, "vypořádací koeficient roku 2025"):
            self.adjusted(self.goods("2025-02-10", ucel="kraceny", vyuziti=[self.change()]), zalohovyKoeficient=60)

    def test_deadline(self):
        """Zbozi se vyrovnava ve lhute pro odpocet, stavba na prodej i po ni."""
        def run(day, year, **fields):
            changed = self.goods(day, vyuziti=[self.change(day=f"{year}-04-20")], **fields)
            return self.adjusted(changed, year=year, **({"obrat2022": []} if year == 2023 else {}))
        self.assertEqual(self.row(run("2025-02-10", 2027)), (-21000, 0))
        self.assertEqual(self.row(run("2023-05-10", 2026)), (-21000, 0))
        late = run("2023-02-10", 2026)
        self.assertEqual((self.row(late), late["nakupy"][0]["vyrovnani"][0]["duvod"]), ((0, 0), "Lhůta pro vyrovnání skončila 2026-03-02"))
        self.assertEqual(self.row(run("2023-02-10", 2026, nemovitost=True)), (-21000, 0))

    def test_inputs(self):
        for bad, message in (
                (self.goods(vyuziti=[self.change("plny")]), "stejný jako při nákupu"),
                (self.goods(vyuziti=[self.change(base=60000), self.change(base=40001)]), "převyšuje základ dokladu"),
                (self.goods(vyuziti=[self.change(day="2026-02-09")]), "následovat po nákupu"),
                (self.goods(vyuziti=[self.change(day="2026-05-01"), self.change()]), "seřaďte podle dne"),
                (self.goods(vyuziti=[{**self.change("kraceny"), "pomer": 50}]), "zaklad části"),
                (self.goods(used=20000, vyuziti=[self.change()]), "celého uplatněného odpočtu"),
                (self.goods(used=None, ucel="bezNaroku", vyuziti=[self.change("plny")]), "celého uplatněného odpočtu"),
                (self.goods(vyrazeno="2026-04-10", duvodVyrazeni="nedolozenaZtrata"), "zapište jiné použití i ztrátu do vyuziti"),
                (self.asset(vyuziti=[self.change(base=1)]), "mění použití jako celek"),
                (service(vyuziti=[self.change()]), "daň účtoval dodavatel")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.adjusted(bad)
        with self.assertRaisesRegex(ValueError, "při registraci nepočítáme"):
            vat(platceOd="2026-03-01", nakupy=[stock(vyuziti=[self.change()])])
        for row, message in ((self.goods(vyuziti=[self.change()]), "odpočet vyrovnal podle vyuziti"),
                             (self.asset("2026-02-10", vyrazeno="2026-06-20", duvodVyrazeni="prodejBezNaroku", id="zbozi"), "s opravou ceny nepočítáme")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.adjusted(row, opravy=[correction("d", "sleva", puvodni="zbozi", zaklad=1000)])


class ClosingTests(AssetCase):
    """§ 79a, § 79e a § 76 odst. 8: zruseni registrace, posledni priznani a snizeni odpoctu na radku 45."""

    def closed(self, *purchases, end="2026-05-24", **fields):
        return self.adjusted(*purchases, platceDo=end, year=int(end[:4]), **fields)

    def stored(self, day="2026-02-10", used=21000, left=100000, **fields):
        return without(self.asset(day, used, **{"id": "zasoby", "zbyvaKeZruseni": left, **fields}), "majetek")

    def cut(self, result):
        """Snizeni podle nakupu a kontrola, ze ho nese posledni priznani."""
        found = {x["id"]: (x["zruseni"]["snizeni"], x["zruseni"]["zDluhu"]) for x in result["nakupy"] if "zruseni" in x}
        rows = [sum(d["celkem"] for d in p["radky"].get("45", {"doklady": []})["doklady"] if d["druh"].startswith("zruseni"))
                for p in result["priznani"]]
        self.assertEqual(rows[:-1], [0] * (len(rows) - 1))
        self.assertEqual(rows[-1], -sum(sum(pair) for pair in found.values()))
        return found

    def test_last_return(self):
        """Posledni je priznani za mesic nebo ctvrtleti, ve kterem platcovstvi skoncilo. Lhuta bezi od jeho konce."""
        for end, count, due in (("2026-05-24", 5, "2026-06-25"), ("2026-05-31", 5, "2026-06-25"), ("2026-06-01", 6, "2026-07-27")):
            with self.subTest(end=end):
                result = self.closed(end=end)
                self.assertEqual((len(result["priznani"]), result["priznani"][-1]["lhuta"]["den"]), (count, due))
        quarterly = self.closed(end="2026-05-24", ctvrtletne=True, minulyObrat=1000000, pokracovani=True)
        self.assertEqual([p["do"] for p in quarterly["priznani"]], ["2026-03-31", "2026-06-30"])
        state = quarterly["registrace"]
        self.assertEqual((state["platce"], state["platceDo"]), (False, "2026-05-24"))
        self.assertTrue(self.closed(end="2026-05-24", keDni="2026-05-24")["registrace"]["platce"])

    def test_sales(self):
        """Prodej v posledni den jeste nese dan, den potom uz ne. Do obratu patri oba."""
        result = self.closed(prodeje=[sale("a", "2026-05-24", 10000), sale("b", "2026-05-25", 10000)])
        self.assertEqual([x["vystup"] for x in result["priznani"]], [0, 0, 0, 0, 2100])
        self.assertEqual((result["konecRoku"]["obrat"], result["penize"]["vynosy"]), (20000, 20000))

    def test_goods(self):
        """Zasoby vrati cely odpocet ze zbytku, drobny majetek dvanactiny za mesice pred porizenim."""
        self.assertEqual(self.cut(self.closed(self.stored(left=40000))), {"zasoby": (8400, 0)})
        def small(day, used=21000, base=100000, **fields):
            return self.cut(self.closed(self.stored(day, used, base, zaklad=base, dan=used, vUzivani=True, **fields)))["zasoby"][0]
        self.assertEqual([small(d) for d in ("2026-05-02", "2026-02-10", "2025-06-01", "2025-05-31")], [19250, 14000, 0, 0])
        self.assertEqual([small("2026-02-10", tax, tax * 100 // 21) for tax in (2100, 2079)], [1400, 0])

    def test_share(self):
        """Vraci se jen uplatneny odpocet, u kraceneho po vyporadani za cast roku do zruseni."""
        self.assertEqual(self.cut(self.closed(self.stored(used=8400, pomer=40))), {"zasoby": (8400, 0)})
        for share, expected in ((60, 12600), (50, 8400)):
            earlier = self.stored("2025-11-10", 8400, pomer=40, skutecnyPomer=share)
            self.assertEqual(self.cut(self.closed(earlier)), {"zasoby": (expected, 0)})
        actual = self.closed(self.stored(used=8400, pomer=40, skutecnyPomer=60))
        self.assertEqual(self.cut(actual), {"zasoby": (12600, 0)})
        self.assertEqual(actual["priznani"][-1]["odpocet"], 4200 - 12600)
        sales = [sale("dane", "2026-03-10", 300000), without(sale("byty", "2026-03-10", 700000, rezim="osvobozenoObrat"), "sazba")]
        later = without(sale("pozdeji", "2026-06-10", 500000, rezim="osvobozenoObrat"), "sazba")
        result = self.closed(self.stored(ucel="kraceny"), prodeje=sales + [later], zalohovyKoeficient=50)
        self.assertEqual((result["kraceni"]["vyporadaciKoeficient"], self.cut(result)), (30, {"zasoby": (6300, 0)}))
        self.assertEqual(sum(x["odpocet"] for x in result["priznani"]), 0)

    def test_assets(self):
        """Dlouhodoby majetek vrati zbyvajici roky vcetne letosniho, vyrazeny ani po lhute nic."""
        rows = {"2026-02-10": 21000, "2024-05-10": 12600, "2022-05-10": 4200, "2021-05-10": 0}
        for day, expected in rows.items():
            with self.subTest(day=day):
                self.assertEqual(self.cut(self.closed(self.asset(day)))["stroj"][0], expected)
        self.assertEqual(self.cut(self.closed(self.asset(nemovitost=True)))["stroj"], (12600, 0))
        sold = self.closed(self.asset(vyrazeno="2026-04-10", duvodVyrazeni="prodejBezNaroku"))
        self.assertEqual((self.cut(sold), self.line(sold)), ({}, {"2026-04-30": -4200}))
        changed = self.closed(self.asset("2024-05-10", vyuziti=self.used(("2025-01-01", "bezNaroku", None))))
        self.assertEqual((self.cut(changed), self.line(changed)), ({"stroj": (12600, 0)}, {}))

    def test_successor(self):
        """Pri pokracovani nastupce se odpocet z majetku nevraci. Rocni uprava pak patri do posledniho priznani."""
        self.assertEqual(self.cut(self.closed(self.asset(), self.stored(), zruseniBezSnizeni=True)), {"stroj": (0, 0), "zasoby": (0, 0)})
        changed = self.closed(self.asset(vyuziti=self.used(("2026-01-01", "bezNaroku", None))), zruseniBezSnizeni=True)
        self.assertEqual(self.line(changed), {"2026-05-31": -4200})

    def test_debt(self):
        """Neuhrazeny nakup vrati dan z dluhu, nejvys ale odpocet, ktery zbyl po snizeni z majetku."""
        def owing(debt, day="2026-02-10", **fields):
            return self.cut(self.closed(without(self.stored(day, dluhKeZruseni=debt, **fields), *(() if "zbyvaKeZruseni" in fields else ("zbyvaKeZruseni",)))))
        self.assertEqual(owing(121000), {"zasoby": (0, 21000)})
        self.assertEqual(owing(12100), {"zasoby": (0, 2100)})
        self.assertEqual(owing(121000, zbyvaKeZruseni=40000), {"zasoby": (8400, 12600)})

    def test_debt_age(self):
        """Tri roky bezi od konce obdobi, ve kterem se nakup uskutecnil."""
        def old(day):
            row = without(self.asset(day, id="faktura", dluhKeZruseni=121000), "majetek")
            return self.cut(self.closed(row))
        self.assertEqual((old("2023-05-10"), old("2023-04-10")), ({"faktura": (0, 21000)}, {}))

    def test_money(self):
        """Vracena dan je nakladem i vydajem roku. Kontrolni hlaseni uvede jen odpocet z posledniho obdobi."""
        last = self.closed(self.stored("2026-05-10", dic=OURS, cisloDokladu="f"))
        self.assertEqual((last["priznani"][-1]["odpocet"], listed(last["kontrolniHlaseni"][-1])), (0, {"B2": [("f", "2026-05-10", 121000)]}))
        paid = {"zaplaceno": "2026-02-10"}
        kept, back = (self.closed(self.stored(left=left, **paid), prodeje=[invoice("p", "2026-05-10", 20000)]) for left in (1, 100000))
        for field in ("naklady", "vydaje"):
            self.assertAlmostEqual(float(back["penize"][field] - kept["penize"][field]), 21000 - .21)
        reasons = [x["duvod"] for x in back["kontrolniHlaseni"][-1]["mimoHlaseni"]]
        self.assertEqual(reasons, ["Snížení odpočtu při zrušení registrace"])
        self.assertEqual(self.closed(without(self.stored(), "zbyvaKeZruseni"))["zruseniRegistrace"]["neuvedeno"], ["zasoby"])

    def test_workshop_example(self):
        """Tabulka v prikladu truhlarky: co vrati podle dne, kdy platcovstvi skonci."""
        path = ROOT / "examples/scenare/dph-zruseni.md"
        found = json.loads(subprocess.check_output([ROOT / "berne", "dph", path, "--json"], text=True))["varianty"]
        self.assertNotIn("zruseniRegistrace", found[0])
        rows = [self.cut(v) for v in found[1:]]
        self.assertEqual(rows, [
            {"dodavka": (75600, 0), "material": (8400, 0), "bruska": (3150, 0), "lak": (0, 2100)},
            {"dodavka": (75600, 0), "material": (2100, 0), "bruska": (700, 0)}, {"dodavka": (0, 0)}])
        self.assertEqual([v["zruseniRegistrace"]["neuvedeno"] for v in found[1:]], [[], ["lak"], []])
        self.assertEqual([sum(p["vystup"] for p in v["priznani"]) for v in found[1:]], [0, 10500, 0])
        text = path.read_text()
        for value in ("75 600", "8 400", "2 100", "3 150", "700", "89 250", "78 400", "10 500"):
            self.assertIn(value + " Kč", text)

    def test_inputs(self):
        late = [sale("a", "2026-03-10", 1900000), sale("b", "2026-06-10", 200000)]
        for fields, message in (
                (dict(prodeje=late), "Nové plátcovství evidence nespočítá"),
                (dict(prodeje=[sale("a", "2026-06-10", platby=[{"datum": "2026-05-10", "castka": 500, "urcite": True}])]), "zálohu přijatou před zrušením"),
                (dict(prodeje=[sale("a", "2026-05-10")], opravy=[correction("o", "sleva", "2026-06-10", zaklad=100, usili="2026-06-10", doruceno="2026-06-10")]), "opravu po zrušení registrace")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.closed(**fields)
        for row, message in (
                (self.asset(zbyvaKeZruseni=1000), "spočítáme zbývající roky sami"),
                (self.stored(left=100001), "převyšuje základ"),
                (without(self.stored(vUzivani=True), "zbyvaKeZruseni"), "doplňuje zbyvaKeZruseni"),
                (self.stored(dluhKeZruseni=121001), "převyšuje cenu včetně daně"),
                (self.stored("2026-05-25", None), "následuje po zrušení registrace"),
                (self.stored(uplatneni=[claim("2026-06-10", 21000)]), "nejpozději v přiznání"),
                (self.asset(used=20000), "celého uplatněného odpočtu"),
                (self.asset(vyrazeno="2026-06-10", duvodVyrazeni="prodejBezNaroku"), "po zrušení registrace nezapisujte"),
                (service(id="sluzba", datum="2026-06-10"), "přeshraniční plnění po zrušení")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.closed(row)
        for fields, message in ((dict(platceDo="2025-05-24"), "evidence končí rokem zrušení"), (dict(platceDo="2026-01-31", platceOd="2026-02-01"), "ještě nejde o plátce"),
                                (dict(zruseniBezSnizeni=True), "doplňuje platceDo"), (dict(nakupy=[self.stored()]), "doplňte platceDo")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                vat(**{"platceOd": "2020-01-01", **fields})


def acquired(name="stroj", day="2026-03-10", base=100000, **fields):
    """Zbozi od firmy registrovane v Nemecku, ktere prijelo z jineho clenskeho statu."""
    return {"id": name, "datum": day, "vystaveno": day, "zaklad": base, "sazba": 21, "ucel": "plny", "dodavatel": "registrovanyVEu",
            "dic": "DE123456789", "cisloDokladu": "RE-7", "plneni": "zbozi", "odkud": "jinyStatEU", **fields}


def imported(name="dovoz", day="2026-03-10", base=100000, **fields):
    """Zbozi ze treti zeme. Do zakladu dane patri i clo a preprava, ktera v celni hodnote neni."""
    row = without(acquired(name, day, base), "dic")
    return {**row, "dodavatel": "ostatniNeusazeny", "odkud": "tretiZeme", "celniHodnota": 102000, "clo": 5000, "vedlejsi": 3000, **fields}


def shipped(name="dodavka", day="2026-03-10", price=50000, **fields):
    """Zbozi pro firmu registrovanou v Nemecku, ktere tam prokazatelne odjelo."""
    return {"id": name, "druh": "zbozi", "datum": day, "vystaveno": day, "cena": price, "odberatel": "registrovanyVEu",
            "dic": "DE123456789", "kam": "jinyStatEU", "prepravaDolozena": True, **fields}


def exported(name="vyvoz", day="2026-03-10", price=50000, **fields):
    row = without(shipped(name, day, price), "dic", "prepravaDolozena")
    return {**row, "odberatel": "mimoEu", "kam": "tretiZeme", **fields}


def taxed(row, **fields):
    """Tentyz prodej s ceskou dani."""
    return {**row, "sazba": 21, "sDani": False, "zarazeni": "Stroje", "puvod": "Objednávka", **fields}


class GoodsTests(StatementCase):
    """§ 16, § 20, § 22, § 23, § 25, § 64 a § 66: zbozi z EU a do EU, dovoz a vyvoz."""

    def rows(self, result):
        """Dny koncu obdobi s radky priznani a jejich dani nebo hodnotou."""
        return {(p["do"], int(k)): row.get("dan", row.get("hodnota")) for p in result["priznani"] for k, row in p["radky"].items()
                if isinstance(row, dict) and row.get("doklady")}

    def test_acquisition(self):
        """§ 25 odst. 1: dan ke dni dokladu, nejpozdeji k 15. dni pristiho mesice. Odpocet uz v temze priznani."""
        for issued, day, end in [("2026-03-20", "2026-03-20", "2026-03-31"), ("2026-04-02", "2026-04-02", "2026-04-30"),
                                 ("2026-04-20", "2026-04-15", "2026-04-30"), (None, "2026-04-15", "2026-04-30"),
                                 ("2026-02-27", "2026-02-27", "2026-02-28")]:
            with self.subTest(issued=issued):
                row = acquired(uplatneni=[claim(end, 21000)], **({"vystaveno": issued} if issued else {}))
                result = payer(nakupy=[row if issued else without(row, "vystaveno")])
                self.assertEqual(declared(result, "nakupy"), [day])
                self.assertEqual(self.rows(result), {(end, 3): 21000, (end, 43): 21000})
                content, = self.matched(result)
                self.assertEqual([(r["dic"], r["cisloDokladu"], r["den"]) for r in content["casti"]["A2"]], [("DE123456789", "RE-7", day)])
                self.assertEqual("predpoklad" in result["nakupy"][0], issued is None)
        lower = payer(nakupy=[acquired(sazba=12)])
        self.assertEqual(self.rows(lower), {("2026-03-31", 4): 12000})

    def test_acquisition_limit(self):
        """§ 2a, § 2b a § 6g: neplatce dani az porizeni, kterym rocni hodnota prekroci 326 000 Kc, a vsechna dalsi."""
        def who(result):
            person = result.get("identifikovanaOsoba")
            return person and (person["od"], person["prihlaskaDo"])
        exact = [acquired("a", base=200000), acquired("b", "2026-05-10", 126000)]
        result = vat(nakupy=exact)
        self.assertIsNone(who(result))
        self.assertEqual([n["stav"] for n in result["nakupy"]], ["bezDane"] * 2)
        self.assertIn("326 000 Kč", result["nakupy"][0]["predpoklad"])
        over = vat(nakupy=[exact[0], acquired("b", "2026-05-10", 126000.01), acquired("c", "2026-06-10", 1000)])
        self.assertEqual(who(over), ("2026-05-10", "2026-05-25"))
        self.assertEqual(self.rows(over), {("2026-05-31", 3): 26460, ("2026-06-30", 3): 210})
        self.assertEqual(filed(over)[0][2], "identifikovanaOsoba")
        # Loni prekroceny limit dani i letosni zbozi, at je v evidenci, nebo v poli porizeniZboziOd.
        last = vat(nakupy=[acquired("a", "2025-11-03", 400000), acquired("b", base=1000)])
        known = vat(nakupy=[acquired("b", base=1000)], porizeniZboziOd="2025-11-03")
        self.assertEqual(self.rows(last), {("2026-03-31", 3): 210})
        self.assertEqual(self.rows(known), self.rows(last))
        with self.assertRaisesRegex(ValueError, "do konce dalšího roku"):
            vat(porizeniZboziOd="2024-11-03")
        # Cizi dan je nakladem, do limitu ale nepatri. Drive vystaveny doklad neplatce identifikovanou osobou neudela.
        paid = vat(nakupy=[acquired(base=326000, dan=61940, zaplaceno="2026-03-10")])
        self.assertEqual((who(paid), paid["penize"]["vydaje"]), (None, 387940))
        early = vat(nakupy=[acquired(base=400000, vystaveno="2026-02-20")])
        self.assertEqual((who(early), declared(early)), (("2026-03-10", "2026-03-25"), ["2026-03-10"]))

    def test_acquisition_currency(self):
        """§ 4 odst. 8: kurz plati ke dni povinnosti priznat dan, zaplacene koruny jsou vydajem."""
        eur = dict(base=1000, mena="EUR", kurz=25, vystaveno="2026-04-02")
        result = payer(nakupy=[acquired(**eur, denKurzu="2026-04-02", platby=[{"datum": "2026-04-20", "castka": 1000, "castkaKc": 24800}])])
        self.assertEqual(self.rows(result), {("2026-04-30", 3): 5250})
        self.assertEqual(result["penize"]["vydaje"], 24800)
        for fields, message in [(dict(eur, denKurzu="2026-04-03"), "poslední kurz"), (dict(base=1000, mena="EUR"), "kurz")]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                payer(nakupy=[acquired(**fields)])

    def test_import(self):
        """§ 23, § 38 a § 108: platce prizna dan z celni hodnoty, cla a dopravy, neplatci ji vymeri celni urad."""
        result = payer(nakupy=[imported(zaplaceno="2026-03-01", uplatneni=[claim("2026-03-31", 23100)])])
        self.assertEqual(self.rows(result), {("2026-03-31", 7): 23100, ("2026-03-31", 43): 23100})
        self.assertNotIn("kontrolniHlaseni", result)
        self.assertEqual((result["penize"]["vydaje"], result["penize"]["tok"]), (105000, -105000))
        for fields, tax in (({}, 23100), ({"dan": 23105}, 23105)):
            with self.subTest(fields=fields):
                other = vat(nakupy=[imported(zaplaceno="2026-03-01", **fields)])
                self.assertEqual((other["priznani"], other.get("identifikovanaOsoba")), ([], None))
                self.assertEqual((other["penize"]["vydaje"], other["nakupy"][0]["dan"]), (105000 + tax, tax))
        with self.assertRaisesRegex(ValueError, "spočítáme ji z celní hodnoty"):
            payer(nakupy=[imported(dan=100)])
        with self.assertRaisesRegex(ValueError, "mění celní úřad"):
            payer(nakupy=[imported(uplatneni=[claim("2026-03-31", 23100)])], opravy=[correction("d", "sleva", puvodni="dovoz", zaklad=1000)])

    def test_goods_already_here(self):
        """§ 108 odst. 3 pism. b): dan ze zbozi neusazeneho dodavatele, ktere uz bylo v Cesku, prizna jen platce."""
        result = payer(nakupy=[acquired(odkud="tuzemsko", vystaveno="2026-04-02", platby=[{"datum": "2026-02-10", "castka": 40000, "urcite": True}])])
        self.assertEqual(self.rows(result), {("2026-02-28", 12): 8400, ("2026-03-31", 12): 12600})
        with self.assertRaisesRegex(ValueError, "přiznává daň jen plátce"):
            vat(nakupy=[acquired(odkud="tuzemsko")])
        abroad = payer(nakupy=[without(acquired(dodavatel="ostatniNeusazeny", dan=19000), "dic", "sazba")])
        self.assertEqual((self.rows(abroad), abroad["nakupy"][0]["vydaj"], abroad["nakupy"][0]["mistoPlneni"]), ({}, 119000, "jinyStatEU"))

    def test_shipped(self):
        """§ 22 a § 64: osvobozene dodani na radku 20 a s kodem 0 v souhrnnem hlaseni. Patri do obratu, do kontrolniho hlaseni ne."""
        result = payer(prodeje=[shipped(), shipped("b", "2026-03-30", 1000, vystaveno="2026-04-10", mena="EUR", kurz=25, denKurzu="2026-04-10"),
                                without(shipped("c", "2026-03-30", 200.5), "vystaveno")])
        self.assertEqual(self.rows(result), {("2026-03-31", 20): 50000, ("2026-04-30", 20): 25201})
        self.assertEqual([[(r["kod"], r["pocet"], r["hodnota"]) for r in h["radky"]] for h in result["souhrnnaHlaseni"]],
                         [[(0, 1, 50000)], [(0, 2, 25201)]])
        self.assertEqual(result["konecRoku"]["obrat"], Decimal("75200.5"))
        self.assertNotIn("kontrolniHlaseni", result)
        self.assertEqual(["predpoklad" in p for p in result["prodeje"]], [False, False, True])
        # Zbozi a sluzba temuz odberateli maji vlastni radek.
        both = payer(prodeje=[shipped(), export(datum="2026-03-15")])
        self.assertEqual([(r["kod"], r["hodnota"]) for r in both["souhrnnaHlaseni"][0]["radky"]], [(0, 50000), (3, 50000)])
        north = payer(prodeje=[shipped(dic="XI123456789")])
        self.assertEqual(north["souhrnnaHlaseni"][0]["radky"][0]["dic"], "XI123456789")
        with self.assertRaisesRegex(ValueError, "Severního Irska"):
            payer(prodeje=[export(dic="XI123456789")])
        with self.assertRaisesRegex(ValueError, "vyžaduje DIČ"):
            payer(prodeje=[without(shipped(), "dic")])

    def test_shipped_without_registration(self):
        """§ 4a a § 6: neplatce dodani do EU nehlasi, do obratu ale patri a muze z nej platce udelat."""
        small = vat(prodeje=[without(shipped(), "dic")])
        self.assertEqual((small["priznani"], small.get("souhrnnaHlaseni"), small["konecRoku"]["obrat"]), ([], None, 50000))
        large = vat(prodeje=[shipped(price=2600000), shipped("b", "2026-03-20", 1000)])
        self.assertEqual(large["konecRoku"]["platceOd"], "2026-03-11")
        # Prvni dodavka se uskutecnila pred platcovstvim, proto ji priznani nema.
        self.assertEqual(self.rows(large), {("2026-03-31", 20): 1000})

    def test_unproven(self):
        """§ 64 a § 66: bez dolozene prepravy, bez vyvozu a u odberatele bez registrace zustava ceska dan."""
        cases = [(taxed(shipped(prepravaDolozena=False)), None), (taxed(without(exported(), "vyvezeno")), "vyvezeno"),
                 (taxed(without(shipped(odberatel="spotrebitel"), "dic", "prepravaDolozena")), "kam"),
                 (taxed(without(shipped(odberatel="neregistrovanyVEu"), "dic", "prepravaDolozena")), "kam"),
                 (taxed(without(shipped(odberatel="spotrebitel", kam="tuzemsko"), "dic", "prepravaDolozena")), None),
                 (taxed(without(shipped(odberatel="tuzemsky", bezDic=True), "dic", "prepravaDolozena")), None)]
        for row, field in cases:
            with self.subTest(row=row):
                result = payer(prodeje=[row])
                self.assertEqual(self.rows(result), {("2026-03-31", 1): 10500})
                self.assertEqual(result["prodeje"][0].get("predpokladPole"), field)
                self.assertEqual(list(result["kontrolniHlaseni"][0]["casti"]), ["A5"])
        old = vat(rok=2020, obrat2019=[], platceOd="2020-01-01", prodeje=[taxed(without(shipped(day="2020-03-10", odberatel="spotrebitel"), "dic", "prepravaDolozena"))])
        self.assertIn("limit státu zákazníka", old["prodeje"][0]["predpoklad"])

    def test_export(self):
        """§ 66: vyvoz se uskutecni dnem, kdy zbozi opusti EU. Vyvazet muze i tuzemsky odberatel."""
        for buyer in ("mimoEu", "tuzemsky", "registrovanyVEu"):
            with self.subTest(buyer=buyer):
                result = payer(prodeje=[exported(vyvezeno="2026-04-02", odberatel=buyer)])
                self.assertEqual(self.rows(result), {("2026-04-30", 22): 50000})
                self.assertNotIn("souhrnnaHlaseni", result)
        year = payer(prodeje=[exported(day="2026-12-30", vyvezeno="2027-01-02")])
        self.assertEqual((self.rows(year), year["konecRoku"]["obrat"]), ({}, 0))

    def test_monthly_reports(self):
        """§ 102 odst. 6 a 7: prvni zbozi do EU prevede ctvrtletniho platce na mesicni hlaseni do konce roku."""
        quarterly = dict(platceOd="2023-01-01", ctvrtletne=True, pokracovani=True, minulyObrat=2000000)
        rows = [export(id=f"s{m}", datum=f"2026-{m:02}-07", cena=1000) for m in (2, 4, 7)]
        result = vat(**quarterly, prodeje=[*rows, shipped(day="2026-05-20")])
        self.assertEqual([(h["od"], h["do"], h["lhuta"]["den"], [r["kod"] for r in h["radky"]]) for h in result["souhrnnaHlaseni"]],
                         [("2026-01-01", "2026-03-31", "2026-04-27", [3]), ("2026-04-01", "2026-04-30", "2026-06-25", [3]),
                          ("2026-05-01", "2026-05-31", "2026-06-25", [0]), ("2026-07-01", "2026-07-31", "2026-08-25", [3])])
        services = vat(**quarterly, prodeje=rows)
        self.assertEqual([h["do"] for h in services["souhrnnaHlaseni"]], ["2026-03-31", "2026-06-30", "2026-09-30"])

    def test_corrections(self):
        """§ 42 odst. 11: sleva zmeni hodnotu i hlaseni k vlastnimu dni, do dne priznani patri rovnou do ceny."""
        fix = dict(zaklad=10000, vystaveno="2026-05-04", usili="2026-05-04")
        sold = payer(prodeje=[shipped()], opravy=[correction("d", "sleva", puvodni="dodavka", **fix)])
        self.assertEqual(self.rows(sold), {("2026-03-31", 20): 50000, ("2026-05-31", 20): -10000})
        self.assertEqual([(h["do"], h["radky"][0]["kod"], h["radky"][0]["hodnota"]) for h in sold["souhrnnaHlaseni"]],
                         [("2026-03-31", 0, 50000), ("2026-05-31", 0, -10000)])
        self.assertEqual(sold["konecRoku"]["obrat"], 40000)
        bought = payer(nakupy=[acquired(uplatneni=[claim("2026-03-31", 21000)])], opravy=[correction("d", "sleva", puvodni="stroj", **fix)])
        self.assertEqual(self.rows(bought), {("2026-03-31", 3): 21000, ("2026-03-31", 43): 21000, ("2026-04-30", 3): -2100, ("2026-04-30", 43): -2100})
        with self.assertRaisesRegex(ValueError, "přímo k původnímu dokladu"):
            payer(prodeje=[without(shipped(), "vystaveno")], opravy=[correction("d", "sleva", "2026-04-01", puvodni="dodavka", **fix)])

    def test_workshop_example(self):
        """Tabulky v prikladu truhlarny a v navodu: dan z obou nakupu, hodnoty prodeju a naklady obou variant."""
        path = ROOT / "examples/scenare/dph-zbozi.md"
        small, full = json.loads(subprocess.check_output([ROOT / "berne", "dph", path, "--json"], text=True))["varianty"]
        self.assertEqual([r["penize"]["tok"] for r in (small, full)], [-289450, -242000])
        self.assertEqual((small["priznani"], small["nakupy"][1]["dan"], small.get("identifikovanaOsoba")), ([], 9450, None))
        self.assertEqual(self.rows(full), {("2026-03-31", 3): 42000, ("2026-03-31", 43): 42000, ("2026-04-30", 7): 9450,
                                           ("2026-04-30", 43): 9450, ("2026-05-31", 20): 60000, ("2026-06-30", 22): 30000})
        self.assertEqual(reported(full), [("2026-05-31", "platce", "2026-06-25", [("ATU12345678", 1, 60000)])])
        self.assertEqual([r["konecRoku"]["obrat"] for r in (small, full)], [90000, 90000])

    def test_rejections(self):
        cases = [(dict(nakupy=[acquired(dan=21000)]), "přiznává příjemce"), (dict(nakupy=[acquired(clo=100)]), "jen k dovozu"),
                 (dict(nakupy=[acquired(urcite=True)]), "ze zálohy na toto zboží"), (dict(nakupy=[acquired(misto="tuzemsko")]), "jen ke službě"),
                 (dict(nakupy=[acquired(platby=[{"datum": "2026-02-01", "castka": 1, "urcite": False}])]), "ze zálohy na toto zboží"),
                 (dict(nakupy=[without(acquired(), "sazba")]), "sazba"), (dict(nakupy=[without(imported(), "celniHodnota")]), "celniHodnota je povinné"),
                 (dict(nakupy=[purchase(odkud="tuzemsko")]), "neusazenému v tuzemsku"),
                 (dict(prodeje=[shipped(sazba=21)]), "bez české daně"), (dict(prodeje=[shipped(vyvezeno="2026-03-12")]), "do třetí země"),
                 (dict(prodeje=[without(shipped(), "prepravaDolozena")]), "prepravaDolozena"),
                 (dict(prodeje=[exported(vyvezeno="2026-03-12", dic="DE123456789")]), "DIČ odběratele nepotřebujeme"),
                 (dict(prodeje=[exported(vyvezeno="2026-03-12", prepravaDolozena=True)]), "registrovanému v jiném státě EU"),
                 (dict(platceDo="2026-03-31", prodeje=[without(shipped(), "vystaveno")]), "přeshraniční plnění po zrušení")]
        for fields, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                payer(**fields)


def distant(name="zasilka", day="2026-03-10", price=1190, state="DE", rate=19, **fields):
    """Zbozi poslane spotrebiteli do jineho statu EU za cenu s dani v eurech."""
    return {"id": name, "druh": "zbozi", "datum": day, "odberatel": "spotrebitel", "kam": "jinyStatEU", "cena": price, "sDani": True,
            "sazba": 21, "zarazeni": "Boty", "puvod": "Objednávka", "stat": state, "zahranicniSazba": rate, "mena": "EUR", "kurz": 25,
            "denKurzu": day, **fields}


def digital(name="aplikace", day="2026-03-10", price=1190, state="DE", rate=19, **fields):
    row = without(distant(name, day, price, state, rate), "kam")
    return {**row, "druh": "sluzba", "plneni": "digitalniSluzba", "misto": "jinyStatEU", **fields}


def crowns(row, **fields):
    return {**without(row, "mena", "kurz", "denKurzu"), **fields}


class ConsumerTests(StatementCase):
    """§ 8, § 10e az 10i a § 110a a nasl.: prodej spotrebitelum do EU a rezim jednoho spravniho mista."""

    chosen = dict(zdaneniVEuOd="2025-01-01")
    registered = dict(chosen, ossOd="2024-01-01")

    def rows(self, result):
        return {(p["do"], int(k)): row.get("dan", row.get("hodnota")) for p in result["priznani"]
                for k, row in p["radky"].items() if isinstance(row, dict) and row.get("doklady")}

    def quarters(self, result, *fields):
        return {q["do"]: tuple(q[k] for k in fields) if len(fields) > 1 else q[fields[0]] for q in result["oss"]["priznani"]}

    def states(self, result):
        return {q["do"]: [(r["stat"], r["zaklad"], r["dan"]) for r in q["radky"]] for q in result["oss"]["priznani"] if q["radky"]}

    def test_crossing(self):
        """§ 8 odst. 3: objednavka, ktera limit prekroci, patri cela do statu zakaznika. Presne na limitu jeste ne."""
        half = distant("a", "2026-02-10", 6050)
        exact = payer(prodeje=[half, distant("b", "2026-03-10", 6050)])
        self.assertEqual(self.rows(exact), {("2026-02-28", 1): 26250, ("2026-03-31", 1): 26250})
        self.assertEqual(exact["prodejDoEu"]["roky"], [{"rok": 2026, "hodnota": 10000, "veStateZakaznikaOd": None}])
        self.assertEqual(exact["prodeje"][0]["predpokladPole"], "kam")
        over = payer(prodeje=[half, distant("b", "2026-03-10", 6051), distant("c", "2026-04-10", 123, "PL", 23)])
        self.assertEqual(self.rows(over), {("2026-02-28", 1): 26250, ("2026-03-31", 24): 127122, ("2026-04-30", 24): 2500})
        self.assertEqual(over["prodejDoEu"]["roky"][0]["veStateZakaznikaOd"], "2026-03-10")
        self.assertEqual([(r["stat"], r["zaklad"], r["dan"]) for r in over["prodejDoEu"]["mimoOss"]],
                         [("DE", Decimal("5084.87"), Decimal("966.13")), ("PL", 100, 23)])
        self.assertEqual(over["prodejDoEu"]["prihlaskaDo"], "2026-04-10")
        self.assertNotIn("oss", over)

    def test_order(self):
        """O prekroceni rozhoduje den plneni, ne poradi zapisu. Limit je spolecny pro zbozi i digitalni sluzby."""
        late, early = distant("a", "2026-05-10", 6050), digital("b", "2026-02-10", 6171, "PL", 23)
        result = payer(prodeje=[late, early])
        self.assertEqual([row["zdaneno"] for row in result["prodeje"]], [False, True])
        other = digital("c", "2026-02-10", 60500, plneni="nemovitost")
        alone = payer(prodeje=[late, without(other, "sazba")])
        self.assertEqual(alone["prodeje"][0]["dan"], 26250)

    def test_next_year(self):
        """§ 8 odst. 2 pism. c): prekroceny limit plati i cely dalsi rok, potom rozhoduje zase nova hodnota."""
        sold = [distant("a", "2024-06-10", 12101), distant("b", "2025-02-10", 119), distant("c", "2026-02-10", 119)]
        result = payer(prodeje=sold)
        self.assertEqual([row["zdaneno"] for row in result["prodeje"]], [False, False, True])
        self.assertEqual([(r["rok"], r["veStateZakaznikaOd"]) for r in result["prodejDoEu"]["roky"]],
                         [(2024, "2024-06-10"), (2025, "2025-02-10"), (2026, None)])
        chosen = payer(prodeje=sold[2:], zdaneniVEuOd="2024-06-01")
        self.assertEqual(self.rows(chosen), {("2026-02-28", 24): 2500})
        # Do 30. 9. 2021 pocita evidence ceskou dan, prodeje ale do rocni hodnoty patri.
        old = vat(rok=2021, obrat2020=[], platceOd="2020-01-01", prodeje=[distant("a", "2021-08-10", 12101), distant("b", "2021-10-01", 119)])
        self.assertEqual(self.rows(old), {("2021-08-31", 1): 52504, ("2021-10-31", 24): 2500})

    def test_limit_currency(self):
        """§ 8 odst. 2: koruny se na limit prepocitaji kurzem z 5. 12. 2017, tedy 256 530 Kc. Zadana cena je bez dane."""
        for price, line in ((256530, 1), (Decimal("256530.01"), 24)):
            with self.subTest(price=price):
                result = payer(prodeje=[crowns(distant(price=price), sDani=False)])
                self.assertEqual([k for _, k in self.rows(result)], [line])

    def test_return(self):
        """§ 110zc az 110zg: dva staty v eurech, lhuta bez posunu z nedele a platba, ktera se v penezich objevi jednou."""
        paid = [{"datum": "2026-10-10", "castka": 1190, "kurz": 25, "denKurzu": "2026-10-09"}]
        sold = [distant("a", "2026-10-10", platby=paid), distant("b", "2026-11-10", 123, "PL", 23), digital("c", "2026-11-10", 595)]
        settled = [{"obdobi": "2026-10-01", "datum": "2026-12-28", "odvod": 7700}]
        result = payer(prodeje=sold, vyporadaniOss=settled, **self.registered)
        self.assertEqual(self.states(result), {"2026-12-31": [("DE", 500, 95), ("DE", 1000, 190), ("PL", 100, 23)]})
        self.assertEqual([r["druh"] for r in result["oss"]["priznani"][3]["radky"]], ["sluzba", "zbozi", "zbozi"])
        self.assertEqual(self.quarters(result, "kUhrade", "odvedeno"),
                         {"2026-03-31": (0, 0), "2026-06-30": (0, 0), "2026-09-30": (0, 0), "2026-12-31": (308, 7700)})
        self.assertEqual(result["oss"]["priznani"][3]["lhuta"]["den"], "2027-01-31")
        cash = result["penize"]
        self.assertEqual((cash["inkaso"], cash["odvedeno"], cash["odvedenoOss"], cash["tok"]), (29750, 0, 7700, 22050))
        self.assertEqual((cash["prijmy"], cash["vynosy"], cash["fakturace"]), (25000, 40000, 47700))
        self.assertEqual(self.rows(result), {("2026-10-31", 24): 25000, ("2026-11-30", 24): 15000})
        self.assertNotIn("kontrolniHlaseni", result)
        self.assertEqual(result["konecRoku"]["obrat"], 0)

    def test_exchange(self):
        """§ 110ze: soucet v korunach se prepocte kurzem posledniho dne ctvrtleti, bez kurzu castka chybi."""
        sold = [crowns(distant("a", price=2975)), crowns(distant("b", "2026-03-11", 1190))]
        missing = payer(prodeje=sold, **self.registered)["oss"]["priznani"][0]
        self.assertEqual((missing["kUhrade"], missing["chybiKurz"]), (None, [{"mena": "CZK", "obdobi": "2026-01-01"}]))
        rate = dict(obdobi="2026-02-01", kurz=Decimal("24.5"), denKurzu="2026-03-31")
        result = payer(prodeje=sold, kurzyOss=[rate], **self.registered)
        # Oba zaklady daji 3 500 Kc a 142,857 EUR, dan 665 Kc a 27,143 EUR.
        self.assertEqual(self.states(result), {"2026-03-31": [("DE", Decimal("142.86"), Decimal("27.14"))]})
        for change, message in ((dict(denKurzu="2026-03-30"), "z 2026-03-31"), (dict(denKurzu="2026-04-06"), "nejbližšího"),
                                (dict(mena="EUR"), "třípísmenný kód")):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, message):
                payer(prodeje=sold, kurzyOss=[{**rate, **change}], **self.registered)
        with self.assertRaisesRegex(ValueError, "jen jednou"):
            payer(prodeje=sold, kurzyOss=[rate, dict(rate, obdobi="2026-01-01")], **self.registered)

    def test_returned_goods(self):
        """§ 110zd: vraceni v temze ctvrtleti snizi radek, pozdejsi ma vlastni opravu. Preplatek jednoho statu druhy nesnizi."""
        def back(day, base, name="v", reason="vraceni", original="zasilka"):
            own = {} if base is None else {"zaklad": base}
            return dict(correction(name, reason, day, puvodni=original, usili=day, vystaveno=day, zaplaceno=day, **own), doruceno=day)
        same = payer(prodeje=[distant()], opravy=[back("2026-03-20", 250)], **self.registered)
        self.assertEqual(self.states(same), {"2026-03-31": [("DE", 750, Decimal("142.5"))]})
        self.assertEqual(self.rows(same), {("2026-03-31", 24): 18750})
        sold = [distant(), distant("b", "2026-05-10", 595), distant("c", "2026-05-10", 123, "PL", 23)]
        later = payer(prodeje=sold, opravy=[back("2026-05-20", 800), back("2026-08-20", None, "z", "storno")], **self.registered)
        second, third = later["oss"]["priznani"][1:3]
        self.assertEqual([(o["stat"], o["obdobi"]["do"], o["dan"]) for o in second["opravy"]], [("DE", "2026-03-31", -152)])
        self.assertEqual([(s["stat"], s["zustatek"]) for s in second["staty"]], [("DE", -57), ("PL", 23)])
        self.assertEqual((second["kUhrade"], second["kVraceni"]), (23, 57))
        self.assertEqual(([o["dan"] for o in third["opravy"]], third["kVraceni"]), ([-38], 38))
        # Zakaznikovi se vraci cena vcetne nemecke dane, vynos klesa jen o zaklad.
        self.assertEqual((later["penize"]["tok"], later["penize"]["prijmy"]), (-29750, -25000))
        self.assertEqual([o["zahranicniDan"] for o in later["opravy"]], [-3800, -950])

    def test_original_rate(self):
        """§ 110ze odst. 2 pism. b): oprava pouzije kurz puvodniho ctvrtleti."""
        rates = [dict(obdobi="2026-01-01", kurz=Decimal("24.5"), denKurzu="2026-03-31"), dict(obdobi="2026-04-01", kurz=25, denKurzu="2026-06-30")]
        fix = dict(correction("v", "sleva", "2026-05-20", puvodni="zasilka", zaklad=2450, usili="2026-05-20", vystaveno="2026-05-20"), doruceno="2026-05-20")
        result = payer(prodeje=[crowns(distant(price=11900))], opravy=[fix], kurzyOss=rates, **self.registered)
        self.assertEqual(self.quarters(result, "opravy")["2026-06-30"][0]["dan"], -19)

    def test_registration(self):
        """§ 110p a § 110r: vcasna prihlaska plati uz od prvniho prodeje, pozdni od dalsiho ctvrtleti."""
        sold = [distant("a", "2026-02-10"), distant("b", "2026-03-20"), distant("c", "2026-04-10")]
        for applied, start, outside in (("2026-03-10", "2026-02-10", 0), ("2026-03-11", "2026-04-01", 2000), ("2025-12-20", "2026-02-10", 0)):
            with self.subTest(applied=applied):
                result = payer(prodeje=sold, ossPrihlaska=applied, **self.chosen)
                expected = "2026-01-01" if applied == "2025-12-20" else start
                self.assertEqual(result["oss"]["od"], expected)
                self.assertEqual(sum(r["zaklad"] for r in result["prodejDoEu"]["mimoOss"]), outside)

    def test_small_business(self):
        """Neplatce: hodnotou je cela cena, prodej v jinem state neni v obratu a do OSS vstoupi jako identifikovana osoba."""
        result = vat(prodeje=[distant("a", "2026-02-10", 6050), distant("b", "2026-03-10", 5950)])
        self.assertEqual([(r["zaklad"], r.get("zahranicniDan")) for r in result["prodeje"]], [(151250, None), (125000, 23750)])
        self.assertEqual((result["konecRoku"]["obrat"], result["priznani"]), (151250, []))
        with self.assertRaisesRegex(ValueError, "identifikovanaOd: do OSS"):
            vat(prodeje=[distant()], **self.registered)
        known = vat(prodeje=[distant()], identifikovanaOd="2024-01-01", **self.registered)
        self.assertEqual((self.states(known), known["priznani"]), ({"2026-03-31": [("DE", 1000, 190)]}, []))

    def test_becoming_payer(self):
        """Hodnotu pro limit pocita druhy pruchod uz s datem platcovstvi, ktere z obratu vyslo v prvnim."""
        big = sale("a", "2026-01-10", 2600000)
        result = vat(prodeje=[big, distant("b", "2026-02-10", 12100), distant("c", "2026-02-11", 121)])
        self.assertEqual(result["konecRoku"]["platceOd"], "2026-01-11")
        self.assertEqual([(r["zdaneno"], r.get("stat")) for r in result["prodeje"]], [(False, None), (True, None), (False, "DE")])
        self.assertEqual(result["prodejDoEu"]["roky"][0]["hodnota"], 10100)

    def test_domestic_currency(self):
        """§ 4 odst. 8: pod limitem se ceska dan pocita z eur kurzem dne plneni, zaloha svym kurzem."""
        paid = [{"datum": "2026-02-20", "castka": 605, "urcite": True, "kurz": 24, "denKurzu": "2026-02-20"},
                {"datum": "2026-03-10", "castka": 605, "castkaKc": 15000}]
        result = payer(prodeje=[distant(price=1210, platby=paid)])
        row = result["prodeje"][0]
        self.assertEqual((row["mena"], row["cenaVMene"], row["celkem"], row["prijato"], row["zbyvaUhradit"]), ("EUR", 1210, 30250, 29520, 0))
        self.assertEqual(self.rows(result), {("2026-02-28", 1): 2520, ("2026-03-31", 1): 2730})
        self.assertEqual(result["penize"]["inkaso"], 29520)

    def test_service_advance(self):
        """§ 24a odst. 3 a § 110zd: zaloha na sluzbu patri do sveho ctvrtleti a storno opravi obe obdobi. U zbozi se nepriznava."""
        paid = [{"datum": "2026-03-20", "castka": 595, "urcite": True, "kurz": 25, "denKurzu": "2026-03-20"}]
        fix = dict(correction("s", "storno", "2026-08-10", puvodni="aplikace", usili="2026-08-10", vystaveno="2026-08-10"), doruceno="2026-08-10")
        result = payer(prodeje=[digital(day="2026-04-10", platby=paid)], opravy=[fix], **self.registered)
        self.assertEqual(self.states(result), {"2026-03-31": [("DE", 500, 95)], "2026-06-30": [("DE", 500, 95)]})
        self.assertEqual([(o["obdobi"]["do"], o["dan"]) for o in result["oss"]["priznani"][2]["opravy"]], [("2026-03-31", -95), ("2026-06-30", -95)])
        goods = payer(prodeje=[distant(day="2026-04-10", platby=paid)], **self.registered)
        self.assertEqual(self.states(goods), {"2026-06-30": [("DE", 1000, 190)]})

    def test_partial_service_correction(self):
        """Sleva u sluzby se zalohou nejdriv snizi posledni cast a teprve zbytek zalohu."""
        paid = [{"datum": "2026-03-20", "castka": 5950, "urcite": True}]
        rates = [dict(obdobi=f"2026-0{m}-01", kurz=25, denKurzu=d) for m, d in ((1, "2026-03-31"), (4, "2026-06-30"))]
        fix = dict(correction("s", "sleva", "2026-08-10", puvodni="aplikace", zaklad=7500, usili="2026-08-10", vystaveno="2026-08-10"), doruceno="2026-08-10")
        result = payer(prodeje=[crowns(digital(day="2026-04-10", price=11900), platby=paid)], opravy=[fix], kurzyOss=rates, **self.registered)
        self.assertEqual([(o["obdobi"]["do"], o["dan"]) for o in result["oss"]["priznani"][2]["opravy"]], [("2026-03-31", -19), ("2026-06-30", -38)])

    def test_other_services(self):
        """§ 10e az 10h: vyjimky jen pro spotrebitele. Poradenstvi ma cizi misto jen mimo EU, u firmy rozhoduje jeji sidlo."""
        def service_to(kind, place=None, **fields):
            row = {"id": "s", "druh": "sluzba", "datum": "2026-03-10", "odberatel": "spotrebitel", "plneni": kind, "cena": 1000, **fields}
            return {**row, "misto": place} if place else row
        domestic = item()
        for kind, place, extra, expected in (
                ("poradenstvi", "tretiZeme", {}, 26), ("poradenstvi", "jinyStatEU", domestic, 1), ("poradenstvi", "tuzemsko", domestic, 1),
                ("digitalniSluzba", "tretiZeme", {}, 26), ("digitalniSluzba", "tuzemsko", domestic, 1),
                ("zprostredkovani", "jinyStatEU", {}, 24), ("prepravaZbozi", "jinyStatEU", {}, 24), ("praceNaMoviteVeci", "jinyStatEU", {}, 24),
                ("praceNaMoviteVeci", "tretiZeme", {}, 26)):
            with self.subTest(kind=kind, place=place):
                self.assertEqual([k for _, k in self.rows(payer(prodeje=[service_to(kind, place, **extra)]))], [expected])
        firm = payer(prodeje=[service_to("poradenstvi", odberatel="registrovanyVEu", dic="DE123456789")])
        self.assertEqual([k for _, k in self.rows(firm)], [21])
        with self.assertRaisesRegex(ValueError, "jen pro službu spotřebiteli"):
            payer(nakupy=[service(plneni="digitalniSluzba")])

    def test_any_selected_service(self):
        """§ 110l odst. 2: do OSS patri i oprava domu v cizine. Bez statu a sazby na ni vystup upozorni, v OSS je povinna."""
        repair = without(digital("oprava", plneni="nemovitost"), "sazba")
        result = payer(prodeje=[repair], ossOd="2024-01-01")
        self.assertEqual(self.states(result), {"2026-03-31": [("DE", 1000, 190)]})
        bare = without(repair, "stat", "zahranicniSazba", "sDani")
        self.assertEqual(payer(prodeje=[bare])["prodeje"][0]["predpokladPole"], "stat")
        with self.assertRaisesRegex(ValueError, "s registrací v OSS doplňte stat"):
            payer(prodeje=[bare], ossOd="2024-01-01")

    def test_rejections(self):
        cases = [(dict(prodeje=[without(distant(), "stat")], **self.chosen), "stat: doplňte"),
                 (dict(prodeje=[without(distant(), "zahranicniSazba")], **self.chosen), "zahranicniSazba: doplňte"),
                 (dict(prodeje=[distant(state="CZ")], **self.chosen), "jiného členského státu"),
                 (dict(prodeje=[digital(state="XI")], **self.chosen), "jiného členského státu"),
                 (dict(prodeje=[sale(stat="DE")]), "jen k prodeji spotřebiteli"),
                 (dict(prodeje=[shipped(stat="DE")]), "jen k prodeji spotřebiteli"),
                 (dict(prodeje=[without(distant(), "sazba", "zahranicniSazba")]), "doplňte sazbu, která je v ní obsažená"),
                 (dict(prodeje=[distant(splatnost="2026-04-10")]), "cizí měně evidence nepočítá"),
                 (dict(prodeje=[distant(denKurzu="2026-03-06")]), "pro 2026-03-10 použijte"),
                 (dict(zdaneniVEuOd="2021-09-30"), "zadejte den od 2021-10-01"), (dict(ossOd="2021-07-01"), "počítá od 2021-10-01"),
                 (dict(ossOd="2024-01-01", ossPrihlaska="2024-01-01"), "zadejte jen"),
                 (dict(kurzyOss=[dict(obdobi="2026-01-01", kurz=25, denKurzu="2026-03-31")]), "patří jen k registraci v OSS"),
                 (dict(vyporadaniOss=[dict(obdobi="2026-01-01", datum="2026-04-30", odvod=1)]), "žádné přiznání OSS nepatří"),
                 (dict(rok=2021, obrat2020=[], prodeje=[digital(day="2021-08-10")], platceOd="2020-01-01"), "digitální služby do jiného státu EU")]
        for fields, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                payer(**fields)

    def test_shop_example(self):
        """Tabulky v prikladu e-shopu: prekroceni jednou objednavkou, prihlaska vcas a pozde a vracena cast zbozi."""
        path = ROOT / "examples/scenare/dph-eshop.md"
        early, late = json.loads(subprocess.check_output([ROOT / "berne", "dph", path, "--json"], text=True))["varianty"]
        for result in (early, late):
            self.assertEqual(self.rows(result), {("2026-02-28", 1): 21000, ("2026-03-31", 1): 26250, ("2026-04-30", 24): 30000,
                                                 ("2026-05-31", 24): 12500, ("2026-08-31", 24): -2500})
            self.assertEqual(result["prodejDoEu"]["roky"][0]["veStateZakaznikaOd"], "2026-04-14")
        self.assertEqual((early["oss"]["od"], late["oss"]["od"]), ("2026-04-14", "2026-07-01"))
        self.assertEqual(self.states(early), {"2026-06-30": [("DE", 1200, 228), ("PL", 500, 115)], "2026-09-30": [("PL", 200, 46)]})
        self.assertEqual(self.states(late), {"2026-09-30": [("PL", 200, 46)]})
        fields = ("kUhrade", "kVraceni")
        self.assertEqual(self.quarters(early, *fields), {"2026-06-30": (343, 0), "2026-09-30": (46, 57), "2026-12-31": (0, 0)})
        self.assertEqual(self.quarters(late, *fields), {"2026-09-30": (46, 0), "2026-12-31": (0, 0)})
        self.assertEqual([q["lhuta"]["den"] for q in early["oss"]["priznani"]], ["2026-07-31", "2026-10-31", "2027-01-31"])
        self.assertEqual([(r["stat"], r["dan"]) for r in late["prodejDoEu"]["mimoOss"]], [("DE", 171), ("PL", 115)])
        self.assertEqual(early["prodejDoEu"]["mimoOss"], [])

    def test_guide_example(self):
        """Ukazka v navodu: 4 900 Kc bez dane je 200 EUR, dan 46 EUR a platba 1 127 Kc jen jednou."""
        result = payer(prodeje=[crowns(distant(price=6027, state="PL", rate=23))], zdaneniVEuOd="2026-01-01", ossOd="2026-01-01",
                       kurzyOss=[dict(obdobi="2026-03-31", kurz=Decimal("24.5"), denKurzu="2026-03-31")],
                       vyporadaniOss=[dict(obdobi="2026-03-31", datum="2026-04-28", odvod=1127)])
        self.assertEqual(self.states(result), {"2026-03-31": [("PL", 200, 46)]})
        cash = result["penize"]
        self.assertEqual((cash["odvedenoOss"], cash["odvedeno"], cash["tok"], cash["vynosy"]), (1127, 0, -1127, 4900))

    def test_late_correction(self):
        """§ 110zd odst. 3: tri roky od lhuty pro puvodni priznani, tedy od 31. 1. 2023 do soboty 31. 1. 2026.
        Lhuta podle § 42 odst. 8, ktera by platci skoncila uz 30. 11. 2025, se tyka jen dane v Cesku."""
        def corrected(day, **who):
            fix = dict(correction("s", "storno", day, puvodni="zasilka", usili=day, vystaveno=day, puvodneCtvrtletne=False), doruceno=day)
            return vat(prodeje=[distant(day="2022-11-10")], opravy=[fix], ossOd="2022-01-01", zdaneniVEuOd="2022-01-01", **who)
        for who in (dict(identifikovanaOd="2022-01-01"), dict(platceOd="2020-01-01")):
            with self.subTest(who=who):
                self.assertEqual(corrected("2026-01-31", **who)["oss"]["priznani"][0]["kVraceni"], 190)
                with self.assertRaisesRegex(ValueError, "vyřiďte přímo ve státě DE"):
                    corrected("2026-02-01", **who)


class DebtCase(AssetCase):
    """Nakup, ktery odberatel nezaplatil vcas nebo cely."""

    def bought(self, day="2026-01-10", due="2026-01-31", used=21000, **fields):
        """Nakup za 121 000 Kc. Odpocet z minulych let uplatnil mesicni platce."""
        row = bill("dluh", day, 100000, splatnost=due, **fields)
        old = {} if day[:4] == "2026" else {"ctvrtletne": False}
        return {**row, "uplatneni": [claim(day, used, **old)], **{k: v for k, v in fields.items() if k == "uplatneni"}}

    def paid(self, *rows):
        return [{"datum": day, "castka": value} for day, value in rows]

    def found(self, *purchases, **fields):
        """Zmeny odpoctu z dluhu podle dne. Radek 34 je opakem zmeny odpoctu v priznani."""
        result = self.adjusted(*purchases, **fields)
        for period in result["priznani"]:
            rows = [d for n in ("40", "41", "45") for d in period["radky"].get(n, {"doklady": []})["doklady"] if d["druh"] in ("neuhrazeno", "nedobytnost")]
            if not any(d.get("kraceny") for d in rows) and "53" not in period["radky"]:
                expected = -sum(d["dan"] for d in rows)
                self.assertLessEqual(abs(period["radky"].get("34", {"opravaOdpoctu": 0})["opravaOdpoctu"] - expected), Decimal("0.5"))
        return {x["datum"]: x["odpocet"] for x in result["nakupy"][0]["neuhrazeno"]["zmeny"]}


class OverdueTests(DebtCase):
    """§ 74b odst. 3 a 4: odpocet z nezaplaceneho nakupu, radky 34 a 40 priznani a priznak P v kontrolnim hlaseni."""

    def test_deadline(self):
        """Lhuta konci sestym mesicem po mesici splatnosti, u naroku od roku 2027 tretim. Starsi narok se nevraci."""
        for due, last in (("2026-01-01", "2026-07-31"), ("2026-01-31", "2026-07-31"), ("2026-02-01", "2026-08-31")):
            with self.subTest(due=due):
                self.assertEqual(self.found(self.bought(due=due)), {last: -21000})
                self.assertEqual(self.found(self.bought(due=due, zaplaceno=last)), {})
        self.assertEqual(self.found(self.bought("2024-12-20", "2025-10-31", puvodneCtvrtletne=False)), {})
        for day, expected in (("2026-12-20", {"2027-07-31": -21000}), ("2027-01-10", {"2027-04-30": -21000})):
            with self.subTest(day=day):
                row = bill("dluh", day, 100000, splatnost="2027-01-26")
                if day[:4] == "2026":
                    row["uplatneni"][0]["ctvrtletne"] = False
                self.assertEqual(self.found(row, year=2027), expected)

    def test_quarter(self):
        """Ctvrtletni platce snizeni neuvede jen pri uplnem zaplaceni do konce ctvrtleti."""
        quarterly = dict(ctvrtletne=True, minulyObrat=1000000, pokracovani=True)
        for day, value, expected in (("2026-09-30", 121000, {}), ("2026-10-01", 121000, {"2026-07-31": -21000, "2026-10-01": 21000}),
                                     ("2026-09-30", 60500, {"2026-07-31": -21000, "2026-09-30": 10500})):
            with self.subTest(day=day, value=value):
                self.assertEqual(self.found(self.bought(platby=self.paid((day, value))), **quarterly), expected)

    def test_parts(self):
        """Castecna uhrada, splatky s vlastni splatnosti a pozastavka."""
        part = self.bought(platby=self.paid(("2026-05-31", 60000), ("2026-09-10", 30500), ("2026-11-10", 30500)))
        changes = self.found(part)
        self.assertEqual(changes, {"2026-07-31": Decimal("-10586.78"), "2026-09-10": Decimal("5293.39"), "2026-11-10": Decimal("5293.39")})
        retained = without(self.bought(zaplaceno=None, splatky=self.paid(("2026-01-31", 108900), ("2028-01-31", 12100))), "splatnost", "zaplaceno")
        self.assertEqual(self.found(retained), {"2026-07-31": -18900})
        self.assertEqual(self.found({**retained, "platby": self.paid(("2026-03-01", 108900))}), {})
        monthly = {**retained, "splatky": self.paid(("2026-02-28", 60500), ("2026-01-31", 60500)), "platby": self.paid(("2026-03-01", 60500))}
        self.assertEqual(self.found(monthly), {"2026-08-31": -10500})

    def test_across_years(self):
        """Stav dluhu se prenasi pres prelom roku podle skutecnych plateb."""
        for paid, expected in (((), {}), ((("2026-03-10", 121000),), {"2026-03-10": 21000}), ((("2025-12-31", 121000),), {}),
                               ((("2025-12-31", 60500), ("2026-03-10", 60500)), {"2026-03-10": 10500})):
            with self.subTest(paid=paid):
                self.assertEqual(self.found(self.bought("2025-02-01", "2025-02-25", platby=self.paid(*paid))), expected)

    def test_late_claim(self):
        """Odpocet uplatneny az po lhute se v tomtez priznani zase snizi, zaplaceni ho pak obnovi."""
        late = self.bought(uplatneni=[claim("2026-09-10", 21000)], zaplaceno="2026-11-10")
        result = self.adjusted(late)
        self.assertEqual([x["odpocet"] for x in result["priznani"]], [0] * 10 + [21000, 0])
        self.assertEqual(self.found(late), {"2026-09-30": -21000, "2026-11-10": 21000})

    def test_partial_use(self):
        """Pomerny a kraceny odpocet se vraci v uplatnene vysi, rocni oprava ani vyporadani dluh neobejdou."""
        share = self.bought(used=10500, pomer=50, skutecnyPomer=70)
        self.assertEqual(self.found(share), {"2026-07-31": -10500, "2026-12-31": -4200})
        result = self.adjusted(share)
        self.assertEqual((sum(x["odpocet"] for x in result["priznani"]), result["priznani"][-1]["radky"]["34"]), (0, {"opravaOdpoctu": 4200}))
        sales = [sale("dane", "2026-03-10", 700000), without(sale("byty", "2026-03-10", 300000, rezim="osvobozenoObrat"), "sazba")]
        cut = self.adjusted(self.bought(ucel="kraceny"), prodeje=sales, zalohovyKoeficient=50)
        returned = {p["do"]: p["radky"]["34"]["opravaOdpoctu"] for p in cut["priznani"] if "34" in p["radky"]}
        self.assertEqual((returned, sum(p["odpocet"] for p in cut["priznani"])), ({"2026-07-31": 10500, "2026-12-31": 4200}, 0))
        self.assertEqual(cut["neuhrazeneNakupy"]["snizeni"], 14700)

    def test_discount(self):
        """Sleva po lhute snizi odpocet podle § 74 a o stejnou cast zmensi vraceny odpocet."""
        reduction = dict(correction("s", "sleva", "2026-09-20", zaklad=10000), puvodni="dluh", usili="2026-09-20", doruceno="2026-09-20")
        row = self.bought(platby=self.paid(("2026-10-15", 108900)))
        self.assertEqual(self.found(row, opravy=[reduction]), {"2026-07-31": -21000, "2026-09-20": 2100, "2026-10-15": 18900})
        result = self.adjusted(row, opravy=[reduction])
        self.assertEqual(sum(x["odpocet"] for x in result["priznani"]), 18900)
        september = next(x for x in result["kontrolniHlaseni"] if x["do"] == "2026-09-30")["casti"]["B2"]
        self.assertEqual([(x.get("priznak"), x["den"], x["celkem"]) for x in september], [(None, "2026-09-20", -12100), ("P", "2026-01-10", 12100)])

    def test_statement(self):
        """Oprava ma v hlaseni vlastni radek i pod hranici 10 000 Kc a puvodni den a cislo dokladu."""
        small = bill("maly", "2026-01-10", 1000, splatnost="2026-01-31")
        result = self.adjusted(small)
        self.assertEqual(result["kontrolniHlaseni"][0]["casti"], {"B3": result["kontrolniHlaseni"][0]["casti"]["B3"]})
        row = result["kontrolniHlaseni"][1]["casti"]["B2"][0]
        self.assertEqual((row["priznak"], row["den"], row["cisloDokladu"], row["celkem"]), ("P", "2026-01-10", "maly", -1210))

    def test_registration(self):
        """Dluh po lhute snizi odpocet pri registraci uz v prvnim priznani, oboji na radku 45."""
        before = without(self.bought("2025-06-10", "2025-06-30", zbyvaKRegistraci=100000, platby=self.paid(("2026-05-10", 121000))), "uplatneni", "puvodneCtvrtletne")
        result = vat(platceOd="2026-02-01", nakupy=[before])
        rows = {p["do"]: (p["radky"].get("34", {}).get("opravaOdpoctu"), p["odpocet"]) for p in result["priznani"]}
        self.assertEqual({k: v for k, v in rows.items() if v != (None, 0)}, {"2026-02-28": (21000, 0), "2026-05-31": (-21000, 21000)})
        self.assertEqual([x["radek"] for x in result["nakupy"][0]["neuhrazeno"]["zmeny"]], [45, 45])

    def test_closing(self):
        """Pri zruseni registrace se dluh po lhute nevraci podruhe a mladsi splatny dluh spocitaji splatnost a platby."""
        def back(row, end="2026-08-20", **fields):
            result = self.adjusted({**row, **fields}, platceDo=end)
            return sum(p["odpocet"] for p in result["priznani"]), result["nakupy"][0].get("zruseni", {})
        self.assertEqual(back(self.bought())[0], 0)
        total, closing = back(self.bought(), zbyvaKeZruseni=100000)
        self.assertEqual((total, closing["odpocet"], closing["snizeni"], closing["zDluhu"]), (0, 0, 0, 0))
        half = self.bought(platby=self.paid(("2026-03-10", 60500)), zbyvaKeZruseni=100000)
        total, closing = back(half)
        self.assertEqual((total, closing["snizeni"]), (0, 10500))
        total, closing = back(self.bought(due="2026-03-31"))
        self.assertEqual((total, closing["snizeni"], closing["zDluhu"]), (0, 0, 21000))
        self.assertEqual(back(self.bought(due="2026-08-21"))[0], 21000)

    def test_money(self):
        """Dilci uhrady deli vydaj mezi roky, vraceni odpoctu naklady ani vydaje nemeni."""
        rows = [("2025-12-10", 60500), ("2026-02-10", 60500)]
        source = self.bought("2025-11-10", "2025-12-10", platby=self.paid(*rows))
        spent = [self.adjusted({**source, "uplatneni": [claim("2025-11-10", 21000, ctvrtletne=False)]}, year=y)["penize"] for y in (2025, 2026)]
        self.assertEqual([(x["vydaje"], x["uhrazenoDodavatelum"], x["naklady"]) for x in spent], [(50000, 60500, 100000), (50000, 60500, 0)])
        unpaid = self.adjusted(self.bought())["penize"]
        self.assertEqual((unpaid["naklady"], unpaid["vydaje"]), (100000, 0))

    def test_undated(self):
        """Bez splatnosti a zaplaceni vypocet upozorni jen na nakupy, u kterych uz lhuta mohla skoncit."""
        rows = [without({**self.bought(day), "id": name}, "splatnost") for name, day in (("leden", "2026-01-10"), ("cerven", "2026-06-10"), ("cervenec", "2026-07-10"))]
        result = self.adjusted(*rows, {**rows[0], "id": "uhrazeny", "zaplaceno": "2026-02-01"})
        self.assertEqual(result["neuhrazeneNakupy"], {"snizeni": 0, "zvyseni": 0, "bezSplatnosti": ["leden", "cerven"]})

    def test_inputs(self):
        row = self.bought()
        for fields, message in (
                ({"splatky": self.paid(("2026-01-31", 121000))}, "jen splatnost, nebo seznam"),
                ({"zaplaceno": "2026-02-01", "platby": self.paid(("2026-02-01", 1))}, "jen zaplaceno, nebo seznam"),
                ({"platby": self.paid(("2026-02-01", 121001))}, "platby převyšují cenu"),
                ({"platby": self.paid(("2026-02-01", 0))}, "kladnou částku"),
                ({"vyuziti": [{"od": "2026-03-01", "ucel": "bezNaroku"}]}, "se změnou jeho použití")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.adjusted({**row, **fields})
        with self.assertRaisesRegex(ValueError, "součet splátek"):
            self.adjusted({**without(row, "splatnost"), "splatky": self.paid(("2026-01-31", 1000))})
        with self.assertRaisesRegex(ValueError, "dluh spočítáme ze splatnosti"):
            self.adjusted({**row, "dluhKeZruseni": 1000}, platceDo="2026-05-24")
        raised = dict(correction("z", "zvyseni", "2026-03-20", zaklad=1000), puvodni="dluh")
        with self.assertRaisesRegex(ValueError, "zvýšením ceny nepočítáme"):
            self.adjusted(row, opravy=[raised])

    def test_printer_example(self):
        """Tabulka v prikladu tiskarny: vraceny a obnoveny odpocet podle dne uhrady."""
        path = ROOT / "examples/scenare/dph-nezaplaceny-nakup.md"
        found = json.loads(subprocess.check_output([ROOT / "berne", "dph", path, "--json"], text=True))["varianty"]
        rows = [{x["datum"]: x["odpocet"] for x in v["nakupy"][0]["neuhrazeno"]["zmeny"]} for v in found]
        self.assertEqual(rows, [{}, {"2026-07-31": -21000, "2026-09-15": 21000}, {"2026-07-31": -10500, "2026-11-10": 10500}, {"2026-07-31": -21000}])
        self.assertEqual(found[1]["priznani"][6]["lhuta"]["den"], "2026-08-25")
        self.assertEqual(found[1]["nakupy"][0]["neuhrazeno"]["zmeny"][1]["nejpozdeji"], "2028-12-31")

    def test_reverse_charge(self):
        """Dan, kterou priznal odberatel sam, se kvuli dluhu nevraci."""
        abroad = service(splatnost="2026-05-31", uplatneni=[claim("2026-05-12", 2100)])
        result = self.adjusted(abroad)
        self.assertNotIn("neuhrazeno", result["nakupy"][0])
        self.assertNotIn("neuhrazeneNakupy", result)


def told(fact, delivered=None, **fields):
    """Oprava dane u dodavatele. Doruceny doklad ma i cislo."""
    return {"datum": fact, **({"doruceno": delivered, "cisloDokladu": f"O{delivered}"} if delivered else {}), **fields}


class SupplierTests(DebtCase):
    """§ 74b odst. 1, 2, 5, 6 a 8, do konce roku 2024 § 74a: odpocet odberatele po oprave dane u dodavatele."""

    def steps(self, *steps, paid=(), **fields):
        return self.bought(nedobytnost=list(steps), platby=self.paid(*paid), **fields)

    def test_learned(self):
        """Snizeni patri ke dni zjisteni bez ohledu na doklad, zvyseni az ke dni doruceni."""
        court = "2026-04-20"
        self.assertEqual(self.found(self.steps(told(court))), {court: -21000})
        self.assertEqual(self.found(self.steps(told(court, "2026-06-02", zjisteno="2026-05-04"))), {"2026-05-04": -21000})
        back = self.steps(told(court), told("2026-05-20", "2026-07-02", neobdrzeno=24200), paid=[("2026-05-20", 96800)])
        result = self.adjusted(back)["nakupy"][0]["neuhrazeno"]
        self.assertEqual([(x["datum"], x["odpocet"], x.get("nejpozdeji")) for x in result["zmeny"]],
                         [(court, -21000, None), ("2026-07-02", 16800, "2028-12-31")])
        self.assertTrue(all(x["podleDodavatele"] for x in result["zmeny"]))
        late = self.adjusted(self.steps(told(court), uplatneni=[claim("2026-05-10", 21000)]))
        self.assertEqual(late["nakupy"][0]["neuhrazeno"]["zmeny"], [{"datum": "2026-05-31", "odpocet": -21000, "radek": 40, "podleDodavatele": True}])
        self.assertEqual(sum(p["odpocet"] for p in late["priznani"]), 0)
        with self.assertRaisesRegex(ValueError, "kdy vám přišel opravný doklad"):
            self.adjusted(self.steps(told(court), told("2026-05-20"), paid=[("2026-05-20", 96800)]))

    def test_overlap(self):
        """§ 74b odst. 6: lhuta a oprava dodavatele se nescitaji. Platba vraci hned jen to, co snizila lhuta."""
        cases = [
            ("po lhute uz konkurs nic nesnizi", [told("2026-09-20")], [("2026-10-05", 60500)], {"2026-07-31": -21000, "2026-10-05": 10500}, None),
            ("po konkursu uz nic nesnizi lhuta", [told("2026-04-20")], [("2026-10-05", 60500)], {"2026-04-20": -21000}, 10500),
            ("lhuta doplni nezaplaceny zbytek", [told("2026-04-20", neobdrzeno=96800)], [("2026-10-05", 24200)],
             {"2026-04-20": -16800, "2026-07-31": -4200, "2026-10-05": 4200}, None),
            ("doklad doplni, co platba nevratila", [told("2026-04-20", neobdrzeno=96800), told("2026-10-05", "2026-11-03")], [("2026-10-05", 60500)],
             {"2026-04-20": -16800, "2026-07-31": -4200, "2026-10-05": 4200, "2026-11-03": 6300}, None),
            ("zruseny konkurs a potom lhuta", [told("2026-04-20"), told("2026-06-10", "2026-06-20", neobdrzeno=0)], [],
             {"2026-04-20": -21000, "2026-06-20": 21000, "2026-07-31": -21000}, None)]
        for name, steps, paid, expected, waiting in cases:
            with self.subTest(name=name):
                row = self.steps(*steps, paid=paid)
                self.assertEqual(self.found(row), expected)
                self.assertEqual(self.adjusted(row)["nakupy"][0]["neuhrazeno"].get("cekaNaDoklad"), waiting)

    def test_assigned(self):
        """§ 74b odst. 5: po postoupeni zvysi odpocet platby novemu veriteli, nejvys o to, co dodavatel danil zpet."""
        sold = told("2026-05-10", "2026-05-20", neobdrzeno=60500, postoupeno=True)
        paid = [("2026-05-15", 12100), ("2026-06-05", 24200), ("2026-09-05", 60500)]
        row = self.steps(told("2026-04-20"), sold, paid=paid)
        self.assertEqual(self.found(row), {"2026-04-20": -21000, "2026-05-20": 2100, "2026-06-05": 4200, "2026-09-05": 4200})
        self.assertNotIn("cekaNaDoklad", self.adjusted(row)["nakupy"][0]["neuhrazeno"])
        self.assertEqual(self.found(self.steps(told("2026-04-20"), sold)), {"2026-04-20": -21000})

    def test_older_claims(self):
        """§ 74a do konce roku 2024: lhuta pro zaplaceni neexistuje a odpocet lze zvysit tri roky, vzdy jen s dokladem."""
        older = dict(day="2023-02-01", due="2023-02-28", puvodneCtvrtletne=False)
        lost, back = told("2023-08-30", neobdrzeno=96800), told("2023-12-08", "2024-01-13")
        row = self.steps(lost, back, paid=[("2023-12-08", 60500)], **older)
        self.assertEqual(self.found({**row, "uplatneni": [claim("2023-02-01", 21000)]}, year=2023), {"2023-08-30": -16800})
        result = self.adjusted(row, year=2024)["nakupy"][0]["neuhrazeno"]
        self.assertEqual((result["zacatekRoku"], [(x["datum"], x["odpocet"], x["nejpozdeji"]) for x in result["zmeny"]], result["konecRoku"]),
                         (16800, [("2024-01-13", 6300, "2027-01-01")], 10500))
        self.assertEqual(self.found(row, year=2026), {})
        with self.assertRaisesRegex(ValueError, "od roku 2025"):
            self.adjusted(self.steps(told("2026-03-01", bezDokladu=True), **older))
        with self.assertRaisesRegex(ValueError, "šlo zvýšit do 2027-01-01"):
            self.adjusted(self.steps(lost, {**back, "doruceno": "2027-01-02"}, paid=[("2023-12-08", 60500)], **older), year=2027)

    def test_statement(self):
        """Do doruceni dokladu ma radek B.2 interni cislo a den zjisteni, potom cislo dokladu. Zvyseni nese den skutecnosti."""
        def rows(report):
            return [(x["cisloDokladu"], x["den"], x["celkem"], x["priznak"], x.get("interniCislo")) for x in report["casti"]["B2"]]
        reports = {r["do"]: r for r in self.adjusted(self.steps(
            told("2026-04-20", "2026-06-02"), told("2026-09-05", "2026-10-03"), paid=[("2026-09-05", 60500)]))["kontrolniHlaseni"]}
        april, october = reports["2026-04-30"], reports["2026-10-31"]
        self.assertEqual(rows(april), [("dluh", "2026-04-20", -121000, "P", True)])
        self.assertEqual([(x["zjisteno"], rows(x)) for x in april["nasledna"]], [("2026-06-02", [("O2026-06-02", "2026-06-02", -121000, "P", None)])])
        self.assertEqual(rows(october), [("O2026-10-03", "2026-09-05", 60500, "P", None)])
        self.assertEqual((april["uplne"], october["uplne"]), (True, True))
        bare = {r["do"]: r for r in self.adjusted(self.steps(told("2026-04-20", bezDokladu=True)))["kontrolniHlaseni"]}
        self.assertEqual((rows(bare["2026-04-30"])[0][0], bare["2026-04-30"].get("nasledna")), ("dluh", None))
        unnamed = without(told("2026-04-20", "2026-04-28"), "cisloDokladu")
        reports = {r["do"]: r for r in self.adjusted(self.steps(unnamed))["kontrolniHlaseni"]}
        self.assertEqual([x["pole"] for x in reports["2026-04-30"]["chybi"]], ["nakupy.dluh.nedobytnost.cisloDokladu"])

    def test_undated(self):
        """Bez splatnosti staci oprava dodavatele, ktera uz snizila odpocet z celeho zbytku."""
        for lost, expected in ((None, None), (96800, ["dluh"])):
            with self.subTest(lost=lost):
                step = told("2026-04-20", **({"neobdrzeno": lost} if lost else {}))
                result = self.adjusted(without(self.steps(step), "splatnost"))
                self.assertEqual(result["neuhrazeneNakupy"]["bezSplatnosti"] or None, expected)

    def test_closing(self):
        """Dluh, ktery odpocet snizil uz podle dodavatele, se pri zruseni registrace nepocita podruhe."""
        for lost, left in ((None, 0), (60500, 10500)):
            with self.subTest(lost=lost):
                step = told("2026-06-20", **({"neobdrzeno": lost} if lost else {}))
                result = self.adjusted(self.steps(step, due="2026-04-30"), platceDo="2026-08-20")
                self.assertEqual(result["nakupy"][0].get("zruseni", {"zDluhu": 0})["zDluhu"], left)
                self.assertEqual(sum(p["odpocet"] for p in result["priznani"]), 0)

    def test_partial_use(self):
        """Vraci se jen uplatnena cast odpoctu, u kraceneho i po rocnim vyporadani."""
        self.assertEqual(self.found(self.steps(told("2026-04-20", neobdrzeno=60500), used=10500, pomer=50)),
                         {"2026-04-20": -5250, "2026-07-31": -5250})
        sales = [sale("dane", "2026-03-10", 700000), without(sale("byty", "2026-03-10", 300000, rezim="osvobozenoObrat"), "sazba")]
        cut = self.adjusted(self.steps(told("2026-04-20"), ucel="kraceny"), prodeje=sales, zalohovyKoeficient=50)
        self.assertEqual(sum(p["odpocet"] for p in cut["priznani"]), 0)

    def test_refused(self):
        fix = dict(correction("s", "sleva", "2026-05-20", zaklad=10000), puvodni="dluh", usili="2026-05-20", doruceno="2026-05-20")
        first = told("2026-04-20")
        for message, steps, fields, extra in (
                ("nezaplacený zbytek ceny je 60 500 Kč", [told("2026-04-20", neobdrzeno=60501)], dict(paid=[("2026-03-01", 60500)]), {}),
                ("se nemění", [first, told("2026-05-20", "2026-05-20")], {}, {}),
                ("se nemění", [told("2026-04-20", neobdrzeno=0)], {}, {}),
                ("pořadí dnů", [told("2026-01-09")], {}, {}), ("pořadí dnů", [told("2026-04-20", zjisteno="2026-04-19")], {}, {}),
                ("pořadí dnů", [told("2026-04-20", "2026-04-19")], {}, {}), ("seřaďte podle dne", [first, told("2026-03-20", neobdrzeno=1)], {}, {}),
                ("patří k pozdějšímu dni 2026-06-01", [told("2026-04-20", zjisteno="2026-06-01"), told("2026-05-01", "2026-05-03", neobdrzeno=1)], {}, {}),
                ("opravný doklad nevzniká", [told("2026-04-20", "2026-04-28", bezDokladu=True)], {}, {}),
                ("pole patří jen k opravě, kterou dodavatel daň zase zvýšil", [told("2026-04-20", postoupeno=True)], {}, {}),
                ("slevu nebo vrácené zboží", [first], {}, dict(opravy=[fix])),
                ("spočítáme ze splatnosti a plateb", [first], dict(dluhKeZruseni=1000), dict(platceDo="2026-08-20"))):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.adjusted(self.steps(*steps, **fields), **extra)
        with self.assertRaisesRegex(ValueError, "daň z tohoto nákupu přiznáváte sami"):
            self.adjusted(service(nedobytnost=[first]))

    def test_carpenter_example(self):
        """Tabulka v prikladu truhlare v oddluzeni."""
        path = ROOT / "examples/scenare/dph-oddluzeni.md"
        found = json.loads(subprocess.check_output([ROOT / "berne", "dph", path, "--json"], text=True))["varianty"]
        changes = [{x["datum"][5:7]: x["odpocet"] for x in v["nakupy"][0]["neuhrazeno"]["zmeny"]} for v in found]
        april = {"04": -14700, "07": -6300}
        self.assertEqual(changes, [{"07": -21000}, april, {**april, "09": 6300}, {**april, "09": 6300, "11": 4200}])
        self.assertEqual([v["nakupy"][0]["neuhrazeno"].get("cekaNaDoklad") for v in found], [None, None, 4200, None])


def owed(*steps, name="dluh", day="2025-06-10", due="2025-06-24", base=8000, **fields):
    """Nezaplaceny prodej s duvody opravy podle § 46."""
    return {**sale(name, day, base, dic=OURS, cisloDokladu=name, splatnost=due), "nedobytnost": list(steps), **fields}


def ground(reason, fact, delivered=None, **fields):
    return {"duvod": reason, "datum": fact, "doruceno": delivered or fact, **fields}


class BadDebtTests(StatementCase):
    """§ 46 az 46g: dan z nezaplaceneho prodeje, radek 33 priznani a priznak P v casti A.4 kontrolniho hlaseni."""

    def found(self, *sales, year=2027, **fields):
        """Zmeny dane podle dne u prvniho prodeje. Radek 33 je opakem zmeny dane na radcich 1 a 2."""
        result = payer(**{"rok": year, "prodeje": list(sales), **fields})
        self.matched(result)
        for period in result["priznani"]:
            rows = [d for n in ("1", "2") for d in period["radky"][n]["doklady"]
                    if d["druh"] in ("nedobytnost", "uhrada", "nahrada", "zmenaCeny")]
            shown = period["radky"].get("33", {"opravaDane": 0})["opravaDane"]
            self.assertLessEqual(abs(shown + sum(d["dan"] for d in rows)), Decimal("0.5"))
        return {x["datum"]: x["dan"] for x in result["prodeje"][0]["nedobytnost"]["zmeny"]}

    def refused(self, message, *sales, year=2027, **fields):
        with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
            payer(**{"rok": year, "prodeje": list(sales), **fields})

    def test_waiting(self):
        """Kazdy duvod ma vlastni cekaci dobu. Den pred jejim koncem oprava neprojde."""
        order = {"exekucniPrikaz": "2025-09-01"}
        cases = [("exekuce", "2026-09-03", order), ("zastavenaExekuce", "2025-07-10", {}), ("insolvence", "2025-07-10", {}),
                 ("pozustalost", "2025-07-10", {}), ("neprihlaseno", "2025-07-10", {"neobdrzeno": 9680}),
                 ("zastavenaJinaExekuce", "2025-10-01", {"konecExekuce": "2024-01-02"}),
                 ("jinaExekuce", "2026-09-03", order), ("jinaExekuce", "2025-10-01", {"exekucniPrikaz": "2024-05-02"})]
        for reason, first, extra in cases:
            with self.subTest(reason=reason, first=first):
                year = int(first[:4])
                self.assertEqual(self.found(owed(ground(reason, first, **extra), base=50000), year=year),
                                 {first: -1680 if reason == "neprihlaseno" else -10500})
                if reason in ("exekuce", "zastavenaJinaExekuce", "jinaExekuce"):
                    before = str(date.fromisoformat(first) - timedelta(days=1))
                    self.refused(f"nejdřív {first}", owed(ground(reason, before, first, **extra), base=50000), year=year)

    def test_estimate(self):
        """Odhad po trech letech od konce obdobi plneni, u starsich plneni po peti. Nasledne zpresneni pod 1 000 Kc se neprovede."""
        running = {"rizeni": [{"od": "2021-01-10"}], "puvodneCtvrtletne": False}
        old = dict(day="2020-06-10", due="2020-06-24", base=50000, **running)
        guess = ground("odhad", "2025-07-02", neobdrzeno=36300)
        since = dict(platceOd="2019-01-01")
        self.assertEqual(self.found(owed(guess, **old), year=2025, **since), {"2025-07-02": -6300})
        self.refused("nejdřív 2025-07-02", owed({**guess, "datum": "2025-07-01"}, **old), year=2025, **since)
        self.refused("nejdřív 2025-10-02", owed(guess, **{**old, "puvodneCtvrtletne": True, "day": "2020-07-10"}), year=2025, **since)
        self.refused("puvodneCtvrtletne", owed(guess, **without(old, "puvodneCtvrtletne")), year=2025, **since)
        for value, change in ((37500, {}), (37510, {"2026-03-10": -210}), (35090, {"2026-02-10": 210}), (0, {"2026-02-10": 6300})):
            with self.subTest(value=value):
                after = ground("insolvence", "2026-02-10", "2026-03-10", neobdrzeno=value)
                self.assertEqual(self.found(owed(guess, after, **old), year=2026, **since), {"2025-07-02": -6300, **change})

    def test_small_claims(self):
        """Dve vyzvy: do roku 2026 jen v poslednim obdobi roku, od roku 2027 kdykoli a s vyssim limitem i pro plneni od roku 2025."""
        self.assertEqual(self.found(owed(ground("vyzvy", "2025-12-29")), year=2025), {"2025-12-29": -1680})
        self.assertEqual(self.found(owed(ground("vyzvy", "2026-02-10", "2026-12-01")), year=2026), {"2026-12-01": -1680})
        self.refused("posledního období roku", owed(ground("vyzvy", "2026-02-10", "2026-11-30")), year=2026)
        self.refused("posledního období roku", owed(ground("vyzvy", "2025-12-30", "2026-12-10")), year=2026)
        self.assertEqual(self.found(owed(ground("vyzvy", "2026-02-10", "2026-10-01")), year=2026, **QUARTERLY), {"2026-10-01": -1680})
        self.assertEqual(self.found(owed(ground("vyzvy", "2025-12-30", "2027-01-04"))), {"2027-01-04": -1680})
        limit = lambda gross: dict(cena=gross, sDani=True)
        self.assertEqual(self.found(owed(ground("vyzvy", "2027-01-04"), **limit(20000))), {"2027-01-04": Decimal("-3471.07")})
        self.refused("nejvýš 20 000 Kč", owed(ground("vyzvy", "2027-01-04"), **limit(Decimal("20000.01"))))
        self.refused("nejvýš 10 000 Kč", owed(ground("vyzvy", "2026-12-04"), **limit(Decimal("10000.01"))), year=2026)
        late = dict(day="2026-12-10", due="2026-12-20")
        self.assertEqual(self.found(owed(ground("vyzvy", "2027-03-22"), **late)), {"2027-03-22": -1680})
        self.refused("nejdřív 2027-03-22", owed(ground("vyzvy", "2027-03-21"), **late))
        # Cast uz zaplacena do pohledavky nepatri.
        partly = owed(ground("vyzvy", "2027-01-04"), base=50000, platby=[{"datum": "2025-07-01", "castka": 48400}])
        self.assertEqual(self.found(partly), {"2027-01-04": -2100})

    def test_yearly_total(self):
        """Souhrn za dluznika a rok. Do roku 2026 obsahuje i opravy z jinych duvodu, od roku 2027 jen male pohledavky."""
        def several(*bases, year, **fields):
            return [owed(ground("vyzvy", f"{year}-12-04"), name=f"d{i}", base=base, **fields) for i, base in enumerate(bases)]
        self.assertEqual(self.found(*several(8000, 8000, year=2026), year=2026), {"2026-12-04": -1680})
        self.refused("29 040 Kč.*20 000 Kč", *several(8000, 8000, 8000, year=2026), year=2026)
        self.found(*several(8000, 8000, 8000, year=2027))
        other = owed(ground("insolvence", "2026-03-10"), name="velka", base=50000)
        self.refused("70 180 Kč", *several(8000, year=2026), other, year=2026)
        self.found(*several(8000, year=2027), {**other, "nedobytnost": [ground("insolvence", "2027-03-10")]})
        # Pohledavka opravena v roce ze dvou duvodu se do souhrnu pocita jednou.
        twice = owed(ground("insolvence", "2026-02-10", neobdrzeno=3025), ground("zastavenaExekuce", "2026-06-10"), name="dvakrat", base=5000)
        self.assertEqual(self.found(twice, *several(8000, year=2026), year=2026), {"2026-02-10": -525, "2026-06-10": -525})
        self.refused("101 640 Kč.*100 000 Kč", *several(*[14000] * 6, year=2027))
        # Kazdy odberatel ma vlastni souhrn, bez DIC ho rozlisi oznaceni.
        named = [{**without(row, "dic"), "bezDic": True, "dluznik": name} for row, name in zip(several(8000, 8000, 8000, year=2026), "aab")]
        self.found(*named, year=2026)
        self.refused("dluznik: doplňte", without(named[0], "dluznik"), year=2026)

    def test_deadline(self):
        """Tri roky od konce obdobi plneni. Rizeni lhutu prodlouzi o sve dny a bez konce ji zastavi."""
        row = dict(day="2024-02-10", due="2024-02-24", base=50000)
        self.assertEqual(self.found(owed(ground("insolvence", "2027-02-10", "2027-03-01"), **row)), {"2027-03-01": -10500})
        late = ground("insolvence", "2027-02-10", "2027-03-02")
        self.refused("skončila 2027-03-01", owed(late, **row))
        for finish in ({"do": "2026-01-01"}, {}):
            with self.subTest(finish=finish):
                self.assertEqual(self.found(owed(late, rizeni=[{"od": "2026-01-01", **finish}], **row)), {"2027-03-02": -10500})
        result = payer(rok=2027, prodeje=[owed(ground("insolvence", "2027-02-10"), rizeni=[{"od": "2026-01-01"}], **row)])
        self.assertIsNone(result["prodeje"][0]["nedobytnost"]["opravitDo"])

    def test_later_payment(self):
        """Uhrada, pojistne a zruseny konkurs vrati dan ke svemu dni. Lhuta pro dodatecnou opravu je pet let."""
        first = ground("insolvence", "2026-02-10", "2026-03-10")
        changed = dict(platby=[{"datum": "2026-01-05", "castka": 12100}, {"datum": "2026-05-04", "castka": 24200, "cisloDokladu": "o2"}],
                       nahrady=[{"datum": "2026-06-10", "castka": 6050}])
        self.assertEqual(self.found(owed(first, base=50000, **changed), year=2026),
                         {"2026-03-10": -8400, "2026-05-04": 4200, "2026-06-10": 1050})
        cancelled = owed(first, without(ground("zruseniKonkursu", "2026-08-04"), "doruceno"), base=50000, **changed)
        self.assertEqual(self.found(cancelled, year=2026), {"2026-03-10": -8400, "2026-05-04": 4200, "2026-06-10": 1050, "2026-08-04": 3150})
        old = owed(ground("insolvence", "2020-05-10"), day="2020-02-10", due="2020-02-24", base=50000)
        for day, change in (("2025-06-02", {"2025-06-02": 2100}), ("2025-06-03", {})):
            with self.subTest(day=day):
                self.assertEqual(self.found({**old, "platby": [{"datum": day, "castka": 12100}]}, year=2025, platceOd="2019-01-01"), {"2020-05-10": -10500, **change})

    def test_revised(self):
        """Dalsi zvyseni neobdrzene castky potrebuje novy opravny doklad."""
        plan = ground("insolvence", "2026-02-10", neobdrzeno=24200)
        more = ground("dodatecna", "2026-07-01", "2026-07-20", neobdrzeno=36300)
        self.assertEqual(self.found(owed(plan, more, base=50000), year=2026), {"2026-02-10": -4200, "2026-07-20": -2100})
        self.assertEqual(self.found(owed(plan, base=50000, platby=[{"datum": "2026-05-04", "castka": 36300}]), year=2026), {"2026-02-10": -4200})
        self.refused("vyplyne z plateb", owed(plan, {**more, "neobdrzeno": 12100}, base=50000), year=2026)

    def test_price_change(self):
        """Sleva po oprave dan z nezaplacene ceny vrati a snizi ji podle § 42. Celkem zustane oprava jen jednou."""
        reduction = dict(correction("s", "sleva", "2026-05-20", zaklad=10000), puvodni="dluh", usili="2026-05-20", doruceno="2026-05-20")
        row = owed(ground("insolvence", "2026-02-10"), base=50000)
        self.assertEqual(self.found(row, year=2026, opravy=[reduction]), {"2026-02-10": -10500, "2026-05-20": 2100})
        result = payer(prodeje=[row], opravy=[{**reduction, "cisloDokladu": "s"}])
        rows = next(x for x in result["kontrolniHlaseni"] if x["do"] == "2026-05-31")["casti"]["A4"]
        self.assertEqual([(x.get("priznak"), x["cisloDokladu"], x["celkem"]) for x in rows], [(None, "s", -12100), ("P", "s", 12100)])
        self.refused("zvýšením ceny", row, year=2026, opravy=[dict(reduction, id="z", duvod="zvyseni")])

    def test_statement(self):
        """Radek A.4 pod hranici 10 000 Kc, bez DIC souhrnna cast. Chybejici cislo ukaze presne pole."""
        paid = dict(platby=[{"datum": "2026-05-04", "castka": 1210}], nahrady=[{"datum": "2026-05-05", "castka": 1210}])
        full = payer(prodeje=[owed(ground("insolvence", "2026-02-10", cisloDokladu="o1"), base=5000, **paid)])
        first, second = self.matched(full)
        row, = first["casti"]["A4"]
        self.assertEqual((row["priznak"], row["den"], row["cisloDokladu"], row["celkem"], first["uplne"]), ("P", "2026-02-10", "o1", -6050, True))
        self.assertEqual(gaps(second), ["prodeje.dluh.platby.cisloDokladu", "prodeje.dluh.nahrady.cisloDokladu"])
        self.assertEqual(gaps(payer(prodeje=[owed(ground("insolvence", "2026-02-10"))])["kontrolniHlaseni"][0]), ["prodeje.dluh.nedobytnost.cisloDokladu"])
        private = {**without(owed(ground("insolvence", "2026-02-10"), base=50000), "dic"), "bezDic": True}
        report, = self.matched(payer(prodeje=[private]))
        self.assertEqual((list(report["casti"]), report["uplne"]), (["A5"], True))
        bare = {**private, "nedobytnost": [{"duvod": "insolvence", "datum": "2026-02-10", "bezDokladu": True}]}
        self.assertEqual(self.found(bare, year=2026), {"2026-02-10": -10500})

    def test_rates_and_coefficient(self):
        """Snizena sazba patri na radek 2. Oprava meni i soucet plneni pro koeficient, vynosy a prijmy ne."""
        row = owed(ground("insolvence", "2026-02-10"), base=50000, sazba=12)
        result = payer(prodeje=[row, sale(price=100000)])
        self.assertEqual((result["priznani"][1]["radky"]["2"]["dan"], result["priznani"][1]["radky"]["33"]), (-6000, {"opravaDane": 6000}))
        self.assertEqual((result["penize"]["vynosy"], result["penize"]["prijmy"]), (100000, 0))
        rent = without(sale("byty", "2026-03-10", 100000, rezim="osvobozenoObrat"), "sazba")
        mixed = payer(prodeje=[row, sale(price=150000), rent], zalohovyKoeficient=50)
        self.assertEqual(mixed["kraceni"]["sNarokem"], 100000)

    def test_document(self):
        """Doklad k pozdejsi zmene se vystavuje do 30 dnu, lhuta konci v pracovni den. U zakladni opravy zavisi na rozhodnuti."""
        row = owed(ground("insolvence", "2026-02-10", neobdrzeno=4840), ground("dodatecna", "2026-04-01", "2026-04-08", neobdrzeno=6050),
                   ground("zruseniKonkursu", "2026-09-04"), platby=[{"datum": "2026-05-04", "castka": 8470}])
        changes = payer(prodeje=[row])["prodeje"][0]["nedobytnost"]["zmeny"]
        self.assertEqual([(x["datum"], x.get("vystavitDo")) for x in changes], [
            ("2026-02-10", None), ("2026-04-08", "2026-05-04"), ("2026-05-04", "2026-06-03"), ("2026-09-04", "2026-10-05")])

    def test_possible(self):
        """Prodej se splatnosti ukaze, odkdy ho lze po dvou vyzvach opravit. Vetsi, zaplaceny a starsi prodej ne."""
        def offered(year, **fields):
            row = without(owed(**fields), "nedobytnost")
            return payer(rok=year, prodeje=[row])["prodeje"][0].get("nedobytnost", {}).get("moznaOprava")
        self.assertEqual(offered(2026), {"neuhrazeno": 9680, "od": "2026-12-01", "do": "2028-07-03"})
        self.assertEqual(offered(2027, base=15000), {"neuhrazeno": 18150, "od": "2027-01-01", "do": "2028-07-03"})
        self.assertEqual(offered(2026, day="2026-06-10", due="2026-06-24")["od"], "2026-12-26")
        for year, fields in ((2026, dict(base=15000)), (2026, dict(platby=[{"datum": "2025-07-01", "castka": 9680}])),
                             (2027, dict(day="2024-06-10", due="2024-06-24")), (2026, dict(day="2026-10-10", due="2026-10-24"))):
            with self.subTest(year=year, fields=fields):
                self.assertIsNone(offered(year, **fields))

    def test_studio_example(self):
        """Tabulka v prikladu grafickeho studia a den, od ktereho lze malou fakturu opravit."""
        path = ROOT / "examples/scenare/dph-nezaplaceny-prodej.md"
        found = json.loads(subprocess.check_output([ROOT / "berne", "dph", path, "--json"], text=True))["varianty"]
        months = [[sum(p["vystup"] for p in v["priznani"][a:b]) for a, b in ((0, 2), (4, 5), (9, 10), (11, 12))] for v in found]
        self.assertEqual(months, [[22680, 0, 0, 0], [22680, -21000, 0, -1680], [22680, -21000, 4200, -1680]])
        self.assertEqual(found[0]["prodeje"][1]["nedobytnost"]["moznaOprava"]["od"], "2026-12-01")
        self.assertNotIn("nedobytnost", found[0]["prodeje"][0])
        self.assertTrue(all(h["uplne"] for v in found for h in v["kontrolniHlaseni"]))

    def test_refused(self):
        old = dict(day="2024-02-10", due="2024-02-24", base=50000)
        step = ground("insolvence", "2026-02-10")
        for message, row, fields in (
                ("až u plnění od roku 2025", owed(ground("vyzvy", "2026-12-04"), **old), {}),
                ("až u plnění od roku 2025", owed({"duvod": "insolvence", "datum": "2026-02-10", "bezDokladu": True}, **old), {}),
                ("musel být odběratel plátce", {**without(owed(step, **old), "dic"), "bezDic": True}, {}),
                ("chybí den, kdy odběratel dostal", owed(without(step, "doruceno")), {}),
                ("nezaplacený zbytek ceny je 9 680 Kč", owed({**step, "neobdrzeno": 9681}), {}),
                ("chybí kvalifikovaný odhad", owed(ground("neprihlaseno", "2026-02-10")), {}),
                ("chybí den splatnosti", without(owed(ground("jinaExekuce", "2026-02-10", exekucniPrikaz="2024-02-10")), "splatnost"), {}),
                ("chybí den vydání", owed(ground("exekuce", "2026-02-10")), {}),
                ("nejdřív v roce před rokem splatnosti", owed(ground("zastavenaJinaExekuce", "2026-02-10", konecExekuce="2023-12-31")), {}),
                ("navazuje na předchozí", owed(ground("dodatecna", "2026-02-10", neobdrzeno=100)), {}),
                ("nevznikla kvůli insolvenci", owed(ground("zastavenaExekuce", "2026-02-10"), ground("zruseniKonkursu", "2026-03-10")), {}),
                ("seřaďte podle dne", owed(ground("insolvence", "2026-03-10", neobdrzeno=100), ground("zastavenaExekuce", "2026-02-10")), {}),
                ("nesouhlasí pořadí dnů", owed(ground("insolvence", "2026-03-10", "2026-03-09")), {}),
                ("přiznali daň v jediné sazbě", owed(step, preneseni="stavebniPrace", odberatelPlatce=True, ekonomickaCinnost=True), {}),
                ("po zrušení registrace", owed(ground("insolvence", "2026-05-10")), dict(platceDo="2026-04-30")),
                ("pole doplňuje nedobytnost", without(owed(rizeni=[{"od": "2026-01-01"}]), "nedobytnost"), {}),
                ("odběratele určuje dic", owed(step, dluznik="a"), {}),
                ("jen k prodeji s českou daní", export(splatnost="2026-06-01"), {})):
            self.refused(message, row, year=2026, **fields)


if __name__ == "__main__":
    unittest.main()
