"""Obsah rocni zpravy nad hotovym dokladem a prepoctem hranic."""

from typing import NamedTuple

import proofs
import review
from model_cli import form_notes
from presentation import LABELS, correction_value, money, more_or_less, settlement, tax_base_change

KINDS = {"strop": "strop", "mez": "mez", "prah": "práh"}
# Kolik nejblizsich hranic zprava u varianty uvede.
NEAREST = 3


class Section(NamedTuple):
    title: str
    items: list
    numbered: bool = False


def citation(quote):
    return f"{quote['ustanoveni']} ({quote['zneni']}): „{quote['text']}“"


def ranking(receipt, outcome, who):
    variants = receipt["varianty"]
    control = receipt["kontrola"]
    purpose = control["ucel"]
    title = {"tok": "Pořadí podle toho, kolik zbude", "odvody": "Pořadí podle odvodů",
             "dan-celkem": "Pořadí podle celkové daně", "duchodove": "Pořadí podle důchodového pojistného OSVČ",
             "zdravotni": "Pořadí podle zdravotního pojistného OSVČ",
             "dan": "Pořadí podle roční daně po bonusu", "doplatek": "Vypořádání daně podle výše doplatku"}[purpose]
    label = review.beside_amount(review.PURPOSES[purpose][1])
    order = []
    skipped = []
    for v, item in zip(variants, control["polozky"]):
        if not item["srovnatelne"]:
            skipped.append(v["nazev"])
            continue
        line = f"{v['nazev']}: {label} {money(item['hodnota'])}"
        if purpose == "tok":
            line += f", odvody {money(v['castky']['odvody'])}"
        order.append((item["hodnota"], line))
    if skipped:
        yield Section("Mimo pořadí", skipped)
    source = outcome.notices(control) if outcome else control
    notes, other = [], []
    for notice in source["upozorneni"]:
        if notice["id"].startswith("pausalni."):
            notes.append((notice["nazev"], notice["zprava"]))
        else:
            other.append(notice)
    if scope := list(review.warnings(dict(source, upozorneni=other), who=who if outcome else None)):
        yield Section("Rozsah a předpoklady", scope)
    ranked = [line for _, line in sorted(order, key=lambda x: x[0], reverse=purpose == "tok")]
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
            from interpretations import description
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
    yield Section("Korekce podle formulářů", changes or [status])


def differences(receipt):
    variants = receipt["varianty"]
    control = receipt["kontrola"]
    purpose = control["ucel"]
    label = review.beside_amount(review.PURPOSES[purpose][1])
    changes = []
    seen = {}
    records = {v["nazev"]: v for v in variants}
    for v, item in zip(variants, control["polozky"]):
        if "zaklad" in v:
            base = seen.get(v["zaklad"])
            prefix = f"{v['nazev']} proti variantě {v['zaklad']}"
            if not (item["srovnatelne"] and base and base["srovnatelne"]):
                changes.append(f"{prefix}: různé nebo neúplné podklady, rozdíl neuvádíme.")
            elif purpose == "tok":
                delta = v["rozdilProtiZakladu"]
                changes.append(f"{prefix}: odvody {money(delta['odvody'])}, zbude {more_or_less(delta['tokPoOdvodech'])}")
            else:
                changes.append(f"{prefix}: {label} {money(item['hodnota'] - base['hodnota'])}")
            if item["srovnatelne"] and base and base["srovnatelne"]:
                if tax := tax_base_change(records[v["zaklad"]], v):
                    changes.append(tax)
        seen[v["nazev"]] = item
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
    return [*ranking(receipt, outcome, who), *amounts(receipt), *differences(receipt),
            *references(receipt, who), *boundaries(limits, outcome), Section(proofs.TITLE, list(proofs.lines(receipt)))]
