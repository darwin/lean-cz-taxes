#!/usr/bin/env python3
"""Regrese hledani neposouzenych ustanoveni a porovnani s evidenci."""

import unittest

from fixtures.laws import ACT, citations, law, quote

from check_provisions import (Change, Section, compare_changes, compare_sections, fingerprint, mentioned, new_provisions,
                              selected_acts, uncited_sections)

NAME = "1/2000 Sb."


def section(numbers, **changes):
    return {"predpis": NAME, "stav": "mimo", "ustanoveni": numbers, "duvod": "Nepočítáme.", **changes}


class SearchTests(unittest.TestCase):
    def test_uncited_sections(self):
        laws = {ACT: law(v2024={"par_1": "§ 1", "par_1/odst_1": "(1) Sazba.", "par_2": "§ 2", "par_2/odst_1": "(1) Starý text.",
                                "par_3/odst_1": "(1) Zrušený paragraf."},
                         v2025={"par_1": "§ 1", "par_1/odst_1": "(1) Sazba.", "par_2": "§ 2", "par_2/odst_1": "(1) Nový text."}),
                "sb-2000-2": law(v2024={"par_5": "Vybraný předpis."})}
        found = uncited_sections(laws, citations(laws, [quote("par_1/odst_1", "Sazba", 2024)]), {"2/2000 Sb."})
        self.assertEqual(found, [Section(NAME, "§ 2", "(1) Nový text."), Section(NAME, "§ 3", "(1) Zrušený paragraf.")])

    def changes(self, before, after, *, cited="par_1/odst_1", since="2026-01-01"):
        laws = {ACT: law(v2025={**before, "par_1/odst_1": "(1) Sazba činí 15 %."},
                         v2026={**after, "par_1/odst_1": "(1) Sazba činí 15 %."})}
        quotes = [quote("par_1/odst_1", "Sazba", 2025), quote(cited, "Sazba", 2026)]
        return [(c.od, c.misto, c.text) for c in new_provisions(laws, citations(laws, quotes), since)]

    def test_new_and_changed(self):
        old, new = {"par_1/odst_2": "(2) Limit je 10 Kč."}, {"par_1/odst_2": "(2) Limit je 20 Kč."}
        expected = [("2026-01-01", "§ 1 odst. 2", "(2) Limit je 20 Kč.")]
        self.assertEqual(self.changes({}, new), expected)
        self.assertEqual(self.changes(old, new), expected)
        self.assertEqual(self.changes(old, new, since="2026-01-02"), [])
        self.assertEqual(self.changes(old, new, cited="par_1/odst_2"), [])

    def test_unchanged_wording(self):
        """Presun, precislovani, interpunkce ani nadpis nejsou nove pravidlo."""
        self.assertEqual(self.changes({"par_1/odst_2": "(2) Limit je 10 Kč."}, {"par_1/odst_3": "(3) Limit je 10 Kč."}), [])
        self.assertEqual(self.changes({"par_1/pism_a": "a) příjem, a"}, {"par_1/pism_a": "a) příjem,"}), [])
        self.assertEqual(self.changes({}, {"par_1": "§ 1", "par_1/frag_7": "Sazba daně"}), [])

    def test_only_cited_sections(self):
        """O necitovanem paragrafu rozhoduje jeho vlastni zaznam."""
        self.assertEqual(self.changes({}, {"par_2/odst_1": "(1) Jiné pravidlo."}), [])

    def test_mentioned(self):
        numbers = ("1", "2", "2a", "3", "4")
        laws = {ACT: law(v2024={f"par_{n}": f"§ {n}" for n in numbers}), "sb-2000-2": law(v2024={"par_4": "§ 4"})}
        document = "# Úvod\n\n## Mzdy\n\nNepočítáme § 2 až\n§ 3.\n\n### Dary\n\nVíc v § 4 odst. 1 zákona č. 2/2000 Sb.\n"
        self.assertEqual(mentioned(document, laws), {
            "Úvod": set(), "Mzdy": {(NAME, "§ 2"), (NAME, "§ 2a"), (NAME, "§ 3")}, "Dary": {("2/2000 Sb.", "§ 4")}})


class RegisterTests(unittest.TestCase):
    boundaries = {"Mzdy": {(NAME, "§ 2")}}

    def test_sections(self):
        sections = [Section(NAME, "§ 2", "Text druhého."), Section(NAME, "§ 3", "Text třetího.")]
        limit = {"stav": "omezeni", "hranice": "Mzdy"}
        for entries, expected in (
                ([section(["§ 2", "§ 3"])], []),
                ([section(["§ 2"], **limit), section(["§ 3"])], []),
                ([section(["§ 2"])], ["Neposouzene ustanoveni § 3"]),
                ([section(["§ 2", "§ 3", "§ 9"])], ["Uz neplati, z evidence odstrante: § 9"]),
                ([section(["§ 2", "§ 3"]), section(["§ 3"])], ["Ustanoveni je v evidenci dvakrat: § 3"]),
                ([section(["§ 2", "§ 3"], **limit)], ["Oddil „Mzdy“ v hranicich modelu nezminuje § 3"]),
                ([section(["§ 2", "§ 3"], stav="omezeni", hranice="Dary")], ["Oddil „Dary“ v hranicich modelu neni"]),
                ([section(["§ 3"]), section(["§ 2"], duvod=" ")], ["Neplatny zaznam", "Neposouzene ustanoveni § 2"]),
                ([section(["§ 3"]), section(["§ 2"], stav="omezeni")], ["Neplatny zaznam", "Neposouzene ustanoveni § 2"]),
                ([section(["§ 3"]), section(["§ 2"], stav="jiny")], ["Neplatny zaznam", "Neposouzene ustanoveni § 2"])):
            with self.subTest(entries=entries):
                self.check(compare_sections(entries, sections, self.boundaries), expected)

    def test_changes(self):
        day = "2026-01-01"
        changes = [Change(NAME, day, "§ 2 odst. 1", "První."), Change(NAME, day, "§ 3 odst. 1", "Druhá.")]

        def entry(*places, texts, **more):
            return {"predpis": NAME, "od": day, "misto": list(places), "otisk": fingerprint(texts), "duvod": "Nepočítáme.", **more}

        first, second = entry("§ 2 odst. 1", texts=["První."]), entry("§ 3 odst. 1", texts=["Druhá."])
        for entries, expected in (
                ([entry("§ 2 odst. 1", "§ 3 odst. 1", texts=["První.", "Druhá."])], []),
                ([{**first, "hranice": "Mzdy"}, second], []),
                ([first], [f"Neposouzena zmena § 3 odst. 1 zakona c. {NAME} od {day}, otisk {second['otisk']}: Druhá."]),
                ([first, {**second, "otisk": first["otisk"]}],
                 [f"Posouzeny text se zmenil. Posudte ho znovu a zapiste otisk {second['otisk']}"]),
                ([first, second, entry("§ 4", texts=[""])], ["Uz neplati, z evidence odstrante: § 4"]),
                ([first, second, second], ["Zmena je v evidenci dvakrat: § 3 odst. 1"]),
                ([first, {**second, "duvod": ""}], ["Zmena bez duvodu: § 3 odst. 1"]),
                ([first, {**second, "hranice": "Mzdy"}], ["Oddil „Mzdy“ v hranicich modelu nezminuje § 3"])):
            with self.subTest(entries=entries):
                self.check(compare_changes(entries, changes, self.boundaries), expected)

    def test_selected_acts(self):
        laws = {ACT: law(v2024={"par_1": "§ 1"})}
        self.assertEqual(selected_acts([{"predpis": [NAME], "duvod": "Jen lhůta."}], laws), ({NAME}, []))
        self.check(selected_acts([{"predpis": [NAME, NAME, "9/2000 Sb."], "duvod": ""}], laws)[1],
                   ["Predpis je mezi vybranymi dvakrat", "Vybrany predpis v podkladech neni: 9/2000 Sb.", "Vyber bez duvodu"])

    def check(self, errors, expected):
        self.assertEqual(len(errors), len(expected), errors)
        for error, start in zip(errors, expected):
            self.assertTrue(error.startswith(start), error)


if __name__ == "__main__":
    unittest.main()
