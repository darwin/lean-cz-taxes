#!/usr/bin/env python3
"""Zjisti, ktere chyby ve vypoctu by verejne vety neodmitly.

V kazdem pravidle modulu zmeni po jednom miste: ostrost porovnani, vetev podminky, min a max, plus a minus,
smer zaokrouhleni, cislo o jednicku, orez nuly nebo cely vysledek. Pro kazdou zmenu hleda na vzorcich
protipriklad k vetam, jejichz vyrok na pravidle stoji. Protipriklad dokazuje, ze veta zmenu odmita.
Zmeny delaji docasne kopie v Leanu (tools/Mutants.lean), model na disku zustava beze zmeny.
"""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
import subprocess

from model_cli import ROOT, run_lake

ACCEPTED = ROOT / "validation/pokazene-definice.json"
FIELDS = {"deklarace", "pred", "po", "duvod"}
STATES = {
    "odmitnuta": "odmítla věta",
    "nehlidana": "projde všemi větami",
    "nerozhodnuta": "protipříklad se nenašel, důkaz by ale potřeboval změnit",
    "beze zmeny": "na vzorcích dává stejný výsledek jako původní pravidlo",
    "nesestavena": "změnu nelze sestavit",
}


def accepted_changes():
    """Moduly, u kterych jsou vety uplne, a zmeny, ktere v nich smeji projit."""
    record = json.loads(ACCEPTED.read_text(encoding="utf-8"))
    for module, entries in record["moduly"].items():
        for entry in entries:
            if set(entry) != FIELDS or not all(isinstance(v, str) and v.strip() for v in entry.values()):
                raise ValueError(f"{module}: záznam potřebuje neprázdná pole {', '.join(sorted(FIELDS))}")
    return record["moduly"]


def run_part(modules, declarations, part, parts, samples):
    config = {"moduly": modules, "deklarace": declarations, "cast": part, "casti": parts, "vzorku": samples}
    env = dict(os.environ, CZLAW_MUTANTS=json.dumps(config))
    result = run_lake("env", "lean", ROOT / "tools/Mutants.lean", env=env, capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        reason = "\n".join(line for line in (result.stderr + result.stdout).splitlines() if not line.startswith("{"))
        raise ValueError("Lean zkoušku vět nedokončil. " + reason[:2000])
    return [json.loads(line) for line in result.stdout.splitlines()]


def state(entry):
    if "odmitla" in entry:
        return "odmitnuta"
    if "nesestaveno" in entry:
        return "nesestavena"
    if entry["lisiSe"] is False:
        return "beze zmeny"
    return "nerozhodnuta" if entry["nejasne"] else "nehlidana"


def measure(modules, declarations=(), parallel=None, samples=40):
    """Vrati zmeny se stavem a vety, ktere nebylo cim zkouset."""
    parts = max(1, parallel or min(6, os.cpu_count() or 2))
    run_lake("-q", "build", "RuleChanges", check=True)
    with ThreadPoolExecutor(max_workers=parts) as pool:
        rows = [row for part in pool.map(lambda i: run_part(modules, list(declarations), i, parts, samples), range(parts)) for row in part]
    untested = [{"veta": r["veta"], "duvod": r["duvod"]} for r in rows if "duvod" in r]
    changes = sorted((r for r in rows if "deklarace" in r), key=lambda r: r["poradi"])
    if not changes:
        raise ValueError("Výběru neodpovídá žádné pravidlo s výpočtem")
    return [dict({k: v for k, v in r.items() if k != "poradi"}, stav=state(r)) for r in changes], untested


def compare(module, changes, entries):
    """Rozdily proti prijatym zmenam: nove prezily, nebo je zaznam zbytecny."""
    key = lambda e: (e["deklarace"], e["pred"], e["po"])
    survived = {key(c) for c in changes if c["stav"] != "odmitnuta"}
    known = {key(e) for e in entries}
    text = lambda k: f"{module}: {k[0]}: {k[1]} → {k[2]}"
    return ([f"{text(k)}: žádná věta změnu neodmítla" for k in sorted(survived - known)]
            + [f"{text(k)}: přijatou změnu už věta odmítá nebo v modelu není" for k in sorted(known - survived)])


def short(text, length=110):
    return text if len(text) <= length else text[:length - 1] + "…"


def show(changes, untested):
    for name in dict.fromkeys(c["deklarace"] for c in changes):
        counts = Counter(c["stav"] for c in changes if c["deklarace"] == name)
        total = sum(counts.values())
        print(f"{name}: věty odmítnou {counts['odmitnuta']} z {total}")
        for c in changes:
            if c["deklarace"] == name and c["stav"] != "odmitnuta":
                print(f"  {STATES[c['stav']]}\n    {short(c['pred'])}\n    → {short(c['po'])}")
    for entry in untested:
        print(f"Nezkoušeno {entry['veta']}: {short(entry['duvod'])}")
    counts = Counter(c["stav"] for c in changes)
    print(f"Změn {len(changes)}. " + ", ".join(f"{STATES[s]} {counts[s]}" for s in STATES if counts[s]) + ".")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("moduly", nargs="*", help="modul nebo jeho začátek, například CzLaw.Zdp.Odpisy")
    parser.add_argument("--over", action="store_true", help="porovná hotové moduly s validation/pokazene-definice.json")
    parser.add_argument("--deklarace", action="append", default=[], help="jen toto pravidlo (celé jméno nebo jeho konec), lze opakovat")
    parser.add_argument("--vzorku", type=int, default=40, help="počet vzorků v prvním kole, druhé kolo jich má dvacetkrát víc")
    parser.add_argument("--soubezne", type=int, help="počet souběžných běhů Leanu")
    parser.add_argument("--json", action="store_true", help="vypíše výsledek jako JSON")
    args = parser.parse_args()
    if args.over == bool(args.moduly) or (args.over and args.deklarace):
        parser.error("zadejte modul, nebo samotné --over")
    if args.over:
        errors = []
        for module, entries in accepted_changes().items():
            changes, _ = measure([module], parallel=args.soubezne, samples=args.vzorku)
            errors += compare(module, changes, entries)
            print(f"{module}: změn {len(changes)}, přijatých {len(entries)}")
        print("\n".join(errors) if errors else "Věty odmítnou všechny ostatní změny.")
        return 1 if errors else 0
    changes, untested = measure(args.moduly, args.deklarace, args.soubezne, args.vzorku)
    if args.json:
        print(json.dumps({"zmeny": changes, "nezkouseno": untested}, ensure_ascii=False, indent=1))
    else:
        show(changes, untested)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
