"""Obsah rocni zpravy nad hotovym dokladem a prepoctem hranic."""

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
    earlier_bases: dict[int, int]
    last_by_name: dict[str, int]

    def display_order(self, outcome):
        if not outcome:
            return self.ranked + self.skipped
        # U pruzkumu poradi urcuje tabulka. Nahore je vychozi kombinace vcetne spolupracujici osoby.
        first = outcome.records.get(outcome.name(cell), []) if (cell := outcome.start()) else []
        count = len(self.ranked) + len(self.skipped)
        return [*first, *(i for i in range(count) if i not in first)]


@dataclass(frozen=True)
class Report:
    sections: list[Section]
    comparison: Comparison


def comparison(receipt):
    control = receipt["kontrola"]
    items = control["polozky"]
    ranked, skipped = [], []
    for i, item in enumerate(items):
        if item["srovnatelne"]:
            ranked.append(i)
        else:
            skipped.append(i)
    ranked.sort(key=lambda i: items[i]["hodnota"], reverse=control["ucel"] == "tok")
    ranked_by_name = {items[i]["nazev"]: i for i in ranked}
    # Jmeno spolupracujici osoby muze byt i jmenem jine varianty. Prehled vyhleda zaklad v poradi,
    # text rozdilu overuje posledni predchozi vyskyt a pro zaklad dane cte posledni zaznam v dokladu.
    bases, earlier, last = {}, {}, {}
    for i, variant in enumerate(receipt["varianty"]):
        name = variant.get("zaklad")
        if items[i]["srovnatelne"] and name in ranked_by_name:
            bases[i] = ranked_by_name[name]
            if name in last and items[last[name]]["srovnatelne"]:
                earlier[i] = last[name]
        last[variant["nazev"]] = i
    return Comparison(ranked, skipped, bases, earlier, last)


def citation(quote):
    return f"{quote['ustanoveni']} ({quote['zneni']}): „{quote['text']}“"


def ranking(receipt, comparison, outcome, who):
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
        base = compared.earlier_bases.get(i)
        prefix = f"{v['nazev']} proti variantě {v['zaklad']}"
        if base is None:
            changes.append(f"{prefix}: různé nebo neúplné podklady, rozdíl neuvádíme.")
            continue
        if purpose == "tok":
            delta = v["rozdilProtiZakladu"]
            changes.append(f"{prefix}: odvody {money(delta['odvody'])}, zbude {more_or_less(delta['tokPoOdvodech'])}")
        else:
            changes.append(f"{prefix}: {label} {money(items[i]['hodnota'] - items[base]['hodnota'])}")
        record = variants[compared.last_by_name[v["zaklad"]]]
        if tax := tax_base_change(record, v):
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


def boundaries(limits, outcome):
    near, restrictions = [], []
    for person in limits:
        restrictions.extend(f"{person['nazev']} – `{b['id']}` – {b['omezeni']}"
                            for b in person["hranice"] if "omezeni" in b)
        rows = sorted(person["hranice"], key=lambda b: (abs(b["rezerva"]), b["id"]))[:NEAREST]
        for b in rows:
            text = (f"{person['nazev']}: {KINDS[b['druh']]} `{b['id']}` {money(b['mez'])} podle {b['ustanoveni']}, "
                    f"hodnota {money(b['hodnota'])}, rezerva {money(b['rezerva'])}")
            if "rozdil" in b:
                text += (f". Změna pole o {money(b['zmenaPole'])} překročí hranici. Mezi {money(b['pred'])} a {money(b['po'])} v poli `{b['menenePole']}` se odvody změní o "
                         f"{money(b['rozdil']['odvody'])}")
                if b["rozdil"]["tokPoOdvodech"] is not None:
                    text += f" a zbude {more_or_less(b['rozdil']['tokPoOdvodech'])}"
            near.append(text + f" (`{b['deklarace']}`)")
    near = near or ["Model u variant neměří žádnou hranici."]
    if outcome:
        near.insert(0, f"Hledáme je jen u těchto kombinací – {', '.join(outcome.focus())}.")
    yield Section("Nejbližší hranice", near)
    if restrictions:
        yield Section("Omezení hledání hranic", restrictions)


def sections(receipt, limits, outcome=None):
    """Obsah i poradi oddilu sdileji Markdown a HTML."""
    who = outcome.groups.who if outcome else ", ".join
    compared = comparison(receipt)
    parts = [*ranking(receipt, compared, outcome, who), *amounts(receipt), *differences(receipt, compared),
             *references(receipt, who), *boundaries(limits, outcome),
             Section(proofs.TITLE, list(proofs.lines(receipt)), role="proofs")]
    return Report(parts, compared)
