#!/usr/bin/env python3
"""Zkouska, zda vety odmitnou pokazene pravidlo."""

import unittest
from unittest.mock import patch

import fixtures

from model_cli import MODEL
import mutate_rules as tool

MODULE = "CzLaw.Zdp.Odpisy"


class MutateRulesTests(unittest.TestCase):
    def test_depreciation(self):
        """Hranice, orez i tabulka sazeb. Prezit smeji jen prijate zmeny tabulky."""
        changes, untested = tool.measure([MODULE], ["bounded", "eligible", "schedules"], parallel=2)
        counts = {name: sum(c["deklarace"] == f"{MODULE}.{name}" for c in changes) for name in ("bounded", "eligible", "schedules")}
        self.assertEqual(sum(counts.values()), len(changes))
        # Sest radku tabulky, v kazdem doba a tri sazby, kazda nahoru i dolu.
        self.assertEqual(counts["schedules"], 48)
        self.assertGreater(min(counts["bounded"], counts["eligible"]), 3)
        self.assertEqual(untested, [])
        entries = tool.accepted_changes()[MODULE]
        self.assertEqual(tool.compare(MODULE, changes, entries), [])
        self.assertEqual(len(tool.compare(MODULE, changes, [])), len(entries))
        strict = next(c for c in changes if c["pred"] == f"c.price + c.costs > {MODULE}.threshold")
        self.assertEqual((strict["po"], strict["odmitla"]), (f"c.price + c.costs ≥ {MODULE}.threshold", f"{MODULE}.depreciates_iff"))

    def test_shared_proofs(self):
        """Dukazy vybranych vet nad touz zmenou. Spolecne pomocne vety se smeji zalozit jen jednou."""
        changes, _ = tool.measure(["CzLaw.ZdravotniPojistne.Obzp"], ["liable"], parallel=1, theorems=[
            "legal_form_edges", "companyLevy_eq", "companyLevy_mono", "legal_form_2026"])
        change = next(c for c in changes if (c["pred"], c["po"]) == ("resident && !employee", "resident || !employee"))
        self.assertEqual((change["stav"], change["nejasna"]), ("nehlidana", None))
        self.assertGreater(len(change["prosly"]), 2)

    def test_recursion(self):
        """Rekurzivni pravidlo se meni v rozvinovaci rovnici. V ulozenem tele by zadna zmena nebyla videt."""
        changes, _ = tool.measure(["CzLaw.Zdp.Dppo"], ["backward"], parallel=2)
        self.assertGreater(len(changes), 10)
        self.assertEqual({c["stav"] for c in changes}, {"odmitnuta"})

    def test_unwritten_defaults(self):
        """Mzda ve firme predava prazdne osobni udaje a pocet mesicu bez kroku. Vychozi hodnoty poli se nemeni."""
        changes, _ = tool.measure(["CzLaw.Zdp.Dppo"], ["payroll"], parallel=1)
        self.assertGreater(len(changes), 5)
        self.assertEqual([c["po"] for c in changes if c["pred"] in ("{ }", "[:months]")], [])
        self.assertEqual({c["stav"] for c in changes}, {"odmitnuta"})

    def test_statement_forms(self):
        """Vychozi hodnota argumentu, castka omezena az uvnitr zaveru, prvek seznamu, typovy parametr a rozbor pripadu."""
        changes, untested = tool.measure(
            ["CzLaw.SocialniPojistne.Osvc", "CzLaw.ZdravotniPojistne.Zamestnanec", "CzLaw.Zdp.Mzdy", "CzLaw.Dph.Pohledavky"],
            ["premiumBase", "remittances", "advancePayments", "after"], parallel=4)
        self.assertEqual(untested, [])
        self.assertGreater(len(changes), 20)

    def test_external_cases(self):
        """Lhutu bez povinnosti podat priznani hlida priklad pojistovny, vyjimku pro rok 2021 jen veta."""
        changes, _ = tool.measure(["CzLaw.ZdravotniPojistne.Osvc"], ["reportDeadline"], parallel=2)
        ends = lambda text: text.rsplit(".", 1)[-1]
        guarded, exception = (next(c for c in changes if (ends(c["pred"]), ends(c["po"])) == pair) for pair in (
            ("toInt 4 8", "toInt 4 9"), ("monthDay 2021 8 2", "monthDay 2021 8 3")))
        guarded, exception = dict(guarded, stav="nehlidana"), dict(exception, stav="nehlidana")
        equal = dict(exception, stav="beze zmeny")
        tool.add_cases([guarded, exception, equal], parallel=1)
        self.assertTrue(guarded["pripady"][0].startswith("zp-prehled-a-zalohy.json: "))
        self.assertEqual(exception["pripady"], [])
        self.assertNotIn("pripady", equal)

    def test_topics(self):
        """Kazdy modul s pravidly patri do nektereho tematu evidence."""
        topics = tuple(m + "." for m in tool.accepted_changes())
        modules = [".".join(p.relative_to(MODEL).with_suffix("").parts) for p in (MODEL / "CzLaw").rglob("*.lean")
                   if "[law_rule]" in p.read_text(encoding="utf-8")]
        self.assertGreater(len(modules), 50)
        self.assertEqual([m for m in modules if not m.startswith(topics)], [])

    def test_table(self):
        """Prilohu se sazbami porovnava s vyhlaskou jiny test, ostatni pravidla urazoveho pojisteni hlidaji vety."""
        topic = "CzLaw.UrazovePojisteni"
        changes, _ = tool.measure([topic], parallel=2)
        self.assertNotIn(f"{topic}.Zamestnavatel.annex", {c["deklarace"] for c in changes})
        self.assertEqual(tool.compare(topic, changes, tool.accepted_changes()[topic]), [])
        with patch.object(tool, "known_tables", return_value={f"{topic}.nic": "důvod"}), \
                self.assertRaisesRegex(ValueError, "vynechana tabulka .*nic v modelu neni"):
            tool.measure([topic], ["premium"], parallel=1)

    def test_unknown_selection(self):
        with self.assertRaisesRegex(ValueError, "žádné pravidlo"):
            tool.measure([MODULE], ["nic"], parallel=1)

    def test_state(self):
        base = {"lisiSe": True, "prosly": [], "nejasna": None}
        for entry, expected in (({"odmitla": "a"}, "odmitnuta"), ({"nesestaveno": "a"}, "nesestavena"), (base, "nehlidana"),
                                (dict(base, prosly=["a"]), "nehlidana"), (dict(base, nejasna="a"), "nerozhodnuta"),
                                (dict(base, lisiSe=None), "nehlidana"), ({"lisiSe": False}, "beze zmeny")):
            with self.subTest(entry):
                self.assertEqual(tool.state(entry), expected)

    def test_compare(self):
        change = {"deklarace": "a", "pred": "x", "po": "y", "stav": "nehlidana"}
        entry = {"deklarace": "a", "pred": "x", "po": "y", "duvod": "d"}
        self.assertEqual(tool.compare("M", [change], [entry]), [])
        self.assertIn("žádná věta změnu neodmítla", *tool.compare("M", [change], []))
        self.assertIn("přijatou změnu už věta odmítá", *tool.compare("M", [dict(change, stav="odmitnuta")], [entry]))


if __name__ == "__main__":
    unittest.main()
