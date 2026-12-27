"""Radky prehledu OSVC pro zdravotni pojistovnu proti webovemu prehledu, rocnimu vypoctu a ze scenare."""

from decimal import Decimal
import json
import unittest

from fixtures import ROOT
from fixtures.scenario import EXAMPLES, ScenarioCase

from model_cli import run_model

FORMS = ROOT / "validation/formulare"


def rows(year, parse_float=Decimal, **entries):
    entries = {key.removeprefix("r"): value for key, value in entries.items()}
    return run_model({"rok": year, "radky": entries}, "prehled", parse_float=parse_float)


class FormTests(unittest.TestCase):
    def test_annual_readings(self):
        """Odecty, se kterymi porovnavame rocni vypocet, sedi i na radcich opsanych z tiskopisu."""
        checked = 0
        for path in sorted(FORMS.glob("cpzp-osvc*.json")):
            for case in json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)["priklady"]:
                values = case["hodnoty"]
                if "41" not in values:
                    continue
                base = "12" if case["obdobi"] == 2020 else "3"
                entries = {key: values[key] for key in (base, "4", "5", "6", "41")}
                if base == "12":
                    entries.update({"6a": 6, "6b": 0})
                with self.subTest(path=path.name, case=case["nazev"]):
                    form = run_model({"rok": case["obdobi"], "radky": entries}, "prehled", parse_float=Decimal)["radky"]
                    compared = {key: value for key, value in values.items() if key in form}
                    self.assertEqual({key: form[key] for key in compared}, compared)
                    self.assertLessEqual({"9", "14", "16", "43", "51"}, set(compared))
                    checked += 1
        self.assertEqual(checked, 15)

    def test_new_advance(self):
        """Odectena nova zaloha odpovida jedne z obou voleb. Bez minima je od prehledu za rok 2025 nulova."""
        record = json.loads((FORMS / "cpzp-osvc.json").read_text(encoding="utf-8"))
        found = set()
        for case in record["priklady"]:
            values = case["hodnoty"]
            if "nová" not in values:
                continue
            exempt = values["nová"] == 0
            advance = rows(2025, r3=values["3 pro zálohu"], r4=12, r5=12, r6=0 if exempt else 12)["novaZaloha"]
            self.assertEqual(advance["bezMinima" if exempt else "sMinimem"], values["nová"])
            self.assertEqual({key: advance[key] for key in ("sMinimem", "bezMinima")}, advance["podleZakona"])
            found.add(values["nová"])
        self.assertEqual(found, {0, 3306, 4500})

    def test_advance_after_minimum(self):
        """Do roku 2024 pocital tiskopis zalohu bez minima z danoveho zakladu, zakon z vymerovaciho."""
        advance = rows(2024, r3=50000, r4=12, r5=12, r6=12)["novaZaloha"]
        self.assertEqual((advance["bezMinima"], advance["podleZakona"]["bezMinima"]), (282, 2968))

    def test_unissued(self):
        report = rows(2026, r3=600000.01, r4=12, r5=12, r6=12)
        self.assertEqual((report["vydano"], report["novaZaloha"]["sMinimem"]), (False, None))
        self.assertEqual((report["radky"]["14"], report["radky"]["16"]), (Decimal("300000.005"), 40501))
        self.assertNotIn("43", report["radky"])


class ScenarioTests(ScenarioCase):
    EXAMPLE = EXAMPLES / "prehled.md"

    def report(self, code, *options):
        return json.loads(self.cli("prehled", self.write(code), "--json", *options))["varianty"]

    def refuse(self, code, message, *options):
        self.assertIn(message, self.cli("prehled", self.write(code), *options, error=True))

    def test_example(self):
        """Tabulka v doc/vstup/pojistne.md vychazi z ukazky."""
        path = self.EXAMPLE
        first, second = json.loads(self.cli("prehled", path, "--json"))["varianty"]
        self.assertEqual(first["radky"], {"3": 600000, "4": 12, "5": 12, "6": 12, "9": 279342, "14": 300000, "16": 40500,
                                          "41": 37716, "43": -2784, "51": 3375})
        self.assertEqual((second["radky"]["6"], second["radky"]["14"], second["radky"]["43"]), (6, 139671, 18860))
        annual = json.loads(self.cli("spocitej", path, "--json"))["varianty"]
        for form, record in zip((first, second), annual):
            premium = record["radky"]["zdravotni: pojistne OSVC § 2"]
            self.assertEqual((form["radky"]["16"], form["radky"]["43"]), (premium, -record["platby"]["doplatekZdravotni"]))
        shown = self.cli("prehled", path)
        for text in ("Doplatek 2 784 Kč", "Přeplatek 18 860 Kč", "139 671 Kč", "−2 784 Kč",
                     "Nová záloha od měsíce podání 3 375 Kč. Neplatí-li pro vás minimum, 0 Kč."):
            self.assertIn(text, shown)
        self.assertEqual(json.loads(self.cli("prehled", path, "--varianta", "Od července v důchodu", "--json"))["varianty"], [second])

    def test_months(self):
        """Mesice cinnosti pochazi z rozpisu zaloh, z duchodoveho pojisteni, nebo z celorocniho minima."""
        start = "rok 2025\nvarianta A\n    osvc.zivnost = 500 000\n    osvc.vydaje = pausal\n    pojistne.zdravotniMinimumMesicu = "
        months = lambda code: [self.report(start + code)[0]["radky"][key] for key in "456"]
        self.assertEqual(months("12"), [12, 12, 12])
        self.assertEqual(months("5\n    pojistne.duchodoveHlavniMesicu = 7"), [7, 7, 5])
        self.assertEqual(months("5\n    pojistne.zdravotniZalohy.cinnost = [8, 9, 10, 11, 12]\n    pojistne.zdravotniZalohy.zahajeni = ano"),
                         [5, 5, 5])
        self.refuse(start + "5", "Pro řádek 4 doplňte měsíce činnosti do pojistne.zdravotniZalohy.cinnost.")
        self.refuse(start + "0\n    pojistne.zdravotniZalohy.cinnost = []", "Varianta nemá žádný měsíc samostatné výdělečné činnosti")
        self.refuse(start + "12\n    pojistne.duchodoveHlavniMesicu = 7", "Měsíců s minimem je víc než měsíců činnosti.")

    def test_missing(self):
        self.refuse("rok 2025\nvarianta A\n    zamestnani = 500 000", "Doplňte pojistne.zdravotniMinimumMesicu")
        code = self.EXAMPLE.read_text(encoding="utf-8").split("```alenka\n")[1].split("```")[0]
        self.refuse(code.replace("rok 2025", "rok 2027"), "počítáme za roky 2020 až 2026, ne za rok 2027")
        self.refuse(code, "--subjekt patří jen k propojenému plánu.", "--subjekt", "jan")
        self.assertIn("použijte příkaz roky", self.cli("prehled", EXAMPLES / "roky.md", error=True))
        self.assertIn("použijte příkaz dph", self.cli("prehled", EXAMPLES / "dph.md", error=True))

    def test_flat_regime(self):
        """Pri dani rovne pausalni dani se prehled nepodava. Po nesplneni ho sestavime jen za cely rok v rezimu."""
        code = "rok 2026\nvarianta A\n    osvc.zivnost = {}\n    osvc.vydaje = pausal\n    pausalniRezim.pasmo = 1\n{}"
        self.refuse(code.format(900000, ""), "Daň je rovna paušální dani, přehled se nepodává.")
        paid = "".join(f"    pausalniRezim.zaplaceneZalohy.{key} = {value}\n" for key, value in (("dan", 1200), ("duchodove", 0), ("zdravotni", 39672)))
        report, = self.report(code.format(1600000, paid))
        self.assertEqual([report["radky"][key] for key in ("4", "6", "16", "41", "43")], [12, 12, 43200, 39672, -3528])
        self.refuse(code.format(1600000, paid + "    pausalniRezim.mesicu = 7\n"), "neznáme měsíce činnosti pro řádky 4 a 6")

    def test_first_year(self):
        """Za rok 2020 pridava prehled zalohy povazovane za zaplacene."""
        code = "rok 2020\nvarianta A\n    osvc.zivnost = 1 500 030\n    osvc.vydaje = pausal\n    pojistne.zdravotniMinimumMesicu = {}{}"
        report, = self.report(code.format(12, ""))
        self.assertEqual([report["radky"][key] for key in ("12", "14", "16", "40", "41a")], [600012, 300006, 40501, 2352, 14112])
        self.refuse(code.format(5, "\n    pojistne.duchodoveHlavniMesicu = 12\n    pojistne.ulevaZdravotniMesicu = 3"), "Za rok 2020 sestavíme přehled jen s minimem po celý rok.")

    def test_linked(self):
        path = EXAMPLES / "spolecnik.md"
        reports = json.loads(self.cli("prehled", path, "--json"))["varianty"]
        self.assertTrue(all(report["nazev"].endswith(" · jan") for report in reports))
        self.assertEqual(json.loads(self.cli("prehled", path, "--subjekt", "jan", "--varianta", "Navíc živnost, skutečné výdaje",
                                             "--json"))["varianty"], [reports[-1]])
        self.assertIn("V plánu není osoba eva.", self.cli("prehled", path, "--subjekt", "eva", error=True))
        self.assertIn("Plán nemá osobu se zdravotním pojistným OSVČ.", self.cli("prehled", EXAMPLES / "rodinna-firma.md", error=True))


if __name__ == "__main__":
    unittest.main()
