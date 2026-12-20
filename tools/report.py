#!/usr/bin/env python3
from pathlib import Path
import sys

import proofs
import review
from cli_help import CliParser
from model_cli import build_receipt, expand_scenarios, form_notes, read_with_document, with_quotes
from presentation import LABELS, conditions, correction_value, paid_cash, settlement, tax_base_change
from progress import silent, track
from report_html import html
from reserves import amount, reserves

KINDS = {"strop": "strop", "mez": "mez", "prah": "práh"}
# Kolik nejblizsich hranic zprava u varianty uvede.
NEAREST = 3


def money(value):
    return "neuvedeno" if value is None else amount(value) + " Kč"


def citation(quote):
    return f"{quote['ustanoveni']} ({quote['zneni']}): „{quote['text']}“"


def sections(receipt, limits):
    """Zprava jako seznam oddilu. Kazdy oddil ma nadpis a odstavce nebo odrazky slozene jen z udaju dokladu."""
    variants = receipt["varianty"]
    control = receipt["kontrola"]
    purpose = control["ucel"]
    title = {"tok": "Pořadí podle čistého toku", "odvody": "Pořadí podle odvodů",
             "dan-celkem": "Pořadí podle celkové daně", "duchodove": "Pořadí podle důchodového pojistného OSVČ",
             "zdravotni": "Pořadí podle zdravotního pojistného OSVČ",
             "dan": "Pořadí podle roční daně po bonusu", "doplatek": "Vypořádání daně podle výše doplatku"}[purpose]
    label = review.PURPOSES[purpose][1]
    result = []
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
        result.append(("Mimo pořadí", skipped, False))
    if control["upozorneni"] or control.get("vynechane"):
        result.append(("Rozsah a předpoklady", list(review.warnings(control)), False))
    ranked = [line for _, line in sorted(order, key=lambda x: x[0], reverse=purpose == "tok")]
    result.append((title, ranked or ["Pro toto srovnání chybějí úplné varianty."], bool(ranked)))
    notes = [f"{v['nazev']} · {note}" for v, item in zip(variants, control["polozky"])
             for note in [*conditions(v), paid_cash(v) if purpose == "tok" and item["uplne"] else ""] if note]
    if notes:
        result.append(("Podmínky a skutečné platby", notes, False))
    for variant in variants:
        for view in variant.get("pouziteVyklady", []):
            from interpretations import description
            result.append(("Použité výklady · " + variant["nazev"], list(description(view)), False))
    parts = [f"{v['nazev']}: " + ", ".join(f"{LABELS[k]} {money(v['castky'][k])}" for k in LABELS
                                          if k not in ("odvody", "tokPoOdvodech") and v["castky"][k] is not None)
             for v in variants]
    result.append(("Složení odvodů", parts, False))
    balances = []
    for v, item in zip(variants, control["polozky"]):
        source = receipt["vstup"]["varianty"][item["oddil"]]
        rows = settlement(v, source) if "spoluprace" not in source else []
        if rows:
            balances.append(v["nazev"] + " · " + ", ".join(f"{key} {value}" for key, value in rows))
    if balances:
        result.append(("Vypořádání DPFO", balances, False))
    changes = [f"{v['nazev']} – {note}" for v in variants for note in form_notes(v, correction_value)]
    status = "Čistý výpočet bez korekcí." if receipt["korekce"] == "zadne" else "Zapnuté korekce žádnou hodnotu nezměnily."
    result.append(("Korekce podle formulářů", changes or [status], False))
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
                changes.append(f"{prefix}: odvody {money(delta['odvody'])}, čistý tok {money(delta['tokPoOdvodech'])}")
            else:
                changes.append(f"{prefix}: {label} {money(item['hodnota'] - base['hodnota'])}")
            if item["srovnatelne"] and base and base["srovnatelne"]:
                if tax := tax_base_change(records[v["zaklad"]], v):
                    changes.append(tax)
        seen[v["nazev"]] = item
    if changes:
        result.append(("Rozdíly proti základu", changes, False))
    shared = set.intersection(*(set(v["deklarace"]) for v in variants))
    differing = []
    for name in sorted({name for v in variants for name in v["deklarace"]} - shared):
        users = ", ".join(v["nazev"] for v in variants if name in v["deklarace"])
        rules = [q for q in receipt["pravidla"][name] if q["druh"] == "rule"]
        if rules:
            differing.append(f"`{name}` ({users}): {citation(rules[0])}")
    if len(variants) > 1:
        result.append(("Pravidla, která nepoužily všechny varianty", differing or ["Všechny varianty použily stejná pravidla."], False))
    assumptions = []
    for name in sorted({name for v in variants for name in v["deklarace"]}):
        users = ", ".join(v["nazev"] for v in variants if name in v["deklarace"])
        assumptions += [f"`{name}` ({users}): {citation(q)}" for q in receipt["pravidla"][name] if q["druh"] == "input"]
    result.append(("Podmínky převzaté ze vstupu", assumptions or ["Doklad neuvádí žádnou podmínku převzatou ze vstupu."], False))
    notes = []
    for key in sorted(receipt["vyklady"]):
        users = ", ".join(v["nazev"] for v in variants if key in v["vyklady"])
        notes.append(f"`{key}` ({users}): {receipt['vyklady'][key]['text']}")
    result.append(("Použité výklady", notes or ["Doklad neuvádí žádný výklad."], False))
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
                    text += f" a čistý tok o {money(b['rozdil']['tokPoOdvodech'])}"
            near.append(text + f" (`{b['deklarace']}`)")
    result.append(("Nejbližší hranice", near or ["Model u variant neměří žádnou hranici."], False))
    if restrictions:
        result.append(("Omezení hledání hranic", restrictions, False))
    result.append((proofs.TITLE, list(proofs.lines(receipt)), False))
    return result


def markdown(year, parts):
    lines = [f"# Srovnání variant za rok {year}", ""]
    for title, items, numbered in parts:
        lines += [f"## {title}", ""]
        lines += [(f"{i}. " if numbered else "- ") + item for i, item in enumerate(items, 1)]
        lines.append("")
    return "\n".join(lines)


def render(receipt, parts, as_html):
    return html(receipt, parts) if as_html else markdown(receipt["rok"], parts)


def build(source, purpose="auto", strict=False):
    """Doklad, hranice se zmenou za nimi a oddily zpravy pro zadany soubor variant."""
    data, document = read_with_document(source)
    computed, quotes = with_quotes(data)
    control = review.annual(computed, purpose)
    if document:
        review.annotate(control, document.notes())
    if strict:
        review.require(control)
    return build_data(computed, quotes, control, notes=document.notes() if document else None)


def build_data(computed, quotes, control, notify=silent, notes=None):
    options, scenarios = expand_scenarios(computed["vstup"], computed)
    notify("Připravuji doklad")
    receipt = build_receipt(computed, quotes, notes)
    receipt.update(kontrola=control, vstup=computed["vstup"], podklady=notes,
                   pokryti=review.annual(computed, "odvody"))
    people = [[] for _ in scenarios]
    for item, record in zip(control["polozky"], computed["varianty"]):
        people[item["oddil"]].append(record)
    limits = []
    for i, scenario in enumerate(track(scenarios, "Hledám hranice", notify)):
        limits.extend(reserves(options, scenario, assessed=people[i]))
    notify("Sestavuji zprávu")
    return receipt, limits, sections(receipt, limits)


def main():
    parser = CliParser(description="Sestavit zprávu s výsledky, rozdíly variant, pravidly a nejbližšími hranicemi.",
                       epilog="Podrobnosti najdete v doc/nastroje.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="roční scénář v Markdownu nebo JSON")
    parser.add_argument("--html", action="store_true", help="HTML místo Markdownu")
    review.add_options(parser)
    args = parser.parse_args()
    receipt, _, parts = build(args.soubor, args.ucel, args.strict)
    print(render(receipt, parts, args.html), end="")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, IndexError, TypeError, ArithmeticError) as error:
        sys.exit(f"Zprávu nelze sestavit: {error}")
