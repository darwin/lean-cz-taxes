#!/usr/bin/env python3
"""Overi citace z Leanu proti textum e-Sbirky a hodnoty ciselnych deklaraci proti citacim.

Citovany uzel predpisu, ktery manifest vaze na obdobi modelu, musi mit stejny text ve vsech znenich
ucinnych v tomto obdobi. Uzel zmeneny behem obdobi musi model citovat v kazde podobe, ktera v nem platila.
Kazda citace musi mit podobu, ktera v jejim roce a v mezich jeji ucinnosti opravdu platila.
"""

from collections import defaultdict
from datetime import date, timedelta
from functools import lru_cache
from fractions import Fraction
import json
import re

from law_references import FOOTNOTE
from model_cli import ROOT, law_quotes
from source_batch import act_versions, manifest, version_dates

# Cislo plati za hodnotu jen jako castka v Kc, procento, procentni bod, nasobek, desetinne cislo nebo cela bunka tabulky za popisem.
# Cisla paragrafu, odstavcu a roku se tak za hodnotu nepocitaji.
INTEGER = r"(?:\d{1,3}(?: \d{3})+|\d+)"
STATED = re.compile(rf"(?<![\d,])(?:[-−+] ?)?{INTEGER}(?:,\d+|(?= ?(?:Kč|EUR|%|násob|procentní)))|(?<=[^\W\d] \| )\d+(?= \d|$)")
# Pocet hodin nebo smen, souvisle obdobi v mesicich a delka lhuty v letech nebo vymera bez dane plati, jen kdyz uryvek jinou hodnotu nema. Doprovazi totiz i castky, treba minimalni mzdu za 40 hodin tydne.
HOURS = re.compile(rf"(?<![\d,]){INTEGER}(?= (?:hodin|směn|po sobě jdoucích měsíců|kalendářních měsíců))|(?:(?<=činí )|(?<=prodlužuje na )|(?<=na dobu )){INTEGER}(?= let| roky)|(?<=uplynuly méně než ){INTEGER}(?= roky)|(?<=nejméně ){INTEGER}(?= rok)|(?<=uplynulo ){INTEGER}(?= let)|(?<=uplynuly ){INTEGER}(?= roky)|(?<=po uplynutí ){INTEGER}(?= let)|(?<=provést do ){INTEGER}(?= let)|(?<=alespoň ){INTEGER}(?= měsíc[eů] po splatnosti)|(?<=do ){INTEGER}(?= dnů)|(?<=přesahující ){INTEGER}(?= m2)")
# Nasobky a dily, ktere predpis pise slovem.
WORDS = {"jedna desetina": 10, "pěti let": 5, "pětisetkorun": 500, "stokorun": 100, "pětinu": 5, "celé tisíce kč": 1000, "třetin": 3, "šestinásob": 6, "dvanáctin": 12, "třicetišestinásob": 36, "čtyřicetiosminásob": 48}
SPELLED = re.compile(r"\b(?:" + "|".join(WORDS) + ")", re.IGNORECASE)
# Druhy citaci podle CzLaw.QuoteKind.
KINDS = ("rule", "input", "excluded")
MONTHS = ("ledna", "února", "března", "dubna", "května", "června", "července", "srpna", "září", "října",
          "listopadu", "prosince")


def normalized(text):
    return " ".join(text.split())


def stands_whole(excerpt, node):
    """Uryvek nezacina ani nekonci uprostred slova nebo cisla. Hned za slovem smi stat znacka poznamky."""
    start = node.find(excerpt)
    while start >= 0:
        end = start + len(excerpt)
        opened = start > 0 and node[start - 1].isalnum() and excerpt[0].isalnum()
        closed = end < len(node) and node[end].isalnum() and excerpt[-1].isalnum()
        if not opened and (not closed or excerpt[-1].isalpha() and FOOTNOTE.match(node, end)):
            return True
        start = node.find(excerpt, start + 1)
    return False


def value_spans(text, hours=False):
    """S cislem uchovame obe jeho hranice vcetne znamenka a oddelenych tisicu."""
    if hours:
        for match in HOURS.finditer(text):
            yield match.span(), Fraction(match.group().replace(" ", ""))
        return
    for match in SPELLED.finditer(text):
        yield match.span(), Fraction(WORDS[match.group().lower()])
    for match in STATED.finditer(text):
        number = match.group().replace(" ", "").replace(",", ".").replace("−", "-")
        yield match.span(), Fraction(number)


def stated_values(text, node=None):
    """Vsechna cisla uryvku museji byt cela v tomtez vyskytu v uzlu."""
    text = normalized(text)
    tokens = list(value_spans(text))
    hours = not tokens
    if hours:
        tokens = list(value_spans(text, hours))
    if not tokens:
        return set()
    if node is not None:
        source = normalized(node)
        full = dict(value_spans(source, hours))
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


def by_provision(nodes, source):
    """Texty zneni podle ustanoveni. Dve cesty tehoz ustanoveni by citaci nechaly nejednoznacnou."""
    indexed = {}
    for path, text in nodes(source).items():
        key = provision(path)
        if key in indexed:
            raise ValueError(f"{source}: nejednoznacna cesta ustanoveni {key}")
        indexed[key] = text
    return indexed


def applies(quote, version):
    """Zneni lezi v mezich ucinnosti, ktere citace uvadi."""
    return (not quote.get("since") or quote["since"] <= version) and (not quote.get("until") or version <= quote["until"])


def in_force(quote, provisions, years):
    """Citovanou podobu ustanoveni musi mit aspon jedno zneni ucinne v roce a v mezich citace."""
    act, path = quote["source"].partition("_")[0], provision(quote["path"])
    text = provisions(quote["source"]).get(path)
    active = {v for year, versions in years.items() if quote.get("year") in (None, year) for v in versions}
    return any(provisions(f"{act}_{v}").get(path) == text for v in active if applies(quote, v))


def documented_end(quote, dates, node):
    """Posledni den ucinnosti predchazi dalsimu zneni predpisu, nebo ho uvadi primo citovany uzel."""
    last = date.fromisoformat(quote["until"])
    return ((last + timedelta(days=1)).isoformat() in dates
            or f"{last.day}. {MONTHS[last.month - 1]} {last.year}" in node)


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

    legal_texts = lru_cache(None)(lambda version: by_provision(nodes, f"{act}_{version}"))
    errors = []
    for path, group in sorted(citations.items()):
        witnesses = [(q, nodes(q["source"]).get(q["path"])) for q in group]
        supported = set()
        expected = set()
        for version in versions:
            applicable = [(q, text) for q, text in witnesses if applies(q, version)]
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
    data = law_quotes()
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
        if not excerpt or node is None or q["kind"] not in KINDS or not stands_whole(excerpt, node):
            errors.append(f"{q['ids']}: {q['source']} {q['path']} — {q['text']}")
    errors += value_errors(entries, values, nodes)
    batch = manifest()
    periods = batch["periods"]
    if {str(y) for y in data["periods"]} != set(periods):
        errors.append("Roky modelu a manifestu se lisi")
    for year, period in periods.items():
        if period["from"] != f"{year}-01-01" or period["through"] != f"{year}-12-31" or not period["acts"]:
            errors.append(f"Neuplne rocni obdobi {year}")
    by_act = act_versions(batch)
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
    dates = version_dates(batch)
    provisions = lru_cache(None)(lambda source: by_provision(nodes, source))
    for q in entries:
        act, _, version = q["source"].partition("_")
        years, place = by_act.get(act, {}), f"{q['source']} {q['path']}"
        if years and q["year"] in data["periods"] and q["year"] not in years:
            errors.append(f"{q['source']}: predpis neni v manifestu pro rok {q['year']}")
        elif years and not in_force(q, provisions, years):
            period = f"v roce {q['year']}" if q["year"] else "v zadnem obdobi modelu"
            errors.append(f"{q['ids']}: podoba {place} {period} neplatila")
        if q.get("since"):
            if not any(q["since"] in active for active in years.values()) or q["since"] > version:
                errors.append(f"{place}: nedolozeny zacatek ucinnosti {q['since']}")
        if q.get("until") and not documented_end(q, dates[act], nodes(q["source"]).get(q["path"], "")):
            errors.append(f"{place}: nedolozeny konec ucinnosti {q['until']}")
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
