#!/usr/bin/env python3
"""Katalog, zdrojove polohy, vazby na doklad a rozsah dukazu."""

from copy import deepcopy
import json
import re
import subprocess
import unittest

from fixtures import ROOT
from fixtures.scenario import EXAMPLES, ScenarioCase
from model_cli import MODEL_BIN, MODEL, build_receipt, run_model, with_quotes
import proofs
import snapshots

COMPUTE = "CzLaw.Zdp.Dpfo.compute"
EXAMPLE = "CzLaw.Zdp.Dpfo.employee_first_tax"
GENERAL = "CzLaw.Zdp.Dpfo.employee_pays_from"
THRESHOLD = "CzFixes.Formulare.Zdp.Dpfo.secondary_threshold_2026"
PLAN = ROOT / "examples/scenare/vyplata.md"


class ProofTests(ScenarioCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads(subprocess.check_output([MODEL_BIN, "vety"]))

    def test_public_sources(self):
        # Kontrola uplnosti nezavisla na pruchodu prostredim. Soukrome pomocne vety nejsou soucasti rozhrani.
        source = {}
        for folder in proofs.SCOPE:
            for path in (MODEL / folder).rglob("*.lean"):
                for line, text in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    match = re.match(r"\s*(?:@\[[^]]+\] )?(?:protected )?(?:theorem|lemma) +([^\s:(]+)", text)
                    if match:
                        source[str(path.relative_to(MODEL)), line] = (match.start(1) + 1, match[1])
        self.assertTrue(source)
        for name, info in self.catalogue.items():
            pos = info["soubor"], info["radek"]
            column, local = source.pop(pos)
            self.assertTrue(name.endswith("." + local), (name, pos))
            self.assertEqual(info["sloupec"], column, name)
            self.assertEqual(info["modul"].replace(".", "/") + ".lean", pos[0])
            self.assertIn(info["druh"], proofs.KIND)
        self.assertFalse(source)

    def test_axiom_scope(self):
        # Kontrola axiomu vidi jen moduly nactene pres importy. Koren CzTax ji sam importuje a nic nedefinuje.
        modules = {".".join(path.relative_to(MODEL).with_suffix("").parts): path for folder in proofs.SCOPE
                   for path in (MODEL / f"{folder}.lean", *(MODEL / folder).rglob("*.lean"))}
        seen, queue = set(), ["CzTax.Proofs"]
        while queue:
            name = queue.pop()
            if name in modules and name not in seen:
                seen.add(name)
                queue += re.findall(r"^(?:public )?import (\S+)", modules[name].read_text(encoding="utf-8"), re.M)
        self.assertEqual(modules.keys() - seen, {"CzTax"})

    def verify_receipt(self, doc):
        # Vety o cislech vyhlasenych let do dokladu odhadu nepatri.
        catalogue = {name: info for name, info in self.catalogue.items()
                     if not (doc.get("odhad") and info["jenVyhlaseneRoky"])}
        index = doc["vetyKPravidlum"]
        self.assertEqual(index.keys(), doc["pravidla"].keys())
        self.assertTrue(any(not names for names in index.values()))
        for name, info in doc["vety"].items():
            original = catalogue[name]
            self.assertEqual(info["deklarace"], sorted(set(original["deklarace"]) & index.keys()))
            self.assertNotIn("jenVyhlaseneRoky", info)
            for field in ("soubor", "radek", "sloupec", "druh", "modul", "knihovna"):
                self.assertEqual(info[field], original[field])
        for rule, names in index.items():
            self.assertEqual(names, sorted(name for name, info in doc["vety"].items() if rule in info["deklarace"]))
            self.assertTrue(all(name in names for name, info in catalogue.items()
                                if info["knihovna"] == "CzLaw" and rule in info["deklarace"]))

    def test_annual(self):
        doc = run_model(dict(rok=2026, varianty=[dict(zamestnani=205700)]), "--json")
        self.verify_receipt(doc)
        for name, kind in [(EXAMPLE, "priklad"), (GENERAL, "obecna")]:
            self.assertIn(name, doc["vetyKPravidlum"][COMPUTE])
            self.assertEqual(doc["vety"][name]["druh"], kind)
            self.assertEqual(doc["vety"][name]["rozsah"], "cistyModel")
        self.assertEqual(doc["vety"]["CzLaw.Zdp.Dpfo.wage_thresholds"]["parametryRoku"],
                         [f"CzLaw.Zdp.Dpfo.p{year}" for year in range(2020, 2028)])
        self.assertIn("nemají vlastní důkaz", doc["rozsahDukazu"]["vstup"])
        self.assertEqual({v["knihovna"] for v in doc["vety"].values()}, {"CzLaw"})
        self.assertNotIn("vety", run_model(dict(rok=2026, varianty=[{}])))

    def test_estimate(self):
        """Obecna veta plati i pro odhad. Veta o cislech vyhlasenych let v jeho dokladu chybi."""
        trade = dict(osvc=dict(zivnost=800000))
        data = dict(rok=2027, varianty=[dict(trade, pojistne=dict(duchodoveHlavniMesicu=12)),
                                        dict(trade, pausalniRezim=dict(pasmo=1))])
        enacted = run_model(data, "--json")
        estimate = run_model(dict(data, rok=2028, odhad=dict(rustPrumerneMzdy=5, rustMinimalniMzdy=10)), "--json")
        for doc, published in [(enacted, True), (estimate, False)]:
            self.verify_receipt(doc)
            self.assertTrue("CzLaw.SocialniPojistne.Osvc.premiumFor_mono" in doc["vety"])
            self.assertEqual("CzLaw.Zdp.PausalniRezim.monthly_matches_annual" in doc["vety"], published)
            self.assertEqual("odhad" in doc["rozsahDukazu"], not published)

    def test_threshold(self):
        data = dict(rok=2026, varianty=[dict(osvc=dict(zivnost=293802), pojistne=dict(duchodoveVedlejsiMesicu=12))])
        clean, forms = [run_model(dict(data, korekce=mode), "--json") for mode in ("zadne", "formulare")]
        self.verify_receipt(forms)
        self.assertEqual([r["varianty"][0]["castky"]["duchodove"] for r in (clean, forms)], [0, 18877])
        self.assertNotIn(THRESHOLD, clean["vety"])
        self.assertEqual(forms["vety"][THRESHOLD]["rozsah"], "korekce")
        self.assertEqual(forms["vety"][THRESHOLD]["druh"], "priklad")
        self.assertEqual(forms["vety"][THRESHOLD]["parametryRoku"], ["CzLaw.Zdp.Dpfo.p2026"])
        self.assertIn("nelze převzít", forms["rozsahDukazu"]["korekce"])
        for name, info in clean["vety"].items():
            self.assertEqual(forms["vety"][name], info)
            self.assertEqual(info["rozsah"], "cistyModel")
        self.assertIn("jen čistý model", next(s for s in proofs.lines(forms) if EXAMPLE in s))

    def test_reports(self):
        path = EXAMPLES / "osvc.md"
        self.assertNotIn(proofs.TITLE, self.cli("spocitej", path))
        for args in [("spocitej", path, "--vety"), ("zprava", path), ("zprava", path, "--html")]:
            text = self.cli(*args)
            self.assertIn(proofs.TITLE, text)
            self.assertIn(EXAMPLE + " · model/" + self.catalogue[EXAMPLE]["soubor"], text)
            self.assertIn("jen čistý model", text)
        group = "CzViews.Zdp.Dpfo.Derivatives.joint_le_separate"
        decision = "CzTax.Linked.Decision.common_optimal"
        args = (PLAN, "--pruzkum", "Výplata", "--striktni")
        result = json.loads(self.cli("vyklady", *args, "--json"))
        for doc in result["doklady"]:
            self.verify_receipt(doc)
            self.assertEqual(doc["vety"][group]["rozsah"], "vyklad")
            self.assertEqual(doc["vety"][decision]["rozsah"], "vyber")
            self.assertFalse(any(".Contracts." in name for name in doc["vety"]))
        for text in [self.cli("vyklady", *args, "--vety"), self.cli("zprava", *args, "--vyklady", "--html")]:
            self.assertEqual(text.count(decision), 1)
            self.assertEqual(text.count(group), 1)
        self.assertIn("CzViews.Zdp.Dpfo.Contracts.premium_once",
                      self.cli("vyklady", EXAMPLES / "kontrakty.md", "--ucel", "dan", "--vety"))

    def test_snapshot(self):
        old = snapshots.create(dict(rok=2026, varianty=[dict(zamestnani=600000)]), {})
        new = deepcopy(old)
        new["vysledek"]["doklady"][0]["vety"][EXAMPLE]["radek"] += 1
        diff = snapshots.compare(old, new)
        self.assertEqual(diff["vysledky"], [])
        self.assertEqual([v["pole"] for v in diff["vety"]], ["2026 / " + EXAMPLE])
        for key in ("vety", "vetyKPravidlum", "rozsahDukazu"):
            del old["vysledek"]["doklady"][0][key]
        self.assertTrue(snapshots.compare(old, new)["vety"])

    def test_receipts_are_independent(self):
        """Citace a vyklady se v jednom behu ctou jednou. Zmena dokladu nesmi pronikout do dalsiho, zmenene uryvky se
        musi dohledat znovu."""
        computed, evidence = with_quotes(dict(rok=2026, varianty=[dict(zamestnani=600000)]))
        first = build_receipt(computed, evidence)
        expected = deepcopy(first)
        for citation in (c for group in first["pravidla"].values() for c in group):
            citation.clear()
        for note in first["vyklady"].values():
            note.clear()
        self.assertEqual(build_receipt(computed, evidence), expected)
        changed = deepcopy(evidence)
        for quote in changed["quotes"]:
            quote["text"] += " (změna)"
        rules = build_receipt(computed, changed)["pravidla"]
        self.assertEqual(rules.keys(), expected["pravidla"].keys())
        self.assertTrue(all(c["text"].endswith(" (změna)") for group in rules.values() for c in group))


if __name__ == "__main__":
    unittest.main()
