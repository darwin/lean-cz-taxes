#!/usr/bin/env python3
"""Porovna vnejsi pripady s modelem a vypise, ktera pravidla a radky tabulky nektery pripad hlida.

Vnejsi pripad je synteticky vstup s hodnotami, ktere ukazal zdroj mimo tento repozitar: formular uradu,
uredni priklad, zkouska, vyukovy priklad, nezavisly model nebo soudni rozhodnuti. Zaznamy lezi ve slozkach
validation/formulare/, validation/priklady/ a validation/rozsudky/ a maji spolecny format popsany v doc/overeni.md.
"""

from collections import Counter
from decimal import Decimal
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

from case_model import cell, evaluate, run
from case_records import KINDS, SUPPORT, CaseError, check_case, check_record, read_record, record_paths, require
from model_cli import ROOT, law_quotes

DOC = ROOT / "doc" / "overeni.md"
DOC_START, DOC_END = "<!-- vnejsi-pripady:zacatek -->", "<!-- vnejsi-pripady:konec -->"

# Radky s mesicem, platcem, rokem ztraty nebo poradim nemovitosti tvori jeden druh radku.
FAMILIES = [(re.compile(r"^mzda \d+:"), "mzda N:"), (re.compile(r"^DPP \d+/\d+:"), "DPP N/N:"),
            (re.compile(r"^ztrata \d+:"), "ztrata N:"), (re.compile(r"^nemovitost \d+:"), "nemovitost N:"),
            (re.compile(r": zaloha \d+$"), ": zaloha N"), (re.compile(r"^OBZP: mesic \d+$"), "OBZP: mesic N")]


def family(label):
    for pattern, replacement in FAMILIES:
        label = pattern.sub(replacement, label)
    return label


def compared_values(record, command, selectors, case, lookup):
    """Hodnoty modelu na porovnavanych radcich pripadu."""
    values = {}
    for row in sorted(check_case(record, command, selectors, case)):
        try:
            values[row] = lookup(selectors[row])
        except (KeyError, IndexError, TypeError):
            raise CaseError(f"radek {row}: model nevypsal {selectors[row]!r}") from None
    return values


def compare(record, command, selectors, case, lookup):
    """Porovna radky pripadu. Vrati pocet porovnanych hodnot a pocet zapsanych odchylek."""
    model = case.get("odchylky", {}).get("model", {})
    values = compared_values(record, command, selectors, case, lookup)
    for row, actual in values.items():
        expected = model.get(row, case["hodnoty"][row])
        if isinstance(actual, (int, Fraction)) and not isinstance(actual, bool) and isinstance(expected, (int, Decimal)):
            actual, expected = Fraction(actual), Fraction(expected)
        if actual != expected:
            noted = " podle zapsane odchylky" if row in model else ""
            shown = [float(v) if isinstance(v, Fraction) and v.denominator != 1 else v for v in (actual, expected)]
            raise CaseError(f"radek {row} ({selectors[row]}): model {shown[0]}, ocekavano{noted} {shown[1]}")
    return len(values), len(model)


def rule_declarations(quotes):
    return {name for quote in quotes if quote["kind"] == "rule" for name in quote["ids"]}


def required_evidence(rules):
    """Kazde pravidlo musi mit vlastni doklad pro kazde deklarovane obdobi."""
    required = set()
    seen = set()
    for rule in rules:
        key = rule["id"]
        require(key not in seen and rule["overenoProObdobi"], f"Nejedinecna korekce nebo chybejici obdobi: {key}")
        seen.add(key)
        documents = rule.get("dokladyPodleRoku", {})
        required.update((key, documents.get(str(year), rule["doklad"]), year) for year in rule["overenoProObdobi"])
    return required


def evidence(name, case, selectors, changes, original):
    """Doklad musi zmenit i skutecne porovnany radek proti cistemu vypoctu."""
    found = set()
    for key, row in case["overujeKorekce"].items():
        year = case["obdobi"]
        require(any(c["id"] == key and c["overeno"] and year in c["overenoProObdobi"] and c["doklad"] == name
                    and cell(c["presne"]) != cell(c["podleFormulare"]) for c in changes),
                f"{key}: korekce chybi v dokladu nebo nezmenila hodnotu.")
        require(original(selectors[row]) != Fraction(case["hodnoty"][row]),
                f"{key}: radek {row} se shoduje i bez korekci.")
        found.add((key, name, year))
    return found


def collect(paths=None):
    """Projde vsechny zaznamy. Vrati souhrn po zdrojich, dotcene deklarace, porovnane radky a chyby."""
    sources, touched, rows, errors = [], set(), set(), []
    found = set()
    rules = json.loads(run("korekce"))
    required = required_evidence(rules)
    known = {r["id"] for r in rules}
    for path in record_paths() if paths is None else paths:
        name = str(path.relative_to(ROOT))
        try:
            record = read_record(path)
            command, selectors = check_record(record, path.parent.name)
            for case in record["priklady"]:
                check_case(record, command, selectors, case)
            outcomes = evaluate(command, record["priklady"])
            probes = {i: dict(case, korekce="zadne") for i, case in enumerate(record["priklady"]) if "overujeKorekce" in case}
            originals = dict(zip(probes, evaluate(command, list(probes.values()))))
        except (CaseError, ValueError, KeyError) as error:
            errors.append(f"{name}: {error}")
            continue
        entry = {"soubor": name, "druh": record["zdroj"]["druh"], "nazev": record["zdroj"]["nazev"], "url": record["zdroj"]["url"],
                 "prikaz": command, "pripady": 0, "hodnoty": 0, "dopocitane": 0, "odchylky": 0, "mimoModel": len(record.get("mimoModel", [])),
                 "opory": [case["rozhodnuti"]["opora"] for case in record["priklady"] if "rozhodnuti" in case]}
        for i, (case, result) in enumerate(zip(record["priklady"], outcomes)):
            try:
                compared, deviations = compare(record, command, selectors, case, result.lookup)
                for change in result.changes:
                    require(change["id"] in known, f"Neznama korekce {change['id']}.")
                if i in originals:
                    found.update(evidence(name, case, selectors, result.changes, originals[i].lookup))
            except (CaseError, KeyError) as error:
                errors.append(f"{name}: {case['nazev']}: {error}")
                continue
            used = set(case["hodnoty"]) & set(selectors)
            entry["pripady"] += 1
            entry["hodnoty"] += compared
            entry["dopocitane"] += len(used - set(case.get("zadano", {})))
            entry["odchylky"] += deviations
            touched.update(result.declared)
            if command == "dpfo":
                for row in used:
                    selector = selectors[row]
                    labels = selector.get("plus", []) + selector.get("minus", []) if isinstance(selector, dict) else [selector]
                    rows.update(family(label) for label in labels)
        sources.append(entry)
    if paths is None:
        errors.extend(f"Chybi doklad korekce {key} v {name} za rok {year}." for key, name, year in sorted(required - found))
        errors.extend(f"Neznama korekce {key} v {name} za rok {year}." for key, name, year in sorted(found - required))
    return sources, touched, rows, errors


def summary(sources, touched, rows, rules):
    """Souhrn pro just check a tabulky pro dokumentaci ze stejnych cisel."""
    table = []
    for label in json.loads(run("radky")):
        if family(label) not in table:
            table.append(family(label))
    bare_rules = sorted(rules - touched)
    bare_rows = [label for label in table if label not in rows]
    total = {key: sum(s[key] for s in sources) for key in ("pripady", "hodnoty", "dopocitane", "odchylky", "mimoModel")}
    lines = [f"Vnejsi pripady: {len(sources)} zdroju, {total['pripady']} pripadu, {total['hodnoty']} porovnanych hodnot "
             f"({total['dopocitane']} dopocital zdroj), {total['odchylky']} odchylek s duvodem, {total['mimoModel']} casti mimo model."]
    doc = ["| Druh zdroje | Zdrojů | Případů | Porovnaných hodnot | Z toho dopočítal zdroj | Odchylek s důvodem | Částí mimo model |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for kind, (title, _) in KINDS.items():
        group = [s for s in sources if s["druh"] == kind]
        if not group:
            continue
        sums = [sum(s[key] for s in group) for key in ("pripady", "hodnoty", "dopocitane", "odchylky", "mimoModel")]
        lines.append(f"  {kind}: {len(group)} zdroju, {sums[0]} pripadu, {sums[1]} hodnot ({sums[2]} dopocital zdroj), "
                     f"{sums[3]} odchylek, {sums[4]} mimo model")
        doc.append(f"| {title} | {len(group)} | " + " | ".join(map(str, sums)) + " |")
    doc.append(f"| **celkem** | **{len(sources)}** | " + " | ".join(f"**{total[key]}**" for key in total) + " |")
    support = Counter(kind for s in sources for kind in s["opory"])
    if support:
        doc += ["", "Výsledek v soudních rozhodnutích: " + ", ".join(f"{text} {support[kind]}×" for kind, text in SUPPORT.items()) + "."]
    lines.append(f"Deklarace s oporou pravidla: {len(rules)}, pripady se dotknou {len(rules & touched)}. Bez pripadu {len(bare_rules)}:")
    lines += ["  " + name for name in bare_rules]
    lines.append(f"Radky tabulky: {len(table)} druhu, pripady porovnavaji {len(table) - len(bare_rows)}. Bez porovnani {len(bare_rows)}:")
    lines += ["  " + label for label in bare_rows]
    doc += ["", f"Z {len(rules)} deklarací s oporou pravidla se varianty vnějších případů dotknou {len(rules & touched)}.",
            f"Z {len(table)} druhů řádků tabulky porovnávají případy {len(table) - len(bare_rows)}.", "",
            "<details>", "<summary>Jednotlivé zdroje a odkazy na záznamy</summary>", "",
            "| Zdroj | Druh | Příkaz | Případů | Hodnot | Odchylek | Záznam |", "| --- | --- | --- | ---: | ---: | ---: | --- |"]
    for s in sources:
        doc.append(f"| [{s['nazev']}]({s['url']}) | {KINDS[s['druh']][0]} | `{s['prikaz']}` | {s['pripady']} | {s['hodnoty']} | "
                   f"{s['odchylky']} | [{Path(s['soubor']).name}](../{s['soubor']}) |")
    doc += ["", "</details>"]
    return lines, doc


def project_scope(sources, rules, quotes, proofs):
    """Tytez pocty pro README a pro anglickou stranku o dukazech."""
    general = sum(p["druh"] == "obecna" for p in proofs.values())
    examples = len(proofs) - general
    cases = sum(s["pripady"] for s in sources)
    czech = ["| Co ověřujeme | Počet | Co počítáme do přehledu |",
             "| --- | ---: | --- |",
             f"| [Pravidla](doc/overeni.md#citace) | {len(rules)} | Deklarace s citací pravidla včetně konstant |",
             f"| [Důkazy](doc/overeni.md#věty) | {len(proofs)} | Veřejné věty v Leanu, z toho {general} obecných a "
             f"{examples} konkrétních příkladů |",
             f"| [Citace](doc/overeni.md#citace) | {len(quotes)} | Úryvky porovnávané s e-Sbírkou včetně podmínek a výluk |",
             f"| [Vnější případy](doc/overeni.md#přehled-a-pokrytí) | {cases} | Zadání s doloženým výsledkem "
             "včetně vysvětlených odchylek |"]
    english = ["| Evidence | Count | What is counted |",
               "| --- | ---: | --- |",
               f"| Theorems | {len(proofs)} | Public theorems, {general} with parameters and {examples} about concrete cases |",
               f"| Rules | {len(rules)} | Lean declarations backed by a quotation of the rule, including constants |",
               f"| Quotations | {len(quotes)} | Verbatim excerpts, including conditions and provisions left out of the model |",
               f"| Outside cases | {cases} | Inputs with a published result, including explained differences |"]
    return czech, english


def update_block(path, begin, finish, doc, write):
    text = path.read_text(encoding="utf-8")
    start, end = text.find(begin), text.find(finish)
    if start < 0 or end < start or text.count(begin) != 1 or text.count(finish) != 1:
        raise CaseError(f"{path.name}: chybi nebo se opakuji znacky prehledu")
    start += len(begin)
    block = "\n\n" + "\n".join(doc) + "\n\n"
    if text[start:end] != block:
        if not write:
            sys.exit(f"{path.relative_to(ROOT)}: prehled neodpovida zaznamum, obnov ho volbou --write-doc")
        path.write_text(text[:start] + block + text[end:], encoding="utf-8")


def main(arguments):
    if arguments not in ([], ["--write-doc"]):
        sys.exit("pouziti: external_cases.py [--write-doc]")
    sources, touched, rows, errors = collect()
    if errors:
        sys.exit("\n".join(errors))
    quotes = law_quotes()["quotes"]
    rules = rule_declarations(quotes)
    lines, doc = summary(sources, touched, rows, rules)
    czech, english = project_scope(sources, rules, quotes, json.loads(run("vety")))
    update_block(DOC, DOC_START, DOC_END, doc, bool(arguments))
    for path, overview in ((ROOT / "README.md", czech), (ROOT / "doc/what-lean-proves.md", english)):
        update_block(path, "<!-- rozsah:zacatek -->", "<!-- rozsah:konec -->", overview, bool(arguments))
    print("\n".join(lines))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except CaseError as error:
        sys.exit(str(error))
