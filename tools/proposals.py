#!/usr/bin/env python3
"""Prepocita lokalni profily pro zvolenou verzi snemovniho tisku a vypise jen penezni dopady.
S volbou --vety misto toho zjisti, ktere vety modelu by se zmenenymi hodnotami neplatily."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlencode
from urllib.request import urlopen

from check_quotes import provision
from model_cli import ROOT, build_changed_model, law_quotes, run_changed_model, run_model, run_proposal

LAWS = ("586/1992", "589/1992", "592/1992", "155/1995")
# Pocet vzorku pro hledani protiprikladu k jedne vete.
SAMPLES = 800
CLOSED = {"Vyhlášeno", "Vzat zpět", "Zamítnuto", "Vráceno předkladateli"}


def bill_id(bill, field="tisk"):
    return f"{bill['obdobi']}/{bill[field]}"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal)


def feed(since):
    events = {}
    for law in LAWS:
        params = {"zakon": law, "limit": 500}
        if since:
            params["since"] = since.isoformat()
        with urlopen("https://cosepece.cz/api.php?" + urlencode(params), timeout=30) as response:
            bills = json.load(response)["tisky"]
        if len(bills) >= 500:
            raise ValueError(f"Seznam pro {law} dosáhl limitu API, upřesněte --od")
        for bill in bills:
            events[bill_id(bill, "ct")] = bill
    return events.values()


def relevant_events(events, retrospective):
    result = {}
    for event in events:
        if not (set(event["zakony"]) & set(LAWS)):
            continue
        if not retrospective and event.get("faze") in CLOSED:
            continue
        result[bill_id(event, "ct")] = event
    return result


def numeric_steps(bill, legal):
    year, changed = bill["rok"], bill["zmeny"]
    actual = {}
    for c in changed:
        name = c["deklarace"]
        if name in actual:
            raise ValueError(f"Dvakrát zadaná změna {name}")
        num, y = c["zakon"].split("/")
        act = f"sb-{y}-{num}_"
        if not any(q["kind"] == "rule" and q["year"] in (None, year) and name in q["ids"]
                   and q["source"].startswith(act) and provision(q["path"]) == provision(c["uzel"])
                   for q in legal["quotes"]):
            raise ValueError(f"{name} nemá oporu v {c['zakon']} na {c['uzel']}")
        values = {Fraction(v["amount"]) for v in legal["values"].get(name, []) if v["year"] in (None, year)}
        expected = Fraction(c["po"] if bill["stav"] == "zpetne" else c["pred"])
        if values != {expected}:
            raise ValueError(f"{name}: částka v předloze nesouhlasí s vyhlášeným modelem {year}")
        actual[name] = expected
    steps = []
    for k in range(len(changed) + 1):
        replacements = []
        for i, c in enumerate(changed):
            amount = Fraction(c["po"] if i < k else c["pred"])
            if amount != actual[c["deklarace"]]:
                replacements.append({"deklarace": c["deklarace"], "citatel": amount.numerator,
                                     "jmenovatel": amount.denominator})
        steps.append(replacements)
    return {"rok": year, "kroky": steps}


def hypothetical(config, profiles):
    with tempfile.TemporaryDirectory() as folder:
        policy = Path(folder) / "parametry.json"
        policy.write_text(json.dumps(config), encoding="utf-8")
        build_changed_model()
        return run_proposal(policy, profiles)


def theorems(year, changes, samples=SAMPLES, parallel=None):
    """Vety, jejichz vyrok na zmenenych hodnotach stoji, se stavem plati, neplati nebo nevime."""
    parts = parallel or min(6, os.cpu_count() or 1)
    config = {"rok": year, "zmeny": changes, "vzorku": samples, "casti": parts}
    run = lambda part: run_changed_model("ProposalTheorems.lean", dict(os.environ, CZLAW_PROPOSAL=json.dumps(dict(config, cast=part))))
    build_changed_model()
    with ThreadPoolExecutor(parts) as pool:
        rows = [json.loads(line) for output in pool.map(run, range(parts)) for line in output.splitlines()]
    return sorted(rows, key=lambda row: row["veta"])


def show_theorems(bill, rows):
    print(f"Tisk {bill_id(bill)}, {bill['verze']}, rok {bill['rok']}")
    print("Věty zkoušíme s hodnotami před změnou." if bill["stav"] == "zpetne" else "Věty zkoušíme s navrženými hodnotami.")
    for state, title in (("neplati", "Neplatí"), ("nevime", "Nevíme, důkaz neprošel a protipříklad se nenašel")):
        found = [row for row in rows if row["stav"] == state]
        if found:
            print(f"\n{title}: {len(found)}")
        for row in found:
            print(f"- {row['veta']}" + (" (vzorky k ní neumíme sestavit)" if row["duvod"] else "") + "".join(f"\n  {line.strip()}" for line in row["popis"].splitlines()))
    print(f"\nPlatí dál: {sum(row['stav'] == 'plati' for row in rows)} z {len(rows)} vět, které na těchto hodnotách stojí.")


def monetary(profile):
    fields = dict(profile["castky"])
    for key, value in profile["platby"].items():
        if isinstance(value, list):
            fields.update((f"{key}[{i}]", v) for i, v in enumerate(value, 1))
        elif value is not None:
            fields[key] = value
    return fields


def delta(before, after):
    left, right = monetary(before), monetary(after)
    return {k: {"pred": left.get(k), "po": right.get(k), "rozdil": (right.get(k) or 0) - (left.get(k) or 0)}
            for k in sorted(left.keys() | right.keys()) if (left.get(k) or 0) != (right.get(k) or 0)}


def model_profiles(binary, path, year):
    proc = subprocess.run([binary.resolve(), "--data", path.resolve()], capture_output=True, text=True)
    if proc.returncode:
        raise ValueError(proc.stderr.strip())
    data = json.loads(proc.stdout)
    if data["rok"] != year:
        raise ValueError(f"Alternativní model vrátil rok {data['rok']} místo {year}")
    return data["varianty"]


def impacts(bill, profiles, states, reference, structural):
    if any([v["nazev"] for v in state] != [v["nazev"] for v in profiles] for state in states):
        raise ValueError("Modely vrátily různé poplatníky nebo pořadí")
    if [monetary(v) for v in reference] != [monetary(v) for v in profiles]:
        raise ValueError("Kontrolní strana srovnání se liší od vyhlášeného modelu")
    provisions = [dict(zakon=c["zakon"], ustanoveni=c["ustanoveni"], text=c["text"]) for c in bill["zmeny"]]
    for i, person in enumerate(profiles):
        total = delta(states[0][i], states[-1][i])
        if not total:
            continue
        changes = []
        for k, (before, after) in enumerate(zip(states, states[1:])):
            difference = delta(before[i], after[i])
            if difference:
                changes.append({"ustanoveni": provisions if structural else [provisions[k]], "castky": difference})
        yield {"tisk": bill_id(bill), "verze": bill["verze"], "stav": bill["stav"], "rok": bill["rok"],
               "zdroj": bill["zdroj"], "varianta": i+1, "nazev": person["nazev"], "dopad": total, "zmeny": changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profily", type=Path, nargs="?")
    parser.add_argument("--vety", action="store_true", help="místo dopadu na profily vypíše věty modelu, které by po změně neplatily")
    parser.add_argument("--vzorku", type=int, default=SAMPLES, help="počet vzorků pro jednu větu při --vety, výchozí %(default)s")
    parser.add_argument("--navrhy", type=Path, default=ROOT / "examples/navrhy", help="místní popis nebo adresář verzí předloh")
    parser.add_argument("--tisk", help="volební období/číslo tisku")
    parser.add_argument("--verze", help="vybraná verze nebo pozměňovací návrh v místním popisu")
    parser.add_argument("--zpetne", action="store_true", help="ověří již vyhlášenou novelu")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--zive", action="store_true", help="vybere tisky ze čtyř zákonů z API Hlídače zákonů")
    source.add_argument("--udalosti", type=Path, help="uložená odpověď API s polem tisky")
    parser.add_argument("--od", type=date.fromisoformat, help="filtr poslední změny při živém dotazu")
    parser.add_argument("--model-navrhu", type=Path, help="lokálně sestavené alenka-model s novou logikou pro jednu předlohu")
    parser.add_argument("--model-pred", type=Path, help="dřívější lokálně sestavené alenka-model při zpětném porovnání")
    args = parser.parse_args()
    if args.vety == bool(args.profily):
        parser.error("zadejte profily, nebo volbu --vety")
    if args.vety and (args.model_navrhu or args.model_pred):
        parser.error("věty lze zkoušet jen u číselných změn")
    if args.model_navrhu and args.model_pred:
        parser.error("zvolte právě jednu alternativní stranu srovnání")
    structural = bool(args.model_navrhu or args.model_pred)
    if structural and (not args.tisk or bool(args.model_pred) != args.zpetne):
        parser.error("zadejte --tisk a model odpovídající směru porovnání")
    assessed = None if args.vety else run_model(read(args.profily))
    paths = sorted(args.navrhy.glob("*.json")) if args.navrhy.is_dir() else [args.navrhy]
    bills = [read(path) for path in paths]
    versions = [(bill_id(b), b["verze"], b["rok"]) for b in bills]
    if len(versions) != len(set(versions)) or any(b["stav"] not in ("navrh", "zpetne") for b in bills):
        raise ValueError("Předloha má duplicitní verzi nebo neznámý stav")
    if args.tisk:
        bills = [b for b in bills if bill_id(b) == args.tisk]
        if not bills:
            raise ValueError(f"Tisk {args.tisk} chybí v místním popisu")
    if args.verze:
        bills = [b for b in bills if b["verze"] == args.verze]
        if not bills:
            raise ValueError(f"Verze {args.verze} chybí v místním popisu")
    if args.udalosti or args.zive:
        events = relevant_events(read(args.udalosti)["tisky"] if args.udalosti else feed(args.od), args.zpetne)
        for key in sorted(events.keys() - {bill_id(b) for b in bills}):
            if not args.tisk or key == args.tisk:
                print(f"Tisk {key} vyžaduje převod znění do modelu.", file=sys.stderr)
        matched = []
        for b in bills:
            event = events.get(bill_id(b))
            if not event or not any(c["zakon"] in event["zakony"] for c in b["zmeny"]):
                continue
            if b["stav"] == "navrh" and event.get("posledni_zmena") and (
                    not b.get("overenoK") or event["posledni_zmena"] > b["overenoK"]):
                print(f"Tisk {bill_id(b)} má novější krok. Ověřte znění verze {b['verze']}.", file=sys.stderr)
                continue
            matched.append(b)
        bills = matched
    bills = [b for b in bills if b["stav"] == ("zpetne" if args.zpetne else "navrh") and (args.vety or b["rok"] == assessed["rok"])]
    if structural and len(bills) > 1:
        parser.error("alternativní model vyžaduje jedinou verzi, doplňte --verze")
    legal = None
    for bill in bills:
        if not bill["zmeny"] or not bill["zdroj"] or not bill["verze"]:
            raise ValueError("Předloha musí uvádět zdroj, verzi a změněná ustanovení")
        if not all(c["zakon"] in LAWS and c["ustanoveni"] and c["text"] for c in bill["zmeny"]):
            raise ValueError("Chybí podporovaný zákon, ustanovení nebo navržené znění")
        if args.vety:
            legal = legal or law_quotes()
            config = numeric_steps(bill, legal)
            # Krajni krok obsahuje vsechny hodnoty, kterymi se predloha lisi od vyhlaseneho modelu.
            show_theorems(bill, theorems(bill["rok"], config["kroky"][0 if args.zpetne else -1], args.vzorku))
            continue
        profiles = assessed["varianty"]
        if structural:
            alternative = model_profiles(args.model_pred or args.model_navrhu, args.profily, bill["rok"])
            states = [alternative, profiles] if args.zpetne else [profiles, alternative]
        else:
            if legal is None:
                legal = law_quotes()
            states = hypothetical(numeric_steps(bill, legal), args.profily)
        reference = states[-1] if args.zpetne else states[0]
        for report in impacts(bill, profiles, states, reference, structural):
            print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError, ArithmeticError, subprocess.CalledProcessError) as error:
        sys.exit(f"Avízo nelze sestavit: {error}")
