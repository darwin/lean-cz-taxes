#!/usr/bin/env python3
"""Porovna vnejsi pripady s modelem a vypise, ktera pravidla a radky tabulky nektery pripad hlida.

Vnejsi pripad je synteticky vstup s hodnotami, ktere ukazal zdroj mimo tento repozitar: formular uradu,
uredni priklad, zkouska, vyukovy priklad, nezavisly model nebo soudni rozhodnuti. Zaznamy lezi ve slozkach
validation/formulare/, validation/priklady/ a validation/rozsudky/ a maji spolecny format popsany v doc/overeni.md.
"""

import json
import sys

from case_comparison import evidence, prepare, required_evidence
from case_model import evaluate, run
from case_records import CaseError, check_record, read_record, record_paths, require
from case_summary import Coverage, report
from model_cli import ROOT, law_quotes


def evaluate_record(record, command, selectors):
    """Pred vypoctem overi cely zaznam. Jen doklady korekci spusti i bez nich."""
    cases = record["priklady"]
    comparisons = [prepare(record, command, selectors, case) for case in cases]
    results = evaluate(command, cases)
    probes = {i: dict(case, korekce="zadne") for i, case in enumerate(cases) if "overujeKorekce" in case}
    originals = dict(zip(probes, evaluate(command, list(probes.values()))))
    return [(comparison, result, originals.get(i)) for i, (comparison, result) in enumerate(zip(comparisons, results))]


def collect(paths=None):
    """Porovna zaznamy a vrati pokryti a chyby. U uplne sady overi i vsechny povinne doklady korekci."""
    coverage = Coverage()
    errors = []
    found = set()
    rules = json.loads(run("korekce"))
    required = required_evidence(rules)
    known = {r["id"] for r in rules}
    for path in record_paths() if paths is None else paths:
        name = str(path.relative_to(ROOT))
        try:
            record = read_record(path)
            command, selectors = check_record(record, path.parent.name)
            results = evaluate_record(record, command, selectors)
        except (CaseError, ValueError, KeyError) as error:
            errors.append(f"{name}: {error}")
            continue
        source = coverage.add_source(name, record, command)
        for comparison, result, original in results:
            case = comparison.case
            try:
                counts = comparison.compare(result.lookup)
                for change in result.changes:
                    require(change["id"] in known, f"Neznama korekce {change['id']}.")
                if original is not None:
                    found.update(evidence(name, case, comparison.selectors, result.changes, original.lookup))
            except (CaseError, KeyError) as error:
                errors.append(f"{name}: {case['nazev']}: {error}")
                continue
            coverage.add_case(source, comparison, result.declared, counts)
    if paths is None:
        errors.extend(f"Chybi doklad korekce {key} v {name} za rok {year}." for key, name, year in sorted(required - found))
        errors.extend(f"Neznama korekce {key} v {name} za rok {year}." for key, name, year in sorted(found - required))
    return coverage, errors


def main(arguments):
    if arguments not in ([], ["--write-doc"]):
        sys.exit("pouziti: external_cases.py [--write-doc]")
    coverage, errors = collect()
    if errors:
        sys.exit("\n".join(errors))
    lines = report(coverage, law_quotes()["quotes"], json.loads(run("radky")), json.loads(run("vety")), write=bool(arguments))
    print("\n".join(lines))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except CaseError as error:
        sys.exit(str(error))
