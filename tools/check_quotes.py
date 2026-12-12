#!/usr/bin/env python3
"""Overi citace z Leanu proti textum e-Sbirky a hodnoty ciselnych deklaraci proti citacim.

Citovany uzel predpisu, ktery manifest vaze na obdobi modelu, musi mit stejny text ve vsech znenich
ucinnych v tomto obdobi. Uzel zmeneny behem obdobi musi model citovat v kazde podobe, ktera v nem platila.
"""

from collections import defaultdict
from functools import lru_cache
from fractions import Fraction
import json
import re
import subprocess
from pathlib import Path

from source_batch import manifest, period_versions, version_key

ROOT = Path(__file__).resolve().parents[1]

# Cislo plati za hodnotu jen jako castka v Kc, procento, nasobek nebo desetinne cislo.
# Cisla paragrafu, odstavcu a roku se tak za hodnotu nepocitaji.
INTEGER = r"(?:\d{1,3}(?: \d{3})+|\d+)"
STATED = re.compile(rf"(?<![\d,])(?:[-−+] ?)?{INTEGER}(?:,\d+|(?= ?(?:Kč|%|násob)))")
# Nasobky a dily, ktere predpis pise slovem.
WORDS = {"jedna desetina": 10, "pětisetkorunu": 500, "celé tisíce kč": 1000, "třetin": 3, "šestinásob": 6, "dvanáctin": 12, "třicetišestinásob": 36, "čtyřicetiosminásob": 48}
SPELLED = re.compile(r"\b(?:" + "|".join(WORDS) + ")", re.IGNORECASE)
# Druhy citaci podle CzLaw.QuoteKind.
KINDS = ("rule", "input", "excluded")


def normalized(text):
    return " ".join(text.split())


def value_spans(text):
    """S cislem uchovame obe jeho hranice vcetne znamenka a oddelenych tisicu."""
    for match in SPELLED.finditer(text):
        yield match.span(), Fraction(WORDS[match.group().lower()])
    for match in STATED.finditer(text):
        number = match.group().replace(" ", "").replace(",", ".").replace("−", "-")
        yield match.span(), Fraction(number)


def stated_values(text, node=None):
    """Vsechna cisla uryvku museji byt cela v tomtez vyskytu v uzlu."""
    text = normalized(text)
    tokens = list(value_spans(text))
    if not tokens:
        return set()
    if node is not None:
        source = normalized(node)
        full = dict(value_spans(source))
        start = source.find(text)
        while start >= 0:
            if all(full.get((start + a, start + b)) == n for (a, b), n in tokens):
                break
            start = source.find(text, start + 1)
        else:
            return set()
    return {n for _, n in tokens}


def value_errors(quotes, values, nodes=None):
    """Kazda hodnota potrebuje vlastni jednoznacny uryvek. Delsi citace mohou dokladat kontext."""
    errors = []
    for name, numbers in sorted(values.items()):
        for entry in numbers:
            number, year = entry["amount"], entry["year"]
            stated = set()
            for quote in quotes:
                if name in quote["ids"] and quote["kind"] == "rule" and (year is None or quote.get("year") == year):
                    node = nodes(quote["source"]).get(quote["path"], "") if nodes else None
                    candidates = stated_values(quote["text"], node)
                    if len(candidates) == 1:
                        stated.update(candidates)
            if Fraction(number) not in stated:
                period = f" pro rok {year}" if year is not None else ""
                errors.append(f"{name}: hodnotu {number}{period} nedoklada jednoznacna citace druhu rule teto deklarace")
    return errors


# Export vede v jednom zneni cast zakona pod prilohou a jeji oznaceni doplnuje poradim za dvojteckou
# (zakon c. 592/1992 Sb. od 1. 1. 2026, cast ctvrta). Paragrafy takove casti patri k norme.
MISFILED = re.compile(r"prilohy/priloha_\d+/cast_\d+:\d+/(par_[^/]+(?:/.*)?)")


def provision(path):
    """Paragraf zustava stejny i po vlozeni hlavy do struktury zakona nebo po chybnem zarazeni casti v exportu."""
    if path.startswith("norma/"):
        match = re.search(r"/(par_[^/]+(?:/.*)?)$", path)
        if match:
            return "norma/" + match[1]
    misfiled = MISFILED.fullmatch(path)
    if misfiled:
        return "norma/" + misfiled[1]
    return path


def check_period(quotes, nodes, act, versions, all_versions=None, year=None, constants=None):
    """Zkontroluje vsechny podoby uzlu a pravni oporu kazde sdilene deklarace v tomto roce."""
    eligible = set(versions if all_versions is None else all_versions)
    citations = defaultdict(list)
    numeric = set()
    evidenced = set()
    rules = set()
    for quote in quotes:
        law, _, date = quote["source"].partition("_")
        if law != act or date not in eligible:
            continue
        if constants and quote["kind"] == "rule":
            numeric.update(name for name in quote["ids"] if name in constants and
                           stated_values(quote["text"]) == {constants[name]})
        if quote.get("year") in (None, year):
            citations[provision(quote["path"])].append(quote)
    if not versions or not citations:
        return [f"{act}: zadna citace ze zneni ucinneho v obdobi"], set()

    @lru_cache(None)
    def legal_texts(version):
        indexed = {}
        for path, text in nodes(f"{act}_{version}").items():
            key = provision(path)
            if key in indexed:
                raise ValueError(f"{act}_{version}: nejednoznacna cesta ustanoveni {key}")
            indexed[key] = text
        return indexed

    errors = []
    for path, group in sorted(citations.items()):
        witnesses = [(q, nodes(q["source"]).get(q["path"])) for q in group]
        supported = set()
        expected = set()
        for version in versions:
            applicable = [(q, text) for q, text in witnesses if (not q.get("since") or q["since"] <= version)
                          and (not q.get("until") or version <= q["until"])]
            if not applicable:
                continue
            actual = legal_texts(version).get(path)
            expected.update((name, q.get("kind")) for q, _ in applicable for name in q["ids"])
            matches = [q for q, text in applicable if actual is not None and actual == text]
            if not matches:
                errors.append(f"{act} {path}: podobu ze zneni {version} zadna citace necerpa")
            supported.update((name, q.get("kind")) for q in matches for name in q["ids"])
            for q in matches:
                if q.get("kind") == "rule":
                    rules.update(q["ids"])
                    if constants:
                        evidenced.update(name for name in q["ids"] if name in numeric and
                                         stated_values(q["text"], actual) == {constants[name]})
        if year is not None:
            for name, kind in sorted(expected - supported):
                errors.append(f"{name}: {act} {path} nema v roce {year} citaci druhu {kind}")
    for name in sorted((rules & numeric) - evidenced):
        errors.append(f"{name}: {act} nema v roce {year} citaci castky {constants[name]}")
    return errors, rules


def main():
    data = json.loads(subprocess.check_output(["lake", "exe", "lawQuotes"], cwd=ROOT, text=True))
    entries, values = data["quotes"], data["values"]
    if not entries or not values:
        raise SystemExit("V modelu chybi citace nebo ciselne hodnoty")
    laws = {}

    def nodes(source):
        if source not in laws:
            act, version = source.split("_")
            path = ROOT / "sources" / "esbirka" / act / (version + ".jsonl")
            with path.open(encoding="utf-8") as file:
                laws[source] = {r["path"]: normalized(r["text"]) for r in map(json.loads, file)}
        return laws[source]

    errors = []
    for q in entries:
        node = nodes(q["source"]).get(q["path"])
        excerpt = normalized(q["text"])
        if not excerpt or node is None or excerpt not in node or q["kind"] not in KINDS:
            errors.append(f"{q['ids']}: {q['source']} {q['path']} — {q['text']}")
    errors += value_errors(entries, values, nodes)
    batch = manifest()
    periods = batch["periods"]
    if {str(y) for y in data["periods"]} != set(periods):
        errors.append("Roky modelu a manifestu se lisi")
    by_act = defaultdict(dict)
    for year, period in periods.items():
        if period["from"] != f"{year}-01-01" or period["through"] != f"{year}-12-31" or not period["acts"]:
            errors.append(f"Neuplne rocni obdobi {year}")
        for law in period["acts"]:
            dates = [e["effective"] for e in batch["versions"] if version_key(e)[0] == law]
            by_act[law.replace("/", "-")][int(year)] = period_versions(dates, period)
    constants = {name: Fraction(group[0]["amount"]) for name, group in values.items()
                 if len(group) == 1 and group[0]["year"] is None}
    annual_rules = defaultdict(set)
    for act, years in by_act.items():
        versions = set().union(*years.values())
        for year, active in years.items():
            problems, rules = check_period(entries, nodes, act, active, versions, year, constants)
            errors += [f"{year}: {error}" for error in problems]
            annual_rules[year].update(rules)
    for year in data["periods"]:
        for name in sorted(set(data["annualTheorems"]) - annual_rules[year]):
            errors.append(f"{name}: veta pro vsechna obdobi nema oporu pravidla v roce {year}")
    for q in entries:
        years = by_act.get(q["source"].partition("_")[0], {})
        if years and q["year"] in data["periods"] and q["year"] not in years:
            errors.append(f"{q['source']}: predpis neni v manifestu pro rok {q['year']}")
        if q.get("since"):
            if not any(q["since"] in dates for dates in years.values()) or q["since"] > q["source"].partition("_")[2]:
                errors.append(f"{q['source']} {q['path']}: nedolozeny zacatek ucinnosti {q['since']}")
    if errors:
        raise SystemExit("\n".join(errors))
    declarations = {name for q in entries for name in q["ids"]}
    kinds = [sum(q["kind"] == kind for q in entries) for kind in KINDS]
    amounts = sum(len(numbers) for numbers in values.values())
    print(f"Overeno {len(entries)} citaci pro {len(declarations)} deklaraci: {kinds[0]} opor pravidel, "
          f"{kinds[1]} podminek vstupu, {kinds[2]} mimo model. Overeno {amounts} ciselnych hodnot.")
    for year, period in periods.items():
        count = sum(len(years.get(int(year), [])) for years in by_act.values())
        print(f"Overeno obdobi {year}: {len(period['acts'])} predpisu, {count} ucinnych zneni.")



if __name__ == "__main__":
    main()
