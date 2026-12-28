"""Obsah rocni zpravy nad hotovym dokladem a prepoctem hranic."""

from collections import Counter
from dataclasses import dataclass
from typing import Literal

import proofs
import review
from model_cli import form_notes
from presentation import LABELS, correction_value, money, more_or_less, settlement, tax_base_change
from view_descriptions import description

KINDS = {"strop": "strop", "mez": "mez", "prah": "práh"}
# Kolik nejblizsich hranic zprava u varianty uvede.
NEAREST = 3


@dataclass(frozen=True)
class Section:
    title: str
    items: list[str]
    numbered: bool = False
    role: Literal["list", "scope", "corrections", "proofs"] = "list"


@dataclass(frozen=True)
class Comparison:
    ranked: list[int]
    skipped: list[int]
    bases: dict[int, int]

    def display_order(self, outcome):
        if not outcome:
            return self.ranked + self.skipped
        # U pruzkumu poradi urcuje tabulka. Nahore je vychozi kombinace vcetne spolupracujici osoby.
        first = outcome.records.get(outcome.name(cell), []) if (cell := outcome.start()) else []
        count = len(self.ranked) + len(self.skipped)
        return [*first, *(i for i in range(count) if i not in first)]


def partner_labels(names, groups):
    """Rozlisime jen opakovana jmena. I cely popisek uz muze byt nazvem jine varianty."""
    counts = Counter(names)
    labels = {}
    for group in groups:
        for i in group.people[1:]:
            if counts[names[i]] == 1:
                continue
            title = f"{names[i]} · spolupracující osoba ve variantě {names[group.primary]}"
            label, number = title, 1
            while label in counts:
                number += 1
                label = f"{title} ({number})"
            labels[i] = label
            counts[label] = 1
    return labels


class ReportPeople:
    """Pri shode jmen doplnime roli jen ve zprave. Nazvy vstupnich variant zustanou beze zmeny."""

    def __init__(self, receipt, outcome=None):
        self.groups = review.annual_sections(receipt, receipt["kontrola"])
        self.outcome = outcome
        names = [v["nazev"] for v in receipt["varianty"]]
        focus = outcome.focus() if outcome else ()
        self.focus = [group for group in self.groups if not outcome or names[group.primary] in focus]
        self.labels = partner_labels(names, self.groups)
        self.separate = set(self.labels.values())

    def who(self, names):
        """Pruzkum zkrati vycet kombinaci. Osoby s doplnenou roli uvedeme zvlast."""
        if not self.outcome:
            return ", ".join(names)
        if not self.separate:
            return self.outcome.groups.who(names)
        grouped = self.outcome.groups.who(name for name in names if name not in self.separate)
        extra = dict.fromkeys(name for name in names if name in self.separate)
        return ", ".join(filter(None, [grouped, *extra]))

    def display(self, receipt):
        if not self.labels:
            return receipt
        variants = [dict(v) for v in receipt["varianty"]]
        for i, label in self.labels.items():
            variants[i]["nazev"] = label
        for group in self.groups:
            if group.base:
                for i, base in zip(group.people, group.base.people):
                    variants[i]["zaklad"] = variants[base]["nazev"]
        control = receipt["kontrola"]
        items = [dict(item, nazev=variants[i]["nazev"]) for i, item in enumerate(control["polozky"])]
        notices = [dict(note, nazev=variants[note["index"]]["nazev"]) for note in control["upozorneni"]]
        return dict(receipt, varianty=variants, kontrola=dict(control, polozky=items, upozorneni=notices))


@dataclass(frozen=True)
class Report:
    sections: list[Section]
    comparison: Comparison
    people: ReportPeople


def comparison(control, groups):
    items = control["polozky"]
    ranked, skipped = [], []
    for i, item in enumerate(items):
        if item["srovnatelne"]:
            ranked.append(i)
        else:
            skipped.append(i)
    ranked.sort(key=lambda i: items[i]["hodnota"], reverse=control["ucel"] == "tok")
    bases = {group.primary: group.base.primary for group in groups if group.comparable}
    return Comparison(ranked, skipped, bases)


def citation(quote):
    return f"{quote['ustanoveni']} ({quote['zneni']}): „{quote['text']}“"


def ranking(receipt, comparison, people):
    outcome, who = people.outcome, people.who
    variants = receipt["varianty"]
    control = receipt["kontrola"]
    purpose = control["ucel"]
    title = {"tok": "Pořadí podle toho, kolik zbude", "odvody": "Pořadí podle odvodů",
             "dan-celkem": "Pořadí podle celkové daně", "duchodove": "Pořadí podle důchodového pojistného OSVČ",
             "zdravotni": "Pořadí podle zdravotního pojistného OSVČ",
             "dan": "Pořadí podle roční daně po bonusu", "doplatek": "Vypořádání daně podle výše doplatku"}[purpose]
    label = review.beside_amount(review.PURPOSES[purpose][1])
    ranked = []
    for i in comparison.ranked:
        v = variants[i]
        value = control["polozky"][i]["hodnota"]
        line = f"{v['nazev']}: {label} {money(value)}"
        if purpose == "tok":
            line += f", odvody {money(v['castky']['odvody'])}"
        ranked.append(line)
    if comparison.skipped:
        yield Section("Mimo pořadí", [variants[i]["nazev"] for i in comparison.skipped])
    source = outcome.notices(control) if outcome else control
    notes, other = [], []
    for notice in source["upozorneni"]:
        if notice["id"].startswith("pausalni."):
            notes.append((notice["nazev"], notice["zprava"]))
        else:
            other.append(notice)
    if scope := list(review.warnings(dict(source, upozorneni=other), who=who if outcome else None)):
        yield Section("Rozsah a předpoklady", scope, role="scope")
    yield Section(title, ranked or ["Pro toto srovnání chybějí úplné varianty."], bool(ranked))
    if outcome:
        notes = [(who([name for name, other in notes if other == note]), note) for note in dict.fromkeys(note for _, note in notes)]
    notes = [f"{name} · {note}" for name, note in notes]
    if notes:
        yield Section("Podmínky a skutečné platby", notes)


def amounts(receipt):
    variants = receipt["varianty"]
    for variant in variants:
        for view in variant.get("pouziteVyklady", []):
            yield Section("Použité výklady · " + variant["nazev"], list(description(view)))
    parts = [f"{v['nazev']}: " + ", ".join(f"{LABELS[k]} {money(v['castky'][k])}" for k in LABELS
                                          if k not in ("odvody", "tokPoOdvodech") and v["castky"][k] is not None)
             for v in variants]
    yield Section("Složení odvodů", parts)
    balances = []
    for v, item in zip(variants, receipt["kontrola"]["polozky"]):
        source = receipt["vstup"]["varianty"][item["oddil"]]
        rows = settlement(v, source) if "spoluprace" not in source else []
        if rows:
            balances.append(v["nazev"] + " · " + ", ".join(f"{key} {value}" for key, value in rows))
    if balances:
        yield Section("Vypořádání DPFO", balances)
    changes = [f"{v['nazev']} – {note}" for v in variants for note in form_notes(v, correction_value)]
    status = "Čistý výpočet bez korekcí." if receipt["korekce"] == "zadne" else "Zapnuté korekce žádnou hodnotu nezměnily."
    yield Section("Korekce podle formulářů", changes or [status], role="corrections")


def differences(receipt, compared):
    variants = receipt["varianty"]
    control = receipt["kontrola"]
    purpose = control["ucel"]
    label = review.beside_amount(review.PURPOSES[purpose][1])
    changes = []
    items = control["polozky"]
    for i, v in enumerate(variants):
        if "zaklad" not in v:
            continue
        base = compared.bases.get(i)
        prefix = f"{v['nazev']} proti variantě {v['zaklad']}"
        if base is None:
            changes.append(f"{prefix}: různé nebo neúplné podklady, rozdíl neuvádíme.")
            continue
        if purpose == "tok":
            delta = v["rozdilProtiZakladu"]
            changes.append(f"{prefix}: odvody {money(delta['odvody'])}, zbude {more_or_less(delta['tokPoOdvodech'])}")
        else:
            changes.append(f"{prefix}: {label} {money(items[i]['hodnota'] - items[base]['hodnota'])}")
        if tax := tax_base_change(variants[base], v):
            changes.append(tax)
    if changes:
        yield Section("Rozdíly proti základu", changes)


def references(receipt, who):
    variants = receipt["varianty"]
    users = {}
    for variant in variants:
        for name in set(variant["deklarace"]):
            users.setdefault(name, []).append(variant["nazev"])
    differing, assumptions = [], []
    for name in sorted(users):
        people = who(users[name])
        quotes = receipt["pravidla"][name]
        if len(users[name]) != len(variants):
            first = next((q for q in quotes if q["druh"] == "rule"), None)
            if first:
                differing.append(f"`{name}` ({people}): {citation(first)}")
        assumptions.extend(f"`{name}` ({people}): {citation(q)}" for q in quotes if q["druh"] == "input")
    if len(variants) > 1:
        yield Section("Pravidla, která nepoužily všechny varianty",
                      differing or ["Všechny varianty použily stejná pravidla."])
    yield Section("Podmínky převzaté ze vstupu", assumptions or ["Doklad neuvádí žádnou podmínku převzatou ze vstupu."])
    notes = []
    for key in sorted(receipt["vyklady"]):
        people = who([v["nazev"] for v in variants if key in v["vyklady"]])
        notes.append(f"`{key}` ({people}): {receipt['vyklady'][key]['text']}")
    yield Section("Použité výklady", notes or ["Doklad neuvádí žádný výklad."])


def boundaries(limits, people):
    near, restrictions = [], []
    indices = (i for group in people.focus for i in group.people)
    for i, person in zip(indices, limits):
        name = people.labels.get(i, person["nazev"])
        restrictions.extend(f"{name} – `{b['id']}` – {b['omezeni']}"
                            for b in person["hranice"] if "omezeni" in b)
        rows = sorted(person["hranice"], key=lambda b: (abs(b["rezerva"]), b["id"]))[:NEAREST]
        for b in rows:
            text = (f"{name}: {KINDS[b['druh']]} `{b['id']}` {money(b['mez'])} podle {b['ustanoveni']}, "
                    f"hodnota {money(b['hodnota'])}, rezerva {money(b['rezerva'])}")
            if "rozdil" in b:
                text += (f". Změna pole o {money(b['zmenaPole'])} překročí hranici. Mezi {money(b['pred'])} a {money(b['po'])} v poli `{b['menenePole']}` se odvody změní o "
                         f"{money(b['rozdil']['odvody'])}")
                if b["rozdil"]["tokPoOdvodech"] is not None:
                    text += f" a zbude {more_or_less(b['rozdil']['tokPoOdvodech'])}"
            near.append(text + f" (`{b['deklarace']}`)")
    near = near or ["Model u variant neměří žádnou hranici."]
    if people.outcome:
        near.insert(0, f"Hledáme je jen u těchto kombinací – {', '.join(people.outcome.focus())}.")
    yield Section("Nejbližší hranice", near)
    if restrictions:
        yield Section("Omezení hledání hranic", restrictions)


def sections(receipt, limits, people=None):
    """Obsah i poradi oddilu sdileji Markdown a HTML."""
    people = people or ReportPeople(receipt)
    receipt = people.display(receipt)
    compared = comparison(receipt["kontrola"], people.groups)
    parts = [*ranking(receipt, compared, people), *amounts(receipt), *differences(receipt, compared),
             *references(receipt, people.who), *boundaries(limits, people),
             Section(proofs.TITLE, list(proofs.lines(receipt)), role="proofs")]
    return Report(parts, compared, people)
