#!/usr/bin/env python3
"""Regrese cteni odkazu mezi ustanovenimi a kontroly jejich cilu."""

import unittest

from fixtures import ROOT  # noqa: F401 - zpristupni tools/

from check_references import (Finding, Law, applicable_citations, compare, label, load_law, orphan_findings, provision_paths,
                              read_references, registered, renumbering_findings, uncited_findings)
from law_references import location, references
from model_cli import run_lake

HERE = location("norma/par_10/odst_3")
ACT = "sb-2000-1"


def read(text, here=HERE):
    """Druh, predpis a cile vsech odkazu. Rozsah ma tvar `prvni až posledni`."""
    return [(r.kind, r.act, [" až ".join(label(a) for a in target if a) for target in r.targets])
            for r in references(text, here)]


def law(**versions):
    """Predpis z cest a textu. Zneni `v2024` plati od 1. 1. 2024."""
    nodes = [{f"norma/{path}": text for path, text in rows.items()} for rows in versions.values()]
    return Law([f"{name[1:]}-01-01" for name in versions], nodes, [{path: path for path in rows} for rows in nodes])


def quote(path, text, year, name="pravidlo", **changes):
    return {"ids": [name], "kind": "rule", "source": f"{ACT}_{year}-01-01", "path": f"norma/{path}", "text": text,
            "since": None, "until": None, "year": year, **changes}


def citations(laws, quotes):
    years = {act: {int(v[:4]): [v] for v in law.versions} for act, law in laws.items()}
    return applicable_citations(laws, years, quotes)


class ReferenceTests(unittest.TestCase):
    def check(self, cases):
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(read(text), expected)

    def test_lists_and_ranges(self):
        self.check([
            ("podle § 34 odst. 4 a 5 se použije", [("same", None, ["§ 34 odst. 4", "§ 34 odst. 5"])]),
            ("podle § 38k odst. 1 až 3 se použije", [("same", None, ["§ 38k odst. 1 až § 38k odst. 3"])]),
            ("podle § 5, 7 nebo 9 zákona", [("other", None, ["§ 5", "§ 7", "§ 9"])]),
            ("podle § 24 odst. 2 písm. a), b) a zp) se použije",
             [("same", None, [f"§ 24 odst. 2 písm. {letter})" for letter in ("a", "b", "zp")])]),
            ("podle § 10 odst. 1 písm. h) bodů 2 až 6 se použije",
             [("same", None, ["§ 10 odst. 1 písm. h) bod 2 až § 10 odst. 1 písm. h) bod 6"])]),
            ("podle § 6 odst. 2 a § 7 odst. 1 písm. d) se použije",
             [("same", None, ["§ 6 odst. 2", "§ 7 odst. 1 písm. d)"])]),
        ])

    def test_relative(self):
        self.check([
            ("příjmy uvedené v odstavci 1 se nezahrnou", [("same", None, ["§ 10 odst. 1"])]),
            ("podle odstavců 4 a 5 se nepostupuje", [("same", None, ["§ 10 odst. 4", "§ 10 odst. 5"])]),
            ("výdaje podle písmene b) bodu 2 se uznají", [("same", None, ["§ 10 odst. 3 písm. b) bod 2"])]),
            ("na účtech neuvedených v písmeni c) se zdaní", [("same", None, ["§ 10 odst. 3 písm. c)"])]),
            ("údaje pod písmeny b) a c) se sdělí",
             [("same", None, ["§ 10 odst. 3 písm. b)", "§ 10 odst. 3 písm. c)"])]),
            ("Odstavec 2 platí obdobně. Písmeno a) se nepoužije.",
             [("same", None, ["§ 10 odst. 2"]), ("same", None, ["§ 10 odst. 3 písm. a)"])]),
        ])

    def test_number_after_conjunction(self):
        """Mnozstvi za spojkou neni dalsi cil."""
        self.check([
            ("podle odstavce 2 a 50 % průměrné mzdy", [("same", None, ["§ 10 odst. 2"])]),
            ("podle § 7 a 12 kalendářních měsíců", [("same", None, ["§ 7"])]),
        ])

    def test_other_acts(self):
        self.check([
            ("podle § 9 odst. 6 zákona č. 155/1995 Sb., o důchodovém pojištění", [("act", "sb-1995-155", ["§ 9 odst. 6"])]),
            ("podle § 141 daňového řádu", [("act", "sb-2009-280", ["§ 141"])]),
            ("podle § 3 odst. 1 zvláštního právního předpisu", [("other", None, ["§ 3 odst. 1"])]),
            ("podle § 3 odst. 1 tohoto zákona", [("same", None, ["§ 3 odst. 1"])]),
        ])
        self.assertEqual([r.kind for r in references("podle čl. 5 odst. 2 smlouvy", HERE)], ["article"])

    def test_earlier_version(self):
        """Prechodne ustanoveni miri na zneni, ktere uz neplati."""
        self.check([
            ("podle § 34 odst. 5 dosavadního zákona", [("dated", None, ["§ 34 odst. 5"])]),
            ("podle § 34 odst. 5 zákona č. 586/1992 Sb., ve znění účinném přede dnem nabytí účinnosti",
             [("dated", None, ["§ 34 odst. 5"])]),
        ])

    def test_unread_is_reported(self):
        self.check([("podle odst. prvního se postupuje", [("unread", None, [])]),
                    ("splní uvedené body programu", [("prose", None, [])])])
        laws = {ACT: law(v2024={"par_1/odst_1": "(1) Postupuje se podle odst. prvního."})}
        _, counts, unread = read_references(laws)
        self.assertEqual((counts["checked"], len(unread)), (0, 1))
        self.assertIn("1/2000 Sb. § 1 odst. 1", unread[0])


class OrphanTests(unittest.TestCase):
    def test_removed_paragraph(self):
        """§ 34 odst. 5 zakona c. 586/1992 Sb. zmizel od roku 2026, dva odkazy na nej zustaly."""
        def orphans(*versions):
            laws = {"sb-1992-586": load_law("sb-1992-586", versions)}
            return sorted((f.misto, f.od, f.do) for f in orphan_findings(laws, read_references(laws)[0])
                          if f.cil == "§ 34 odst. 5")
        self.assertEqual(orphans("2025-10-01"), [])
        self.assertEqual(orphans("2025-10-01", "2026-01-01"), [("§ 23a odst. 5 písm. c)", "2026-01-01", None),
                                                               ("§ 23c odst. 8 písm. c)", "2026-01-01", None)])

    def test_versions_of_other_act(self):
        """Cil v jinem predpisu musi existovat ve vsech jeho znenich, ktera plati soucasne s odkazem."""
        other = "sb-1995-155"
        laws = {ACT: law(v2023={"par_1": "Bez odkazu."}, v2024={"par_1": "Podle § 2 odst. 1 zákona č. 155/1995 Sb."}),
                other: law(v2023={"par_2": "§ 2"}, v2024={"par_2/odst_1": "(1) Text."}, v2025={"par_2": "§ 2"})}
        self.assertEqual(orphan_findings(laws, read_references(laws)[0]), [
            Finding("bezCile", "1/2000 Sb.", "§ 1", "§ 2 odst. 1 zákona č. 155/1995 Sb.", None, "2025-01-01", None)])

    def test_invalid_input(self):
        result = run_lake("-q", "exe", "lawReferences", input='{"a":{"outline":[["§ 1",0]],"references":[]}}',
                          text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Neplatny zapis zneni", result.stdout + result.stderr)

    def test_unlabelled_nodes(self):
        """Export vede nektera pismena a cele paragrafy bez oznaceni v ceste."""
        letter = provision_paths([("norma/par_72g/odst_1", "(1) Úvod"), ("norma/par_72g/odst_1/frag_1", "i) text")])
        self.assertEqual(letter["norma/par_72g/odst_1/frag_1"], "norma/par_72g/odst_1/pism_i")
        paragraph = provision_paths([("norma/cast_1/frag_1", "§ 38ldaa"), ("norma/cast_1/odst_1", "(1) Text")])
        self.assertEqual(paragraph["norma/cast_1/odst_1"], "norma/par_38ldaa/odst_1")
        with self.assertRaisesRegex(ValueError, "stejnou cestu"):
            provision_paths([("norma/par_1/pism_a", "a) text"), ("norma/par_1/frag_1", "a) text")])


class CitationTests(unittest.TestCase):
    def test_uncited_target(self):
        """Hleda jen v citovanem useku. Rozsah zahrne i vlozene ustanoveni, citace podrizeneho uzlu staci."""
        text = "Uzná se výdaj podle § 2 až 3. Neuzná se výdaj podle § 4."
        laws = {ACT: law(v2024={"par_1": text, "par_2": "§ 2", "par_2a": "§ 2a", "par_3/odst_1": "(1) Text třetího paragrafu.",
                                "par_4": "§ 4"})}
        rule = quote("par_1", "Uzná se výdaj podle § 2 až 3.", 2024)
        def targets(*quotes):
            return sorted(f.cil for f in uncited_findings(laws, citations(laws, quotes)))
        self.assertEqual(targets(rule), ["§ 2", "§ 2a", "§ 3"])
        self.assertEqual(targets(rule, quote("par_3/odst_1", "Text", 2024, kind="excluded")), ["§ 2", "§ 2a"])
        self.assertEqual(targets({**rule, "kind": "input"}), [])

    def test_renumbered_text(self):
        """Citace zustala u stareho cisla odstavce. Jakmile deklarace cituje i nove misto, nalez zmizi."""
        expense = "Nárok na odpočet nemá plátce u plnění použitého pro reprezentaci."
        gift = "Výjimku tvoří dárky malé hodnoty a obchodní vzorky poskytnuté zdarma."
        laws = {ACT: law(v2024={"par_72/odst_4": f"(4) {expense}", "par_72/odst_5": f"(5) {gift}"},
                         v2025={"par_72/odst_5": f"(5) {expense}", "par_72/odst_6": f"(6) {gift}"})}
        old = quote("par_72/odst_4", expense, 2024)
        moved = Finding("presunute", "1/2000 Sb.", "§ 72 odst. 4", "§ 72 odst. 5", "pravidlo", "2024-01-01", "2025-01-01")
        self.assertEqual(renumbering_findings(laws, citations(laws, [old])), [moved])
        self.assertEqual(renumbering_findings(laws, citations(laws, [old, quote("par_72/odst_5", expense, 2025)])), [])

    def test_changed_content(self):
        """Tataz deklarace cituje stejne misto, ktere uz upravuje neco jineho."""
        texts = "Limit činí deset tisíc korun za kalendářní měsíc.", "Účast vzniká dosažením čtvrtiny průměrné mzdy."
        laws = {ACT: law(v2024={"par_7": texts[0]}, v2025={"par_7": texts[1]})}
        quotes = [quote("par_7", text, year) for text, year in zip(texts, (2024, 2025))]
        self.assertEqual(renumbering_findings(laws, citations(laws, quotes)), [
            Finding("zmenene", "1/2000 Sb.", "§ 7", None, None, "2024-01-01", "2025-01-01")])
        self.assertEqual(renumbering_findings(laws, citations(laws, quotes[:1])), [])


class RegisterTests(unittest.TestCase):
    ENTRY = {"predpis": "1/2000 Sb.", "misto": ["§ 1", "§ 2"], "cil": "§ 9", "duvod": "Přechodné ustanovení."}

    def read(self, *entries):
        return registered({"bezCile": list(entries), "necitovane": [], "presunute": [], "zmenene": []})

    def test_new_and_resolved_finding(self):
        known, errors = self.read(self.ENTRY)
        first, second = known
        self.assertEqual((errors, first.misto, second.misto, compare([first, second], known)), ([], "§ 1", "§ 2", []))
        new = first._replace(misto="§ 3")
        messages = compare([first, new], known)
        self.assertEqual(len(messages), 2)
        self.assertRegex(messages[0], "^Bez duvodu v evidenci.*§ 3")
        self.assertRegex(messages[1], "^Uz neplati.*§ 2")

    def test_changed_period_is_new(self):
        known, _ = self.read(self.ENTRY)
        changed = [f._replace(od="2025-01-01") for f in known]
        self.assertEqual(len(compare(changed, known)), 4)

    def test_invalid_entries(self):
        for entry in ({**self.ENTRY, "duvod": " "}, {**self.ENTRY, "cil": ["§ 8", "§ 9"]}, {**self.ENTRY, "paragraf": "§ 1"}):
            with self.subTest(entry=entry):
                self.assertEqual(len(self.read(entry)[1]), 1)
        self.assertEqual(len(self.read(self.ENTRY, {**self.ENTRY, "misto": "§ 1"})[1]), 1)
        self.assertEqual(len(registered({"bezCile": []})[1]), 1)


if __name__ == "__main__":
    unittest.main()
