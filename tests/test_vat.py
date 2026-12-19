"""Tuzemska DPH od zarazeni plneni po radky priznani a inkaso."""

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


def claim(day, value=840, **fields):
    return {"obdobi": day, "castka": value, **fields}


def correction(name, reason, date="2026-04-30", **fields):
    return {"id": name, "puvodni": "a", "duvod": reason, "datum": date, "usili": "2026-05-01",
            "vystaveno": date, "zjisteno": date, "doruceno": "2026-05-04", **fields}


class VatTests(unittest.TestCase):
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
            self.assertEqual(vat(rok=2025, prodeje=rows, **early)["registrace"]["platceOd"], case["hodnoty"]["platce"])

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
        rows = json.loads(subprocess.check_output([ROOT / "cz-tax", "dph", ROOT / "examples/scenare/dph.md",
                                                   "--json", "--formy"]))["varianty"]
        self.assertEqual([x["penize"]["tok"] for x in rows], [6000, 8100])
        for row in rows:
            self.assertFalse(any("paušální režim" in x["forma"] for x in row["srovnani"]["formy"]))
            p = row["penize"]
            self.assertEqual(p["tok"], p["inkaso"] - p["uhrazenoDodavatelum"] - p["odvedeno"] + p["vraceno"])


if __name__ == "__main__":
    unittest.main()
