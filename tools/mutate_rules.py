#!/usr/bin/env python3
"""Zjisti, ktere chyby ve vypoctu by verejne vety neodmitly.

V kazdem pravidle modulu zmeni po jednom miste: ostrost porovnani, vetev podminky, min a max, plus a minus,
smer zaokrouhleni, cislo o jednicku, orez nuly nebo cely vysledek. Pro kazdou zmenu hleda na vzorcich
protipriklad k vetam, jejichz vyrok na pravidle stoji. Protipriklad dokazuje, ze veta zmenu odmita.
Zmeny delaji docasne kopie v Leanu (tools/Mutants.lean), model na disku zustava beze zmeny.
Zmeny, ktere vety neodmitly, umi pustit jeste pres vnejsi pripady (--pripady).
"""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
import subprocess

from external_cases import CaseError
from model_cli import ROOT, build_changed_model, run_changed_model
from mutate_constants import caught

ACCEPTED = ROOT / "validation/pokazene-definice.json"
FIELDS = {"deklarace", "pred", "po", "duvod"}
STATES = {
    "odmitnuta": "odmítla věta",
    "nehlidana": "projde všemi větami",
    "nerozhodnuta": "protipříklad se nenašel, důkaz by ale potřeboval změnit",
    "beze zmeny": "na vzorcích dává stejný výsledek jako původní pravidlo",
    "nesestavena": "změnu nelze sestavit",
}
EQUAL = {"beze zmeny", "nesestavena"}


def accepted_changes():
    """Moduly, u kterych jsou vety uplne, a zmeny, ktere v nich smeji projit."""
    record = json.loads(ACCEPTED.read_text(encoding="utf-8"))
    for module, entries in record["moduly"].items():
        for entry in entries:
            if set(entry) != FIELDS or not all(isinstance(v, str) and v.strip() for v in entry.values()):
                raise ValueError(f"{module}: záznam potřebuje neprázdná pole {', '.join(sorted(FIELDS))}")
    return record["moduly"]


def known_tables():
    """Tabulky, ktere jiny test cele porovnava s uradnim textem. Zmeny v nich nezkousime, vybrat je jde jen jmenovite."""
    return {entry["deklarace"]: entry["duvod"] for entry in json.loads(ACCEPTED.read_text(encoding="utf-8"))["tabulky"]}


def run_part(modules, declarations, theorems, part, parts, samples):
    tables = [name for name in known_tables() if not any(name == d or name.endswith("." + d) for d in declarations)]
    config = {"moduly": modules, "deklarace": declarations, "tabulky": tables, "vety": theorems, "cast": part, "casti": parts,
              "vzorku": samples}
    env = dict(os.environ, CZLAW_MUTANTS=json.dumps(config))
    return [json.loads(line) for line in run_changed_model("Mutants.lean", env).splitlines()]


def state(entry):
    if "odmitla" in entry:
        return "odmitnuta"
    if "nesestaveno" in entry:
        return "nesestavena"
    if entry["lisiSe"] is False:
        return "beze zmeny"
    return "nerozhodnuta" if entry["nejasna"] else "nehlidana"


def measure(modules, declarations=(), parallel=None, samples=40, theorems=()):
    """Vrati zmeny se stavem a vety, ktere nebylo cim zkouset."""
    parts = max(1, parallel or min(6, os.cpu_count() or 2))
    build_changed_model()
    with ThreadPoolExecutor(max_workers=parts) as pool:
        rows = [row for part in pool.map(lambda i: run_part(modules, list(declarations), list(theorems), i, parts, samples), range(parts)) for row in part]
    untested = [{"veta": r["veta"], "duvod": r["duvod"]} for r in rows if "duvod" in r]
    changes = sorted((r for r in rows if "deklarace" in r), key=lambda r: r["poradi"])
    if not changes:
        raise ValueError("Výběru neodpovídá žádné pravidlo s výpočtem")
    return [dict({k: v for k, v in r.items() if k != "poradi"}, stav=state(r)) for r in changes], untested


def add_cases(changes, parallel=None):
    """Ke zmenam, ktere vety neodmitly a ktere mohou zmenit vysledek, pripise vnejsi pripady, ktere je zachyti."""
    open_changes = [c for c in changes if c["stav"] != "odmitnuta" and c["stav"] not in EQUAL]
    steps = [{"deklarace": c["deklarace"], "zmena": c["zmena"]} for c in open_changes]
    for change, found in zip(open_changes, caught(steps, parallel=parallel) if steps else []):
        if "nesestaveno" in found:
            raise ValueError(f"{change['deklarace']}: změnu nejde přepočítat. {found['nesestaveno']}")
        change["pripady"] = found["zachytily"]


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


def show(changes, untested, tables):
    for name in dict.fromkeys(c["deklarace"] for c in changes):
        counts = Counter(c["stav"] for c in changes if c["deklarace"] == name)
        total = sum(counts.values())
        print(f"{name}: věty odmítnou {counts['odmitnuta']} z {total}")
        for c in changes:
            if c["deklarace"] == name and c["stav"] != "odmitnuta":
                print(f"  {STATES[c['stav']]}\n    {short(c['pred'])}\n    → {short(c['po'])}")
                if "pripady" in c:
                    print("    " + (f"zachytí vnější případy: {len(c['pripady'])}, například {c['pripady'][0]}" if c["pripady"]
                                    else "nezachytí ani vnější případ"))
    for entry in untested:
        print(f"Nezkoušeno {entry['veta']}: {short(entry['duvod'])}")
    for name, reason in tables.items():
        print(f"Vynecháno {name}: {reason}")
    counts = Counter(c["stav"] for c in changes)
    print(f"Změn {len(changes)}. " + ", ".join(f"{STATES[s]} {counts[s]}" for s in STATES if counts[s]) + ".")
    if checked := [c for c in changes if "pripady" in c]:
        print(f"Z {len(checked)} změn, které věty neodmítly, zachytí vnější případy {sum(bool(c['pripady']) for c in checked)}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("moduly", nargs="*", help="modul nebo jeho začátek, například CzLaw.Zdp.Odpisy")
    parser.add_argument("--over", action="store_true", help="porovná hotové moduly s validation/pokazene-definice.json")
    parser.add_argument("--deklarace", action="append", default=[], help="jen toto pravidlo (celé jméno nebo jeho konec), lze opakovat")
    parser.add_argument("--veta", action="append", default=[], help="jen tato věta (celé jméno nebo jeho konec), lze opakovat")
    parser.add_argument("--vzorku", type=int, default=40, help="počet vzorků v prvním kole, druhé kolo jich má dvacetkrát víc")
    parser.add_argument("--soubezne", type=int, help="počet souběžných běhů Leanu")
    parser.add_argument("--pripady", action="store_true", help="u změn, které věty neodmítly, přepočítá i vnější případy")
    parser.add_argument("--json", action="store_true", help="vypíše výsledek jako JSON")
    args = parser.parse_args()
    if args.over == bool(args.moduly) or (args.over and (args.deklarace or args.veta)):
        parser.error("zadejte modul, nebo samotné --over")
    if args.over and args.pripady:
        parser.error("--pripady patří k výběru modulu")
    if args.over:
        errors = []
        for module, entries in accepted_changes().items():
            changes, _ = measure([module], parallel=args.soubezne, samples=args.vzorku)
            errors += compare(module, changes, entries)
            print(f"{module}: změn {len(changes)}, přijatých {len(entries)}")
        print("\n".join(errors) if errors else "Věty odmítnou všechny ostatní změny.")
        return 1 if errors else 0
    changes, untested = measure(args.moduly, args.deklarace, args.soubezne, args.vzorku, args.veta)
    if args.pripady:
        add_cases(changes, args.soubezne)
    if args.json:
        print(json.dumps({"zmeny": changes, "nezkouseno": untested}, ensure_ascii=False, indent=1))
    else:
        show(changes, untested, {} if args.deklarace else {
            name: reason for name, reason in known_tables().items() if any(name.startswith(m + ".") for m in args.moduly)})
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, CaseError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
