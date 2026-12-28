#!/usr/bin/env python3
"""Zjisti, ktere castky ze zakona hlidaji vnejsi pripady.

Kazdou ciselnou konstantu s citaci zmeni o nejmensi krok nahoru i dolu (korunu, procentni bod, jeden nasobek,
posledni desetinne misto) a prepocte vsechny vnejsi pripady. Zmenu zachyti pripad, kteremu se zmeni aspon
jedna porovnavana hodnota. Upraveny vypocet sestavi docasne prostredi Leanu stejne jako tools/proposals.py.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import tempfile
from typing import Union

from case_comparison import Comparison, prepare
from case_model import case_input, proposal_lookup
from case_records import CaseError, check_record, read_record, record_paths
from model_cli import build_changed_model, law_quotes, money_json, run_proposal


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


@dataclass(frozen=True)
class CaseRequest:
    label: str
    command: str
    data: Union[dict, list]
    comparison: Comparison

    def request(self):
        return {"prikaz": self.command, "vstup": self.data}

    def values(self, result):
        """Chyba po zmene pravidla se pocita jako zachycena zmena."""
        if "chyba" in result:
            return "chyba: " + result["chyba"]
        lookup = proposal_lookup(self.command, result["vystup"])
        try:
            return self.comparison.values(lookup)
        except CaseError as error:
            return "chyba: " + str(error)


def case_requests():
    """Poradi vstupu, vysledku i hlaseni v protokolu urcuji zaznamy."""
    for path in record_paths():
        record = read_record(path)
        command, selectors = check_record(record, path.parent.name)
        for case in record["priklady"]:
            data = case_input(command, case)
            label = f"{path.name}: {case['nazev']}"
            try:
                comparison = prepare(record, command, selectors, case)
            except CaseError as error:
                raise ValueError(f"{label}: chyba: {error}") from None
            yield CaseRequest(label, command, data, comparison)


def run_steps(steps, folder, index):
    """Prepocte pripady pro davku zmen v jednom behu Leanu. Vrati vysledek kazdeho kroku."""
    policy, scenarios = Path(folder) / f"kroky-{index}.json", Path(folder) / "pripady.json"
    policy.write_text(json.dumps({"rok": 0, "vypocet": "pripady", "kroky": steps}), encoding="utf-8")
    return run_proposal(policy, scenarios, keep_failed=True)


def batch_report(cases, results):
    """Nezmeneny model na zacatku davky musi odpovidat zdrojum vcetne odchylek."""
    baseline = []
    for case, result in zip(cases, results[0]):
        values = case.values(result)
        if isinstance(values, str):
            raise ValueError(f"{case.label}: {values}")
        case.comparison.check_values(values)
        baseline.append(values)
    for result in results[1:]:
        if isinstance(result, dict):
            yield result
            continue
        found = [case.label for case, before, after in zip(cases, baseline, result) if case.values(after) != before]
        yield {"zachytily": found}


def caught(steps, batch=12, parallel=None, *, cases=None):
    """Pro kazdou zmenu pravidla pripady, kterym se zmeni nektera porovnavana hodnota, nebo duvod, proc ji nelze sestavit."""
    if cases is None:
        cases = list(case_requests())
    build_changed_model()
    # Prvni krok kazde davky je nezmeneny model: slouzi jako zaklad a overi shodu s prikazem alenka-model.
    batches = [[[], *([step] for step in steps[i:i + batch])] for i in range(0, len(steps), batch)]
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "pripady.json").write_text(money_json([case.request() for case in cases]), encoding="utf-8")
        with ThreadPoolExecutor(max_workers=max(1, parallel or os.cpu_count() or 2)) as pool:
            outputs = pool.map(lambda job: run_steps(job[1], folder, job[0]), enumerate(batches))
            return [entry for results in outputs for entry in batch_report(cases, results)]


def shown(value):
    return str(float(value)) if value.denominator != 1 else str(value.numerator)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deklarace", action="append", default=[], help="jen tato deklarace (cele jmeno nebo jeho konec), lze opakovat")
    parser.add_argument("--davka", type=int, default=12, help="pocet zmen v jednom behu Leanu")
    parser.add_argument("--soubezne", type=int, default=os.cpu_count() or 2, help="pocet soubeznych behu Leanu")
    parser.add_argument("--json", action="store_true", help="vypise vysledek jako JSON")
    args = parser.parse_args()
    legal = law_quotes()
    steps = mutations(legal["values"], args.deklarace)
    if not steps:
        raise ValueError("Výběru neodpovídá žádná číselná deklarace")
    changes = [{"deklarace": name, "citatel": changed.numerator, "jmenovatel": changed.denominator,
                **({"rok": year} if year is not None else {})} for name, year, _, changed in steps]
    cases = list(case_requests())
    results = caught(changes, args.davka, args.soubezne, cases=cases)
    report = [{"deklarace": name, "rok": year, "hodnota": shown(original), "zmena": shown(changed), **found}
              for (name, year, original, changed), found in zip(steps, results)]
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
            detected = entry["zachytily"]
            hits += bool(detected)
            sources = sorted({case.split(":")[0] for case in detected})
            sample = f" ({', '.join(sources[:3])}{', ...' if len(sources) > 3 else ''})" if detected else ""
            parts.append(f"{entry['zmena']}: {len(detected)} pripadu{sample}")
        state = "nesestaveno" if any("nesestaveno" in e for e in entries) else ("zadnou", "jednu", "obe")[hits]
        counts[state] += 1
        mark = {"obe": "hlidana", "jednu": "castecne", "zadnou": "NEHLIDANA", "nesestaveno": "NESESTAVENO"}[state]
        print(f"{mark:11} {name}{period} = {value}: " + "; ".join(parts))
    print(f"Z {len(guarded)} hodnot zachyti vnejsi pripady obe zmeny u {counts['obe']}, jen jednu u {counts['jednu']}, "
          f"zadnou u {counts['zadnou']}. Nesestaveno {counts['nesestaveno']}. Pripadu {len(cases)}.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, CaseError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
