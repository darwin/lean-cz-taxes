# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.66.0", "pypdf==7.3.1"]
# ///
"""Kontrola skutecne stranky v Chromu. Zavislosti potrebuje pouze tento test."""

import hashlib
import html
from io import BytesIO
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader

from fixtures import ROOT
from fixtures.console import COLOR, OSVC, PLAN, TerminalCase
from fixtures.gallery import COMMANDS, PAYOUTS, SURVEY, pages as gallery_pages

from doctor import project_version
from report_components import asset, brand
from terminal import Terminal

DESKTOP = {"width": 1220, "height": 930}
MOBILE = {"width": 390, "height": 844}
PREVIEWS = ROOT / "doc/obrazky"


def terminal_page(text):
    """Barvy ANSI prevedeme na styly az po osetreni textu z terminalu."""
    colors = {"bold": "font-weight:bold;color:#f6faf8", "dim": "color:#9bb2bf",
              "accent": "font-weight:bold;color:#7ebdff", "ok": "color:#56dbaf",
              "warn": "color:#ffdc91", "error": "color:#ff958b"}
    styles = {Terminal.STYLES[name]: style for name, style in colors.items()}

    def span(match):
        code = match[0][2:-1]
        return "</span>" if code == "0" else f'<span style="{styles[code]}">'

    body = COLOR.sub(span, html.escape(text.rstrip()))
    return """<!doctype html><meta charset="UTF-8"><style>
* {margin:0} body{background:#10222b} main{background:#10222b;display:inline-block;padding:31px 38px 35px;color:#deebe9;font:20px/1.5 Menlo,monospace;white-space:pre}
b{color:#56dbaf} pre{font:inherit;margin-top:18px}</style>
<main><b>❯</b> ./alenka spocitej examples/scenare/osvc.md<pre>""" + body + "</pre></main>"


# Cely radek muze byt vyssi kvuli nazvu varianty. Merime jen text castky.
LAYOUT = """() => {
  const issues = [];
  for (const el of document.querySelectorAll("body,header,.hero,.panel,.amounts,details,table")) {
    if (el.scrollWidth > el.clientWidth + 1) issues.push(el.tagName + "." + el.className);
  }
  for (const cell of document.querySelectorAll(".panel td, .matrix td, .amounts td")) {
    if (!cell.getClientRects().length || cell.firstChild?.nodeType !== Node.TEXT_NODE) continue;
    const range = new Range();
    range.selectNodeContents(cell.firstChild);
    if (range.getClientRects().length > 1) issues.push(cell.firstChild.data);
  }
  // Castka s mezerami se nesmi rozdelit na dva radky ani uvnitr vety nebo citace.
  const texts = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let text; text = texts.nextNode();) {
    if (!text.parentElement.getClientRects().length || text.parentElement.closest("script,option")) continue;
    for (const amount of text.data.matchAll(/\\d{1,3}(\\s\\d{3})+(?!\\d)(,\\d+)?(\\sKč)?|\\d\\sKč/g)) {
      const range = new Range();
      range.setStart(text, amount.index);
      range.setEnd(text, amount.index + amount[0].length);
      if (new Set([...range.getClientRects()].map(box => Math.round(box.top))).size > 1) issues.push(amount[0]);
    }
  }
  // Prvni sloupec pruzkumu zustava pri posunu na miste a castky nesmi zakryt.
  for (const grid of document.querySelectorAll(".grid")) {
    const name = grid.querySelector("tbody th");
    if (grid.scrollWidth > grid.clientWidth + 1 && name.offsetWidth > grid.clientWidth / 2) issues.push(name.textContent);
  }
  return issues;
}"""


# Bezny text a jednobarevne logo na plnych podkladech. Graf ma samostatne ciselne popisky.
CONTRAST = """() => {
  function luminance(color) {
    const [r, g, b] = color.match(/[0-9]+/g).slice(0, 3).map(n => {
      const c = n / 255;
      return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
    });
    return .2126 * r + .7152 * g + .0722 * b;
  }
  const issues = new Set();
  for (const e of document.querySelectorAll('body *:not(script,style,svg), .brand svg')) {
    if (!e.getClientRects().length || e.matches(':disabled')) continue;
    const logo = e.matches('.brand svg');
    if (!logo && ![...e.childNodes].some(n => n.nodeType === Node.TEXT_NODE && n.data.trim())) continue;
    let bg = e;
    while (bg && getComputedStyle(bg).backgroundColor === "rgba(0, 0, 0, 0)") bg = bg.parentElement;
    if (!bg) continue;
    const style = getComputedStyle(e);
    const fg = luminance(logo ? style.fill : style.color);
    const paper = luminance(getComputedStyle(bg).backgroundColor);
    const ratio = (Math.max(fg, paper) + .05) / (Math.min(fg, paper) + .05);
    if (ratio < (logo || parseFloat(style.fontSize) >= 24 ? 3 : 4.5))
      issues.add((logo ? ".brand svg" : e.tagName + "." + e.className) + " " + ratio.toFixed(2));
  }
  return [...issues];
}"""


class ReportTests(TerminalCase):
    previews = {}

    @classmethod
    def setUpClass(cls):
        engine = sync_playwright().start()
        cls.addClassCleanup(engine.stop)
        chrome = os.environ.get("CHROME_BIN")
        cls.browser = engine.chromium.launch(executable_path=chrome) if chrome else engine.chromium.launch(channel="chrome")
        cls.addClassCleanup(cls.browser.close)
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.folder = Path(directory.name)

    def visit(self, name="osvc", *args, dark=False, script=True):
        # Dve ruzne sady voleb nesmeji omylem sdilet drive vytvorenou stranku.
        suffix = "-" + hashlib.sha256(repr(args).encode()).hexdigest()[:12] if args else ""
        path = self.folder / (name + suffix + ".html")
        if not path.exists():
            path.write_text(self.cli("zprava", *(args or (OSVC,)), "--html"), encoding="utf-8")
        page = self.browser.new_page(viewport=DESKTOP, color_scheme="dark" if dark else "light",
                                     java_script_enabled=script, offline=True)
        page.set_default_timeout(5000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        self.addCleanup(self.assertEqual, errors, [])
        self.addCleanup(page.close)
        page.goto(path.as_uri())
        return page

    def test_views(self):
        source = ROOT / "examples/scenare/vyklady.md"
        page = self.visit("vyklady", source, "--vyklady", "--obe-korekce", "--ucel", "dan", script=False)
        expect(page.locator("tbody tr")).to_have_count(4)
        expect(page.locator("tbody tr").first).to_contain_text("66 512 Kč")
        expect(page.locator("main > section").first).to_contain_text("6 004 Kč")
        expect(page.locator("details:not(#proofs)")).to_have_count(4)
        expect(page.locator("#proofs")).to_contain_text("CzViews.Zdp.Dpfo.Derivatives.joint_le_separate")
        page.locator("summary").nth(1).click()
        expect(page.locator("details[open]")).to_contain_text("neuplatněné výdaje 40 000 Kč")
        for size in (DESKTOP, MOBILE, {"width": 320, "height": 640}):
            page.set_viewport_size(size)
            self.assertEqual(page.evaluate(LAYOUT), [])
        printed = PdfReader(BytesIO(page.pdf(prefer_css_page_size=True)))
        text = " ".join(" ".join(sheet.extract_text().split()) for sheet in printed.pages)
        for item in ("6 004", "6 000", "derivatives.grouping.separate", "40 000"):
            self.assertIn(item, text)

    def test_credit_views(self):
        source = ROOT / "examples/scenare/zapocet.md"
        page = self.visit("zapocet", source, "--vyklady", "--obe-korekce", "--ucel", "dan", script=False)
        expect(page.locator("tbody tr")).to_have_count(8)
        expect(page.locator("tbody tr").first).to_contain_text("59 660 Kč")
        expect(page.locator("main > section").nth(1)).to_contain_text("změna zápočtu 1 Kč")
        expect(page.locator("#proofs")).to_contain_text("CzViews.Zdp.Dpfo.ForeignCredit.simpleCredit_gap")
        page.locator("summary").first.click()
        expect(page.locator("details[open]")).to_contain_text("foreignCredit.rounding.half")
        for size in (DESKTOP, MOBILE, {"width": 320, "height": 640}):
            page.set_viewport_size(size)
            self.assertEqual(page.evaluate(LAYOUT), [])
        printed = PdfReader(BytesIO(page.pdf(prefer_css_page_size=True)))
        text = " ".join(" ".join(sheet.extract_text().split()) for sheet in printed.pages)
        for item in ("59 660", "59 659", "1 001", "foreignCredit.rounding.up"):
            self.assertIn(item, text)

    def test_investor(self):
        source = ROOT / "examples/scenare/vyplata.md"
        page = self.visit("investor", source, "--pruzkum", "Výplata", "--vyklady", "--obe-korekce", script=False)
        expect(page.locator("main > section").first).to_contain_text("Jediný společný vítěz · Výplata C")
        expect(page.locator("tbody tr")).to_have_count(16)
        expect(page.locator("details:not(#proofs)")).to_have_count(16)
        page.locator("#proofs summary").click()
        expect(page.locator("#proofs")).to_contain_text("CzTax.Linked.Decision.common_optimal")
        for size in (DESKTOP, MOBILE, {"width": 320, "height": 640}):
            page.set_viewport_size(size)
            self.assertEqual(page.evaluate(LAYOUT), [])
        single = self.visit("vyplata", source, "--pruzkum", "Výplata")
        expect(single.locator("#current")).to_have_text("Výplata C")
        expect(single.locator("#comparison")).to_contain_text("Bez výplaty")
        expect(single.locator("#more")).to_contain_text("600 000 Kč")
        expect(single.locator("#more")).to_contain_text("derivatives.grouping.separate")
        expect(single.locator("#more")).to_contain_text("CzTax.Linked.Decision.common_optimal")

    def test_linked_navigation(self):
        """Vysledek je dostupny z klavesnice i na uzkem displeji se zvetsenym pismem."""
        page = self.visit("linked", *PAYOUTS)
        row = page.locator("#cards article").first.locator("tbody tr").first
        amounts = row.locator("td")
        for width, scale in ((390, 100), (320, 150), (801, 150), (320, 200)):
            with self.subTest(width=width, scale=scale):
                page.set_viewport_size(dict(MOBILE, width=width))
                page.evaluate("scale => document.documentElement.style.fontSize = scale", f"{scale}%")
                expect(page.locator("#verdict strong")).to_be_in_viewport()
                page.locator('a[href="#current"]').focus()
                page.keyboard.press("Enter")
                expect(page.locator("#current")).to_be_focused()
                expect(row).to_be_in_viewport(ratio=1)
                expect(amounts).to_have_text(["823 560", "2 016 024", "+1 192 464"])
                self.assertEqual(amounts.evaluate_all("cells => cells.map(c => c.dataset.column)"),
                                 ["Základ", "Varianta", "Rozdíl"])
                self.assertEqual(page.evaluate(LAYOUT), [])
                page.keyboard.press("Tab")
                expect(page.locator('a[href="#choices"]')).to_be_focused()
                page.keyboard.press("Enter")
                expect(page.locator("#choices")).to_be_focused()
                expect(page.locator("#choices")).to_be_in_viewport()
        page.emulate_media(media="print")
        expect(page.locator(".jump:visible")).to_have_count(0)
        expect(row).to_have_css("display", "table-row")

    def test_linked(self):
        """Kazde pole pruzkumu ma vlastni prepinac. Dlouhou tabulku nahradi nejlepsi volby, cela zustane sbalena."""
        page = self.visit("linked", *PAYOUTS)
        expect(page.locator("#subtitle")).to_have_text("Počet kombinací 288")
        card = page.locator("#cards article").filter(has_text="Jan [jan]")
        expect(page.locator("#cards article").first.locator("h3")).to_have_text("Jan [jan]")
        expect(card.locator("tbody tr").first).to_contain_text("Zbude")
        amounts, chosen = card.locator("tbody tr").first.locator("td"), page.locator("td.chosen:visible")
        base, verdict = page.locator("#base"), page.locator("#verdict")
        option = lambda field, value: page.get_by_role("radiogroup", name=field, exact=True).get_by_label(value, exact=True)
        expect(amounts).to_have_text(["823 560", "2 016 024", "+1 192 464"])
        expect(chosen).to_have_text("2 016 024")
        expect(page.locator("thead .chosen:visible")).to_have_text("ne")
        option("atelier.vyplataZisku", "500 000").check()
        expect(amounts).to_have_text(["823 560", "1 888 524", "+1 064 964"])
        expect(chosen).to_have_text("1 888 524")
        expect(verdict.locator("strong")).to_have_text("Zbude 1 888 524 Kč")
        expect(verdict).to_contain_text("O 127 500 Kč lépe vychází v této situaci „atelier.vyplataZisku = 1 000 000“.")
        page.locator("#pin").focus()
        page.keyboard.press("Enter")
        expect(base.locator("option:checked")).to_have_text("Výplaty 281 · 120 000 · 50 000 · 500 000 · 600 000 · ne")
        # Postup z navodu. Jan dostane stejne z mensi vyplaty Dilny.
        option("atelier.vyplataZisku", "1 000 000").check()
        option("dilna.vyplataZisku", "300 000").check()
        expect(amounts).to_have_text(["1 888 524", "1 888 524", "0"])
        option("atelier.vyplataZisku", "500 000").check()
        option("dilna.vyplataZisku", "600 000").check()
        option("jan.zahranicniDividenda.zahrnout", "ano").check()
        expect(amounts.last).to_have_text("+85 000")
        # Kombinace mimo nejlepsi volby je az v cele tabulce. Klik do ni prepne i prepinace.
        option("atelier.mzda.jan", "[60 000, 90 000]").check()
        expect(chosen).to_have_count(0)
        page.locator("#survey summary", has_text="Všech 144 voleb").click()
        expect(chosen).to_have_count(1)
        page.locator("#survey details[open] td[data-cell]").first.click()
        expect(amounts).to_have_text(["1 888 524", "823 560", "−1 064 964"])
        for field, value in (("atelier.mzda.jan", "60 000"), ("dilna.vyplataZisku", "0"), ("jan.zahranicniDividenda.zahrnout", "ne")):
            expect(option(field, value)).to_be_checked()
        page.locator("#paste summary").click()
        expect(page.locator("#paste pre")).to_contain_text('varianta "Výplaty 1" z "Současný stav" atelier.mzda.jan = 60 000 dilna.mzda.jan = 30 000')
        self.assertNotIn("\u00a0", page.locator("#paste pre").inner_text())
        for width in (320, 390, 950, 1220):
            page.set_viewport_size({"width": width, "height": 780})
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
        page.locator("#reset").click()
        expect(amounts).to_have_text(["823 560", "2 016 024", "+1 192 464"])
        self.assertFalse(page.evaluate("performance.getEntriesByType('resource').map(e => e.name)"))
        printed = PdfReader(BytesIO(page.pdf(format="A4")))
        self.assertIn("Jan [jan]", " ".join(p.extract_text() for p in printed.pages))
        family = self.visit("family", ROOT / "examples/scenare/dite.md")
        expect(family.locator("#cards")).to_contain_text("+15 204")
        expect(family.locator("#cards")).to_contain_text("600 000")

    def test_linked_notices(self):
        """Vetu spolecnou obema zobrazenym variantam uvede zprava jednou a bez nazvu."""
        page = self.visit("notices", self.write("""rok 2026
osoba jan Jan
varianta Plán
    jan.osvc.zivnost = 900 000
    jan.pausalniRezim.pasmo = 1
    jan.pausalniRezim.mesicu = 12
varianta Více z Plán
    jan.osvc.zivnost = 950 000
varianta Mzda
    jan.zamestnani = 600 000
"""), "--ucel", "dan")
        lines = page.locator("#messages div")
        message = "Předpoklad · jan.pausalniRezim.pasmo · Paušální režim předpokládá splnění podmínek vstupu do zvoleného pásma."
        expect(lines).to_have_text([message])
        page.locator("#variant").select_option(label="Mzda")
        expect(lines).to_have_text(["Plán · " + message])
        page.locator("#pin").click()
        expect(lines).to_have_count(0)
        page.locator("#variant").select_option(label="Více")
        expect(lines).to_have_text(["Více · " + message])

    def test_survey(self):
        """Prepinace i klik do tabulky vyberou kombinaci. Karta, verdikt, rozpis i hlavicka pak ukazuji tutez."""
        page = self.visit("pruzkum", *SURVEY)
        chosen, verdict, lead = page.locator("td.chosen"), page.locator("#verdict"), page.locator(".hero:visible")
        option = lambda name: page.get_by_label(name, exact=True)
        expect(chosen).to_have_text("490 072")
        expect(option("První pásmo")).to_be_checked()
        expect(verdict).to_have_text("„První pásmo“ vychází v této situaci nejlépe.")
        option("Nová zakázka").check()
        expect(chosen).to_have_text("588 856")
        expect(lead).to_contain_text("Nová zakázka + První pásmo")
        expect(lead).to_contain_text("+171 616 Kč vůči variantě „Výdajový paušál“")
        expect(verdict).to_have_text("O 10 208 Kč lépe vychází v této situaci „Druhé pásmo“.")
        option("První pásmo").press("ArrowRight")
        expect(chosen).to_have_text("599 064")
        expect(page.locator("thead .chosen")).to_have_text("Druhé pásmo")
        expect(page.locator("article:visible h2")).to_have_text("Jak vyšel výsledek · Nová zakázka + Druhé pásmo")
        page.locator("#paste summary").click()
        expect(page.locator("#paste pre")).to_have_text(
            'varianta "Nová zakázka + Druhé pásmo" z "Výdajový paušál" + "Nová zakázka" + "Druhé pásmo"')
        page.get_by_role("cell", name="301 406").click()
        for name, on in (("Nová zakázka", False), ("Dražší materiál", True), ("Skutečné výdaje", True), ("Druhé pásmo", False)):
            expect(option(name)).to_be_checked(checked=on)
        page.get_by_role("link", name="Ukázat podklady").click()
        expect(page.locator("#inputs details[open] summary")).to_contain_text("Dražší materiál + Skutečné výdaje")
        # Zaklad uz ve scenari je, neni co vkladat.
        page.get_by_role("cell", name="417 240").click()
        expect(page.locator("#paste")).to_be_hidden()
        printed = PdfReader(BytesIO(page.pdf(prefer_css_page_size=True)))
        text = " ".join(" ".join(sheet.extract_text().split()) for sheet in printed.pages)
        for part in ("Co mě letos čeká", "O 72 832 Kč lépe", "Nejvyšší možná ztráta", "Kolik která změna přidá"):
            self.assertIn(part.replace(" ", ""), text.replace(" ", ""))
        self.assertNotIn("Co nastane", text)

        # Na telefonu se tabulka posune sama, vybrana castka nezustane za okrajem ani pod nazvem radku.
        page.set_viewport_size({"width": 320, "height": 844})
        for name in ("Druhé pásmo", "Výdajový paušál"):
            option(name).check()
            self.assertTrue(chosen.evaluate("""cell => {
                const box = cell.getBoundingClientRect(), grid = cell.closest(".grid").getBoundingClientRect();
                return box.left >= cell.parentElement.cells[0].getBoundingClientRect().right - 1 && box.right <= grid.right + 1;
            }"""), name)
        plain = self.visit("pruzkum", *SURVEY, script=False)
        expect(plain.locator("#switches")).to_be_hidden()
        plain.get_by_role("link", name="599 064").click()
        expect(plain.locator("article").filter(has_text="Nová zakázka + Druhé pásmo").first).to_be_in_viewport()

    def test_survey_limits(self):
        """Kombinaci, ktera neexistuje, vybrat nejde. Nepripustna ukaze duvod a dve spolupracujici osoby stoji vedle sebe."""
        base = ("rok 2026\nvarianta A\n    osvc.zivnost = 1 000 000\n    osvc.vydaje = pausal\n    pojistne.zdravotniMinimumMesicu = 12\n"
                "    pojistne.duchodoveHlavniMesicu = 6\n    tok.prijato = 1 000 000\n    tok.zaplaceno = 500 000\n")
        plan = self.write(base + "varianta Déle z A\n    pojistne.duchodoveHlavniMesicu += 6\nvarianta Zakázka z A\n    osvc.zivnost += 100 000\n"
                          "varianta Větší z Zakázka\n    osvc.zivnost += 50 000\nvarianta Vedlejší z A\n    pojistne.duchodoveVedlejsiMesicu = 6\n"
                          "prozkoumej P z A\n    kdyby Déle, Zakázka, Větší\n    volba Vedlejší\n", "meze.md")
        page = self.visit("meze", plan, "--pruzkum", "P")
        option = lambda name: page.get_by_label(name, exact=True)
        expect(option("Větší")).to_be_disabled()
        option("Zakázka").check()
        option("Větší").check()
        expect(option("Zakázka")).to_be_disabled()
        expect(page.locator(".hero:visible h2").first).to_contain_text("Větší")
        option("Vedlejší").check()
        option("Déle").check()
        expect(page.locator("td.chosen")).to_have_text("nelze")
        expect(page.locator("#verdict")).to_have_text("Tuto kombinaci nejde spočítat.")
        expect(page.locator(".hero:visible")).to_contain_text("součet měsíců výkonu hlavní a vedlejší činnosti přesahuje 12")
        for part in ("#pair", "#inputs", "#paste", "article:visible"):
            expect(page.locator(part).locator("visible=true")).to_have_count(0)
        option("Déle").uncheck()
        expect(page.locator("article:visible")).to_have_count(1)
        expect(page.locator("#pair")).to_be_visible()

        plan = self.write(base + "".join(f"    spoluprace.{line}\n" for line in (
            "podilProcent = 30", "mesicu = 12", "manzel.pojistne.zdravotniMinimumMesicu = 12", "manzel.pojistne.duchodoveVedlejsiMesicu = 12",
            "manzel.tok.prijato = 0", "manzel.tok.zaplaceno = 0")) +
            "varianta Víc z A\n    spoluprace.podilProcent = 45\nprozkoumej P z A\n    volba Víc\n", "osoby.md")
        page = self.visit("osoby", plan, "--pruzkum", "P")
        for name in ("A", "Víc"):
            page.get_by_label(name, exact=True).check()
            expect(page.locator(".hero:visible h2").filter(has_text=re.compile(rf"^{name}( \(manzel\))? "))).to_have_count(2)
            expect(page.locator("article:visible")).to_have_count(2)
            total = page.locator("td.chosen").inner_text()
            expect(page.locator(".hero:visible").first).to_contain_text(f"Obě osoby dohromady {total} Kč")

    def test_linked_survey(self):
        """V propojenem planu prepinace nahradi dlouhy seznam variant. Tabulka patri vybranemu subjektu."""
        source = (ROOT / "examples/scenare/spolecnik.md").read_text(encoding="utf-8").partition("prozkoumej ")[0]
        source += ('varianta Víc z "Současný stav"\n    atelier.vyplataZisku += 600 000\n'
                   'varianta Ještě z "Současný stav"\n    atelier.vyplataZisku += 700 000\nprozkoumej Firmy z "Současný stav"\n'
                   '    kdyby "Vyplácí Dílna"\n    volba Víc\n    volba Ještě\n    subjekt = jan\n    cil = nejvyssiCistyPrijem\n```\n')
        plan = self.root / "firmy.md"
        plan.write_text(source, encoding="utf-8")
        page = self.visit("firmy", plan, "--pruzkum", "Firmy")
        expect(page.locator("#title")).to_have_text("Firmy · 2026")
        expect(page.locator("#subtitle")).to_have_text("Počet kombinací 8")
        expect(page.locator("#variant")).to_be_hidden()
        current, chosen = page.locator("#current"), page.locator("td.chosen")
        amount = page.locator("#cards article").filter(has_text="Jan [jan]").locator("tbody tr").first
        expect(current).to_have_text("Ještě")
        page.get_by_label("Vyplácí Dílna", exact=True).check()
        expect(current).to_have_text("Vyplácí Dílna + Ještě")
        expect(amount).to_contain_text(chosen.inner_text())
        page.get_by_label("Víc", exact=True).check()
        expect(chosen).to_have_text("nelze")
        expect(page.locator("#messages")).to_contain_text("atelier.vyplataZisku: přesahuje starsiZisk")
        expect(page.locator("#cards")).to_be_empty()
        expect(page.locator("#pin")).to_be_disabled()
        page.get_by_role("cell", name="823 560", exact=True).first.click()
        expect(current).to_have_text("Současný stav")
        expect(amount).to_contain_text("823 560")
        page.locator("#reset").click()
        expect(current).to_have_text("Ještě")
        for width in (320, 390, 950, 1220):
            page.set_viewport_size({"width": width, "height": 780})
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)

    def test_epo(self):
        path = self.folder / "epo.html"
        self.cli("epo", "navod", PLAN, "--varianta", "Skutečnost", "--html", "--vystup", path)
        page = self.browser.new_page(offline=True)
        self.addCleanup(page.close)
        page.set_default_timeout(5000)
        page.goto(path.as_uri())
        for width in (320, 720, 1280):
            page.set_viewport_size({"width": width, "height": 780})
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
            warning = page.locator(".privacy").bounding_box()
            self.assertLessEqual(warning["y"] + warning["height"], page.locator(".form-title").bounding_box()["y"])
        page.set_viewport_size(DESKTOP)
        expect(page.locator(".paper")).to_have_css("background-color", "rgb(253, 224, 220)")
        expect(page.locator('[data-line="37"] .box')).to_have_css("background-color", "rgb(248, 253, 227)")
        page.locator('[data-line="37"] a').click()
        self.assertTrue(page.url.endswith("#priloha-1"))
        self.assertIn("792 000", page.locator('[data-line="102"] .box').inner_text())
        page.locator('[data-xml="VetaT.pr_prij7"]').click()
        self.assertIn("plan.md:", page.locator("#detail").inner_text())
        page.evaluate("navigator.clipboard.writeText = async value => { window.copied = value }")
        page.locator("#detail .copy").click()
        self.assertEqual(page.evaluate("window.copied"), "1320000")
        self.assertIn("1320000", page.locator("#detail #message").inner_text())
        page.locator("#detail input").check()
        page.keyboard.press("Escape")
        page.locator("#list-view").click()
        self.assertIn("1 /", page.locator("#count").inner_text())
        page.locator(".task input:checked").uncheck()
        page.locator("summary", has_text="Příjem ·").first.click()
        self.assertIn("plan.md:", page.locator("details[open]").inner_text())
        page.evaluate("window.copied = null")
        page.locator(".copy").first.click()
        self.assertEqual(page.evaluate("window.copied"), "1320000")
        self.assertIn("1320000", page.locator("#message").inner_text())
        page.locator("#filter").check()
        self.assertEqual(page.locator(".result:visible").count(), 0)
        page.locator("#pending").check()
        page.locator(".input:visible input").first.check()
        self.assertIn("1 /", page.locator("#count").inner_text())
        self.assertEqual(page.locator(".done:visible").count(), 0)
        page.emulate_media(media="print")
        self.assertGreater(page.locator(".result:visible").count(), 0)
        self.assertEqual(page.locator(".copy:visible").count(), 0)
        self.assertTrue(page.pdf(format="A4").startswith(b"%PDF"))
        page.emulate_media(media="screen", color_scheme="dark")
        page.reload()
        page.locator("#list-view").click()
        self.assertIn("0 /", page.locator("#count").inner_text())

    def test_epo_comparison(self):
        plan = self.write('rok 2025\nvarianta "Mzda"\nzamestnani = 600000\nplatbyDane.srazeneZalohy = 60000')
        xml = self.root / "mzda.xml"
        path = self.root / "kontrola.html"
        self.cli("epo", "export", plan, "--vystup", xml)
        raw = xml.read_text(encoding="utf-8")
        xml.write_text(raw.replace('kc_zalzavc="60000"', 'kc_zalzavc="59000"')
                       .replace('kc_zbyvpred="-840"', 'kc_zbyvpred="160"'), encoding="utf-8")
        self.tty("epo", "over", plan, xml, "--html", "--vystup", path, status=1)
        page = self.browser.new_page(offline=True, viewport=MOBILE, color_scheme="dark")
        self.addCleanup(page.close)
        page.set_default_timeout(5000)
        page.goto(path.as_uri())
        expected = page.locator('[data-line="84"] .box')
        expect(expected).to_be_in_viewport()
        expect(expected).to_be_focused()
        self.assertIn("59 000", expected.locator(".xml-value").inner_text())
        self.assertIn("60 000", expected.locator(".plan-value").inner_text())
        page.locator("#next-field").click()
        balance = page.locator('[data-line="91"] .box')
        expect(balance).to_be_focused()
        balance.click()
        self.assertIn("ř. 84", page.locator("#detail").inner_text())
        page.locator("#close").click()
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), MOBILE["width"])
        page.set_viewport_size(DESKTOP)
        page.locator("#next-field").click()
        expect(page.locator('#links a[href="#placeni"]')).to_have_attribute("aria-current", "location")
        self.previews["epo.png"] = page.screenshot()
        page.set_viewport_size(MOBILE)
        page.locator("#list-view").click()
        page.locator("#filter").check()
        self.assertEqual(page.locator(".task:visible").count(), 2)
        self.assertIn("ř. 84", page.locator(".task.rozdil").last.inner_text())
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), MOBILE["width"])
        plain = self.browser.new_page(offline=True, java_script_enabled=False)
        self.addCleanup(plain.close)
        plain.goto(path.as_uri())
        self.assertIn("59 000 Kč", plain.locator("body").inner_text())
        self.assertFalse(plain.locator("#bar").is_visible())

    def test_epo_short(self):
        plan = self.write('rok 2025\nvarianta "Zaměstnání"\nzamestnani = 2500000\n'
                          'odpocty.uroky = 20000\nodpocty.urokyMesicu = 10\nplatbyDane.srazeneZalohy = 305000')
        path = self.root / "kratke.html"
        self.cli("epo", "navod", plan, "--formular", "DPFZC2", "--html", "--vystup", path)
        page = self.browser.new_page(offline=True, viewport=DESKTOP)
        self.addCleanup(page.close)
        page.set_default_timeout(5000)
        page.goto(path.as_uri())
        left = page.locator('[data-line="26"]')
        right = page.locator('[data-line="29"]')
        self.assertEqual(left.bounding_box()["y"], right.bounding_box()["y"])
        self.assertIn("20 000", left.inner_text())
        self.assertEqual(left.locator('[data-xml="VetaS.m_uroky"] .figures').inner_text(), "10")
        self.assertIn("Kč", page.locator('[data-line="34"]').inner_text())
        page.set_viewport_size({"width": 320, "height": 780})
        self.assertLess(left.bounding_box()["y"], right.bounding_box()["y"])
        self.assertEqual(page.evaluate("document.documentElement.scrollWidth"), 320)
        printed = PdfReader(BytesIO(page.pdf(prefer_css_page_size=True)))
        text = " ".join(sheet.extract_text() for sheet in printed.pages)
        self.assertIn("2500000", "".join(text.split()))
        self.assertIn("305000", "".join(text.split()))
        self.assertNotIn("Další vstup", text)

    def test_linked_cents(self):
        plan = self.folder / "halere.md"
        plan.write_text("""```alenka
verze 1
rok 2026
osoba ja "Já"
    prohlaseniU = a
    dalsiTok.prijato = 1.15
    dalsiTok.zaplaceno = 0
firma a "Firma"
    mzda.ja = 50 000 Kč
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 0 Kč
varianta Dnes
    a.vyplataZisku = 0
varianta Změna z Dnes
    ja.dalsiTok.prijato = 1.05
```
""", encoding="utf-8")
        page = self.visit("halere", plan, "--subjekt", "ja", "--ucel", "tok")
        row = page.locator("#cards article").first.locator("tbody tr").first
        expect(row).to_contain_text("471 241,05")
        expect(row).to_contain_text("−0,10")

    def test_custom_comparison(self):
        page = self.visit()
        base = page.get_by_label("Porovnat výběr s variantou")
        expect(base).to_have_value("0")
        chart = page.locator("#pair-output")
        expect(chart.locator("strong")).to_have_text("První pásmo oproti „Výdajový paušál“ · Zbude o 86 092 Kč více")
        expect(chart.locator(".waterfall")).to_contain_text("+57 960 Kč")
        base.select_option("1")
        expect(chart).to_contain_text("Zbude o 54 196 Kč více")
        expect(page.locator(".hero:visible")).to_contain_text("+86 092 Kč")
        page.locator("input:checked").press("ArrowDown")
        expect(chart).to_contain_text("Zbude o 31 896 Kč více")
        expect(chart).to_contain_text("+836 Kč")
        page.locator("input:checked").press("ArrowDown")
        base.select_option("1")
        expect(chart).to_contain_text("Zbude o 31 896 Kč méně")
        expect(chart.locator(".loss")).to_have_count(3)
        page.evaluate("window.print = () => {}")
        page.get_by_role("button", name="Tisk pro konzultaci").click()
        sheet = PdfReader(BytesIO(page.pdf(prefer_css_page_size=True, print_background=True)))
        self.assertEqual(len(sheet.pages), 1)
        text = " ".join(sheet.pages[0].extract_text().split())
        for part in ("Ke konzultaci", "Skutečné výdaje", "Výdajový paušál", "otevřené otázky", "Zdroje modelu SHA-256"):
            self.assertIn(part, text)
        self.assertNotIn("První pásmo", text)
        page.evaluate("window.dispatchEvent(new Event('afterprint'))")
        expect(page.locator("#brief")).to_be_hidden()

    def test_consultation_privacy(self):
        plan = self.write("""rok 2026
varianta Ukázka
    zamestnani = 600000 zdroj "ZDROJ-NEPOSILAT"
varianta VYNECHANO z Ukázka
    odpocty.dary = ?""")
        page = self.visit("soukroma", plan, "--pripravene", "--ucel", "dan")
        expect(page.locator("main")).to_contain_text("VYNECHANO")
        page.evaluate("window.print = () => {}")
        page.get_by_role("button", name="Tisk pro konzultaci").click()
        shared = self.visit("vyber", plan, "--varianta", "Ukázka", "--ke-sdileni", "--ucel", "dan", script=False)
        self.assertNotIn("VYNECHANO", shared.content())
        self.assertNotIn("ZDROJ-NEPOSILAT", shared.content())
        for report in (page, shared):
            pdf = PdfReader(BytesIO(report.pdf(prefer_css_page_size=True, print_background=True)))
            self.assertEqual(len(pdf.pages), 1)
            text = " ".join(pdf.pages[0].extract_text().split())
            self.assertIn("Ukázka", text)
            self.assertNotIn("VYNECHANO", text)
            self.assertNotIn("ZDROJ-NEPOSILAT", text)
        pair = self.visit("dvojice", OSVC, "--varianta", "První pásmo", "--varianta", "Skutečné výdaje", "--ke-sdileni")
        for size in (DESKTOP, MOBILE, {"width": 320, "height": 640}):
            pair.set_viewport_size(size)
            self.assertEqual(pair.evaluate(LAYOUT), [])
        pdf = PdfReader(BytesIO(pair.pdf(prefer_css_page_size=True, print_background=True)))
        self.assertEqual(len(pdf.pages), 1)
        self.assertIn("+54196", "".join(pdf.pages[0].extract_text().split()))
        self.assertNotIn("Výdajový paušál", pdf.pages[0].extract_text())

    def test_incomplete_pair(self):
        page = self.visit("nezname", ROOT / "doc/vystup.md", "--ucel", "doplatek")
        expect(page.locator("#reference")).to_be_hidden()
        page.locator("input:checked").press("ArrowDown")
        expect(page.locator("#brief")).to_contain_text("mimo srovnání")
        expect(page.locator("#brief")).to_contain_text("Doplatek DPFO nelze určit")
        expect(page.locator("#pair-output")).to_be_empty()

    def test_annual_wage_pair(self):
        """Neuplne castky nejde porovnat s libovolnou variantou, rozdil proti zakladu ale zname."""
        page = self.visit("mzda", self.write("""rok 2026
varianta Dnes
    zamestnani = 600000
varianta Dar z Dnes
    odpocty.dary = 20000
varianta Přesčasy z Dnes
    zamestnani = 660000"""))
        pair, brief = page.locator("#pair-output"), page.locator("#brief")
        for expected, shown in (("Dar oproti „Dnes“ · Odvody −3 000 Kč", "Dar · Odvody neúplné"), ("", "Přesčasy · mimo srovnání")):
            page.locator("input:checked").press("ArrowDown")
            expect(pair).to_have_text(expected)
            expect(brief.locator("h3").first).to_have_text(shown)
        page.locator("input:checked").press("ArrowUp")
        expect(page.locator("#reference option")).to_have_text(["Dnes"])
        expect(brief).to_contain_text("Základ · Dnes · Odvody neúplné")
        expect(brief).to_contain_text("pokud je stejné i pojistné zaměstnance")

    def test_shared_controls(self):
        for name, args in [("osvc", ()), ("pruzkum", SURVEY), ("propojeny", (ROOT / "examples/scenare/dite.md",)),
                           ("vyplaty", PAYOUTS), ("vyklady", (ROOT / "examples/scenare/vyklady.md", "--vyklady", "--ucel", "dan"))]:
            page = self.visit(name, *args, dark=True)
            self.check_controls(page)

    def check_controls(self, page):
        switch = page.get_by_role("button", name="Tmavý režim")
        expect(switch).to_have_attribute("aria-pressed", "true")
        switch.press("Space")
        expect(switch).to_have_attribute("aria-pressed", "false")
        page.keyboard.press("Tab")
        expect(page.get_by_role("button", name="Tisk / PDF")).to_be_focused()
        for dark in (False, True):
            if dark:
                switch.press("Space")
            page.set_viewport_size(DESKTOP)
            self.assertEqual(page.evaluate(CONTRAST), [])
            page.set_viewport_size({"width": 320, "height": 760})
            self.assertEqual(page.evaluate(LAYOUT), [])
            self.assertEqual(page.evaluate("""() => [...document.querySelectorAll('input, button, select')]
                .filter(e => e.getClientRects().length && !e.labels?.length && !e.textContent.trim()
                             && !e.getAttribute('aria-label') && !e.getAttribute('aria-labelledby'))
                .map(e => e.id)"""), [])

    def test_sizes(self):
        code = ('rok 2026\nvarianta "Plán s rezervou na listopad a několik dalších měsíců"\n'
                'zamestnani = 55000000\nvarianta "VelmiDlouhýNázevBezJedinéMezery" '
                'z "Plán s rezervou na listopad a několik dalších měsíců"\nzamestnani = 119000000')
        long_names = self.write(code)
        long_survey = self.write(code + '\nvarianta "Volba s dlouhým názvem, který popisuje celé rozhodnutí" '
                                 'z "Plán s rezervou na listopad a několik dalších měsíců"\nosobni.ztpp = ano\nosobni.mesiceZtpp: 1..12\n'
                                 'prozkoumej "Co se změní" z "Plán s rezervou na listopad a několik dalších měsíců"\n'
                                 'kdyby "VelmiDlouhýNázevBezJedinéMezery"\nvolba "Volba s dlouhým názvem, který popisuje celé rozhodnutí"',
                                 "průzkum.md")
        for name, args in [
                ("osvc", (OSVC,)),
                ("dlouhe", (long_names, "--ucel", "dan")),
                ("doplatek", (PLAN, "--varianta", "Skutečnost", "--ucel", "doplatek")),
                ("odhady", (PLAN, "--pripravene", "--ucel", "odvody")),
                ("pruzkum", SURVEY),
                ("pruzkum-dlouhe", (long_survey, "--pruzkum", "Co se změní", "--ucel", "dan")),
                ("vyplaty", PAYOUTS), ("uroky", (OSVC.with_name("uroky.md"), "--pruzkum", "Rozdělení v rodině")),
                ("varianty", (OSVC.with_name("varianty.md"),))]:
            page = self.visit(name, *args)
            page.evaluate("document.querySelectorAll('details').forEach(el => el.open = true)")
            for width in (320, 390, 730, 731, 768, 850, 851, 1024, 1220):
                with self.subTest(scenario=name, width=width):
                    page.set_viewport_size({"width": width, "height": 844})
                    self.assertEqual(page.evaluate(LAYOUT), [])
                    if name == "osvc":
                        panel = page.locator(".panel").bounding_box()
                        self.assertLess(panel["y"] + panel["height"], 720)

    def test_navigation(self):
        page = self.visit()
        expect(page.locator("tr.chosen")).to_contain_text("První pásmo")
        page.locator("input:checked").press("ArrowDown")
        expect(page.locator("tr.chosen")).to_contain_text("Skutečné výdaje")
        expect(page.locator(".hero:visible")).to_contain_text("335 876")
        expect(page.locator("article:visible")).to_contain_text("−31 896")
        page.get_by_role("link", name="Ukázat podklady").click()
        expect(page.locator("#source-1")).to_have_js_property("open", True)
        expect(page.locator("#source-1 tbody tr").first).to_contain_text("osvc.vydaje")
        page.locator("nav a[href='#overview']").click()
        page.get_by_role("cell", name="390 072", exact=True).first.click()
        expect(page.locator("#result-2")).to_be_visible()
        page.locator("nav a[href='#inputs']").click()
        expect(page.locator("#source-2")).to_have_js_property("open", True)
        expect(page.locator("#source-1")).to_be_hidden()
        page.locator("footer a[href='#top']").click()
        page.wait_for_function("scrollY === 0")

    def test_references(self):
        page = self.visit()
        page.set_viewport_size(MOBILE)
        page.get_by_role("link", name="Použitá ustanovení").click()
        search = page.get_by_role("searchbox")
        search.fill("duchodov")
        expect(page.locator("#laws li:visible").first).to_contain_text(re.compile("důchodov", re.I))
        self.assertGreater(page.locator("#laws li[hidden]").count(), 0)
        search.fill("neexistující-ustanovení")
        expect(page.locator("#laws output")).to_have_text("Žádné shody")
        page.locator("nav a[href='#calculation']").click()
        page.locator("article:visible summary").filter(has_text="Paušální režim").click()
        link = page.locator("article:visible .references a").first
        target = page.locator(link.get_attribute("href"))
        link.click()
        expect(target).to_be_in_viewport()
        expect(search).to_have_value("")
        self.assertGreaterEqual(target.bounding_box()["y"], page.locator("header").bounding_box()["height"])

    def test_proof_search(self):
        page = self.visit()
        page.locator("#proofs summary").click()
        page.get_by_role("searchbox", name="Hledat ve větách").fill("employee_first_tax")
        expect(page.locator("#proofs li:visible")).to_have_count(1)
        expect(page.locator("#proofs li:visible")).to_contain_text("jen čistý model")
        expect(page.locator("#proofs li:visible")).to_contain_text("CzLaw.Zdp.Dpfo.compute")
        expect(page.locator("#proofs p").first).to_contain_text("nemají vlastní důkaz")
        page.set_viewport_size({"width": 320, "height": 640})
        self.assertEqual(page.evaluate(LAYOUT), [])

    def test_theme_and_print(self):
        page = self.visit(dark=True)
        page.set_viewport_size(MOBILE)
        theme = page.get_by_role("button", name="Tmavý režim")
        expect(theme).to_have_attribute("aria-pressed", "true")
        dark = page.locator("body").evaluate("el => getComputedStyle(el).backgroundColor")
        theme.click()
        expect(theme).to_have_attribute("aria-pressed", "false")
        self.assertNotEqual(dark, page.locator("body").evaluate("el => getComputedStyle(el).backgroundColor"))
        theme.click()
        page.locator("input:checked").press("ArrowDown")
        page.locator("nav a[href='#inputs']").click()
        expect(page.locator("#source-1 table")).to_be_visible()
        pdf = PdfReader(BytesIO(page.pdf(prefer_css_page_size=True, print_background=True)))
        self.assertEqual(len(pdf.pages), 1)
        sheet = pdf.pages[0]
        self.assertAlmostEqual(float(sheet.mediabox.width), 595, delta=2)
        self.assertAlmostEqual(float(sheet.mediabox.height), 842, delta=2)
        text = " ".join(sheet.extract_text().split())
        for part in ("První pásmo", "Skutečné výdaje", "Výdajový paušál", "osvc.vydaje"):
            self.assertIn(part, text)
        self.assertIn("31896", text.replace(" ", ""))
        self.assertNotIn("pausalniRezim.pasmo", text)
        self.assertNotIn("Tisk / PDF", text)

    def test_without_script(self):
        page = self.visit(script=False)
        expect(page.locator("#theme")).to_be_hidden()
        expect(page.locator(".panel a")).to_have_count(3)
        page.locator(".panel a[href='#result-1']").click()
        expect(page.locator("#result-1")).to_be_in_viewport()
        expect(page.locator("article:visible")).to_have_count(3)

    def logo_scale(self, page):
        """Stred ikony patri k nazvu, stitek verze zustava na vlastnim radku."""
        name = page.locator(".brand-name")
        icon = name.locator("svg")
        expect(icon).to_be_visible()
        row, box = name.bounding_box(), icon.bounding_box()
        self.assertAlmostEqual(box["y"] + box["height"] / 2, row["y"] + row["height"] / 2, delta=0.5)
        badge = page.locator(".brand .dev")
        if badge.is_visible():
            self.assertGreaterEqual(badge.bounding_box()["y"], row["y"] + row["height"])
        return box["width"] / name.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")

    def test_gallery(self):
        """Kazdou cerstve sestavenou ukazku otevreme, vyzkousime a vratime se na rozcestnik."""
        files = gallery_pages()
        for name, body in files.items():
            (self.root / name).write_text(body, encoding="utf-8")
        page = self.browser.new_page(viewport=DESKTOP, color_scheme="light", offline=True)
        self.addCleanup(page.close)
        page.set_default_timeout(5000)
        errors, requests = [], set()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda request: requests.add(request.url.split("#")[0]))
        index = (self.root / "index.html").as_uri()
        page.goto(index)
        expect(page.locator("nav a")).to_have_count(6)
        development = project_version().endswith("-dev")
        expect(page.locator("header")).to_contain_text(project_version())
        scale = self.logo_scale(page)
        for theme in ("dark", "light"):
            page.emulate_media(color_scheme=theme)
            self.assertEqual(page.evaluate(CONTRAST), [])
            for width in (320, 390, 780, 781, 1220):
                page.set_viewport_size({"width": width, "height": 930})
                expect(page.locator(".brand .dev")).to_be_visible(visible=development)
                self.assertEqual(page.evaluate(LAYOUT), [])
        for name in COMMANDS:
            with self.subTest(page=name):
                page.locator(f'nav a[href="{name}.html"]').click()
                expect(page.locator("body")).to_contain_text("Vzorová data")
                self.assertAlmostEqual(self.logo_scale(page), scale, delta=0.01)
                expect(page.locator("footer .model-id")).to_be_visible()
                self.assertNotIn("Soukromá zpráva", page.title())
                self.previews[("zprava" if name == "osvc" else name) + ".png"] = page.screenshot()
                expect(page.locator(".brand .dev")).to_be_visible(visible=development)
                page.set_viewport_size(MOBILE)
                expect(page.locator(".brand .dev")).to_be_visible(visible=development)
                self.assertAlmostEqual(self.logo_scale(page), scale, delta=0.01)
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), MOBILE["width"])
                if name == "osvc":
                    expect(page.locator(".hero:visible")).to_contain_text("Skutečné výdaje")
                    expect(page.locator("#pair-output")).to_contain_text("Zbude o 31 896 Kč více")
                    page.get_by_role("radio", name="Výdajový paušál").check()
                    expect(page.locator("#pair-output")).to_contain_text("Zbude o 31 896 Kč méně")
                elif name == "pruzkum":
                    page.get_by_label("Nová zakázka", exact=True).check()
                    expect(page.locator("#verdict")).to_contain_text("Druhé pásmo")
                elif name == "rodina":
                    page.locator("#variant").select_option(label="Větší úvazek, dítě Eva")
                    expect(page.locator("#current")).to_have_text("Větší úvazek, dítě Eva")
                elif name == "spolecnik":
                    group = page.get_by_role("radiogroup", name="atelier.vyplataZisku", exact=True)
                    group.get_by_label("500 000", exact=True).check()
                    expect(page.locator("#verdict")).to_contain_text("1 888 524 Kč")
                elif name == "investor":
                    page.locator("summary").first.click()
                    expect(page.locator("details[open]").first).to_contain_text("Se mzdou")
                elif name == "priznani":
                    page.locator('[data-line="37"] a').click()
                    expect(page.locator("#priloha-1")).to_be_in_viewport()
                page.locator('a[href="index.html"]').click()
                expect(page).to_have_url(index)
                page.set_viewport_size(DESKTOP)
        self.assertEqual(errors, [])
        self.assertEqual(requests, {(self.root / name).as_uri() for name in files})

    def test_social_preview(self):
        """Nahled ke sdileni pouziva konecny stav ukazky i pri vypnutych animacich."""
        page = self.browser.new_page(viewport={"width": 1280, "height": 640}, reduced_motion="reduce", offline=True)
        self.addCleanup(page.close)
        demo = (PREVIEWS / "porovnani.svg").read_text(encoding="utf-8")
        identity = asset("report_identity.css")
        page.set_content("""<!doctype html><html lang="cs"><meta charset="utf-8"><style>""" + identity + """
body{margin:0;background:#103e39;color:white;font:500 32px/1.3 system-ui}
header{display:flex;align-items:center;gap:14px;height:140px;padding:0 62px}
.brand{color-scheme:dark;font-size:52px;font-weight:700}
span{margin-left:auto;color:#c4ddd5;letter-spacing:-.025em}
svg{display:block}
</style><header>""" + brand(show_version=False) + "<span>České daně a pojistné v Leanu 4</span></header>" + demo)
        self.assertEqual(page.evaluate("document.getAnimations().length"), 0)
        expect(page.locator("#result")).to_have_css("opacity", "1")
        self.assertEqual(page.evaluate("[document.body.scrollWidth, document.body.scrollHeight]"), [1280, 640])
        self.previews["alenka.png"] = page.screenshot()
        page.emulate_media(reduced_motion="no-preference")
        page.evaluate("""() => {
          for (const animation of document.getAnimations()) {
            animation.pause();
            animation.currentTime = 2400;
          }
        }""")
        expect(page.locator("#command")).to_have_css("width", "0px")
        expect(page.locator("#result")).to_have_css("opacity", "0")
        page.evaluate("document.getAnimations().forEach(animation => animation.finish())")
        expect(page.locator("#result")).to_have_css("opacity", "1")

    def test_terminal_preview(self):
        page = self.browser.new_page(viewport=DESKTOP, offline=True)
        self.addCleanup(page.close)
        output, error = self.tty("spocitej", OSVC, columns=90)
        self.assertFalse(error)
        page.set_content(terminal_page(output))
        self.previews["terminal.png"] = page.locator("main").screenshot()


if __name__ == "__main__":
    write = "--write-previews" in sys.argv
    if write:
        sys.argv.remove("--write-previews")
    result = unittest.main(exit=False).result
    if write and result.wasSuccessful():
        for name, data in ReportTests.previews.items():
            (PREVIEWS / name).write_bytes(data)
            print(f"Obnoven náhled doc/obrazky/{name}")
    sys.exit(not result.wasSuccessful())
