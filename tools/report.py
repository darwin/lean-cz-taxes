#!/usr/bin/env python3
from pathlib import Path
import sys

import matrix_report
import proofs
import review
from cli_help import CliParser
from model_cli import annual_only, build_receipt, expand_scenarios, form_notes, read_with_document, with_quotes
from presentation import LABELS, correction_value, money, more_or_less, settlement, tax_base_change
from progress import silent, track
from report_html import html
from reserves import reserves

KINDS = {"strop": "strop", "mez": "mez", "prah": "práh"}
# Kolik nejblizsich hranic zprava u varianty uvede.
NEAREST = 3


def citation(quote):
    return f"{quote['ustanoveni']} ({quote['zneni']}): „{quote['text']}“"


def sections(receipt, limits, outcome=None):
    """Zprava jako seznam oddilu. Kazdy oddil ma nadpis a odstavce nebo odrazky slozene jen z udaju dokladu. U pruzkumu misto
    dlouheho vyctu kombinaci popiseme, co maji spolecneho."""
    who = outcome.groups.who if outcome else ", ".join
    variants = receipt["varianty"]
    control = receipt["kontrola"]
    purpose = control["ucel"]
    title = {"tok": "Pořadí podle toho, kolik zbude", "odvody": "Pořadí podle odvodů",
             "dan-celkem": "Pořadí podle celkové daně", "duchodove": "Pořadí podle důchodového pojistného OSVČ",
             "zdravotni": "Pořadí podle zdravotního pojistného OSVČ",
             "dan": "Pořadí podle roční daně po bonusu", "doplatek": "Vypořádání daně podle výše doplatku"}[purpose]
    label = review.beside_amount(review.PURPOSES[purpose][1])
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
    source = outcome.notices(control) if outcome else control
    notes, other = [], []
    for notice in source["upozorneni"]:
        if notice["id"].startswith("pausalni."):
            notes.append((notice["nazev"], notice["zprava"]))
        else:
            other.append(notice)
    if scope := list(review.warnings(dict(source, upozorneni=other), who=who if outcome else None)):
        result.append(("Rozsah a předpoklady", scope, False))
    ranked = [line for _, line in sorted(order, key=lambda x: x[0], reverse=purpose == "tok")]
    result.append((title, ranked or ["Pro toto srovnání chybějí úplné varianty."], bool(ranked)))
    if outcome:
        notes = [(who([name for name, other in notes if other == note]), note) for note in dict.fromkeys(note for _, note in notes)]
    notes = [f"{name} · {note}" for name, note in notes]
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
                changes.append(f"{prefix}: odvody {money(delta['odvody'])}, zbude {more_or_less(delta['tokPoOdvodech'])}")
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
        users = who([v["nazev"] for v in variants if name in v["deklarace"]])
        rules = [q for q in receipt["pravidla"][name] if q["druh"] == "rule"]
        if rules:
            differing.append(f"`{name}` ({users}): {citation(rules[0])}")
    if len(variants) > 1:
        result.append(("Pravidla, která nepoužily všechny varianty", differing or ["Všechny varianty použily stejná pravidla."], False))
    assumptions = []
    for name in sorted({name for v in variants for name in v["deklarace"]}):
        users = who([v["nazev"] for v in variants if name in v["deklarace"]])
        assumptions += [f"`{name}` ({users}): {citation(q)}" for q in receipt["pravidla"][name] if q["druh"] == "input"]
    result.append(("Podmínky převzaté ze vstupu", assumptions or ["Doklad neuvádí žádnou podmínku převzatou ze vstupu."], False))
    notes = []
    for key in sorted(receipt["vyklady"]):
        users = who([v["nazev"] for v in variants if key in v["vyklady"]])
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
                    text += f" a zbude {more_or_less(b['rozdil']['tokPoOdvodech'])}"
            near.append(text + f" (`{b['deklarace']}`)")
    near = near or ["Model u variant neměří žádnou hranici."]
    if outcome:
        near.insert(0, f"Hledáme je jen u těchto kombinací – {', '.join(outcome.focus())}.")
    result.append(("Nejbližší hranice", near, False))
    if restrictions:
        result.append(("Omezení hledání hranic", restrictions, False))
    result.append((proofs.TITLE, list(proofs.lines(receipt)), False))
    return result


def markdown(year, parts, outcome=None):
    lines = [f"# Srovnání variant za rok {year}", ""]
    for block in matrix_report.markdown(outcome) if outcome else ():
        lines += [block, ""]
    for title, items, numbered in parts:
        lines += [f"## {title}", ""]
        lines += [(f"{i}. " if numbered else "- ") + item for i, item in enumerate(items, 1)]
        lines.append("")
    return "\n".join(lines)


def render(receipt, parts, as_html, outcome=None):
    return html(receipt, parts, outcome) if as_html else markdown(receipt["rok"], parts, outcome)


def build(source, purpose="auto", strict=False):
    """Doklad, hranice se zmenou za nimi a oddily zpravy pro zadany soubor variant."""
    data, document = read_with_document(source)
    annual_only(data)
    computed, quotes = with_quotes(data)
    control = review.annual(computed, purpose)
    if document:
        review.annotate(control, document.notes())
    if strict:
        review.require(control)
    return build_data(computed, quotes, control, notes=document.notes() if document else None)


def build_data(computed, quotes, control, notify=silent, notes=None, outcome=None):
    options, scenarios = expand_scenarios(computed["vstup"], computed)
    notify("Připravuji doklad")
    receipt = build_receipt(computed, quotes, notes)
    receipt.update(kontrola=control, vstup=computed["vstup"], podklady=notes,
                   pokryti=review.annual(computed, "odvody"))
    people = [[] for _ in scenarios]
    for item, record in zip(control["polozky"], computed["varianty"]):
        people[item["oddil"]].append(record)
    limits = []
    # Hledani za hranici vyzaduje desitky vypoctu na variantu, u vsech kombinaci pruzkumu by trvalo i minuty.
    focus = outcome.focus() if outcome else ()
    chosen = [i for i, scenario in enumerate(scenarios) if not outcome or scenario["nazev"] in focus]
    for i in track(chosen, "Hledám hranice", notify):
        limits.extend(reserves(options, scenarios[i], assessed=people[i]))
    notify("Sestavuji zprávu")
    return receipt, limits, sections(receipt, limits, outcome)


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
