#!/usr/bin/env python3
"""Kontrola zaznamu E2E a prehrani dolozenych vypoctu bez spousteni agentu."""

from collections import Counter
from copy import deepcopy
from functools import cache, partialmethod
from hashlib import sha256
import re
import unittest

from e2e_index import CRITERIA, E2E, RATINGS, VISITS, assignments, description, rating, read_json, render
from e2e_prepare import prepare
from fixtures import ROOT, temporary_directory
from fixtures.visits import query
from model_cli import MODEL_BIN, with_quotes
import proofs
from receipt import model_notes, witnesses
from scenarios import compile_document
from snapshot_diff import proof_references
import snapshots
from source_batch import manifest
from year_transfers import amount

# Snimky pred rozsirenim na rok 2024. Na nove zaznamy stejneho zadani zmeny neaplikujeme.
MANIFEST_2025_2027 = "c611a239bc41749d876acd04abb1fd421600b0c3c073083ab3ffdebc60584685"


RECORDS = sorted((E2E / "vysledky").glob("*/*/beh.json"))


def amounts(result):
    return [item["hodnota"] for item in result["kontrola"]["polozky"]]


def preserves_history(before, after):
    # Nova varianta muze pribyt i uprostred. Kazdou puvodni polozku hledame az za predchozi shodou.
    remaining = iter(after)
    return all(item in remaining for item in before)


@cache
def annual_evidence(year):
    _, evidence = with_quotes(dict(rok=year, varianty=[{}]))
    return list(witnesses(evidence["quotes"], manifest(), year)), evidence["vety"]


def expect_declaration(doc, name, beside):
    """Nove pravidlo i s citacemi pribude jen k dokladum, ktere uz pouzivaly pravidlo beside."""
    rows = [row for row in doc.get("doklady", doc["varianty"]) if beside in row["deklarace"]]
    if rows:
        doc["pravidla"][name] = [quote for ids, quote in annual_evidence(doc["rok"])[0] if name in ids]
    for row in rows:
        row["deklarace"] = sorted({*row["deklarace"], name})


def expect_personal_credits(result):
    """Slevy podle osobnich pomeru se oddelily od souctu § 35ba, ktery ma od roku 2027 i slevu na evidenci trzeb. Vety, ktere
    dnes misto o souctu mluvi jen o nich, proto maji i jinou vazbu."""
    total, personal = "CzLaw.Zdp.Dpfo.credits35ba", "CzLaw.Zdp.Dpfo.personalCredits"
    for doc in snapshots.documents(result):
        expect_declaration(doc, personal, total)
        catalogue = annual_evidence(doc["rok"])[1]
        for name, entry in doc.get("vety", {}).items():
            current = catalogue.get(name, {}).get("deklarace", [])
            if total in entry["deklarace"] and personal in current and total not in current:
                entry["deklarace"] = sorted({*entry["deklarace"], personal} - {total})


# Slevy na pojistnem zmenily jen dovetek tri poznamek. Vypocty bez slevy zustaly stejne. Strop zahranicniho zapoctu
# zaokrouhluje vychozi vystup krome podilu i na halere. Dan si halere ponecha az do odecteni zapoctu.
REWORDED = {
    "foreign-credit.base": [
        ("pred slevami, v roce 2020", "pred slevami s presnosti na halere, v roce 2020"),
        ("Cisty model pocita podil presne. Vychozi vystup zaokrouhli procentni podil v obecnem zakladu na dve desetinna mista podle",
         "Cisty model pocita podil i strop presne. Vychozi vystup zaokrouhli v obecnem zakladu procentni podil na dve desetinna "
         "mista a strop na halere podle"),
        ("Dan po zapoctu zaokrouhli oba na cele koruny nahoru (§ 146 odst. 1 danoveho",
         "V samostatnem zakladu od roku 2021 omezi zapocet 15 % zahranicniho prijmu. "
         "Na cele koruny nahoru zaokrouhli oba az dan po zapoctu (§ 146 odst. 1 a 3 danoveho")],
    "salary.employer": [("spolecna bezna sazba bez slev na pojistnem.",
                         "jen bezna sazba a pred slevami. Zvysene sazby pocita modul Activities, slevy modul Discounts.")],
    "salary.insurance": [("a slev na pojistnem,", "a pred slevami na pojistnem,")],
    "employee-insurance.scope": [(", bez slev na pojistnem.", ". Zkracene zapisy mezd a dohod slevy na pojistnem nenesou.")],
}


# Presuny z puvodniho Dpfo/Model.lean. Cil nezavisle na dnesnim zdroji urcuje ID poznamky.
MOVED_NOTES = {
    "Taxpayer": ("annual.residence", "derivatives.scope", "occasional.agriculture", "personal.entitlement",
                 "preschool.eligibility", "retirement.certificate", "sales-registration.first", "securities.redemption"),
    "TaxBase": ("actual-expenses.eligible", "aggregate.holding", "business.allocation", "capital.net", "crypto.types",
                "employment.annual", "flat-expenses.precision", "flat-rent.precision", "ordinary.base", "rent.marital",
                "transition.direction"),
    "IncomeTax": ("gift.eligibility", "gift.precision", "mortgage-mixed.limit", "mortgage-mixed.months",
                  "mortgage.allocation", "mortgage.eligibility", "ordinary.solidarity", "ordinary.solidarity-loss"),
    "Credits": ("children.income", "personal.invalidity", "preschool.agreement", "sales-registration.rounding"),
}
MOVED_THEOREMS = {
    ("Dpfo", "Model", "TaxBase"): ("Transfers.gain_withTaxable", "Transfers.limit_unchanged", "derivative_contribution",
                                   "derivative_empty", "derivative_gain_nonneg", "derivative_proceeds", "derivative_single"),
    ("Dpfo", "Theorems", "Properties"): (
        "childBenefit_nonneg", "childrenBenefit_nonneg", "credits35ba_empty", "deductions_bounds", "deductions_empty",
        "eligible_bonus_amount", "employment_protected", "empty_business_expenses", "empty_business_income",
        "empty_rent_expenses", "giftDeduction_zero", "interest_nonneg", "otherTaxableIncome_empty", "partial10_empty",
        "partial7_flat_le_actual_iff", "positive_bonus_iff", "positive_bonus_zero_tax", "result_bounds", "tax16_below",
        "tax16_exact_hundreds", "tax16_marginal", "tax16_mono", "taxBase_nonneg", "trade_cap",
    ),
    ("Dpfo", "Theorems", "Employee"): (
        "employee_after_loss", "employee_annualNet", "employee_cash", "employee_cash_same_hundred",
        "employee_deductions", "employee_first_tax", "employee_more_pays", "employee_more_pays_hundreds",
        "employee_net", "employee_partial10", "employee_pays_from", "employee_reducedBase", "employee_taxBase",
        "employee_zero_tax", "parent_cash", "parent_more_pays",
    ),
    ("Dpfo", "Theorems", "Examples"): (
        "assessment_limit_change", "bonus_income_example", "capital_example", "child_benefit_examples",
        "disability_credit_examples", "gift_cap_change", "housing_limits", "other_income_example",
        "other_income_limits", "personal_credit_examples", "personal_credit_sum", "prior_loss_example",
        "rate_thresholds", "savings_examples", "separate_assessment", "solidarity_2020", "solidarity_prior_loss",
        "tax_examples", "transition_adjustments", "transition_example", "unused_loss_example", "yearly_amounts",
    ),
    ("PausalniRezim", "BreakEven", "Levies"): ("ordinaryLevy_eq", "ordinaryLevy_mono", "ordinaryLevy_step"),
    ("PausalniRezim", "TradeBoundary", "Levies"): ("tradeLevy_mono",),
}


def expect_split_modules(doc):
    """V kopii stareho dokladu zmenime jen zname dvojice identifikatoru a puvodniho souboru."""
    for module, keys in MOVED_NOTES.items():
        for key in keys:
            entry = doc["vyklady"].get(key)
            if entry and entry["soubor"] == "CzLaw/Zdp/Dpfo/Model.lean":
                entry["soubor"] = f"CzLaw/Zdp/Dpfo/{module}.lean"
    for (topic, old, new), names in MOVED_THEOREMS.items():
        for name in names:
            entry = doc.get("vety", {}).get(f"CzLaw.Zdp.{topic}.{name}")
            if (entry and entry["modul"] == f"CzLaw.Zdp.{topic}.{old}"
                    and entry["soubor"] == f"CzLaw/Zdp/{topic}/{old}.lean"):
                entry.update(modul=f"CzLaw.Zdp.{topic}.{new}", soubor=f"CzLaw/Zdp/{topic}/{new}.lean")


def expect_needed_caps(result):
    """Zaokrouhleny strop zapoctu dnes doklad uvadi jen tehdy, kdyz zmeni zapoctenou dan. Starsi doklady zapisovaly kazdy
    nepresny podil, i kdyz zapocet omezila az zaplacena dan. S posledni korekci odpadnou i jeji vety."""
    for doc in snapshots.documents(result):
        rows = doc.get("doklady", doc["varianty"])
        corrected = any(row.get("korekce") for row in rows)
        for row in rows:
            for change in list(row.get("korekce", [])):
                if change["radek"] == "324 (%)":
                    share = min(amount(change["presne"]), amount(change["podleFormulare"])) / 100
                    if amount(row["radky"]["zapocet § 38f: obecny zaklad"]) <= amount(row["radky"]["dan § 16"]) * share:
                        row["korekce"].remove(change)
        if corrected and "vety" in doc and not any(row["korekce"] for row in rows):
            doc["vety"] = {name: entry for name, entry in doc["vety"].items() if entry["knihovna"] != "CzFixes"}


def expect_exact_tax(result):
    """Dan pred zapoctem si od roku 2021 nechava halere vyssi sazby. Veta o techto letech proto misto cele castky popisuje
    vypocet v halerich."""
    for doc in snapshots.documents(result):
        if entry := doc.get("vety", {}).get("CzLaw.Zdp.Dpfo.beforeCredit_later"):
            details = {"CzLaw.Zdp.Dpfo.reducedBase", "CzLaw.Zdp.Dpfo.tax16Halere"}
            entry["deklarace"] = sorted({*entry["deklarace"], *details & set(doc["pravidla"])})


def expect_moved_lines(result):
    """Poznamka modelu i veta se ve zdroji smi posunout a k pravidlu smi pribyt nova citace i veta. Mimo vyjmenovane
    presuny dal porovnavame i soubor. Zmizela nebo zmenena puvodni citace ci veta zustane rozdilem."""
    for doc in snapshots.documents(result):
        expect_split_modules(doc)
        for key, entry in doc["vyklady"].items():
            entry["radek"] = model_notes()[key]["radek"]
            for change in REWORDED.get(key, ()):
                entry["text"] = entry["text"].replace(*change)
        citations, catalogue = annual_evidence(doc["rok"])
        for rule, quotes in doc["pravidla"].items():
            current = []
            for ids, quote in citations:
                if rule in ids and quote not in current:
                    current.append(quote)
            if preserves_history(quotes, current):
                doc["pravidla"][rule] = current
        if "vety" not in doc:
            continue
        original = doc["vety"]
        for name, entry in original.items():
            if name in catalogue:
                entry.update({key: catalogue[name][key] for key in ("radek", "sloupec")})
        proofs.attach(doc, catalogue)
        doc["vety"].update(original)


def expect_employers(result):
    """Rocni souhrn zamestnavatelu do starsich dokladu secteme z jejich vlastnich vyplat."""
    for doc in snapshots.documents(result):
        for work in (row["prace"] for row in doc.get("doklady", doc["varianty"]) if "prace" in row):
            employers = {}
            for slip in work["vyplaty"]:
                insurance = sum(slip[kind + who] for kind in ("socialni", "zdravotni") for who in ("Zamestnance", "Zamestnavatele"))
                gross = sum(part["hodnota"] for contract in slip["vztahy"] for part in contract["slozky"])
                total = employers.setdefault(slip["platce"], Counter())
                total.update(ciste=slip["ciste"], nepenezni=gross - slip["penezni"], odvodPojistneho=insurance,
                             zalohy=slip["zaloha"], bonusy=slip["bonus"], naklad=slip["naklad"],
                             odvodDane=slip["zaloha"] - slip["bonus"] + slip["srazka"])
            work.setdefault("zamestnavatele", [dict(total, platce=payer) for payer, total in employers.items()])


def expect_applied_credits(result):
    """Starsi doklady pocitaly do uplatnenych slev i zapocet zahranicni dane."""
    for doc in snapshots.documents(result):
        for row in doc.get("doklady", doc.get("varianty", [])):
            rows = row.get("radky", {})
            if credit := rows.get("zapocet § 38f: obecny zaklad"):
                rows["uplatnene slevy § 35ba"] = min(rows["narok na slevy § 35ba"], rows["dan § 16"] - credit)


def expect_omissions(result):
    """Vystup nove rekne, co pocita za vynechane pole. V 0007 to jsou v kazde variante mesice deti, v 0018 urazove
    pojisteni firmy."""
    control = result["kontrola"]
    added = []
    for index, item in enumerate(control["polozky"]):
        if item.get("subjekt") == "dilna":
            code, field, message = ("mzda.urazove", "dilna.urazovePojisteni",
                                    "Náklad firmy nezahrnuje úrazové pojištění zaměstnanců. Doplňte urazovePojisteni.")
        elif "subjekt" not in item:
            code, field, message = ("rok.cely", "osobni.deti",
                                    "Zvýhodnění na děti počítáme za celý rok. Pokud to neplatí, doplňte mesice.")
        else:
            continue
        added.append(dict(id=code, druh="predpoklad", rok=item["rok"], nazev=item["nazev"], index=index, pole=field, zprava=message))
    control["upozorneni"][:0] = added


def differences(comparison):
    """Model, predpisy a podklady popisuji puvod snimku, ne jeho vysledek."""
    origin = ("prepocet", "model", "predpisy", "podklady")
    return {key: value for key, value in comparison.items() if key not in origin}


def expect_earlier_periods(result):
    """Pro puvodni doklady 0019, 0023 a 0024 doplnime jen zmeny souvisejici s roky 2020 az 2024."""
    for doc in snapshots.documents(result):
        for key, entry in doc["vyklady"].items():
            if key == "foreign-credit.base":
                entry["text"] = entry["text"].replace(
                    "v samostatnem zakladu dan podle § 16a.",
                    "v roce 2020 vcetne solidarniho zvyseni. U samostatneho zakladu od roku 2021 je to dan podle § 16a."
                ).replace("EPO za roky 2025 a 2026.", "EPO za roky 2020 az 2026.")
            elif key == "foreign-credit.scope":
                entry["text"] = entry["text"].replace("Metodu vynetí,", "Metodu vyneti,")
    expect_personal_credits(result)
    expect_needed_caps(result)
    expect_moved_lines(result)
    expect_employers(result)
    for doc in snapshots.documents(result):
        if doc["rok"] != 2025:
            # Evidence cerpani limitu benefitu a rozsireni platnosti vykladu derivatu.
            expect_declaration(doc, "CzLaw.Zdp.Mzdy.earnings", "CzLaw.Zdp.Mzdy.exempt")
            for row in doc["doklady"]:
                for view in row.get("pouziteVyklady", []):
                    if view["otazka"] == "derivatives.grouping":
                        view["roky"][:0] = [2020, 2021, 2022, 2023, 2024]
        # Nova deklarace zachovava halere solidarniho zvyseni pred zapoctem.
        expect_declaration(doc, "CzLaw.Zdp.Dpfo.beforeCredit", "CzLaw.Zdp.Dpfo.computeCredited")
        # Zbyvajici korekce dokladaji i vypocty DPFDP5 a DPFDP6.
        for row in doc["doklady"]:
            for correction in row.get("korekce", []):
                if correction["overenoProObdobi"] == [2024, 2025, 2026]:
                    correction["overenoProObdobi"][:0] = [2020, 2021, 2022, 2023]
        # Vazby na vety i jejich zdrojove polohy odpovidaji dnesnimu katalogu Leanu.
        proofs.attach(doc, annual_evidence(doc["rok"])[1])


def expect_unverified_cash(result):
    """V 0023 a 0024 je ve vsech variantach jediny investor s vypisem bez zustatku."""
    plans = snapshots.documents(result)
    brokers = [doc["broker"] for plan in plans for doc in plan["doklady"] if "broker" in doc]
    if not brokers or any("hotovost" in broker for broker in brokers):
        return False
    for broker in brokers:
        broker["hotovost"] = dict(stav="neovereno", ucty=[], chyby=[], kPosouzeni=[])
    for plan in plans + ([result] if result["druh"] == "vyklady" else []):
        control = plan["kontrola"]
        notices = []
        for index, item in enumerate(control["polozky"]):
            context = {k: item[k] for k in ("rok", "nazev", "vyklad", "korekce") if k in item}
            notices.append(dict(context, id="broker.hotovost", druh="predpoklad", index=index,
                                pole=item["subjekt"] + ".broker.zustatky",
                                zprava="Hotovost na účtu nebyla ověřena proti zůstatkům."))
        control["upozorneni"] = sorted(notices + control["upozorneni"], key=lambda n: n["index"])
    return True


class E2ETests(unittest.TestCase):
    def test_index(self):
        self.assertEqual((E2E / "README.md").read_text(encoding="utf-8"), render(), "Spusťte just e2e-index")
        for slug, profile in read_json(E2E / "profily.json").items():
            self.assertRegex(slug, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            for key in ("agent", "model", "effort"):
                self.assertTrue(profile[key])

    def test_case_numbers(self):
        root = temporary_directory(self)
        cards = root / "zadani"
        cards.mkdir()
        for number in ("0100", "1000", "0099"):
            (cards / f"{number}.md").write_text(f"# {number} · Zkouška\n", encoding="utf-8")
        self.assertEqual(list(assignments(root)), ["0099", "0100", "1000"])
        (cards / "01.md").write_text("# 01 · Zkouška\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            assignments(root)

    def test_separate_visits(self):
        profiles = read_json(E2E / "profily.json")
        root = temporary_directory(self)
        prepared = list(prepare(root, ["0007", "0023"], profiles))
        self.assertEqual(len(prepared), 2 * len(profiles))
        for folder, command in prepared:
            profile = profiles[folder.name]
            self.assertIn(profile["model"], command)
            self.assertIn(profile["effort"], command)
            for name in VISITS:
                self.assertEqual({f.name for f in (folder / name).iterdir()},
                                 {"skills", "doc", "alenka", "model"})
                self.assertTrue((folder / name / "model/.lake/build/bin/alenka-model").samefile(MODEL_BIN))
                self.assertTrue((folder / name / "model/lakefile.toml").samefile(ROOT / "model/lakefile.toml"))
                self.assertTrue((folder / name / "skills/alenka-dane/SKILL.md").is_file())
                self.assertTrue((folder / name / "alenka").samefile(ROOT / "alenka"))
            (folder / "prvni/plan.md").touch()
            self.assertFalse((folder / "druha/plan.md").exists())

    def test_failed_attempt(self):
        # I pokus bez planu musi byt videt. Druhou navstevu nelze oznacit za uspesnou.
        scores = dict.fromkeys(CRITERIA, "nezjisteno")
        scores["ulozeni"] = "ne"
        agent = dict(agent="Codex CLI", verze=None, model=None, effort=None)
        record = dict(druh="rozhovor", navstevy=[agent], hodnoceni=scores)
        self.assertEqual(rating(record), "nesplněno")
        self.assertIn("neznámé", description(record))
        scores["predani"] = "ano"
        with self.assertRaises(ValueError):
            description(record)
        record["navstevy"].append(dict(agent, agent="Claude Code"))
        self.assertIn(" → Claude Code", description(record))

    def test_preserves_history(self):
        first = dict(nazev="Bez smlouvy", hodnota=None)
        added = dict(nazev="Se smlouvou", hodnota=113350)
        last = dict(nazev="Bez platby", hodnota=107100)
        previous = [first, last]
        self.assertTrue(preserves_history(previous, [first, added, last]))
        self.assertFalse(preserves_history(previous, [first, added]))
        self.assertFalse(preserves_history(previous, [dict(first, hodnota=0), added, last]))
        self.assertFalse(preserves_history(previous, [last, added, first]))

    def check_record(self, path):
        folder = path.parent
        case = folder.parent.name
        record = read_json(path)
        text = (folder / "rozhovor.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(f"# {case} · "))
        self.assertIn(f"](../../../zadani/{case}.md)", text)
        self.assertIn("](beh.json)", text)
        self.assertEqual(record["druh"], "rozhovor")
        self.check_conversation(folder, record, text)

    def test_every_record_has_test(self):
        methods = [name for name in dir(self) if name.startswith("test_record_")]
        self.assertTrue(RECORDS)
        self.assertEqual(len(methods), len(RECORDS))

    def check_conversation(self, folder, record, text):
        scores = record["hodnoceni"]
        self.assertTrue(record["uzivatel"])
        transcript, assessment = text.split("\n## Hodnocení\n")
        row = "| " + " | ".join(RATINGS[scores[key]] for key in CRITERIA) + " |"
        self.assertIn(row, assessment.splitlines())
        first = transcript.split("\n## První návštěva\n", 1)[1]
        parts = first.split("\n## Druhá návštěva\n")
        self.assertEqual(len(parts), len(record["navstevy"]))
        previous = None
        for name, visit, part in zip(VISITS, record["navstevy"], parts):
            self.assertIn("**Uživatel**", part)
            self.assertIn("**Agent**", part)
            self.assertIn("\n> ", part)
            root = folder / name
            files = {f.relative_to(root).as_posix(): sha256(f.read_bytes()).hexdigest()
                     for f in root.rglob("*") if f.is_file()}
            self.assertEqual(files, visit["soubory"])
            for filename in files:
                self.assertIn(f"]({name}/{filename})", part)
            if name == "druha" and scores["historie"] == "ano":
                for filename, digest in record["navstevy"][0]["soubory"].items():
                    if filename != "plan.md":
                        self.assertEqual(files.get(filename), digest, filename)
            for filename in visit.get("prilohy", []):
                source = E2E / "zadani" / filename
                self.assertIn(f"](../../../zadani/{filename})", text)
                if scores["historie"] == "ano":
                    self.assertEqual(source.read_bytes(), (root / source.name).read_bytes())
            if visit["kontrola"] is None:
                self.assertNotEqual(scores["vypocet"], "ano")
                continue
            current = self.replay(root / "plan.md", visit["kontrola"])
            if previous is not None and scores["historie"] == "ano":
                for label, before, after in zip(("vstupy", "výsledky"), previous, current):
                    self.assertTrue(preserves_history(before, after), f"Změnily se původní {label} nebo jejich pořadí.")
            previous = current
            for snapshot in visit.get("snimky", []):
                self.assertIn(snapshot, files)
                comparison = query("snimek", "porovnej", root / snapshot)
                self.assertTrue(comparison["shodaVstupu"])
                expected = snapshots.load(root / snapshot)
                if folder.parent.name in ("0019", "0023", "0024") and expected["model"]["manifest"] == MANIFEST_2025_2027:
                    # Archiv zustane beze zmen. Po doplneni ocekavanych rozdilu porovname cely otisk.
                    original = deepcopy(expected["vysledek"])
                    expect_earlier_periods(expected["vysledek"])
                    expect_applied_credits(expected["vysledek"])
                    if folder.parent.name in ("0023", "0024"):
                        self.assertTrue(expect_unverified_cash(expected["vysledek"]))
                    self.assertFalse(comparison["shodaVysledku"])
                    self.assertEqual(comparison["vyklady"], snapshots.changes(
                        snapshots.references(original, "vyklady"), snapshots.references(expected["vysledek"], "vyklady")))
                    self.assertEqual([change["pole"] for change in comparison["vety"] if "po" not in change], sorted(
                        set(proof_references(original)) - set(proof_references(expected["vysledek"]))))
                    self.assertEqual(comparison["vysledky"], snapshots.amendments(original, expected["vysledek"]))
                    self.assertEqual(comparison["kontrola"],
                                     snapshots.changes(original["kontrola"], expected["vysledek"]["kontrola"]))
                    comparison = snapshots.compare(expected)
                moved = deepcopy(expected["vysledek"])
                expect_personal_credits(moved)
                expect_needed_caps(moved)
                expect_exact_tax(moved)
                expect_moved_lines(moved)
                expect_employers(moved)
                expect_applied_credits(moved)
                if folder.parent.name in ("0007", "0018"):
                    expect_omissions(moved)
                self.assertEqual(differences(comparison), differences(
                    snapshots.compare(expected, dict(expected, vysledek=moved))))

    def replay(self, path, check):
        # Z textu rozhovoru ani z vystupu agenta nikdy nespoustime prikazy.
        views = check.get("vyklady")
        ready = bool(check.get("chybi"))
        doc = compile_document(path, ready=ready, survey=views["pruzkum"] if views else None)
        key = "roky" if doc.series else "varianty"
        if check["ucel"] == "inkaso":
            variants = query("dph", path)["varianty"]
            self.assertEqual([v["penize"]["inkaso"] for v in variants], check["hodnoty"])
            return doc.data[key], variants
        args = ["--ucel", check["ucel"]]
        if ready:
            pending = query("otazky", path)["oddily"]
            missing = {v["nazev"]: [item["pole"] for item in v["chybi"]] for v in pending if v["chybi"]}
            self.assertEqual(missing, check["chybi"])
        if None not in check["hodnoty"]:
            args.append("--striktni")
        if "subjekt" in check:
            args.extend(["--subjekt", check["subjekt"]])
        if views:
            return self.replay_views(path, doc, args, check)
        selection = ["--pripravene"] if ready else []
        result = query("roky" if doc.series else "spocitej", path, *args, *selection)
        self.assertEqual(amounts(result), check["hodnoty"])
        if None in check["hodnoty"] and not doc.series:
            # Neurceny vysledek puvodni varianty nesmi skryt chybu v doplnene variante.
            for item in result["kontrola"]["polozky"]:
                if item["hodnota"] is not None:
                    strict = query("spocitej", path, *args, "--varianta", item["nazev"], "--striktni")
                    self.assertEqual(amounts(strict), [item["hodnota"]])
        if survey := check.get("pruzkum"):
            choices = query("spocitej", path, *args, "--pruzkum", survey["nazev"])
            self.assertEqual(amounts(choices), survey["hodnoty"])
            if "vitezove" in survey:
                self.assertEqual(choices["rozhodnuti"]["vitezove"], survey["vitezove"])
            if "nepripustne" in survey:
                group, = choices["skupiny"]
                self.assertEqual(group["nepripustne"], survey["nepripustne"])
                self.assertEqual(group["hodnota"], survey["maximum"])
        return doc.data[key], result[key]

    def replay_views(self, path, doc, args, check):
        # Ulozena volba seskupeni smi zmenit jen vyber vetve, ne puvodni porovnani.
        views = check["vyklady"]
        args.extend(["--pruzkum", views["pruzkum"]])
        result = query("vyklady", path, *args, "--obe-korekce")
        self.assertEqual(amounts(result), check["hodnoty"])
        self.assertEqual([r["jedinySpolecny"] for r in result["zavery"]], views["vitezove"])
        choice = views["volba"]
        for branch in result["vetve"]:
            self.assertEqual(branch.pop("ulozeno"), branch["id"] == choice)
        if choice:
            selected = query("spocitej", path, *args)
            self.assertEqual(selected["rozhodnuti"]["vitezove"], views["vitezove"][:1])
            for variant in doc.data["varianty"]:
                person = variant["udaje"].get(check["subjekt"], {})
                if "volbaVykladu" in person:
                    self.assertEqual(person.pop("volbaVykladu"), {"seskupeni": choice})
        return doc.data["varianty"], result["vetve"]


# Kazdy zaznam ma vlastni test. Prehrani trva nejdele z cele sady a kontrola ho tak rozdeli mezi vic procesu.
for record_path in RECORDS:
    name = re.sub(r"\W", "_", f"test_record_{record_path.parent.parent.name}_{record_path.parent.name}")
    setattr(E2ETests, name, partialmethod(E2ETests.check_record, record_path))


if __name__ == "__main__":
    unittest.main()
