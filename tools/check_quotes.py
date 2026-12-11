#!/usr/bin/env python3
"""Overi citace z Leanu proti textum e-Sbirky a hodnoty ciselnych deklaraci proti citacim.

Citovany uzel predpisu, ktery manifest vaze na obdobi modelu, musi mit stejny text ve vsech znenich
ucinnych v tomto obdobi. Uzel zmeneny behem obdobi musi model citovat v kazde podobe, ktera v nem platila.
"""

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
STATED = re.compile(rf"(?<![\d,])[-−]?{INTEGER}(?:,\d+|(?= ?(?:Kč|%|násob)))")
# Nasobky a dily, ktere predpis pise slovem.
WORDS = {"šestinásob": 6, "dvanáctin": 12, "třicetišestinásob": 36, "čtyřicetiosminásob": 48}
SPELLED = re.compile(r"\b(?:" + "|".join(WORDS) + ")", re.IGNORECASE)
# Druhy citaci podle CzLaw.QuoteKind.
KINDS = ("rule", "input", "excluded")


def normalized(text):
    return " ".join(text.split())


def stated_values(text):
    """Vrati cisla, ktera text uvadi jako castku, procento, nasobek nebo desetinne cislo."""
    text = normalized(text)
    values = {Fraction(WORDS[word.lower()]) for word in SPELLED.findall(text)}
    for number in STATED.findall(text):
        values.add(Fraction(number.replace(" ", "").replace(",", ".").replace("−", "-")))
    return values


def value_errors(quotes, values):
    """Kazda hodnota potrebuje vlastni jednoznacny uryvek. Delsi citace mohou dokladat kontext."""
    errors = []
    for name, numbers in sorted(values.items()):
        for entry in numbers:
            number, year = entry["amount"], entry["year"]
            stated = set()
            for quote in quotes:
                if name in quote["ids"] and quote["kind"] == "rule" and quote.get("year") == year:
                    candidates = stated_values(quote["text"])
                    if len(candidates) == 1:
                        stated.update(candidates)
            if Fraction(number) not in stated:
                period = f" pro rok {year}" if year is not None else ""
                errors.append(f"{name}: hodnotu {number}{period} nedoklada jednoznacna citace druhu rule teto deklarace")
    return errors


def cited_forms(quotes, nodes, act, versions):
    """Podoby uzlu, ze kterych cerpaji citace ze zneni obdobi: cesta -> text uzlu -> citujici zneni."""
    forms = {}
    for quote in quotes:
        cited_act, _, cited = quote["source"].partition("_")
        if cited_act == act and cited in versions:
            text = nodes(quote["source"]).get(quote["path"])
            forms.setdefault(quote["path"], {}).setdefault(text, set()).add(cited)
    return forms


def period_errors(quotes, nodes, act, versions):
    """Uzel citovany ze zneni obdobi musi mit v kazdem zneni obdobi podobu, ze ktere nektera citace cerpa.

    Uzel beze zmeny staci citovat z jednoho zneni. Uzel zmeneny behem obdobi musi mit citaci kazde podoby.
    """
    errors = []
    cited_nodes = cited_forms(quotes, nodes, act, versions)
    if not cited_nodes:
        return [f"{act}: zadna citace ze zneni ucinneho v obdobi"]
    for path, forms in sorted(cited_nodes.items()):
        cited = ", ".join(sorted(set().union(*forms.values())))
        for version in versions:
            if nodes(f"{act}_{version}").get(path) not in forms:
                errors.append(f"{act} {path}: podobu ze zneni {version} zadna citace necerpa (citovano {cited})")
    return errors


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
    errors += value_errors(entries, values)
    batch = manifest()
    period = batch["period"]
    in_force = {}
    for law in period["acts"]:
        dates = [entry["effective"] for entry in batch["versions"] if version_key(entry)[0] == law]
        act = law.replace("/", "-")
        in_force[act] = period_versions(dates, period)
        errors += period_errors(entries, nodes, act, in_force[act])
    if errors:
        raise SystemExit("\n".join(errors))
    declarations = {name for q in entries for name in q["ids"]}
    kinds = [sum(q["kind"] == kind for q in entries) for kind in KINDS]
    amounts = sum(len(numbers) for numbers in values.values())
    print(f"Overeno {len(entries)} citaci pro {len(declarations)} deklaraci: {kinds[0]} opor pravidel, "
          f"{kinds[1]} podminek vstupu, {kinds[2]} mimo model. Overeno {amounts} ciselnych hodnot.")
    for act, versions in in_force.items():
        forms = cited_forms(entries, nodes, act, versions)
        changed = sum(len(texts) > 1 for texts in forms.values())
        note = f", az na {changed} citovane v kazde podobe" if changed else ""
        print(f"Citovane uzly {act} ({len(forms)}) jsou shodne ve znenich obdobi: {', '.join(versions)}{note}.")


if __name__ == "__main__":
    main()
