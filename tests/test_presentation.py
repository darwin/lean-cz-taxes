#!/usr/bin/env python3
"""Spolecna prezentace radku a samostatna zprava nad skutecnym vystupem modelu."""

from html.parser import HTMLParser
import json
import re
import subprocess
import unittest

from fixtures.console import OSVC, PLAN, TerminalCase
from fixtures.scenario import spaced
from build_model import sources

from model_cli import MODEL_BIN
from presentation import INDEX, ROWS, calculation, more_or_less, settlement, summary_line
from report_html import appendices, cash_note
from report_sections import Section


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
    def test_report_order(self):
        """Shoda hodnot zachova poradi zadani. Zaklad pro rozdil urcuje dedeni, ne soused v poradi."""
        import report
        path = self.write("""verze 1
rok 2026
varianta "A & <B>"
    zamestnani = 600000
varianta Druhá
    zamestnani = 600000
varianta Změna z Druhá
    zamestnani = 600001
varianta Další z Změna
    zamestnani = 400000""")
        receipt, _, parts = report.build(path, "dan")
        text = report.markdown(receipt["rok"], parts)
        page = report.html(receipt, parts)
        self.assertEqual(re.findall(r"^\d+\. (.*?): ", text, re.M), ["Další", "A & <B>", "Druhá", "Změna"])
        self.assertEqual(re.findall(r'<tr data-index="(\d+)"', page), ["3", "0", "1", "2"])
        self.assertEqual(re.findall(r"vůči „([^“]+)“", page), ["Změna", "Druhá"])
        self.assertIn("A &amp; &lt;B&gt;", page)
        self.assertNotIn("A & <B>", page)

    def test_report_partner_name(self):
        """Jmeno vygenerovane pro druhou osobu muze byt i jmenem samostatne varianty."""
        import report
        base = dict(nazev="A (manzel)", zamestnani=500000)
        joint = dict(nazev="A", osvc=dict(zivnost=500000), spoluprace=dict(podilProcent=30, mesicu=12, manzel={}))
        child = dict(nazev="D", zaklad=base["nazev"], zamestnani=900000)
        path = self.root / "varianty.json"
        expected = "Základ daně podle § 5 · 500 000 Kč → 900 000 Kč"
        partner = "A (manzel) · spolupracující osoba ve variantě A"
        for variants in ([base, joint, child], [joint, base, child], [base, child, joint]):
            with self.subTest(order=[v["nazev"] for v in variants]):
                path.write_text(json.dumps(dict(rok=2026, varianty=variants)), encoding="utf-8")
                receipt, _, parts = report.build(path, "dan")
                text = report.markdown(receipt["rok"], parts)
                page = spaced(report.html(receipt, parts))
                self.assertEqual([v["nazev"] for v in receipt["varianty"]].count(base["nazev"]), 2)
                changes = text.split("## Rozdíly proti základu", 1)[1].split("## ", 1)[0]
                self.assertEqual(changes.strip().splitlines(), [
                    "- D proti variantě A (manzel): daň po bonusu 60 000 Kč", "- " + expected])
                self.assertEqual(page.count(expected), 2)
                self.assertIn("vůči variantě „A (manzel)“", page)
                self.assertIn("1. A (manzel): daň po bonusu 44 160 Kč", text)
                self.assertIn(f"2026 / {partner} Mimo pořadí", text)
                self.assertIn(f">{partner}</a>", page)
                self.assertIn(f"Jak vyšel výsledek <span>· {partner}</span>", page)

    def test_partner_named_like_base(self):
        """Vlastni jmeno muze mit vice spolupracujicich osob i samostatny zaklad."""
        path = self.write("""verze 1
rok 2026
varianta B
    zamestnani = 500000
varianta A
    osvc.zivnost = 500000
    spoluprace = {"podilProcent":30,"mesicu":12,"manzel":{"nazev":"B"}}
varianta D z B
    zamestnani = 900000
varianta C z A
    spoluprace.podilProcent = 20""")
        args = path, "--ucel", "dan"
        first, joint = json.loads(self.cli("porovnej", *args, "--json"))
        self.assertEqual(first["rozdily"], [{"nazev": "D", "danPoBonusu": 60000}])
        self.assertEqual(joint["rozdily"], [])
        detail, _ = self.tty("porovnej", *args, "--detail", NO_COLOR="1", columns=120)
        self.assertIn("Základ daně podle § 5 · 500 000 Kč → 900 000 Kč", detail)
        text = self.cli("zprava", *args)
        label = "B · spolupracující osoba ve variantě"
        self.assertIn(f"{label} C proti variantě {label} A: různé nebo neúplné podklady", text)
        alone = self.cli("zprava", *args, "--varianta", "A")
        self.assertIn("## Mimo pořadí\n\n- A\n- B\n", alone)
        self.assertNotIn(label, alone)
        self.assertIn("jednoznačné názvy osob a variant", self.cli("snimek", "vytvor", *args, error=True))

    def test_partner_label_already_used(self):
        """I cely popisek muze uzivatel zadat jako nazev jine varianty."""
        label = "B · spolupracující osoba ve variantě A"
        path = self.write(f"""rok 2026
varianta A
    osvc.zivnost = 500000
    spoluprace.podilProcent = 30
    spoluprace.mesicu = 12
    spoluprace.manzel.nazev = B
varianta B
    zamestnani = 500000
varianta "{label}"
    zamestnani = 700000""")
        text = self.cli("zprava", path, "--ucel", "dan")
        self.assertIn(f"## Mimo pořadí\n\n- A\n- {label} (2)\n", text)
        self.assertIn(f"2. {label}: daň po bonusu", text)

    def test_report_anchors(self):
        """Prejmenovani oddilu nesmi zmenit odkazy ani zdvojit upozorneni z prehledu."""
        parts = [Section("Upozornění", ["Již v přehledu"], role="scope"),
                 Section("Úpravy", ["Beze změny"], role="corrections"),
                 Section("Důkazy", ["Předpoklad", "Věta"], role="proofs")]
        page = "".join(appendices({"rozsahDukazu": {"a": "Předpoklad"}}, parts))
        self.assertIn('id="corrections"><summary>Úpravy', page)
        self.assertIn('id="proofs"><summary>Důkazy', page)
        self.assertIn('id="find-proof"', page)
        self.assertEqual(page.count("Předpoklad"), 1)
        self.assertNotIn("Již v přehledu", page)

    def test_row_dictionary(self):
        keys = json.loads(subprocess.check_output([MODEL_BIN, "radky"]))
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
        tty, _ = self.tty("porovnej", OSVC, "--detail")
        html = spaced(self.cli("zprava", OSVC, "--html"))
        for text in (tty, html):
            for amount in ("−15 000", "−836", "−16 060", "−31 896"):
                self.assertIn(amount, text)
        page = Page()
        page.feed(html)
        for prefix in ("result-", "source-"):
            self.assertEqual([x for x in page.ids if x.startswith(prefix)], [prefix + i for i in "210"])
        self.assertEqual([x for x in page.links if x.startswith("#result-")],
                         ["#result-2", "#result-1", "#result-0"])
        self.assertIn('aria-sort="descending"', html)
        self.assertIn("Rozdíl vůči variantě „Výdajový paušál“", html)
        self.assertIn('<td class="delta">+31 896</td>', html)
        self.assertIn("Změna odvodů proti variantě Výdajový paušál", html)
        self.assertIn('class="highlight"><th scope="row">Zbude po DPFO a pojistném</th><td>390 072 Kč', html)
        self.assertIn("Paušální zálohy (109 944 Kč) jsou o 16 Kč vyšší", html)

    def test_annual_summary(self):
        output = self.tty("spocitej", OSVC, NO_COLOR="1")[0]
        self.assertIn("390 056 Kč", output)
        self.assertIn("beze změny hodnot", output)
        self.assertIn("podmínek vstupu", output)
        changes = self.tty("porovnej", OSVC, "--detail", NO_COLOR="1", columns=120)[0]
        self.assertIn("zbude o 31 896 Kč více", changes)
        self.assertIn("600 000 Kč → 500 000 Kč", changes)
        limited = self.write("rok 2026\nvarianta A\nzamestnani = 100000\nvarianta B z A\nzamestnani = 200000")
        unknown = self.tty("porovnej", limited, "--ucel", "tok")[0]
        self.assertIn("Nesrovnatelné", unknown)
        self.assertNotIn("po odvodech zbude", unknown)

    def test_remaining_amount(self):
        """Rozdil castky, ktera zbude, uvadime slovem misto znamenka. Ostatni ucely znamenko maji."""
        for delta, text in ((31896, "o 31 896 Kč více"), (-7499, "o 7 499 Kč méně"), (0, "stejně")):
            self.assertEqual(summary_line("B", "A", "tok", delta), f"„B“ oproti „A“ · po odvodech zbude {text}.")
        self.assertEqual(summary_line("B", "A", "odvody", -31896), "„B“ oproti „A“ · odvody −31 896 Kč.")
        self.assertEqual(summary_line("B", "A", "odvody", 0), "„B“ oproti „A“ · odvody se nemění.")
        self.assertEqual(summary_line("B", "A", "tok", None), "")
        with self.assertRaises(TypeError):
            more_or_less(None)
        # Odvody porovnat lze, ale bez prijatych a zaplacenych penez neni znamo, kolik zbude.
        path = self.write("rok 2026\nvarianta A\nosvc.zivnost = 500000\npojistne.zdravotniMinimumMesicu = 12\n"
                          "pojistne.duchodoveHlavniMesicu = 12\nvarianta B z A\nosvc.zivnost = 600000")
        self.assertRegex(self.cli("porovnej", path), r"\n  rozdíl odvodů [\d ]+ Kč, nelze porovnat, kolik zbude\n")

    def test_failed_flat_tax(self):
        """Pri nesplneni § 7a uvedou vsechny vystupy duvod bezneho zdaneni, ne predpoklad splneni podminek."""
        variants = """varianta Pásmo
    osvc.zivnost = 1 500 001
    pausalniRezim.pasmo = 1
varianta "Další příjmy" z Pásmo
    osvc.zivnost = 900 000
    zamestnani = 1
    najem.prijmy = 50 001
"""
        path = self.write("rok 2026\n" + variants)
        start = "Paušální daň se nepoužije, varianta se zdaní běžně. Nesplněné podmínky § 7a – "
        reasons = [start + "příjmy z podnikání nad hranicí pásma.",
                   start + "příjmy ze zaměstnání, příjmy podle § 8 až 10 nad limitem."]
        data = json.loads(self.cli("spocitej", path, "--json", "--souhrn", "--ucel", "dan", "--striktni"))
        self.assertEqual([v["podminky"] for v in data["vysledky"]], [[reason] for reason in reasons])
        notes = data["kontrola"]["upozorneni"]
        self.assertEqual([(n["id"], n["pole"], n["zprava"]) for n in notes],
                         [("pausalni.nesplneno", "pausalniRezim.pasmo", reason) for reason in reasons])
        for args in (("over",), ("spocitej",), ("zprava",), ("zprava", "--html")):
            command, *options = args
            shown = " ".join(self.cli(command, path, "--ucel", "dan", *options).split())
            for reason in reasons:
                self.assertIn(reason, shown)
            self.assertNotIn("předpokládá splnění", shown)
        self.assertIn(">zdaněno běžně</small>", shown)
        screen = self.tty("spocitej", path, "--ucel", "dan", NO_COLOR="1", columns=120)[0]
        self.assertIn("Další příjmy · Zdaněno běžně", screen)
        # Vyber ke sdileni duvod neprozradi.
        shared = self.cli("zprava", path, "--ke-sdileni", "--varianta", "Pásmo", "--ucel", "dan")
        self.assertIn("Zdaněno běžně · Podmínky paušální daně nejsou splněné, výsledek je zdaněný běžně.", shared)
        self.assertNotIn("hranicí pásma", shared)
        for amount, message in (("1 000 001", start + "příjmy z podnikání nad limitem."),
                                ("1 000 000", "Paušální režim předpokládá splnění podmínek vstupu")):
            earlier = self.write("rok 2022\n" + variants.partition("varianta \"")[0].replace("1 500 001", amount))
            self.assertIn(message, self.cli("over", earlier))

    def test_paid_cash_across_views(self):
        summary = json.loads(self.cli("spocitej", OSVC, "--json", "--souhrn"))["vysledky"][-1]
        note = summary["priRadneUhrade"]
        first, second = json.loads(self.cli("porovnej", OSVC, "--json"))
        self.assertEqual(first["upozorneni"], [])
        months, *others = second["upozorneni"]
        self.assertEqual(months["id"], "pausalni.mesicu")
        self.assertEqual([n["zprava"] for n in others], [*summary["podminky"], note])
        html = self.cli("zprava", OSVC, "--html")
        # Nad vysledkem by podminky rezimu odsunuly castku z obrazovky telefonu.
        self.assertNotIn('<aside class="notice">', html)
        self.assertIn(months["zprava"], html.partition('<article id="result-2"')[2].partition("</article>")[0])
        for result in (self.tty("porovnej", OSVC, NO_COLOR="1", columns=48)[0],
                       self.cli("porovnej", OSVC, "--plain"), self.cli("spocitej", OSVC, "--plain"),
                       self.cli("zprava", OSVC), html):
            self.assertIn(note, " ".join(result.split()))
        self.assertNotIn(note, self.cli("porovnej", OSVC, "--ucel", "dan"))
        self.assertIn("Po úhradě záloh zbude 390 056 Kč (o 16 Kč méně).", spaced(html))
        survey = self.cli("spocitej", OSVC.with_name("pruzkum.md"), "--pruzkum", "Co mě letos čeká")
        self.assertIn("Paušální zálohy", survey)

    def test_linked_cash(self):
        path = self.write("""rok 2026
osoba jan Jan
varianta Plán
    jan.osvc.zivnost = 1500000
    jan.pausalniRezim.pasmo = 1
    jan.tok.prijato = 1500000
    jan.tok.zaplaceno = 1000000
varianta Více z Plán
    jan.tok.zaplaceno = 990000""")
        output = self.cli("porovnej", path)
        self.assertIn("390 056 Kč", output)
        self.assertIn("400 056 Kč", output)
        pair, = json.loads(self.cli("porovnej", path, "--json"))
        self.assertEqual([(n["nazev"], n["subjekt"]) for n in pair["upozorneni"] if n["id"] == "pausalni.uhrada"],
                         [("Plán", "jan"), ("Více", "jan")])
        self.assertNotIn("Paušální zálohy", self.cli("spocitej", path, "--ucel", "dan"))

    def test_shared_notices(self):
        """Upozorneni spolecne vsem variantam vypise text i terminal jednou a bez vyctu jmen."""
        both = "rok 2026\nvarianta A\n    zamestnani = 600 000\nvarianta B z A\n    zamestnani = 650 000\n"
        for code, text, screen in ((both, ["všechny varianty"], "zamestnani · Roční mzda"),
                                   (both + "varianta C z A\n    odeber zamestnani\n", ["A", "B"], "A, B · zamestnani · Roční mzda")):
            path = self.write(code)
            lines = [line for line in self.cli("over", path, "--ucel", "odvody").splitlines() if "mzda.pojistne" in line]
            self.assertEqual([line.partition(" Neúplné · ")[0] for line in lines], ["- 2026 / " + name for name in text])
            shown = self.tty("over", path, "--ucel", "odvody", NO_COLOR="1", columns=200)[0]
            self.assertRegex(shown, r"(?m)^Omezení +" + screen)
        plan = "\n".join(["rok 2026", "osoba jan Jan", "varianta Plán", "    jan.osvc.zivnost = 900 000",
                          "    jan.pausalniRezim.pasmo = 1", "varianta Více z Plán", "    jan.osvc.zivnost = 950 000"])
        shown = [line for line in self.cli("spocitej", self.write(plan)).splitlines() if "splnění podmínek vstupu" in line]
        self.assertEqual([line.partition(" · ")[0] for line in shown], ["všechny varianty"])

    def test_private_report(self):
        for suffix, args in [("html", ("--html",)), ("md", ())]:
            path = self.root / ("zpráva." + suffix)
            call = ("zprava", OSVC, *args, "--vystup", path)
            self.assertIn("uložena", self.cli(*call))
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(path.read_text(encoding="utf-8"), self.cli("zprava", OSVC, *args))
            path.write_text("Původní", encoding="utf-8")
            self.assertIn("existuje", self.cli(*call, error=True))
            self.assertEqual(path.read_text(encoding="utf-8"), "Původní")
        missing = self.root / "bez-výsledku.md"
        self.cli("zprava", OSVC, "--ucel", "doplatek", "--striktni", "--vystup", missing, error=True)
        self.assertFalse(missing.exists())

    def test_consultation_contains_only_selected_data(self):
        source = self.write("""rok 2026
varianta NEPOSILAT
    zamestnani = ~614321 zdroj "ZDROJ-NEPOSILAT"
varianta Výběr z NEPOSILAT
    odpocty.dary = 15000
varianta "JINÁ VARIANTA"
    zamestnani = 912345
varianta Čekám
    zamestnani = ?""", "SOUKROMY-SOUBOR.md")
        for flags in ([], ["--html"]):
            output = self.cli("zprava", source, "--ke-sdileni", "--varianta", "Výběr", "--ucel", "dan", *flags)
            for secret in ("NEPOSILAT", "SOUKROMY-SOUBOR", "JINÁ VARIANTA", "Čekám", "614321", "912345",
                           "zamestnani", "odpocty.dary", str(self.root), "data-plans", "<script"):
                self.assertNotIn(secret, "".join(output.split()) if secret.isdigit() else output)
            # Dekorativni znacka ma aria-hidden. Skryta pole ani oddily sem nepatri.
            self.assertNotIn("hidden", output.replace('aria-hidden="true"', ""))
            if flags:
                self.assertIn(sources(), output)
            self.assertIn("Výběr", output)
            self.assertIn("Odhad", output)
            self.assertIn("alenka-model SHA-256", output)
        path = self.root / "konzultace.html"
        self.cli("zprava", source, "--ke-sdileni", "--varianta", "Výběr", "--ucel", "dan", "--html", "--vystup", path)
        self.assertEqual(path.read_text(encoding="utf-8"), output)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertIn("Chybí", self.tty("zprava", source, "--ke-sdileni", "--varianta", "Čekám",
                                       stderr=True, status=1)[0])

    def test_consultation_comparison(self):
        args = ("zprava", OSVC, "--ke-sdileni", "--varianta", "První pásmo", "--varianta", "Skutečné výdaje")
        page = spaced(self.cli(*args, "--html"))
        self.assertLess(page.index("První pásmo"), page.index("Skutečné výdaje"))
        self.assertIn("+54 196 Kč", page)
        self.assertIn("390 056 Kč", page)
        self.assertNotIn("Výdajový paušál", page)
        parsed = Page()
        parsed.feed(page)
        self.assertEqual(parsed.links, [])
        self.assertTrue(set(parsed.tags).isdisjoint({"script", "details", "input", "img", "iframe"}))
        self.assertIn("−54 196 Kč", self.cli(*args[:3], *args[5:], *args[3:5]))
        for options in [(), ("--varianta", "A", "--varianta", "A"), ("--varianta", "A", "--vyklady"),
                        ("--varianta", "A", "--varianta", "B", "--varianta", "C")]:
            error, _ = self.tty("zprava", OSVC, "--ke-sdileni", *options, stderr=True, status=2)
            self.assertIn("--ke-sdileni", error)
        output = self.cli(*args, "--ucel", "doplatek")
        self.assertIn("Neúplné", output)
        self.assertIn("nelze pro zvolený účel porovnat", output)
        self.assertNotIn("Změna salda", output)
        self.cli(*args, "--ucel", "doplatek", "--striktni", error=True)

    def test_annual_wage_pair(self):
        """Z rocni mzdy zname jen rozdil odvodu. Kde ho ukazeme, stoji i jeho podminka a castky zustavaji neuplne."""
        path = self.write("""rok 2026
varianta "Bez faktury"
    zamestnani = 600 000 Kč
    osvc.zivnost = 680 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 500 000 Kč
    pojistne.zdravotniMinimumMesicu = 0
    pojistne.duchodoveVedlejsiMesicu = 12
varianta "S fakturou" z "Bez faktury"
    osvc.skutecneVydaje += 100 000 Kč""")
        condition = "pokud je stejné i pojistné zaměstnance."
        screen = self.tty("porovnej", path, "--detail", "--striktni", NO_COLOR="1", columns=140)[0]
        self.assertIn(condition, screen)
        self.assertIn("„S fakturou“ oproti „Bez faktury“ · odvody −50 658 Kč.", screen)
        self.assertRegex(screen, r"Odvody +— +— +−50 658")
        self.assertRegex(self.tty("spocitej", path, NO_COLOR="1", columns=140)[0], r"S fakturou · Neúplné +71 160 +5 400 +0 +—")
        for purpose in ("odvody", "dan"):
            detail = self.tty("spocitej", path, "--ucel", purpose, "--detail", NO_COLOR="1", columns=140)[0]
            self.assertRegex(detail, r"Rozdíl odvodů v Kč +−50 658\nZbude +—\nPředpoklad .*" + re.escape(condition))
            page = spaced(self.cli("zprava", path, "--ucel", purpose, "--html"))
            changes, = re.findall(r"Změna odvodů proti variantě Bez faktury.*?</details>", page, re.S)
            self.assertIn("−50 658", changes)
            self.assertIn(condition, changes)
            for text in (detail, page):
                self.assertNotIn("127 218", text)
        self.assertIn("proti variantě Bez faktury: odvody -50 658 Kč", self.cli("zprava", path))
        chosen = ("--varianta", "S fakturou", "--varianta", "Bez faktury")
        self.assertIn("· −50 658 Kč. Platí, " + condition, self.cli("zprava", path, "--ke-sdileni", *chosen))

    def test_consultation_subject(self):
        plan = OSVC.with_name("spolecnik.md")
        args = ("zprava", plan, "--ke-sdileni", "--varianta", "Současný stav", "--html")
        self.assertIn("--subjekt", self.cli(*args, error=True))
        self.assertIn("--subjekt", self.cli(*args, "--subjekt", "jan", "--subjekt", "atelier", error=True))
        page = spaced(self.cli(*args, "--subjekt", "jan"))
        self.assertIn("823 560 Kč", page)
        for secret in ("Ateliér", "Dílna", "Jan", "atelier", "Modelový stát", "2 400 000"):
            self.assertNotIn(secret, page)
        page = self.cli("zprava", OSVC.with_name("vyklady.md"), "--ke-sdileni", "--varianta", "Stejné obchody",
                        "--ucel", "dan", "--html")
        self.assertIn("derivatives.grouping.joint", page)
        self.assertNotIn("Pro porovnání", page)
        self.assertNotIn("Obchody s podkladem", page)
        path = self.write('rok 2026\nvarianta "<img src=x>"\n    zamestnani = 600000')
        for flags in ([], ["--html"]):
            output = self.cli("zprava", path, "--ke-sdileni", "--varianta", "<img src=x>", "--ucel", "dan", *flags)
            self.assertNotIn("<img", output)

    def test_errors_leave_origins_in_private_files(self):
        marker = "POZNÁMKA-K-DARU"
        path = self.write(f'rok 2026\nvarianta Práce\n    zamestnani = 600000\nvarianta Dar z Práce\n'
                          f'    odpocty.dary = ? zdroj "{marker}"')
        self.assertIn(marker, self.cli("otazky", path, "--json"))
        for error in (self.cli("over", path, error=True), self.cli("over", path, "--json", error=True),
                      self.cli("over", path, "--pripravene", "--striktni", "--json", error=True),
                      self.tty("over", path, stderr=True, status=1)[0]):
            self.assertNotIn(marker, error)
            self.assertIn("odpocty.dary", error)

    def test_paid_cash_requires_matching_balances(self):
        record = {"castky": {"odvody": 100, "tokPoOdvodech": 200}, "radky": {
            "pausalni: uhrn zaloh § 38lk": 98, "pausalni: rozdil rocniho modelu proti zaloham": 2,
            "penezni tok pri radne uhrade stejneho pasma": 202}}
        self.assertIn("o 2 Kč nižší", spaced(cash_note(record)))
        record["castky"]["tokPoOdvodech"] = 199
        self.assertEqual(cash_note(record), "")
        record["castky"]["tokPoOdvodech"] = 200
        record["castky"]["odvody"] = 101
        self.assertEqual(cash_note(record), "")

    def test_result_status(self):
        future = self.write("rok 2027\nvarianta Plán\n    osvc.zivnost = ~279339")
        for path, labels in [(future, ["Odhad", "Neověřená korekce"]), (OSVC.with_name("vyklady.md"), ["Výklad"])]:
            args = (path, "--ucel", "dan", "--striktni")
            check = self.cli("over", *args)
            self.assertIn("rozsah údajů", check)
            table = self.tty("spocitej", *args, columns=120, NO_COLOR="1")[0].split("\n\n")[1]
            card = self.cli("zprava", *args, "--html").split('<div class="lead">')[1].split("</h2>")[0]
            for label in labels:
                self.assertIn(label, check)
                self.assertIn(label, table)
                self.assertIn(">" + label.lower() + "</small>", card)
        incomplete = self.write("rok 2026\nvarianta Práce\n    zamestnani = 600000")
        self.assertIn("Práce · Neúplné", self.tty("spocitej", incomplete, NO_COLOR="1")[0])
        self.assertIn("Neúplné", self.cli("over", incomplete))
        self.assertNotIn("Neúplné", self.cli("over", incomplete, "--ucel", "dan"))

    def test_estimates_and_chained_bases(self):
        html = self.cli("zprava", PLAN, "--pripravene", "--ucel", "odvody", "--html")
        self.assertIn("Odhadované vstupy (3 varianty)", html)
        self.assertIn("vynecháno zadání „Čekám na dar“", html)
        self.assertIn('aria-sort="ascending"', html)
        self.assertIn('−5 302<small>vůči „Po narození“</small>', html)
        self.assertIn('−7 602<small>vůči „Se zakázkou“</small>', html)
        self.assertIn("rozdíl je odhad", html)
        self.assertEqual(html.count('class="delta"'), 4)
        source = html.split('id="source-3"', 1)[1].split('</details>', 1)[0]
        self.assertLess(source.index("osvc.zivnost"), source.index("osvc.vydaje"))
        # Cislo se na konci radku nesmi rozdelit.
        self.assertIn("1\u00a0350\u00a0000 → 1\u00a0320\u00a0000", source)

    def test_open_credit_is_not_a_question_mark(self):
        path = self.write("""rok 2026
varianta Potvrzeno
    zamestnani = 600000
varianta Výpis z Potvrzeno
    kapital.ostatni = 10000
    zapocetZahranicniDane:
        - stat = A
          prijem = 10000
          danPresne = 1000,40
          sazbaSmlouvy = 12""")
        args = (path, "--ucel", "dan", "--pripravene")
        error, _ = self.tty("over", path, "--no-color", stderr=True, status=1)
        self.assertIn("vyklady", error)
        self.assertNotIn("otazníku", error)
        for output in (self.cli("over", *args), self.tty("over", *args, "--no-color", columns=120)[0],
                       self.cli("zprava", *args, "--html")):
            self.assertIn("Výpis", output)
            self.assertIn("celé Kč", output)
            self.assertIn("zapocetZahranicniDane[0].danPresne", output)

    def test_settlement_report(self):
        args = (PLAN, "--varianta", "Skutečnost", "--ucel", "doplatek")
        tty, _ = self.tty("spocitej", *args, columns=48)
        html = spaced(self.cli("zprava", *args, "--html"))
        for text in (tty, html):
            for word in ("Roční daň po bonusu", "33 783 Kč", "−28 200 Kč", "Zbývá doplatit", "= 5 583 Kč"):
                self.assertIn(word, text)
        for word in ("Dohoda rodičů", "2026-07-20", "TaxPayments.balance", "@page", "prefers-color-scheme"):
            self.assertIn(word, html)
        page = Page()
        page.feed(html)
        self.assertTrue(any(link.startswith("#rule-") for link in page.links))
        self.assertIn('type="search"', html)
        self.assertNotIn('class="comparison"', html)
        self.assertTrue(all(link[1:] in page.ids for link in page.links))
        self.assertNotIn(str(PLAN.parent), html)

    def test_html_is_local(self):
        path = self.write('rok 2026\nvarianta "<img src=x>"\n'
                          'zamestnani = ~440000 zdroj "</script><iframe>"\n'
                          'varianta "Čekám" z "<img src=x>"\nodpocty.dary = ?')
        html = self.cli("zprava", path, "--html", "--pripravene", "--ucel", "dan")
        page = Page()
        page.feed(html)
        self.assertEqual(page.tags.count("script"), 1)
        self.assertNotIn("img", page.tags)
        self.assertNotIn("iframe", page.tags)
        self.assertIn("Soukromá zpráva", html)
        self.assertIn("skryté podklady", html)
        self.assertEqual(len(page.ids), len(set(page.ids)))
        self.assertTrue(all(link.startswith("#") and link[1:] in page.ids for link in page.links))
        self.assertIn("&lt;img src=x&gt;", html)
        self.assertLess(html.index("vynecháno"), html.index('<div class="hero"'))
        self.assertIn("Vstupní údaj je odhad", html)
        self.assertIn("Roční mzda nezahrnuje výpočet pojistného zaměstnance", html)
        self.assertEqual(html, self.cli("zprava", path, "--html", "--pripravene", "--ucel", "dan"))


if __name__ == "__main__":
    unittest.main()
