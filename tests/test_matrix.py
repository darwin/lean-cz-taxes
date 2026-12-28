#!/usr/bin/env python3
"""Pruzkum celych variant. Kombinace musi vyjit stejne jako rucne slozena varianta a odporujici si varianty nesmi projit."""

from decimal import Decimal
from itertools import combinations, product
import json
import random
import re
import unittest

from fixtures.console import COLOR, TerminalCase
from fixtures.markdown import blocks
from fixtures.scenario import EXAMPLES

from matrix_decision import decide, rank
from matrix_html import losses
from matrix_json import survey_data
from matrix_report import findings, verdict
from matrix_results import Outcome
from matrix_table import LONG, SHORT, layout, listing
from model_cli import run_model
from scenario_matrix import value_text
from scenario_reader import ScenarioError
from scenarios import compile_document

EXAMPLE = EXAMPLES / "pruzkum.md"
SURVEY = "Co mě letos čeká"
BASE = """verze 1
rok 2026
varianta A
    osvc.zivnost = 1 000 000
    osvc.vydaje = pausal
    osvc.skutecneVydaje = 500 000
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 6
    tok.prijato = 1 000 000
    tok.zaplaceno = 500 000
"""
LINKED = """verze 1
rok 2026
osoba jan Jan
    prohlaseniU = dilna
firma dilna Dílna
    ucast.jan.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000
    starsiZisk = 500 000
varianta A
    dilna.mzda.jan = 40 000
    dilna.vyplataZisku = 0
"""


def scenario(base, variants, *survey, start="A"):
    """Varianty podle jmena a zakladu, za nimi pruzkum P."""
    text = base + "".join(f"varianta {title}\n" + "".join(f"    {line}\n" for line in lines) for title, lines in variants.items())
    return text + f"prozkoumej P z {start}\n" + "".join(f"    {line}\n" for line in survey)


def example_code():
    code, = (body for _, lang, body in blocks(EXAMPLE.read_text(encoding="utf-8")) if lang == "alenka")
    return code


class MatrixCase(TerminalCase):
    def matrix(self, path, survey="P", *args):
        """Kombinace z JSON podle zapnutych variant."""
        data = json.loads(self.cli("spocitej", path, "--pruzkum", survey, "--json", "--souhrn", *args))
        return data["matice"], {(*row["kdyby"], *row["volba"]): row for row in data["matice"]["kombinace"]}

    def issue(self, code, **options):
        """Prvni chyba zapisu a jeji misto v bloku scenare."""
        with self.assertRaises(ScenarioError) as caught:
            self.compiled(code, **options)
        first = caught.exception.issues[0]
        return first["zprava"], code.splitlines()[first["radek"] - 4].strip(), first["sloupec"]

    def pasted(self, code, headers):
        """Tyz scenar, do ktereho uzivatel pred pruzkum vlozil nabidnute hlavicky."""
        before, survey = code.split("prozkoumej ", 1)
        return before + "\n".join(headers) + "\nprozkoumej " + survey


class CombinationTests(MatrixCase):
    def test_example(self):
        """Tabulka z dokumentace. Podle zakazky se rozhoduje mezi dvema pasmy, na cene materialu volba nezavisi."""
        found, rows = self.matrix(EXAMPLE, SURVEY)
        order, material = "Nová zakázka", "Dražší materiál"
        choices = [(), ("Skutečné výdaje",), ("První pásmo",), ("Druhé pásmo",)]
        for situation, values, best in (((), (417240, 403980, 490072, 399064), 2), ((material,), (267240, 301406, 340072, 249064), 2),
                                        ((order,), (588856, 528360, 588856, 599064), 3), ((order, material), (438856, 435075, 438856, 449064), 3)):
            cells = [rows[situation + choice] for choice in choices]
            self.assertEqual([cell["hodnota"] for cell in cells], list(values))
            self.assertEqual([cell["nejlepsi"] for cell in cells], [i == best for i in range(4)])
        self.assertEqual([(row["volba"], row["hodnota"]) for row in found["nejvyssiZtrata"]],
                         [(list(choice), loss) for choice, loss in zip(choices, (72832, 86092, 10208, 91008))])
        self.assertEqual((found["ucel"], found["zaklad"], found["rozhoduje"]), ("tok", "Výdajový paušál", [[order]]))
        self.assertEqual(found["rozhodnuti"], [dict(kdyby=[], volba=[["První pásmo"]]), dict(kdyby=[order], volba=[["Druhé pásmo"]])])
        self.assertEqual(rows[order, "Druhé pásmo"]["hlavicka"],
                         'varianta "Nová zakázka + Druhé pásmo" z "Výdajový paušál" + "Nová zakázka" + "Druhé pásmo"')
        self.assertEqual({item["zmena"]: (item["sama"], item["nejmene"]["hodnota"], item["nejvice"]["hodnota"]) for item in found["prispevky"]}, {
            order: (171616, 98784, 200000), material: (-150000, -150000, -93285), "Skutečné výdaje": (-13260, -60496, 34166),
            "První pásmo": (72832, 0, 72832), "Druhé pásmo": (-18176, -18176, 10208)})
        self.assertEqual(found["prispevky"][1]["nejvice"]["spolu"], [order, "Skutečné výdaje"])

    def test_same_numbers(self):
        """Kombinace ma tytez castky, radky i rozdily jako vlozena hlavicka nebo stejnojmenna varianta scenare."""
        code = example_code()
        variants = lambda *args: {v["nazev"]: v for v in json.loads(self.cli("spocitej", *args, "--json"))["varianty"]}
        found = variants(EXAMPLE, "--pruzkum", SURVEY)
        headers = [row["hlavicka"] for row in self.matrix(EXAMPLE, SURVEY)[1].values() if "hlavicka" in row]
        self.assertEqual((len(found), len(headers)), (16, 10))
        by_hand = variants(self.write(self.pasted(code, headers)))
        self.assertEqual(found, by_hand)
        # Vlozene hlavicky pruzkum pozna a znovu je nenabizi. Varianta s vlastnim radkem uz je jina.
        code = self.pasted(code, headers).replace(headers[-1], headers[-1] + "\n    osvc.zivnost = 5")
        self.assertEqual(variants(self.write(code), "--pruzkum", SURVEY), {
            name + " (2)" if headers[-1].startswith(f'varianta "{name}"') else name: dict(v, nazev=v["nazev"] + (
                " (2)" if headers[-1].startswith(f'varianta "{name}"') else "")) for name, v in found.items()})
        again = [row["hlavicka"] for row in self.matrix(self.write(code), SURVEY)[1].values() if "hlavicka" in row]
        self.assertEqual(again, [headers[-1].replace('" z ', ' (2)" z ', 1)])

    def test_random(self):
        """Nahodne varianty a pruzkumy proti rucne slozenym variantam. Chybou skonci prave ty, ktere by neslo slozit."""
        generator = random.Random(68)
        lines = ("osvc.zivnost += 200 000", "osvc.zivnost -= 50 000", "osvc.zivnost = 900 000", "osvc.zivnost += 5 %", "odeber osvc.vydaje",
                 "osvc.vydaje = skutecne", "tok.prijato += 1 000", "odeber tok", "osobni.mesiceZtpp +: 9", "osobni.mesiceZtpp -: 2",
                 "tok.zaplaceno += 1 000", "tok.zaplaceno -= 500", "osvc.skutecneVydaje += 7", "osobni.mesiceZtpp: 1 2 3")
        base = BASE + "    osobni.ztpp = ano\n    osobni.mesiceZtpp: 1..4\n"
        outcomes = []
        for _ in range(40):
            parents, variants = {"A": ()}, {}
            for name in "BCDEF"[:generator.randint(2, 5)]:
                parent = generator.choice([*parents]) if generator.random() < 0.4 else "A"
                # Dva zapisy jedne varianty nesmeji zasahnout totez misto, proto z kazde skupiny nejvys jeden.
                own = {line.removeprefix("odeber ").split(".")[0]: line for line in generator.sample(lines, generator.randint(1, 3))}
                variants[f"{name} z {parent}"] = own.values()
                parents[name] = (*parents[parent], parent)
            layers = {name: {*above, name} for name, above in parents.items()}
            start = generator.choice([*parents]) if generator.random() < 0.3 else "A"
            options = [name for name in parents if name not in layers[start]]
            generator.shuffle(options)
            axes = []
            for name in options[:4]:
                if axes and generator.random() < 0.3:
                    axes[-1][1].append(name)
                else:
                    axes.append((generator.choice(("kdyby", "volba")), [name]))
            if not axes:
                continue
            code = scenario(base, variants, *(f"{word} " + " nebo ".join(names) for word, names in axes), start=start)
            combined = {}
            for picks in product(*((None, *names) for _, names in axes)):
                active = set().union(*(layers[pick] for pick in picks if pick)) - layers[start]
                if all(set(names) & active <= (layers[pick] if pick else set()) for pick, (_, names) in zip(picks, axes)):
                    combined[picks] = [name for name in parents if name in active]
            hand = "".join(f'varianta "{i}" z {" + ".join([start, *added])}\n' for i, added in enumerate(combined.values()))
            with self.subTest(code=code):
                try:
                    expected = run_model({"varianty": self.compiled(self.pasted(code, [hand])).data["varianty"]}, "rozbal")[-len(combined):]
                except ScenarioError as error:
                    if not any("nelze spojit, " in issue["zprava"] for issue in error.issues):
                        # Varianta je neplatna sama o sobe, treba meni pole, ktere jeji zaklad odebral.
                        with self.assertRaises(ScenarioError):
                            self.compiled(code.partition("prozkoumej ")[0])
                        continue
                    with self.assertRaises(ScenarioError) as caught:
                        self.compiled(code)
                    self.assertTrue(all("nelze v průzkumu spojit, " in issue["zprava"] for issue in caught.exception.issues), caught.exception)
                    outcomes.append("stret")
                    continue
                document = self.compiled(code, survey="P")
                found = {v["nazev"]: v for v in run_model({"varianty": document.data["varianty"]}, "rozbal")}
                self.assertEqual([cell.picks for cell in document.matrix.cells],
                                 [tuple(None if pick is None else names.index(pick) for pick, (_, names) in zip(picks, axes)) for picks in combined])
                for cell, by_hand in zip(document.matrix.cells, expected):
                    name = cell.section.name if cell.section else start
                    self.assertEqual({**found[name], "nazev": ""}, {**by_hand, "nazev": ""})
                outcomes.append("shoda")
        self.assertGreater(min(outcomes.count(kind) for kind in ("stret", "shoda")), 8, outcomes)

    def test_inadmissible(self):
        """Kombinace, kterou model odmitne nebo ktera nesplni meze pole, zustane s duvodem a ostatni se spocitaji."""
        variants = {"Déle z A": ["pojistne.duchodoveHlavniMesicu += 6"], "Vedlejší z A": ["pojistne.duchodoveVedlejsiMesicu = 6"],
                    "Zakázka z A": ["osvc.zivnost, tok.prijato += 100 000"], "Výpadek z A": ["osvc.zivnost, tok.prijato -= 700 000"],
                    "Konec z A": ["osvc.zivnost, tok.prijato -= 600 000"]}
        path = self.write(scenario(BASE, variants, 'kdyby "Zakázka", "Déle"', "volba Vedlejší"))
        _, rows = self.matrix(path)
        self.assertEqual({key for key, row in rows.items() if "chyba" in row}, {("Déle", "Vedlejší"), ("Zakázka", "Déle", "Vedlejší")})
        refused = rows["Déle", "Vedlejší"]
        self.assertEqual((refused["nazev"], refused["chyba"]), (
            "Déle + Vedlejší", "pojistne: součet měsíců výkonu hlavní a vedlejší činnosti přesahuje 12"))
        self.assertNotIn("hodnota", refused)
        shown = self.cli("spocitej", path, "--pruzkum", "P")
        self.assertRegex(shown, r"\nDéle +[\d ]+ \* +nelze\nZakázka +[\d ]+")
        # Duvod plati bez ohledu na zakazku, staci ho uvest jednou.
        self.assertIn("\nNelze  Déle + Vedlejší · pojistne · součet měsíců výkonu hlavní a vedlejší činnosti přesahuje 12\n", shown)
        self.assertEqual(shown.count("Nelze"), 1)
        checked = self.cli("over", path, "--pruzkum", "P")
        self.assertIn("V pořádku.  P, rok 2026, počet kombinací 8, nepřípustných 2.  ·  Kolik zbude\n\nNelze  Déle + Vedlejší · ", checked)
        for command in ("porovnej", "ukaz", "preloz"):
            self.assertNotIn("Déle + Vedlejší", self.cli(command, path, "--pruzkum", "P"))
        report = self.cli("zprava", path, "--pruzkum", "P")
        self.assertIn("\n| Déle | **366 936** | nelze |\n", report)
        self.assertIn("\n- Nelze · Déle + Vedlejší · pojistne · součet měsíců výkonu hlavní a vedlejší činnosti přesahuje 12\n", report)
        self.assertEqual(report.count("Déle + Vedlejší"), 1)

        found, rows = self.matrix(self.write(scenario(BASE, variants, "kdyby Výpadek, Konec, Zakázka", "volba Vedlejší")))
        self.assertEqual({key: row["chyba"] for key, row in rows.items() if "chyba" in row}, {
            (*key, *choice): f"{field}: z 1 000 000 vychází po změně {after}. Nejmenší přípustná hodnota je 0."
            for key, after in ((("Výpadek", "Konec"), "-300 000"), (("Výpadek", "Konec", "Zakázka"), "-200 000"))
            for choice in ((), ("Vedlejší",)) for field in ("osvc.zivnost",)} | {
            key: row["chyba"] for key, row in rows.items() if "tok.prijato" in row.get("chyba", "")})
        # Situace bez jedine pripustne volby nenastane, na vysledek ostatnich nema vliv.
        self.assertTrue(all(row["hodnota"] is not None for row in found["nejvyssiZtrata"]))

    def test_own_errors(self):
        """Chyba zakladu nebo samotne varianty patri k jejimu zapisu a pruzkum zastavi."""
        variants = {"Déle z A": ["pojistne.duchodoveHlavniMesicu = 12", "pojistne.duchodoveVedlejsiMesicu = 1"], "Zakázka z A": ["osvc.zivnost += 5"]}
        code = scenario(BASE, variants, "kdyby Déle, Zakázka")
        message, line, _, field = self.problem(code, "--pruzkum", "P")
        self.assertEqual((message, line), ("součet měsíců výkonu hlavní a vedlejší činnosti přesahuje 12", "varianta Déle z A"))
        self.assertIn("pojistne", field)
        broken = scenario(BASE.replace("HlavniMesicu = 6", "HlavniMesicu = 6\n    pojistne.duchodoveVedlejsiMesicu = 7"), variants, "kdyby Zakázka")
        self.assertEqual(self.problem(broken, "--pruzkum", "P")[:2],
                         ("součet měsíců výkonu hlavní a vedlejší činnosti přesahuje 12", "varianta A"))
        # Jen nabidnuta kombinace dvou platnych variant chybou celeho pruzkumu neni.
        self.cli("over", self.write(scenario(BASE, dict(variants, **{"Jinak z Déle": ["pojistne.duchodoveVedlejsiMesicu = 0"]}),
                                             "kdyby Zakázka")), "--pruzkum", "P")

    def test_dependent(self):
        """Varianta z jine moznosti se zkousi jen spolecne s ni. Ve stejne otazce ji nahradi."""
        variants = {"B z A": ["osvc.zivnost += 100 000"], "C z B": ["osvc.zivnost += 50 000"], "D z A": ["osvc.vydaje = skutecne"]}
        path = self.write(scenario(BASE, variants, "kdyby B, C", "volba D"))
        _, rows = self.matrix(path)
        self.assertEqual(list(rows), [(), ("D",), ("B",), ("B", "D"), ("B", "C"), ("B", "C", "D")])
        self.assertEqual([row["nazev"] for row in rows.values()], ["A", "D", "B", "B + D", "C", "B + C + D"])
        self.assertIn("\n„C“ vychází z varianty „B“, zkouší se proto jen s ní.\n", self.cli("spocitej", path, "--pruzkum", "P"))
        mixed = self.write(scenario(BASE, variants, "kdyby B", "volba C nebo D"))
        found, rows = self.matrix(mixed)
        self.assertEqual(list(rows), [(), ("D",), ("B",), ("B", "C"), ("B", "D")])
        self.assertEqual([row["hodnota"] is None for row in found["nejvyssiZtrata"]], [False, True, False])
        # Bez varianty B se C nezkousi, proto nema prinos sama.
        self.assertEqual([(item["zmena"], item["sama"] is None, item["nejmene"]["spolu"]) for item in found["prispevky"]],
                         [("B", False, ["D"]), ("C", True, ["B"]), ("D", False, ["B"])])
        self.assertRegex(self.cli("spocitej", mixed, "--pruzkum", "P"), r"\nbeze změny +[\d ]+\*? +— +[\d ]+")
        _, rows = self.matrix(self.write(scenario(BASE, variants, "kdyby B nebo C", "volba D")))
        self.assertEqual(list(rows), [(), ("D",), ("B",), ("B", "D"), ("C",), ("C", "D")])

    def test_start(self):
        """Zaklad pruzkumu muze byt i odvozena varianta. Samostatne jmeno moznosti by pak znamenalo dve ruzna cisla."""
        variants = {"B z A": ["osvc.vydaje = skutecne"], "C z A": ["osvc.zivnost += 100 000"], "D z B": ["osvc.skutecneVydaje += 5 000"]}
        code = scenario(BASE, variants, "kdyby C, D", start="B")
        path = self.write(code)
        _, rows = self.matrix(path)
        self.assertEqual({key: row["nazev"] for key, row in rows.items()}, {(): "B", ("C",): "B + C", ("D",): "D", ("C", "D"): "C + D"})
        self.assertEqual(rows["C",]["hlavicka"], 'varianta "B + C" z "B" + "C"')
        self.assertNotIn("hlavicka", rows["D",])
        direct = {v["nazev"]: v["castky"] for v in json.loads(self.cli("spocitej", self.write(
            self.pasted(code, [rows[key]["hlavicka"] for key in (("C",), ("C", "D"))])), "--json"))["varianty"]}
        for row in rows.values():
            self.assertEqual(row["hodnota"], direct[row["nazev"]]["tokPoOdvodech"])

    def test_decided(self):
        """Stret dvou variant rozhodne slozena varianta, kterou pruzkum nabidne jako dalsi moznost."""
        variants = {"B z A": ["osvc.zivnost = 5"], "C z A": ["osvc.zivnost = 6"], "D z A + B + C": ["osvc.zivnost = 9"], "E z A": ["tok.prijato = 7"]}
        document = self.compiled(scenario(BASE, variants, "kdyby B nebo C nebo D", "volba E"), survey="P")
        self.assertEqual([part.inputs.as_object().get("osvc", {}).get("zivnost") for part in document.sections[1:]], [None, 5, 5, 6, 6, 9, 9])


class SyntaxTests(MatrixCase):
    VARIANTS = {"B z A": ["osvc.zivnost += 1"], '"C, větší" z B': ["osvc.jine = 1"], "D": ["osvc.zivnost = 1"], "E z D": ["osvc.zivnost += 1"],
                '"Příjem z práce" z A': ["zamestnani = 5"], '"F nebo G" z A': ["tok.prijato += 5"]}

    def test_names(self):
        """Carka oddeluje otazky, nebo moznosti. Nazvy s temito znaky chrani uvozovky, poradi radku je volne."""
        for lines, expected in (
                (('kdyby B, "Příjem z práce"', 'volba "F nebo G"'), [(["B"], True), (["Příjem z práce"], True), (["F nebo G"], False)]),
                (('volba "Příjem z práce"  nebo "F nebo G"',), [(["Příjem z práce", "F nebo G"], False)]),
                (('kdyby B nebo "C, větší" , "F nebo G"  # poznámka',), [(["B", "C, větší"], True), (["F nebo G"], True)]),
                (("volba B", 'kdyby "F nebo G"', 'volba "Příjem z práce"'), [(["B"], False), (["F nebo G"], True), (["Příjem z práce"], False)])):
            with self.subTest(lines=lines):
                axes = self.compiled(scenario(BASE, self.VARIANTS, *lines)).matrices["P"].axes
                self.assertEqual([(list(axis.options), axis.situation) for axis in axes], expected)

    def test_errors(self):
        head = "prozkoumej P z A"
        other = {"X z A": ["osvc.zivnost = 5"], "Y z A": ["osvc.zivnost = 6"], "Z z A": ["odeber osvc.zivnost"], "Q z A": ["osvc.zivnost += 5 %"]}
        for lines, message, line, column in (
                (["kdyby B, H"], "Varianta 'H' není dřívější varianta.", "kdyby B, H", 14),
                (['volba B nebo "C, vetsi"'], "Možná jste mysleli `C, větší`.", 'volba B nebo "C, vetsi"', 18),
                (["kdyby A"], "Varianta 'A' už je v základu průzkumu, nic by nezměnila.", "kdyby A", 11),
                (["kdyby D"], "Varianta 'D' nic nemění. Za kdyby patří jen varianty odvozené pomocí z.", "kdyby D", 11),
                (["volba E"], "Kombinovat lze jen varianty odvozené ze stejného základu.", "volba E", 11),
                (["kdyby B", "volba B"], "Varianta 'B' je v průzkumu dvakrát.", "volba B", 11),
                (["kdyby B nebo B"], "Varianta 'B' je v průzkumu dvakrát.", "kdyby B nebo B", 18),
                (["kdyby"], "Za kdyby uveďte názvy variant", "kdyby", 5),
                (["kdyby B,"], "Za kdyby uveďte názvy variant", "kdyby B,", 5),
                (["volba B + E"], "Za volba uveďte názvy variant", "volba B + E", 5),
                (["volba „B“"], "v rovných uvozovkách, například volba", "volba „B“", 5),
                (["kdiby B"], "Neznámý příkaz. Možná jste mysleli `kdyby`.", "kdiby B", 5),
                (["jinak B"], "V průzkumu očekávám kdyby, volba nebo pole se seznamem možností.", "jinak B", 5),
                ([], "Průzkum nic nemění. Doplňte kdyby, volba nebo pole se seznamem možností.", head, 1),
                (["cil = nejnizsiDan"], "Průzkum nic nemění.", head, 1),
                (["kdyby B", "cil = nejnizsiVyplata"], "Vyberte cíl nejnizsiDan nebo nejvyssiCistyPrijem.", "cil = nejnizsiVyplata", 5),
                (["kdyby B", "subjekt = A"], "Roční scénář má jediného poplatníka, subjekt vynechte.", "subjekt = A", 5),
                (["kdyby B", "kandidati = [B]"], "kandidati patří k cíli nejnizsiVyplata", "kandidati = [B]", 5),
                (["kdyby B", "seskupitPodle = [B]"], "Uveďte jen pole, která průzkum mění, každé jednou.", "seskupitPodle = [B]", 5),
                (["osvc.vydaje = pausal"], "V průzkumu uveďte neprázdný seznam možností.", "osvc.vydaje = pausal", 5),
                (["osvc.vydaje = [pausal, pausal]"], "Stejná možnost je v seznamu dvakrát.", "osvc.vydaje = [pausal, pausal]", 5),
                (["osvc.jine = [1, 2]"], "Pole v základu průzkumu není. Zapište ho nejdřív tam.", "osvc.jine = [1, 2]", 5),
                (["osvc.zivnost = [1, 2]", "kdyby B"], "Pole mění i varianta 'B' (plán.md:15), hodnoty z průzkumu by její zápis přepsaly.",
                 "osvc.zivnost = [1, 2]", 5),
                (["osvc.zivnost += [0, 5 %]", "kdyby B"], "Na obou místech použijte pevné posuny", "osvc.zivnost += [0, 5 %]", 5),
                (["kdyby X, Y"], "Varianty 'X' (plán.md:27) a 'Y' (plán.md:29) nelze v průzkumu spojit, každá určuje jinou hodnotu. "
                 "Vylučují-li se, spojte je na jednom řádku slovem nebo. Posuny zapište pomocí += nebo -=, ty se sečtou.", head, 1),
                (["kdyby X", "volba Y"], "každá určuje jinou hodnotu. Posuny zapište pomocí += nebo -=, ty se sečtou.", head, 1),
                (["kdyby X, Z"], "jedna z nich toto místo odebírá. Vylučují-li se, spojte je na jednom řádku slovem nebo. "
                 "Není-li odeber nutné, vynechte ho.", head, 1),
                (["kdyby B, Q"], "sečíst lze jen posuny o pevnou částku. Vylučují-li se, spojte je na jednom řádku slovem nebo. "
                 "Podíl v % nahraďte částkou.", head, 1)):
            with self.subTest(lines=lines):
                found = self.issue(scenario(BASE, {**self.VARIANTS, **other}, *lines))
                self.assertIn(message, found[0])
                self.assertEqual(found[1:], (line, column))
        for code, message in (
                (scenario(BASE, self.VARIANTS) + "varianta X z A\n", "Uveďte všechny varianty před průzkumy."),
                (BASE + "    kdyby B\n", "kdyby a volba patří přímo pod hlavičku průzkumu"),
                ("verze 1\nroky\nrok 2026\n    zamestnani = 5\nprozkoumej P z A\n", "V řadě let převezměte vybranou variantu příkazem prevezmi."),
                ("verze 1\nrok 2026\nvarianta A\n    dph.vyberovy = 5\nvarianta B z A\n    dph.vyberovy = 6\nprozkoumej P z A\n    kdyby B\n",
                 "Průzkum porovnává daň z příjmů a odvody, samostatná evidence DPH ho nemá.")):
            with self.subTest(message=message):
                self.assertIn(message, self.issue(code)[0])
        self.write("kdyby B", "moznosti.md")
        self.assertIn("patří přímo pod hlavičku", self.issue(scenario(BASE, self.VARIANTS, "volba B", 'pouzij "moznosti.md"'))[0])
        self.assertIn("Dostupné průzkumy – P", self.cli("over", self.write(scenario(BASE, self.VARIANTS, "volba B")), "--pruzkum", "R", error=True))

    def test_conflicts(self):
        """Tutez dvojici ohlasime jednou, i kdyz je ve vsech kombinacich a s ni i dalsi varianty."""
        variants = {"B z A": ["osvc.zivnost = 5"], "C z A": ["osvc.zivnost = 6"], "D z A": ["osvc.zivnost = 7"], "E z A": ["osvc.vydaje = skutecne"],
                    "F z A": ["osvc.vydaje = pausal"], "G z A": ["tok.prijato += 1"]}
        with self.assertRaises(ScenarioError) as caught:
            self.compiled(scenario(BASE, variants, "kdyby B nebo C, G", "volba D", "volba E"))
        names = lambda issue: [name for name in "BCDEFG" if f"'{name}'" in issue["zprava"]]
        self.assertEqual([names(issue) for issue in caught.exception.issues], [["B", "D"], ["C", "D"]])
        with self.assertRaises(ScenarioError) as caught:
            self.compiled(scenario(BASE, variants, "kdyby B, C, D, E, F"))
        self.assertEqual(sorted(names(issue) for issue in caught.exception.issues), [["B", "C"], ["B", "D"], ["C", "D"], ["E", "F"]])

    def test_limit(self):
        variants = {f"V{i} z A": [f"osvc.zivnost += {i + 1}"] for i in range(11)}
        names = [name.split()[0] for name in variants]
        document = self.compiled(scenario(BASE, variants, "kdyby " + ", ".join(names[:10])), survey="P")
        self.assertEqual(len(document.sections), 1024)
        self.assertEqual({part.inputs.entries["osvc.zivnost"][0] for part in document.sections}, set(range(1000000, 1000056)))
        self.assertEqual(self.issue(scenario(BASE, variants, "kdyby " + ", ".join(names[:9]), "volba " + " nebo ".join(names[9:])))[0],
                         "2 × 2 × 2 × 2 × 2 × 2 × 2 × 2 × 2 × 3 = 1 536 překračuje 1 024 kombinací. Zužte výběr.")

    def test_headers(self):
        """Nabidnutou hlavicku lze vlozit zpatky u vsech typu hodnot. Lisi-li se pak od kombinace, dostane kombinace jine jmeno."""
        base = BASE + "    osobni.ztpp = ano\n    osobni.mesiceZtpp: 1..4\n    osobni.deti = [ne, ano]\n    ostatni.cpPrijmy = 1 000,40\n"
        for line, expected in (
                ("osvc.zivnost = [900 000, 1200000]", ["osvc.zivnost = 900 000", "osvc.zivnost = 1 200 000"]),
                ("osvc.zivnost -= [5 %, 200 000]", ["osvc.zivnost -= 5 %", "osvc.zivnost -= 200 000"]),
                ("osvc.vydaje = [pausal, skutecne]", ["osvc.vydaje = pausal", "osvc.vydaje = skutecne"]),
                ("osobni.mesiceZtpp = [[], [1, 2]]", ["osobni.mesiceZtpp = []", "osobni.mesiceZtpp = [1, 2]"]),
                ("osobni.deti = [[ne], [ne, ano, ne]]", ["osobni.deti = [ne]", "osobni.deti = [ne, ano, ne]"]),
                ("ostatni.cpPrijmy = [1000.45, 7]", ["ostatni.cpPrijmy = 1 000,45", "ostatni.cpPrijmy = 7"]),
                ("ostatni.cpPrijmy += [0.60, 1]", ["ostatni.cpPrijmy += 0,60", "ostatni.cpPrijmy += 1"])):
            with self.subTest(line=line):
                code = scenario(base, {"B z A": ["tok.prijato += 5"]}, line, "kdyby B")
                document = self.compiled(code, survey="P")
                headers = [document.matrix.header(cell) for cell in document.matrix.cells]
                self.assertEqual([header.splitlines()[-1].strip() for header in headers], [text for text in expected for _ in "AB"]
                                 if len(document.matrix.axes) == 2 and document.matrix.axes[0].path else expected * 2)
                again = self.compiled(self.pasted(code, headers), survey="P")
                self.assertEqual([(cell.section.name, cell.variant.name) for cell in again.matrix.cells],
                                 [(cell.section.name, cell.section.name) for cell in document.matrix.cells])
                values = lambda found: run_model({"varianty": found.data["varianty"]}, "rozbal")
                self.assertEqual(values(again), values(document))


class RankingTests(unittest.TestCase):
    def test_missing_value_blocks_comparison_but_absent_choice_does_not(self):
        choices = ["A", "B"]
        rows = {(0,): {"A": 10, "B": 20}, (1,): {"A": 30}, (2,): {}}
        possible, best, loss = rank(rows, choices, "tok")
        self.assertEqual(possible, [(0,), (1,)])
        self.assertEqual(best, {(0,): ["B"], (1,): ["A"]})
        self.assertEqual(loss, {"A": 10})
        self.assertEqual(decide(choices, possible, best).axes, [0])

        rows[(1,)]["B"] = None
        possible, best, loss = rank(rows, choices, "tok")
        self.assertEqual(best, {(0,): ["B"]})
        self.assertEqual(loss, {})
        self.assertIsNone(decide(choices, possible, best))

    def test_shared_winners_keep_scenario_order(self):
        choices = ["C", "A", "B"]
        rows = {(0,): {"A": 1, "B": 1, "C": 1}, (1,): {"C": 2, "A": 3, "B": 2}}
        possible, best, loss = rank(rows, choices, "dan")
        self.assertEqual(loss, {"C": 0, "A": 1, "B": 0})
        self.assertEqual(decide(choices, possible, best).groups, {(): ["C", "B"]})


class DecisionTests(MatrixCase):
    """Porovnani bez vypoctu dane. Castky dosadime sami, aby nejlepsi volba zavisela na ruznych okolnostech."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.lines = "kdyby B, C nebo D, E", "volba F nebo G"

    def document(self):
        variants = {f"{name} z A": [f"osvc.zivnost += {i}"] for i, name in enumerate("BCDEFG", 1)}
        return self.compiled(scenario(BASE, variants, *self.lines), survey="P")

    def outcome(self, document, values, purpose="tok"):
        items = [dict(oddil=i, hodnota=values[part.name], ucel=purpose) for i, part in enumerate(document.sections)]
        return Outcome(document, dict(ucel=purpose, polozky=items, upozorneni=[]))

    def test_tied_choices_in_json(self):
        """Strojovy vystup oznaci vsechny nejlepsi volby i pri uplne shode. Tabulka je nezvyrazni."""
        document = self.document()
        outcome = self.outcome(document, {part.name: 0 for part in document.sections})
        data = survey_data(outcome)
        self.assertTrue(all(row["nejlepsi"] for row in data["kombinace"]))
        self.assertFalse(any(outcome.top(*place) for place in outcome.grid))
        self.assertEqual(data["rozhodnuti"], [{"kdyby": [], "volba": [[], ["F"], ["G"]]}])
        self.assertTrue(all(item["sama"] == item["nejmene"]["hodnota"] == item["nejvice"]["hodnota"] == 0
                            for item in data["prispevky"]))

    def test_turning_field_table_preserves_cells(self):
        code = scenario(BASE, {}, "osvc.skutecneVydaje += [0, 10, 20]", "tok.prijato = [10, 20]",
                        'seskupitPodle = ["tok.prijato"]')
        document = self.compiled(code, survey="P")
        outcome = self.outcome(document, {part.name: i for i, part in enumerate(document.sections)})
        self.assertIsNone(listing(outcome, outcome.choices))
        normal = layout(outcome, outcome.choices, turned=False)
        turned = layout(outcome, outcome.choices, turned=True)
        self.assertEqual((len(normal.rows), len(turned.rows)), (2, 3))
        self.assertEqual(normal.heads, [turned.group])
        self.assertEqual(turned.heads, [normal.group])
        for i, (names, cells) in enumerate(normal.rows):
            self.assertEqual(names, [turned.titles[i]])
            for j, place in enumerate(cells):
                self.assertEqual(place, turned.rows[j][1][i])
                self.assertIn(place, outcome.grid)
        flat = layout(outcome, outcome.choices, turned=False, grouped=False)
        self.assertEqual((flat.group, flat.rows), ("", normal.rows))
        self.assertTrue(all(normal.group in title for title in flat.titles))

    def test_minimal(self):
        """Nejmensi vyber okolnosti, nejlepsi volby i nejvyssi ztratu overime hrubou silou."""
        generator, document = random.Random(69), self.document()
        situations = list(product((None, 0), (None, 0, 1), (None, 0)))
        sizes = []
        for _ in range(400):
            purpose = generator.choice(("tok", "dan"))
            matter = generator.sample(range(3), generator.randint(0, 3))
            good = {}
            for row in situations:
                good.setdefault(tuple(row[i] for i in matter), generator.sample((None, 0, 1), generator.choice((1, 1, 2, 3))))
            table = {(row, column): generator.randint(50, 60) + 100 * (column in good[tuple(row[i] for i in matter)])
                     for row in situations for column in (None, 0, 1)}
            if generator.random() < 0.7:  # Shoda vic voleb by jinak byla vzacna.
                table = {key: value // 100 * 100 for key, value in table.items()}
            sign = 1 if purpose == "tok" else -1
            cells = {(cell.picks[:3], cell.picks[3]): cell for cell in document.matrix.cells}
            found = self.outcome(document, {cell.section.name if cell.section else "A": sign * table[key] for key, cell in cells.items()}, purpose)
            top = {row: max(table[row, column] for column in (None, 0, 1)) for row in situations}
            best = {row: {column for column in (None, 0, 1) if table[row, column] == top[row]} for row in situations}
            self.assertEqual({row: {column for column, in columns} for row, columns in found.best.items()}, best)
            self.assertEqual(found.loss, {(column,): max(top[row] - table[row, column] for row in situations) for column in (None, 0, 1)})
            names = {None: "A", 0: "F", 1: "G"}
            for (row, (column,)), cell in found.grid.items():
                winners = [names[other] for other in (None, 0, 1) if other in best[row] and other != column]
                text, gap = verdict(found, cell), top[row] - table[row, column]
                self.assertEqual(re.findall("„(.)“", text), ([] if gap else [names[column]]) + winners)
                self.assertTrue(text.startswith(f"O {gap} Kč lépe vychází " if gap else f"„{names[column]}“ vychází "), text)

            def common(chosen):
                groups = {}
                for row in situations:
                    key = tuple(row[i] for i in chosen)
                    groups[key] = groups.get(key, {None, 0, 1}) & best[row]
                return groups
            chosen, groups = found.decision
            self.assertEqual({key: {column for column, in columns} for key, columns in groups.items()}, common(chosen))
            self.assertTrue(all(groups.values()))
            self.assertEqual(len(chosen), min(len(other) for n in range(4) for other in combinations(range(3), n) if all(common(other).values())))
            sizes.append(len(chosen))
        self.assertEqual(set(sizes), {0, 1, 2, 3})

    def test_long_decision(self):
        """Tabulka rozhodnuti delsi nez prehled situaci uz nepomuze, zbyde z ni vycet okolnosti. Pri shode neni co zvyraznit."""
        names = "BCDEFGH"
        variants = {f"{name} z A": [f"osvc.zivnost += {i}"] for i, name in enumerate(names + "I", 1)}
        document = self.compiled(scenario(BASE, variants, "kdyby " + ", ".join(names), "volba I"), survey="P")
        active = {part.name: document.matrix.chosen(cell.picks) for part, cell in zip(document.sections, document.matrix.cells)}
        for count in (5, 6):
            # Volba I vyjde lepe pri lichem poctu prvnich okolnosti, zadnou z nich proto nejde vynechat.
            odd = {name: sum(other in names[:count] for other in chosen) % 2 for name, chosen in active.items()}
            outcome = self.outcome(document, {name: 100 * (odd[name] == ("I" in chosen)) for name, chosen in active.items()})
            first, second, *_ = findings(outcome)
            if count == 5:
                self.assertEqual((second[0], len(second[1])), ([*names[:5], "Nejlepší volba"], 32))
            else:
                self.assertEqual(first, "Nejlepší volba závisí jen na těchto okolnostech – B, C, D, E, F, G.")
                self.assertIn("nejméně riskujete", second)
        self.assertEqual(set(losses(self.outcome(document, dict.fromkeys(active, 7))).values()), {"<td>0</td>"})

    def test_contributions(self):
        """Prinos kazde zmeny overime primo z definice. Je to rozdil proti stejne kombinaci bez ni, neuplne vynechame."""
        generator, document = random.Random(71), self.document()
        active = {part.name: frozenset(document.matrix.chosen(cell.picks)) for part, cell in zip(document.sections, document.matrix.cells)}
        for _ in range(200):
            missing = generator.choice((0, 0.2, 0.7))
            values = {name: None if generator.random() < missing else generator.randint(-5, 5) * 100 for name in active}
            table = {active[name]: value for name, value in values.items() if value is not None}
            found = {item.name: item for item in self.outcome(document, values).contributions}
            for name in "BCDEFG":
                changes = {rest: table[rest | {name}] - value for rest, value in table.items() if name not in rest and rest | {name} in table}
                self.assertEqual(name in found, bool(changes))
                if changes:
                    self.assertEqual(found[name].alone, changes.pop(frozenset(), None))
                for end, pick in ((found[name].least, min), (found[name].most, max)) if changes else ():
                    value = pick(changes.values())
                    simplest = min(len(rest) for rest, change in changes.items() if change == value)
                    self.assertEqual((end.value, changes[frozenset(end.together)], len(end.together)), (value, value, simplest))

    def test_descriptions(self):
        """Popis skupiny kombinaci plati prave pro ni, at ji vybereme jakkoli."""
        generator, document = random.Random(70), self.document()
        outcome, matrix = self.outcome(document, {part.name: 0 for part in document.sections}), document.matrix

        def fits(text, cell):
            active = set(matrix.chosen(cell.picks))
            if text in ("všechny kombinace", "A"):
                return text != "A" or not active
            present, _, absent = text.partition("bez ")
            return {*filter(None, present.strip().split(" + "))} <= active and not active & {*re.findall("„(.)“", absent)}
        checked = 0
        for _ in range(400):
            rule = {name: generator.random() < 0.5 for name in generator.sample("BCDEFG", generator.randint(0, 3))}
            group = [cell for cell in matrix.cells if all((name in matrix.chosen(cell.picks)) == on for name, on in rule.items())]
            group += [cell for cell in matrix.cells if cell not in group and generator.random() < 0.03]
            if group and "dalších" not in (text := outcome.groups.describe(group)):
                self.assertEqual([cell.picks for cell in matrix.cells if any(fits(part, cell) for part in text.split("; "))],
                                 [cell.picks for cell in matrix.cells if cell in group], text)
                checked += 1
        self.assertGreater(checked, 200)
        self.assertEqual(outcome.groups.describe(matrix.cells), "všechny kombinace")
        self.assertEqual(outcome.groups.describe(matrix.cells[:1]), "A")
        self.assertEqual(outcome.groups.owners([("A", 0), ("A (manzel)", 1), ("A", 2)]), "A, A (manzel)")
        self.assertEqual(outcome.groups.who(["mimo průzkum", "mimo průzkum"]), "mimo průzkum")
        self.assertEqual(outcome.groups.describe([cell for cell in matrix.cells if cell.picks[1] is None]), "bez „C“ a „D“")
        self.assertEqual(outcome.groups.describe([cell for cell in matrix.cells if cell.picks[0] == 0 and cell.picks[1] is None]), "B bez „C“ a „D“")

    def test_field_choices(self):
        """Volbu z vic poli popise jen to, na cem zalezi. Popis, hlavicku, kratky vyber i radu overime hrubou silou."""
        variants = {f"{name} z A": [f"osvc.zivnost += {i}"] for i, name in enumerate("BCD", 1)}
        document = self.compiled(scenario(BASE, variants, "kdyby B", "volba C nebo D", "osvc.vydaje = [pausal, skutecne]",
                                          "osvc.skutecneVydaje += [0, 1, 2]", "tok.prijato = [1, 2]", 'seskupitPodle = ["tok.prijato"]'), survey="P")
        matrix, generator = document.matrix, random.Random(72)

        def options(text):
            """Moznosti, ktere popis zapina a vypina. Zaklad znamena, ze zadna z variant neplati."""
            present, _, absent = text.partition("bez ")
            names = {*filter(None, re.split(r" \+ |, ", present.strip()))}
            return names - {"A"}, {*"CD"} if "A" in names else {*re.findall("[CD]", absent)}

        def fits(text, column):
            active = {matrix.option_text(axis, i) for axis, i in zip(axes, column) if i is not None}
            return options(text)[0] <= active and not options(text)[1] & active
        ties = 0
        for _ in range(300):
            # Dobra volba zavisi jen na nekterych otazkach a nekterych okolnostech, na ostatnich pak nezalezi.
            matter, facts = generator.sample(range(3), generator.randint(1, 3)), generator.sample(range(2), generator.randint(0, 2))
            good, values = {}, {"A": 0}
            for cell in matrix.cells:
                row, column = [cell.picks[i] for i in (0, 4)], cell.picks[1:4]
                wanted = good.setdefault(tuple(row[i] for i in facts), [generator.choice(((None, 0, 1), (0, 1), (0, 1, 2))[i]) for i in matter])
                values[cell.section.name] = 100 * sum(column[i] == pick for i, pick in zip(matter, wanted))
            outcome = self.outcome(document, values)
            axes, decision = outcome.choice_labels.axes, outcome.decision
            for columns in decision.groups.values():
                texts = outcome.winners(columns)
                self.assertEqual([column for column in outcome.choices if any(fits(text, column) for text in texts)], columns)
                ties += len(columns) > 1
            for row in outcome.possible:
                key, cell = outcome.winner(row)
                same = [other for other in outcome.possible if tuple(other[i] for i in decision.axes) == key]
                self.assertTrue(all(outcome.part(cell, False) in outcome.best[other] for other in same))
            for (row, column), cell in outcome.grid.items():
                text, gaps = verdict(outcome, cell), {best: sum(i != j for i, j in zip(column, best)) for best in outcome.best[row] if best != column}
                nearest = [best for best, gap in gaps.items() if gap == min(gaps.values())]
                advised = [options(name) for name in re.findall("„([^“]+)“", text)]
                self.assertEqual(len(advised), min(len(nearest), 4))
                active = {matrix.option_text(axis, i) for axis, i in zip(axes, column) if i is not None}
                for present, absent in advised:
                    # Nova hodnota pole nahradi tu vybranou, varianta se prida nebo vymeni.
                    changed = [next((n for n, option in enumerate(axis.options) if matrix.option_text(axis, n) in present),
                                    None if absent & active & {*map(str, axis.options)} else i) for axis, i in zip(axes, column)]
                    self.assertIn(tuple(changed), nearest)
                self.assertEqual(text.startswith("Tato volba vychází v této situaci nejlépe"), column in outcome.best[row], text)
            short = outcome.shortlist(limit=8, keep=4)
            self.assertEqual([outcome.loss[column] for column in short], sorted(outcome.loss[column] for column in short))
            self.assertEqual([outcome.loss[column] for column in short[:4]], sorted(outcome.loss.values())[:4])
            self.assertTrue(all({*short} & {*columns} for columns in outcome.best.values()))
            self.assertLessEqual(len(short), 4 + len(outcome.situations))
        self.assertGreater(ties, 50)


class FieldTests(MatrixCase):
    """Pruzkum samotnych poli propojeneho planu rozbali a spocita model. Prehled jeho radku ma stejny tvar jako u celych variant."""
    LINES = ("dilna.mzda.jan = [40 000, 60 000, 50 000]", "dilna.vyplataZisku += [0, 300 000, 900 000]", 'seskupitPodle = ["dilna.mzda.jan"]',
             "subjekt = jan", "cil = nejvyssiCistyPrijem")
    PAYOUTS = (EXAMPLES / "spolecnik.md", "--pruzkum", "Výplaty")

    def rows(self, found):
        """Kombinace bez jmen, ta ma pruzkum modelu cislovana."""
        return [{key: value for key, value in row.items() if key not in ("nazev", "hlavicka")} for row in found["kombinace"]]

    def test_model(self):
        """Tentyz pruzkum slozeny z variant i vlozene hlavicky daji stejna cisla. Radky, skupiny ani souhrn prehledu neodporuji."""
        code = scenario(LINKED, {"N z A": ["dilna.vysledekPredMzdou += 0"]}, *self.LINES)
        path = self.write(code)
        data = json.loads(self.cli("spocitej", path, "--pruzkum", "P", "--json"))
        found, composed = data["matice"], self.matrix(self.write(code + "    kdyby N\n", "slozeny.md"))[0]
        self.assertEqual(self.rows(found), [row for row in self.rows(composed) if "N" not in row["kdyby"]])
        for key in ("zaklad", "ucel", "subjekt", "nejvyssiZtrata", "rozhoduje", "rozhodnuti"):
            self.assertEqual(found[key], composed[key])
        self.assertEqual(found["prispevky"], [item for item in composed["prispevky"] if item["zmena"] != "N"])

        best = {name for group in data["skupiny"] for name in group["nejlepsi"]}
        self.assertEqual((len(best), [row["nazev"] for row in found["kombinace"]]), (3, [v["nazev"] for v in data["varianty"]]))
        for row, model in zip(found["kombinace"], data["varianty"]):
            self.assertEqual("chyba" in row, "chyba" in model)
            if "chyba" not in row:
                self.assertEqual((row["hodnota"], row["nejlepsi"]), (model["osoby"]["jan"]["tokPoOdvodech"], row["nazev"] in best))
        start = data["zakladPruzkumu"]["osoby"]["jan"]["tokPoOdvodech"]
        short = json.loads(self.cli("spocitej", path, "--pruzkum", "P", "--json", "--souhrn"))
        self.assertEqual({entry["nazev"]: entry["rozdil"] for entry in short["vysledky"] if entry["subjekt"] == "jan"},
                         {row["nazev"]: row["hodnota"] - start for row in found["kombinace"] if "chyba" not in row})
        self.assertEqual(short["matice"], found)

        headers = [row["hlavicka"] for row in found["kombinace"] if "chyba" not in row]
        pasted = self.write(self.pasted(code, headers), "vlozeno.md")
        by_hand = {v["nazev"]: v["osoby"]["jan"]["tokPoOdvodech"] for v in json.loads(self.cli("spocitej", pasted, "--json"))["varianty"]}
        self.assertEqual({row["nazev"]: by_hand[row["nazev"]] for row in found["kombinace"] if "chyba" not in row},
                         {row["nazev"]: row["hodnota"] for row in found["kombinace"] if "chyba" not in row})

    def test_names(self):
        """Radky modelu jsou jen cislovane. Po rozsireni pruzkumu proto cislo patri jine kombinaci, nez ktera uz ve scenari je."""
        code = scenario(LINKED, {}, *self.LINES)
        header = self.matrix(self.write(code))[0]["kombinace"][0]["hlavicka"]
        self.assertEqual(header, 'varianta "P 1" z "A"\n    dilna.mzda.jan = 40 000\n    dilna.vyplataZisku += 0')
        code = self.pasted(code, [header])
        rows = self.matrix(self.write(code))[0]["kombinace"]
        self.assertEqual([row["nazev"] for row in rows if "chyba" not in row and "hlavicka" not in row], ["P 1"])
        rows = self.matrix(self.write(code.replace("[40 000, 60 000", "[70 000, 40 000, 60 000")))[0]["kombinace"]
        self.assertEqual([row["nazev"] for row in rows if "chyba" not in row and "hlavicka" not in row], ["P 4"])
        self.assertEqual(rows[0]["hlavicka"].splitlines()[:2], ['varianta "P 1 (2)" z "A"', "    dilna.mzda.jan = 70 000"])

    def test_refused(self):
        """Nepripustnou kombinaci ohlasi vsechny vystupy stejnym duvodem jako u celych variant."""
        path = self.write(scenario(LINKED, {}, *self.LINES))
        found, _ = self.matrix(path)
        self.assertEqual([row.get("chyba") for row in found["kombinace"]], [None, None, "dilna.vyplataZisku: přesahuje starsiZisk"] * 3)
        reason = "Nelze  dilna.vyplataZisku += 900 000 · dilna.vyplataZisku · přesahuje starsiZisk"
        for command in ("spocitej", "over"):
            self.assertIn(f"\n{reason}\n", self.cli(command, path, "--pruzkum", "P") + "\n")
        self.assertIn("V pořádku.  P, rok 2026, počet kombinací 9, nepřípustných 3.  ·  Kolik zbude\n", self.cli("over", path, "--pruzkum", "P"))
        self.assertIn("\n- " + reason.replace("  ", " · ") + "\n", self.cli("zprava", path, "--pruzkum", "P"))
        compared, _ = self.tty("porovnej", path, "--pruzkum", "P", columns=100)
        plain = COLOR.sub("", compared)
        self.assertIn(reason, plain)
        self.assertRegex(plain, r"\nZáklad  A\n")
        self.assertRegex(plain, r"\nČ\.  dilna\.mzda\.jan  dilna\.vyplataZisku +Δ jan +Δ dilna\n─+\n1 +40 000 +\+= 0 +0 +0\n2 +40 000 +\+= 300 000 +\+255 000 +0\n4 ")
        page = self.cli("zprava", path, "--pruzkum", "P", "--html")
        data = json.loads(re.search(r'<script id="data" type="application/json">(.+?)</script>', page)[1])
        self.assertEqual((data["count"], len(data["plans"]), [plan["name"] for plan in data["plans"] if "error" in plan]), (9, 10, ["P 3", "P 6", "P 9"]))
        self.assertEqual({plan["error"] for plan in data["plans"] if "error" in plan}, {"dilna.vyplataZisku: přesahuje starsiZisk"})
        self.assertEqual(data["plans"][1]["title"].replace("\u00a0", " "), "P 1 · 40 000 · += 0")
        # Bez jedine pripustne kombinace neni co ukazat, chyba proto vede na zapis pruzkumu.
        code = scenario(LINKED, {}, "dilna.vyplataZisku = [900 000, 950 000]", *self.LINES[3:])
        error, = json.loads(self.cli("spocitej", self.write(code), "--pruzkum", "P", "--json", error=True))["chyby"]
        self.assertEqual((error["zprava"], code.splitlines()[error["radek"] - 4]),
                         ("Žádná přípustná kombinace s vypočitatelným subjektem. dilna.vyplataZisku přesahuje starsiZisk", "prozkoumej P z A"))

    def test_incomplete(self):
        """Kdyz nektera volba nema srovnatelny vysledek, nejlepsi neurcime ani mezi zbylymi."""
        plan, = (body for _, lang, body in blocks((EXAMPLES / "zahranici.md").read_text(encoding="utf-8")) if lang == "alenka")
        survey = ('prozkoumej P z "Podklad od správce"\n    fond.klasifikace = [neurcena, podilNaZisku]\n    subjekt = hana\n    cil = nejnizsiDan\n')
        for grouped, message in (
                ("", "Nejlepší volbu nejde určit. Některým kombinacím chybí úplný a srovnatelný výsledek."),
                ('    hana.zamestnani = [600 000, 700 000]\n    seskupitPodle = ["hana.zamestnani"]\n',
                 "Nejlepší volbu nejde určit ve všech situacích. Chybí v nich úplné a srovnatelné výsledky.")):
            path = self.write(plan + "\n" + survey + grouped)
            self.assertEqual([(row["hodnota"] is None, row["nejlepsi"]) for row in self.matrix(path)[0]["kombinace"]],
                             [(row, False) for row in (True, False) for _ in range(1 + bool(grouped))])
            shown = self.cli("spocitej", path, "--pruzkum", "P")
            self.assertIn(f"\n{message}\n", shown)
            self.assertRegex(shown, "\nOmezení  fond\\.klasifikace = neurcena · ")
            self.assertNotIn(" *", shown)

    def test_terminal(self):
        """Kazde pole ma vlastni sloupec. Uzsi terminal vynecha ztratu, na jeste uzsim zbyde nejlepsi volba kazde situace."""
        advice = ("Ve všech situacích vychází nejlépe „atelier.mzda.jan = 120 000, dilna.mzda.jan = 50 000, atelier.vyplataZisku = 1 000 000, "
                  "dilna.vyplataZisku = 600 000“.")
        for columns, expected in (
                (150, "atelier.mzda.jan  dilna.mzda.jan    atelier.vyplataZisku  dilna.vyplataZisku           ne          ano  Nejvyšší možná ztráta"),
                (100, "mzda.jan  dilna.mzda.jan    vyplataZisku  vyplataZisku           ne          ano  možná ztráta"),
                (80, "mzda.jan  dilna.mzda.jan    vyplataZisku  vyplataZisku           ne          ano"),
                (60, "Zbude  2 016 024")):
            with self.subTest(columns=columns):
                output, _ = self.tty("spocitej", *map(str, self.PAYOUTS), columns=columns)
                plain = COLOR.sub("", output)
                self.assertIn(f"\n{expected}\n", plain)
                self.assertIn(advice, " ".join(plain.split()))
                self.assertIn("Tabulka obsahuje jen nejlepší volby. Všech 144 voleb vypíše --detail.", " ".join(plain.split()))
                self.assertEqual(len(re.findall(r"(?m)^\d+ 000  .+\d ", plain)), 0 if columns == 60 else SHORT)
                self.fits(output, columns)
        output, _ = self.tty("spocitej", str(EXAMPLES / "uroky.md"), "--pruzkum", "Rozdělení v rodině", columns=100)
        self.assertRegex(COLOR.sub("", output), "\n" + r" +eva\.zamestnani\nrodina\.deti\.klara\.uplatnuje  dum\.uplatnuje +120 000 +144 000 +240 000  Nejvyšší možná ztráta\n"
                         r"─+\njan +jan +25 956 \*  25 956 \*  31 116 \* +0\n")

    def test_shortlist(self):
        """Dlouhou tabulku nahradi nejlepsi volby. Cela zustane v podrobnem vypisu, na konci oddilu v Markdownu a sbalena v HTML."""
        lines = ("dilna.mzda.jan = [40 000, 41 000, 42 000, 43 000, 44 000, 45 000, 46 000]",
                 "dilna.vyplataZisku = [0, 1 000, 2 000, 3 000, 4 000, 5 000, 6 000]", *self.LINES[3:])
        path = self.write(scenario(LINKED, {}, *lines))
        values = [row["hodnota"] for row in self.matrix(path)[0]["kombinace"]]
        self.assertEqual((len(values), len(values) > LONG), (49, True))
        amounts = lambda text: [int(row.replace(" ", "")) for row in re.findall(r"(?m)^4\d 000 .*?((?<= )\d{3} \d{3})(?: \*|  )", text)]
        short = self.cli("spocitej", path, "--pruzkum", "P")
        self.assertEqual(amounts(short), sorted(values, reverse=True)[:SHORT])
        self.assertIn("\nTabulka obsahuje jen nejlepší volby. Všech 49 voleb vypíše --detail.\n", short)
        self.assertEqual(amounts(self.cli("spocitej", path, "--pruzkum", "P", "--detail").partition("Propojený plán")[0]), values)
        report = self.cli("zprava", path, "--pruzkum", "P")
        first, _, whole = report.partition("\n### Všech 49 voleb\n")
        self.assertIn(" Tabulka obsahuje jen nejlepší volby, všech 49 najdete na konci oddílu.\n", first)
        self.assertEqual([len(re.findall(r"(?m)^\| 4\d 000 \|", part)) for part in (first, whole)], [SHORT, 49])
        page = self.cli("zprava", path, "--pruzkum", "P", "--html")
        self.assertIn("<h2>Nejlepší volby <small>", page)
        table, _, rest = page.partition("<details><summary>Všech 49 voleb</summary>")
        self.assertEqual([part.count("data-cell=") for part in (table, rest)], [SHORT, 49])

    def test_values(self):
        """Hodnotu ze zpravy jde opsat zpatky do scenare. Bez uvozovek zustanou jen jednoslovne texty, ktere ctecka nevezme jinak."""
        for value, text in (
                ("jan", "jan"), ("rovnymDilem", "rovnymDilem"), ("ano", '"ano"'), ("null", '"null"'), ("zdroj", '"zdroj"'), ("dva slova", '"dva slova"'),
                ("2026", '"2026"'), ("a-b", '"a-b"'), ("", '""'), (True, "ano"), (120000, "120 000"), (Decimal("1000.45"), "1 000,45"),
                ([60000, 90000], "[60 000, 90 000]"), ([60000], "[60000]"), ([Decimal("1000.45"), 7], "[1 000,45; 7]"), (["jan", "ano"], '[jan, "ano"]')):
            with self.subTest(text=text):
                self.assertEqual(value_text(value), text)
                part, = self.compiled(f"verze 1\nrok 2026\nvarianta A\n    osvc.zkouska = {text}\n").sections
                self.assertEqual(part.inputs.entries["osvc.zkouska"][0], value)


class ResultTests(MatrixCase):
    PLANNED = {'"Vyšší mzda" z A': ["dilna.mzda.jan += 10 000"], "Výplata z A": ["dilna.vyplataZisku = 300 000"],
               '"Větší výplata" z A': ["dilna.vyplataZisku = 400 000"]}

    def test_partner_in_report(self):
        """Zkraceni vyctu kombinaci v citacich nesmi skryt osobu se jmenem jine varianty."""
        base = BASE + '    spoluprace = {"podilProcent":30,"mesicu":12,"manzel":{}}\n'
        variants = {'"A (manzel)" z A': ["spoluprace.podilProcent = 20"], "C z A": ["osvc.zivnost += 100000"]}
        path = self.write(scenario(base, variants, "kdyby C", 'volba "A (manzel)"'))
        page = self.cli("zprava", path, "--pruzkum", "P", "--ucel", "dan", "--html")
        partner = "A (manzel) · spolupracující osoba ve variantě A"
        self.assertIn(partner, page.split('id="laws"', 1)[1].split("</details>", 1)[0])
        self.assertIn(f"{partner}: mez", page)

    def test_persons(self):
        """Dve spolupracujici osoby se scitaji. Kombinace s jinym poctem osob porovnat nejde."""
        joint = "".join(f"    spoluprace.{line}\n" for line in (
            "podilProcent = 30", "mesicu = 12", "manzel.pojistne.zdravotniMinimumMesicu = 12", "manzel.pojistne.duchodoveVedlejsiMesicu = 12",
            "manzel.tok.prijato = 0", "manzel.tok.zaplaceno = 0"))
        variants = {"Víc z A": ["spoluprace.podilProcent = 45"], "Sám z A": ["odeber spoluprace"], "Zakázka z A": ["osvc.zivnost, tok.prijato += 9 000"]}
        path = self.write(scenario(BASE + joint, variants, "kdyby Zakázka", "volba Víc"))
        data = json.loads(self.cli("spocitej", path, "--pruzkum", "P", "--json"))
        amounts = {v["nazev"]: v["castky"]["tokPoOdvodech"] for v in data["varianty"]}
        self.assertEqual({row["nazev"]: row["hodnota"] for row in data["matice"]["kombinace"]},
                         {name: amounts[name] + amounts[name + " (manzel)"] for name in ("A", "Víc", "Zakázka", "Zakázka + Víc")})
        shown = self.cli("spocitej", path, "--pruzkum", "P")
        self.assertIn("Částky jsou součtem za obě spolupracující osoby.", shown)
        self.assertNotIn("Omezení", shown)
        self.assertIn("V pořádku.  P,", self.cli("over", path, "--pruzkum", "P"))
        path = self.write(scenario(BASE + joint.partition("    spoluprace.manzel.tok")[0], variants, "kdyby Zakázka", "volba Sám"))
        found, _ = self.matrix(path)
        self.assertEqual({row["hodnota"] for row in found["kombinace"]}, {None})
        shown = self.cli("spocitej", path, "--pruzkum", "P")
        self.assertIn("Nejlepší volbu nejde určit ve všech situacích.", shown)
        self.assertIn("Omezení  Některé kombinace počítají dvě spolupracující osoby, jiné jen jednu.", shown)
        self.assertIn("Omezení  bez „Sám“ (manzel) · tok · Aby šlo určit, kolik zbude, zadejte", shown)
        self.assertIn("Omezené srovnání  P,", self.cli("over", path, "--pruzkum", "P"))

    def test_certainty(self):
        """Odhad patri ke skupine kombinaci. Neznamy udaj ohlasime jednou a jen u pruzkumu, ktery ho potrebuje."""
        variants = {"B z A": ["tok.prijato += ~5 000"], "C z A": ["osvc.vydaje = skutecne"], "D z A": ["osvc.jine = ?"]}
        code = scenario(BASE.replace("500 000\n    pojistne", "~500 000\n    pojistne"), variants, "kdyby B", "volba C") + \
            "prozkoumej R z A\n    kdyby B, D\n    volba C\n"
        shown = self.cli("spocitej", self.write(code), "--pruzkum", "P")
        self.assertIn("\nOdhad  osvc.skutecneVydaje · všechny kombinace\nOdhad  tok.prijato · B\n", shown)
        with self.assertRaises(ScenarioError) as caught:
            self.compiled(code, survey="R")
        self.assertEqual([(issue["pole"], issue["zprava"]) for issue in caught.exception.issues], [("osvc.jine", "Doplňte chybějící údaj.")])

    def test_goal(self):
        """Cil pruzkumu urcuje, co se porovnava a zda je lepsi vic nebo min. Vyslovny ucel ma prednost."""
        variants = {"Víc z A": ["osvc.zivnost, tok.prijato += 100 000"], "Skutečné z A": ["osvc.vydaje = skutecne"]}
        path = self.write(scenario(BASE, variants, "kdyby Víc", "volba Skutečné", "cil = nejnizsiDan"))
        found, rows = self.matrix(path)
        self.assertEqual(found["ucel"], "dan")
        for situation in ((), ("Víc",)):
            cells = [rows[situation + choice] for choice in ((), ("Skutečné",))]
            values = [cell["hodnota"] for cell in cells]
            self.assertEqual([cell["nejlepsi"] for cell in cells], [value == min(values) for value in values])
        self.assertTrue(all(row["hodnota"] >= 0 for row in found["nejvyssiZtrata"]))
        self.assertEqual(self.matrix(path, "P", "--ucel", "tok")[0]["ucel"], "tok")
        tied = self.write(scenario(BASE, {"Víc z A": ["osvc.zivnost += 100 000"], "Jinak z A": ["osobni.ztpp = ne"]}, "kdyby Víc", "volba Jinak"))
        shown = self.cli("spocitej", tied, "--pruzkum", "P")
        self.assertIn("Na volbě nezáleží, výsledek je vždy stejný.", shown)
        self.assertNotIn(" *", shown)

    def test_linked(self):
        """Kombinace variant propojeneho planu sedi na vlozene hlavicky. Subjekt i ucel jde vybrat."""
        survey = ('kdyby "Vyšší mzda"', 'volba Výplata nebo "Větší výplata"', "subjekt = jan", "cil = nejvyssiCistyPrijem")
        code = scenario(LINKED, self.PLANNED, *survey)
        path = self.write(code)
        found, rows = self.matrix(path)
        self.assertEqual((len(rows), found["subjekt"], found["ucel"]), (6, "jan", "tok"))
        headers = [row["hlavicka"] for row in rows.values() if "hlavicka" in row]
        self.assertEqual(len(headers), 2)
        by_hand = {v["nazev"]: v["osoby"]["jan"]["tokPoOdvodech"] for v in json.loads(self.cli("spocitej", self.write(
            self.pasted(code, headers), "vlozeno.md"), "--json"))["varianty"]}
        self.assertEqual({row["nazev"]: row["hodnota"] for row in rows.values()}, by_hand)
        company, _ = self.matrix(path, "P", "--subjekt", "dilna")
        self.assertEqual((company["subjekt"], company["ucel"]), ("dilna", "dppo"))
        plain = json.loads(self.cli("spocitej", path, "--json"))
        self.assertEqual([(survey["nazev"], survey["kdyby"], survey["volba"]) for survey in plain["pruzkumy"]],
                         [("P", [["Vyšší mzda"]], [["Výplata", "Větší výplata"]])])
        self.assertNotIn("matice", plain)
        self.assertIn("Dostupné průzkumy (--pruzkum) · P\n", self.cli("over", path))
        self.assertIn("\n## P · kolik zbude\n\nZáklad je „A“. Částky jsou v Kč. Tučně je nejlepší volba.\n\n| Situace | A | Výplata | Větší výplata |\n",
                      self.cli("zprava", path, "--pruzkum", "P"))
        shown = self.cli("spocitej", path, "--pruzkum", "P")
        self.assertRegex(shown, r"^P  ·  2026  ·  jan  ·  Kolik zbude  ·  v Kč\nZáklad  A\n")
        self.assertNotIn("Propojený plán 2026", shown)
        self.assertIn("Propojený plán 2026", self.cli("spocitej", path, "--pruzkum", "P", "--detail"))

        both = self.write(scenario(LINKED, self.PLANNED, "dilna.vyplataZisku += [0, 100 000]", 'kdyby "Vyšší mzda"', *survey[2:]))
        self.assertEqual(len(self.matrix(both)[1]), 4)
        for lines, message, field in (
                (survey[:2], "Průzkum v propojeném plánu vyžaduje subjekt. Uveďte osobu nebo domácnost, jejíž výsledek porovnáváte.", "subjekt"),
                (survey[:3], "Průzkum v propojeném plánu vyžaduje cil. Uveďte nejnizsiDan nebo nejvyssiCistyPrijem.", "cil"),
                ((*survey[:2], "subjekt = dilna", survey[3]), "Vyberte osobu nebo domácnost.", "subjekt"),
                ((*survey, "minimalniPrirustek = 5"), "minimalniPrirustek patří k cíli nejnizsiVyplata", "minimalniPrirustek"),
                (("dilna.vyplataZisku = [0, 1]", *survey), "Pole mění i varianta 'Výplata'", "dilna.vyplataZisku")):
            with self.subTest(message=message), self.assertRaises(ScenarioError) as caught:
                self.compiled(scenario(LINKED, self.PLANNED, *lines))
            self.assertIn(message, caught.exception.issues[0]["zprava"])
            self.assertEqual(caught.exception.issues[0]["pole"], field)

    def test_fields(self):
        """Hodnoty pole porovnavame s prvni uvedenou, ta sama zadny prinos nema."""
        path = self.write(scenario(BASE, {"Skutečné z A": ["osvc.vydaje = skutecne"]}, "osvc.zivnost = [800000, 900000, 1000000]", "volba Skutečné"))
        found, _ = self.matrix(path)
        first, *others = (f"osvc.zivnost = {value}" for value in ("800 000", "900 000", "1 000 000"))
        values = {(*row["kdyby"], *row["volba"]): row["hodnota"] for row in found["kombinace"]}
        self.assertEqual([(item["zmena"], item.get("proti"), item["sama"]) for item in found["prispevky"]], [
            ("Skutečné", None, values["Skutečné", first] - values[first,]), *((other, first, values[other,] - values[first,]) for other in others)])
        self.assertIn("\nPřehled změn porovnává hodnoty polí s první uvedenou.\n", self.cli("spocitej", path, "--pruzkum", "P"))

    def test_report(self):
        """Zprava zacina tabulkou. Pomale hledani hranic omezi na kombinace, ktere stoji za rozbor, a skupiny popise strucne."""
        report = self.cli("zprava", EXAMPLE, "--pruzkum", SURVEY)
        best = "Nová zakázka + Druhé pásmo"
        for part in ("| nic z toho | 417 240 | 403 980 | **490 072** | 399 064 |", "| Nejvyšší možná ztráta | 72 832 | 86 092 | 10 208 | 91 008 |",
                     "| První pásmo | +72 832 | 0 až +72 832 |", f'```alenka\nvarianta "{best}" z "Výdajový paušál" + "Nová zakázka" + "Druhé pásmo"\n```',
                     "- První pásmo bez „Nová zakázka“; Druhé pásmo · Paušální režim předpokládá splnění podmínek vstupu do zvoleného pásma.",
                     "- Nová zakázka + První pásmo · Paušální daň se nepoužije, varianta se zdaní běžně. "
                     "Nesplněné podmínky § 7a – příjmy z podnikání nad hranicí pásma.",
                     "- První pásmo bez „Nová zakázka“ · Paušální zálohy (109 944 Kč) jsou o 16 Kč vyšší než roční odvody.",
                     "- Druhé pásmo · Paušální zálohy (200 940 Kč) jsou o 4 Kč vyšší než roční odvody."):
            self.assertIn(f"\n{part}\n", report)
        near = report.partition("\n## Nejbližší hranice\n\n")[2].partition("\n\n")[0].splitlines()
        self.assertEqual(near[0], f"- Hledáme je jen u těchto kombinací – Výdajový paušál, První pásmo, {best}.")
        self.assertEqual({line[2:].partition(":")[0] for line in near[1:]}, {"Výdajový paušál", "První pásmo", best})

        variants = {'"Dražší | materiál" z A': ["osvc.skutecneVydaje, tok.zaplaceno += 150 000"], "Zakázka z A": ["osvc.zivnost, tok.prijato += 400 000"],
                    "ZTP z A": ["osobni.ztpp = ano", "osobni.mesiceZtpp: 1..12"], "Skutečné z A": ["osvc.vydaje = skutecne"]}
        path = self.write(scenario(BASE, variants, 'kdyby "Dražší | materiál", Zakázka, ZTP', "volba Skutečné"))
        rows = [("ne", "ne", "„A“"), ("ne", "ano", "„A“"), ("ano", "ne", "„Skutečné“"), ("ano", "ano", "„A“")]
        self.assertIn("\n\n".join(["Nejlepší volba závisí jen na těchto okolnostech.", "\n".join([
            "| Dražší \\| materiál | Zakázka | Nejlepší volba |", "| --- | --- | --- |", *(f"| {' | '.join(row)} |" for row in rows)]),
            "Když se musíte"]), self.cli("zprava", path, "--pruzkum", "P"))
        shown = self.cli("spocitej", path, "--pruzkum", "P")
        self.assertRegex(shown, r"okolnostech\.\nDražší \| materiál  Zakázka  Nejlepší volba\n─+\n" + "".join(
            rf"{one} +{two} +{choice}\n" for one, two, choice in rows) + r"\nKdyž se musíte")

    def test_advances(self):
        """Rozdil zaloh proti odvodum je u vsech kombinaci stejny, prehled ho uvede jednou. Zustatek se lisi a patri do rozpisu."""
        path = self.write("""rok 2026
osoba jan Jan
varianta Plán
    jan.osvc.zivnost = 1 500 000
    jan.pausalniRezim.pasmo = 1
    jan.tok.prijato = 1 500 000
    jan.tok.zaplaceno = 1 000 000
prozkoumej Výdaje z Plán
    jan.tok.zaplaceno: 1 000 000; 900 000; 800 000
    subjekt = jan
    cil = nejvyssiCistyPrijem
""")
        for command in ("spocitej", "porovnej", "over"):
            shown = " ".join(self.tty(command, path, "--pruzkum", "Výdaje", columns=100)[0].split())
            self.assertEqual(shown.count("Paušální zálohy (109 944 Kč) jsou o 16 Kč vyšší než roční odvody."), 1, shown)
            self.assertNotIn("ve stejném pásmu zbude", shown)
        control = json.loads(self.cli("spocitej", path, "--pruzkum", "Výdaje", "--json"))["kontrola"]
        self.assertEqual([n["zprava"].partition(" Kč.")[0].rpartition("zbude ")[2] for n in control["upozorneni"] if n["id"] == "pausalni.uhrada"],
                         ["390 056", "490 056", "590 056"])

    def test_outputs(self):
        """Kombinace jsou obycejne varianty, proto s nimi umi pracovat i ostatni prikazy."""
        order, material = "Nová zakázka", "Dražší materiál"
        self.assertIn(f"Dostupné průzkumy (--pruzkum) · {SURVEY}", self.cli("over", EXAMPLE))
        both = f"{order} + {material} + Druhé pásmo"
        self.assertIn(f"{both} proti variantě Výdajový paušál\n  osvc.skutecneVydaje: 800 000 → 950 000\n  osvc.zivnost: 1 400 000 → 1 600 000\n",
                      self.cli("porovnej", EXAMPLE, "--pruzkum", SURVEY))
        self.assertIn(f"\n{both}\n", self.cli("ukaz", EXAMPLE, "--pruzkum", SURVEY))
        translated = json.loads(self.cli("preloz", EXAMPLE, "--pruzkum", SURVEY))
        self.assertEqual((len(translated["varianty"]), list(translated)), (16, ["rok", "varianty"]))
        plain = json.loads(self.cli("preloz", EXAMPLE))
        self.assertEqual([v["nazev"] for v in plain["varianty"]],
                         ["Výdajový paušál", "Skutečné výdaje", "První pásmo", "Druhé pásmo", order, material])
        snapshot = self.root / "snimek.json"
        self.cli("snimek", "vytvor", EXAMPLE, "--pruzkum", SURVEY, "--vystup", snapshot)
        self.assertIn("Výsledek včetně dokladů se shoduje.", self.cli("snimek", "porovnej", snapshot))
        self.assertIn(f"Dostupné průzkumy – {SURVEY}\n", self.cli("spocitej", EXAMPLE, "--pruzkum", "Jiný", error=True))

    def test_terminal(self):
        """Siroka tabulka ma volby ve sloupcich. Na uzsi se zalomi nazvy, na jeste uzsi zustane nejlepsi volba kazde situace."""
        advice = "Nejlepší volba závisí jen na tom, jestli nastane „Nová zakázka“. Pokud ano, vychází nejlépe „Druhé pásmo“. Pokud ne, „První pásmo“."
        for columns, expected in (
                (100, "Situace                Výdajový paušál  Skutečné výdaje  První pásmo  Druhé pásmo"),
                (78, "                       Výdajový  Skutečné\nSituace                  paušál    výdaje  První pásmo  Druhé pásmo"),
                (60, "Situace          Nejlepší volba    Zbude")):
            with self.subTest(columns=columns):
                output, _ = self.tty("spocitej", str(EXAMPLE), "--pruzkum", SURVEY, columns=columns)
                plain = COLOR.sub("", output)
                self.assertIn(f"\n{expected}\n", plain)
                self.assertIn(advice, " ".join(plain.split()))
                self.assertEqual("* nejlepší výsledek v dané situaci" in plain, " *\n" in plain or " * " in plain.replace("* nejlepší", ""))
                # Hlavicka je urcena ke zkopirovani, proto ji nelamame.
                header, = (line for line in plain.splitlines() if line.startswith("varianta "))
                self.assertEqual(header, 'varianta "Nová zakázka + Druhé pásmo" z "Výdajový paušál" + "Nová zakázka" + "Druhé pásmo"')
                self.fits(output.replace(header, ""), columns)
        many = {f"V{i} z A": [f"osvc.zivnost, tok.prijato += {10 ** 4 * i}"] for i in range(1, 7)} | {"Skutečné z A": ["osvc.vydaje = skutecne"]}
        path = self.write(scenario(BASE, many, "kdyby " + ", ".join(f"V{i}" for i in range(1, 7)), "volba Skutečné"))
        shown = self.cli("spocitej", path, "--pruzkum", "P")
        self.assertIn("\nVšech 64 situací vypíše --detail.\n", shown)
        self.assertRegex(shown, r"\nVolba +Nejvyšší možná ztráta\n─+\nA +0\nSkutečné +[\d ]+\n")
        self.assertIn("\nV1 + V2 + V3 + V4 + V5 + V6 ", self.cli("spocitej", path, "--pruzkum", "P", "--detail"))
        listed = self.cli("spocitej", self.write(scenario(BASE, many, "kdyby V1, V2")), "--pruzkum", "P")
        self.assertRegex(listed, r"\nSituace +Zbude  Proti základu\n─+\nnic z toho +[\d ]+ +—\nV2 +[\d ]+ +\+[\d ]+\nV1 ")
        self.assertIn('\nvarianta "V1 + V2" z "A" + "V1" + "V2"\n', listed)


if __name__ == "__main__":
    unittest.main()
