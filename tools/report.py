#!/usr/bin/env python3
from decimal import Decimal
from html import escape
from pathlib import Path
import sys

import review
from cli_help import CliParser
from model_cli import expand_scenarios, form_notes, read_with_document, run_model
from progress import silent, track
from reserves import amount, reserves

LABELS = {"danPoBonusu": "daň po bonusu", "danDppMimoPriznani": "daň DPP mimo přiznání",
              "danMzdyMimoPriznani": "daň ze mzdy mimo přiznání", "zdravotni": "zdravotní pojistné", "duchodove": "důchodové pojistné",
          "obzp": "pojistné OBZP", "socialniZamestnance": "sociální pojistné zaměstnance",
          "zdravotniZamestnance": "zdravotní pojistné zaměstnance", "odvody": "odvody", "tokPoOdvodech": "čistý tok"}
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
    parts = [f"{v['nazev']}: " + ", ".join(f"{LABELS[k]} {money(v['castky'][k])}" for k in LABELS
                                          if k not in ("odvody", "tokPoOdvodech") and v["castky"][k] is not None)
             for v in variants]
    result.append(("Složení odvodů", parts, False))
    changes = [f"{v['nazev']} – {note}" for v in variants for note in form_notes(v)]
    status = "Čistý výpočet bez korekcí." if receipt["korekce"] == "zadne" else "Zapnuté korekce žádnou hodnotu nezměnily."
    result.append(("Korekce podle formulářů", changes or [status], False))
    changes = []
    seen = {}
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
    conditions = []
    for name in sorted({name for v in variants for name in v["deklarace"]}):
        users = ", ".join(v["nazev"] for v in variants if name in v["deklarace"])
        conditions += [f"`{name}` ({users}): {citation(q)}" for q in receipt["pravidla"][name] if q["druh"] == "input"]
    result.append(("Podmínky převzaté ze vstupu", conditions or ["Doklad neuvádí žádnou podmínku převzatou ze vstupu."], False))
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
    return result


def markdown(year, parts):
    lines = [f"# Srovnání variant za rok {year}", ""]
    for title, items, numbered in parts:
        lines += [f"## {title}", ""]
        lines += [(f"{i}. " if numbered else "- ") + item for i, item in enumerate(items, 1)]
        lines.append("")
    return "\n".join(lines)


def html(year, parts):
    def inline(text):
        pieces = escape(text).split("`")
        return "".join(f"<code>{piece}</code>" if i % 2 else piece for i, piece in enumerate(pieces))
    body = [f"<h1>Srovnání variant za rok {year}</h1>"]
    for title, items, numbered in parts:
        tag = "ol" if numbered else "ul"
        body += [f"<h2>{escape(title)}</h2>", f"<{tag}>"] + [f"<li>{inline(item)}</li>" for item in items] + [f"</{tag}>"]
    return ("<!DOCTYPE html>\n<html lang=\"cs\">\n<head>\n<meta charset=\"utf-8\">\n"
            f"<title>Srovnání variant za rok {year}</title>\n</head>\n<body>\n" + "\n".join(body) + "\n</body>\n</html>\n")


def build(source, purpose="auto", strict=False):
    """Doklad, hranice se zmenou za nimi a oddily zpravy pro zadany soubor variant."""
    data, document = read_with_document(source)
    computed = run_model(data, parse_float=Decimal)
    control = review.annual(computed, purpose)
    if document:
        review.annotate(control, document.notes())
    if strict:
        review.require(control)
    return build_data(data, computed, control)


def build_data(data, computed, control, notify=silent):
    options, scenarios = expand_scenarios(data, computed)
    # Doklad se pocita z puvodniho zapisu, aby znal zaklad odvozenych variant.
    notify("Připravuji doklad")
    receipt = run_model(data, "--json")
    receipt["kontrola"] = control
    limits = [person for scenario in track(scenarios, "Hledám hranice", notify) for person in reserves(options, scenario)]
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
    print((html if args.html else markdown)(receipt["rok"], parts), end="")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, IndexError, TypeError, ArithmeticError) as error:
        sys.exit(f"Zprávu nelze sestavit: {error}")
