#!/usr/bin/env python3
"""Spolecna prezentace radku a samostatna zprava nad skutecnym vystupem modelu."""

from html.parser import HTMLParser
import json
import subprocess
import unittest

from model_cli import DPFO
from presentation import INDEX, ROWS, calculation, settlement
from test_terminal import OSVC, PLAN, TerminalCase


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.ids = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        for key, value in attrs:
            if key == "id":
                self.ids.append(value)
            if key in ("src", "href"):
                self.links.append(value)


class PresentationTests(TerminalCase):
    def test_row_dictionary(self):
        keys = json.loads(subprocess.check_output([DPFO, "radky"]))
        self.assertEqual(set(ROWS), {INDEX.sub("#", k) for k in keys})
        groups = dict(calculation({"radky": {"zdravotni: zaloha 10": 1000, "zdravotni: zaloha 2": "0",
                                             "duchodove: druh cinnosti § 9": "hlavni + vedlejsi",
                                             "zdravotni: mesicu s minimem § 3a": 8, "dan § 16": "1/3",
                                             "pausalni: zvolene pasmo § 2a/1": 1}}))
        self.assertEqual(groups["Zdravotní pojistné"], [("Počet měsíců s minimem § 3a", "8"),
                                                        ("Záloha 2", "0 Kč"), ("Záloha 10", "1 000 Kč")])
        self.assertEqual(groups["Důchodové pojistné"][0][1], "hlavní + vedlejší")
        self.assertEqual(groups["Daň z příjmů"][0][1], "1/3 Kč")
        self.assertEqual(groups["Paušální režim"][0][1], "1")

    def test_reconciliation(self):
        record = {"castky": {"danPoBonusu": 1000}, "platby": {"doplatekDane": -100}}
        source = {"platbyDane": {"srazeneZalohy": 1200, "vracenyPreplatek": 100}}
        self.assertEqual(settlement(record, source)[-1], ("Přeplatek", "= −100 Kč"))
        record["platby"]["doplatekDane"] = -200
        self.assertEqual(settlement(record, source), [])
        self.assertEqual(settlement(record, {}), [])

    def test_explain_difference(self):
        tty, _ = self.tty("diff", OSVC, "--detail")
        html = self.cli("report", OSVC, "--html")
        for text in (tty, html):
            for amount in ("−15 000", "−836", "−16 060", "−31 896"):
                self.assertIn(amount, text)
        self.assertIn('href="#result-1"', html)
        self.assertIn("Změna odvodů proti variantě Výdajový paušál", html)

    def test_settlement_report(self):
        args = (PLAN, "--varianta", "Skutečnost", "--ucel", "doplatek")
        tty, _ = self.tty("run", *args, columns=48)
        html = self.cli("report", *args, "--html")
        for text in (tty, html):
            for word in ("Roční daň po bonusu", "33 783 Kč", "−28 200 Kč", "Zbývá doplatit", "= 5 583 Kč"):
                self.assertIn(word, text)
        for word in ("Dohoda rodičů", "2026-07-20", "TaxPayments.balance", "@page", "prefers-color-scheme"):
            self.assertIn(word, html)
        page = Page()
        page.feed(html)
        self.assertTrue(any(link.startswith("#rule-") for link in page.links))
        self.assertTrue(all(link[1:] in page.ids for link in page.links))
        self.assertNotIn(str(PLAN.parent), html)

    def test_html_is_local(self):
        path = self.write('rok 2026\nvarianta "<img src=x>"\n'
                          'zamestnani = ~440000 zdroj "</script><iframe>"\n'
                          'varianta "Čekám" z "<img src=x>"\nodpocty.dary = ?')
        html = self.cli("report", path, "--html", "--ready", "--ucel", "dan")
        page = Page()
        page.feed(html)
        self.assertEqual(page.tags.count("script"), 1)
        self.assertNotIn("img", page.tags)
        self.assertNotIn("iframe", page.tags)
        self.assertEqual(len(page.ids), len(set(page.ids)))
        self.assertTrue(all(link.startswith("#") and link[1:] in page.ids for link in page.links))
        self.assertIn("&lt;img src=x&gt;", html)
        self.assertLess(html.index("vynecháno"), html.index('<div class="hero"'))
        self.assertIn("Vstupní údaj je odhad", html)
        self.assertIn("Roční mzda nezahrnuje výpočet pojistného zaměstnance", html)
        self.assertEqual(html, self.cli("report", path, "--html", "--ready", "--ucel", "dan"))


if __name__ == "__main__":
    unittest.main()
