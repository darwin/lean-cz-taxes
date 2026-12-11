#!/usr/bin/env python3
"""Zjisti, ktere castky ze zakona hlidaji vnejsi pripady.

Kazdou ciselnou konstantu s citaci zmeni o nejmensi krok nahoru i dolu (korunu, procentni bod, jeden nasobek,
posledni desetinne misto) a prepocte vsechny vnejsi pripady. Zmenu zachyti pripad, kteremu se zmeni aspon
jedna porovnavana hodnota. Upraveny vypocet sestavi docasne prostredi Leanu stejne jako tools/proposals.py.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from external_cases import (CaseError, ROOT, annual_input, check_record, command_arguments, compare, compared_values,
                            output_lookup, read_record, record_paths, row_lookup)
from model_cli import money_json
import receipt


def step_size(value):
    """Jednotka posledniho desetinneho mista, u celych cisel jedna."""
    digits = -Decimal(value.numerator).__truediv__(Decimal(value.denominator)).as_tuple().exponent
    return Fraction(1, 10 ** max(digits, 0))


def mutations(values, selected):
    """Seznam (deklarace, rok, puvodni hodnota, zmenena hodnota) pro kazdou hodnotu a oba smery."""
    result = []
    for name in sorted(values):
        if selected and not any(name == s or name.endswith("." + s) for s in selected):
            continue
        for entry in values[name]:
            original = Fraction(entry["amount"])
            for direction in (1, -1):
                result.append((name, entry["year"], original, original + direction * step_size(original)))
    return result


def case_requests():
    """Vsechny vnejsi pripady jako vstupy prikazu a k nim udaje potrebne pro porovnani."""
    requests, context = [], []
    for path in record_paths():
        record = read_record(path)
        command, selectors = check_record(record, path.parent.name)
        for case in record["priklady"]:
            arguments = None if command == "dpfo" else command_arguments(command, case["vstup"])
            data = annual_input(case) if command == "dpfo" else arguments if arguments is not None else case["vstup"]
            requests.append({"prikaz": command, "vstup": data})
            context.append((path.name, record, command, selectors, case))
    return requests, context


def run_steps(steps, requests, folder, index):
    """Prepocte pripady pro davku zmen v jednom behu Leanu. Vrati vysledek kazdeho kroku."""
    policy, scenarios = Path(folder) / f"kroky-{index}.json", Path(folder) / "pripady.json"
    kroky = [[] if step is None else [{"deklarace": step[0], "citatel": step[3].numerator, "jmenovatel": step[3].denominator,
                                       **({"rok": step[1]} if step[1] is not None else {})}] for step in steps]
    policy.write_text(json.dumps({"rok": 0, "vypocet": "pripady", "kroky": kroky}), encoding="utf-8")
    env = dict(os.environ, CZLAW_PROPOSAL=str(policy), CZLAW_SCENARIOS=str(scenarios), CZLAW_KEEP_FAILED="1")
    process = subprocess.run(["lake", "env", "lean", "tools/Proposal.lean"], cwd=ROOT, env=env,
                             capture_output=True, text=True, encoding="utf-8")
    if process.returncode:
        raise ValueError("Lean nedokončil přepočet. " + (process.stderr or process.stdout).strip())
    return json.loads(process.stdout)


def values_of(result, context):
    """Porovnavane hodnoty jednoho pripadu z vystupu Leanu, nebo text chyby."""
    _, record, command, selectors, case = context
    if "chyba" in result:
        return "chyba: " + result["chyba"]
    output = result["vystup"]
    if command == "dpfo":
        lookup = row_lookup({label: receipt.cell_value(text) for label, text in output[0].items()})
    else:
        lookup = output_lookup(command, output)
    try:
        return compared_values(record, command, selectors, case, lookup), lookup
    except CaseError as error:
        return "chyba: " + str(error)


def shown(value):
    return str(float(value)) if value.denominator != 1 else str(value.numerator)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deklarace", action="append", default=[], help="jen tato deklarace (cele jmeno nebo jeho konec), lze opakovat")
    parser.add_argument("--davka", type=int, default=12, help="pocet zmen v jednom behu Leanu")
    parser.add_argument("--soubezne", type=int, default=os.cpu_count() or 2, help="pocet soubeznych behu Leanu")
    parser.add_argument("--json", action="store_true", help="vypise vysledek jako JSON")
    args = parser.parse_args()
    legal = json.loads(subprocess.check_output(["lake", "exe", "lawQuotes"], cwd=ROOT, text=True))
    steps = mutations(legal["values"], args.deklarace)
    if not steps:
        raise ValueError("Výběru neodpovídá žádná číselná deklarace")
    requests, context = case_requests()
    # Prvni krok kazde davky je nezmeneny model: slouzi jako zaklad a overi shodu s prikazem dpfo.
    batches = [[None] + steps[i:i + args.davka] for i in range(0, len(steps), args.davka)]
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "pripady.json").write_text(money_json(requests), encoding="utf-8")
        with ThreadPoolExecutor(max_workers=max(1, args.soubezne)) as pool:
            outputs = list(pool.map(lambda job: run_steps(job[1], requests, folder, job[0]), enumerate(batches)))
    report = []
    for batch, results in zip(batches, outputs):
        baseline = []
        for result, item in zip(results[0], context):
            values = values_of(result, item)
            if isinstance(values, str):
                raise ValueError(f"{item[0]}: {item[4]['nazev']}: {values}")
            compare(item[1], item[2], item[3], item[4], values[1])
            baseline.append(values[0])
        for step, result in zip(batch[1:], results[1:]):
            name, year, original, changed = step
            entry = {"deklarace": name, "rok": year, "hodnota": shown(original), "zmena": shown(changed)}
            if isinstance(result, dict):
                entry["nesestaveno"] = result["nesestaveno"]
            else:
                caught = []
                for before, after, item in zip(baseline, result, context):
                    values = values_of(after, item)
                    if isinstance(values, str) or values[0] != before:
                        caught.append(f"{item[0]}: {item[4]['nazev']}")
                entry["zachytily"] = caught
            report.append(entry)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
        return 0
    guarded = {}
    for entry in report:
        key = (entry["deklarace"], entry["rok"], entry["hodnota"])
        guarded.setdefault(key, []).append(entry)
    counts = {"obe": 0, "jednu": 0, "zadnou": 0, "nesestaveno": 0}
    for (name, year, value), entries in guarded.items():
        period = f" ({year})" if year is not None else ""
        parts, hits = [], 0
        for entry in entries:
            if "nesestaveno" in entry:
                parts.append(f"{entry['zmena']}: nelze sestavit")
                continue
            cases = entry["zachytily"]
            hits += bool(cases)
            sources = sorted({case.split(":")[0] for case in cases})
            parts.append(f"{entry['zmena']}: {len(cases)} pripadu" + (f" ({', '.join(sources[:3])}{', ...' if len(sources) > 3 else ''})" if cases else ""))
        state = "nesestaveno" if any("nesestaveno" in e for e in entries) else ("zadnou", "jednu", "obe")[hits]
        counts[state] += 1
        mark = {"obe": "hlidana", "jednu": "castecne", "zadnou": "NEHLIDANA", "nesestaveno": "NESESTAVENO"}[state]
        print(f"{mark:11} {name}{period} = {value}: " + "; ".join(parts))
    print(f"Z {len(guarded)} hodnot zachyti vnejsi pripady obe zmeny u {counts['obe']}, jen jednu u {counts['jednu']}, "
          f"zadnou u {counts['zadnou']}. Nesestaveno {counts['nesestaveno']}. Pripadu {len(context)}.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, CaseError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
