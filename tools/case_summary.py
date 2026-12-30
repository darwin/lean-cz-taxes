"""Pokryti pravidel a radku vnejsimi pripady, souhrn pro terminal a prehledy v dokumentaci."""

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
import re

from case_records import KINDS, SUPPORT, CaseError
from model_cli import ROOT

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


def rule_declarations(quotes):
    return {name for quote in quotes if quote["kind"] == "rule" for name in quote["ids"]}


@dataclass
class Coverage:
    """Do pokryti se zapocitaji jen uspesne porovnane pripady."""

    sources: list = field(default_factory=list)
    touched: set = field(default_factory=set)
    rows: set = field(default_factory=set)
    computed_rows: set = field(default_factory=set)

    def add_source(self, name, record, command):
        source = record["zdroj"]
        entry = {
            "soubor": name, "druh": source["druh"], "nazev": source["nazev"], "url": source["url"], "prikaz": command,
            "pripady": 0, "hodnoty": 0, "dopocitane": 0, "odchylky": 0, "mimoModel": len(record.get("mimoModel", [])),
            "opory": [case["rozhodnuti"]["opora"] for case in record["priklady"] if "rozhodnuti" in case],
        }
        self.sources.append(entry)
        return entry

    def add_case(self, source, comparison, declared, counts):
        compared, deviations = counts
        source["pripady"] += 1
        source["hodnoty"] += compared
        computed = comparison.selectors.keys() - comparison.case.get("zadano", {}).keys()
        source["dopocitane"] += len(computed)
        source["odchylky"] += deviations
        self.touched.update(declared)
        if source["prikaz"] == "dpfo":
            for key, selector in comparison.selectors.items():
                labels = selector.get("plus", []) + selector.get("minus", []) if isinstance(selector, dict) else [selector]
                families = {family(label) for label in labels}
                self.rows.update(families)
                if key in computed:
                    self.computed_rows.update(families)


def totals(sources):
    columns = ("pripady", "hodnoty", "dopocitane", "odchylky", "mimoModel")
    return {key: sum(source[key] for source in sources) for key in columns}


def source_summary(sources):
    total = totals(sources)
    lines = [f"Vnejsi pripady: {len(sources)} zdroju, {total['pripady']} pripadu, {total['hodnoty']} porovnanych hodnot "
             f"({total['dopocitane']} dopocital zdroj), {total['odchylky']} odchylek s duvodem, {total['mimoModel']} casti mimo model."]
    doc = ["| Druh zdroje | Zdrojů | Případů | Porovnaných hodnot | Z toho dopočítal zdroj | Odchylek s důvodem | Částí mimo model |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for kind, (title, _) in KINDS.items():
        group = [s for s in sources if s["druh"] == kind]
        if not group:
            continue
        counts = totals(group)
        lines.append(f"  {kind}: {len(group)} zdroju, {counts['pripady']} pripadu, {counts['hodnoty']} hodnot "
                     f"({counts['dopocitane']} dopocital zdroj), {counts['odchylky']} odchylek, {counts['mimoModel']} mimo model")
        doc.append(f"| {title} | {len(group)} | " + " | ".join(map(str, counts.values())) + " |")
    doc.append(f"| **celkem** | **{len(sources)}** | " + " | ".join(f"**{total[key]}**" for key in total) + " |")
    support = Counter(kind for s in sources for kind in s["opory"])
    if support:
        doc += ["", "Výsledek v soudních rozhodnutích: " + ", ".join(f"{text} {support[kind]}×" for kind, text in SUPPORT.items()) + "."]
    return lines, doc


def summary(coverage, rules, labels):
    """Souhrn pro just check a tabulky pro dokumentaci ze stejnych cisel."""
    lines, doc = source_summary(coverage.sources)
    table = dict.fromkeys(map(family, labels))
    bare_rules = sorted(rules - coverage.touched)
    bare_rows = [label for label in table if label not in coverage.rows]
    input_rows = [label for label in table if label in coverage.rows and label not in coverage.computed_rows]
    covered_rules = len(rules) - len(bare_rules)
    covered_rows = len(table) - len(bare_rows)
    lines.append(f"Deklarace s oporou pravidla: {len(rules)}, pripady se dotknou {covered_rules}. Bez pripadu {len(bare_rules)}:")
    lines += ["  " + name for name in bare_rules]
    lines.append(f"Radky tabulky: {len(table)} druhu, pripady porovnavaji {covered_rows}. Bez porovnani {len(bare_rows)}:")
    lines += ["  " + label for label in bare_rows]
    lines.append(f"Radky porovnane pouze se zadanim zdroje ({len(input_rows)}):")
    lines += ["  " + label for label in input_rows]
    doc += ["", f"Z {len(rules)} deklarací s oporou pravidla se varianty vnějších případů dotknou {covered_rules}.",
            f"Z {len(table)} druhů řádků tabulky porovnávají případy {covered_rows}.",
            f"U {covered_rows - len(input_rows)} z nich porovnáváme řádek samostatně nebo v součtu s výsledkem, který zdroj dopočítal.",
            f"U dalších {len(input_rows)} porovnáváme jen zadané hodnoty.", "",
            "<details>", "<summary>Jednotlivé zdroje a odkazy na záznamy</summary>", "",
            "| Zdroj | Druh | Příkaz | Případů | Hodnot | Odchylek | Záznam |", "| --- | --- | --- | ---: | ---: | ---: | --- |"]
    for s in coverage.sources:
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
            raise CaseError(f"{path.relative_to(ROOT)}: prehled neodpovida zaznamum, obnov ho volbou --write-doc")
        path.write_text(text[:start] + block + text[end:], encoding="utf-8")


def report(coverage, quotes, labels, proofs, write):
    """Overi nebo obnovi vsechny tri prehledy a vrati radky pro terminal."""
    rules = rule_declarations(quotes)
    lines, doc = summary(coverage, rules, labels)
    czech, english = project_scope(coverage.sources, rules, quotes, proofs)
    update_block(DOC, DOC_START, DOC_END, doc, write)
    for path, overview in ((ROOT / "README.md", czech), (ROOT / "doc/what-lean-proves.md", english)):
        update_block(path, "<!-- rozsah:zacatek -->", "<!-- rozsah:konec -->", overview, write)
    return lines
