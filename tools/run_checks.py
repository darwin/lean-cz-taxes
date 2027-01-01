#!/usr/bin/env python3
"""Soubezne spusti testy a kontroly pro just check a just check-docs. Model uz musi byt sestaveny.

Dlouhe sady rozdeli na casti a po dobehnuti porovna pocet spustenych testu s poctem nalezenych, takze zadny test
nevypadne bez povsimnuti. Selhani jedne kontroly ostatni nezastavi, vsechna vypise souhrn na konci."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
PYTHON = (sys.executable, "-BEs")
# Test prikazove radky overuje i samostatny beh v izolovanem rezimu Pythonu.
ISOLATED = {"test_cli": (sys.executable, "-I")}

DOCUMENTATION = ("test_docs", "test_grammar", "test_links")
SUITES = ("test_cli", "test_views", "test_e2e", "test_vat", "test_scenarios", "test_snapshots", "test_changes", "test_matrix", "test_broker", "test_linked", "test_names", "test_terminal",
          "test_presentation", "test_planning", "test_epo", "test_epo_recalculation", "test_external_cases", "test_aliases", "test_proofs", "test_check_quotes",
          "test_property", "test_health_report", "test_environment", "test_accident_insurance", "test_hazardous_work", "test_remittances", "test_settlement",
          "test_premium_discounts", "test_business", "test_check_references", "test_check_provisions", "test_esel_extract", "test_run_checks",
          "test_related_projects", "test_case_sources", "test_certificate", "test_mutate_rules", "test_second_reading", "test_proposals",
          "test_order", "test_rejections", "test_omissions", "test_check_kernel")
# Prohlizec spousti samostatny recept, protoze potrebuje dalsi zavislosti.
SEPARATE = {"test_report": "just check-report"}
# Pocet casti nejdelsich sad. Ostatni bezi vcelku.
PARTS = {"test_cli": 6, "test_views": 5, "test_e2e": 5, "test_vat": 3, "test_scenarios": 3, "test_matrix": 3, "test_docs": 2, "test_broker": 2, "test_linked": 2, "test_certificate": 2,
         "test_mutate_rules": 3}
TOOLS = (("external_cases.py",), ("check_references.py",), ("check_provisions.py",), ("check_quotes.py",),
         ("source_manifest.py", "verify"), ("findings.py",), ("second_reading.py",), ("check_kernel.py",))
LEAN = ("Views.lean", "Proofs.lean", "Hypotheses.lean")
# Pomocne programy bezne sestaveni vynechava. Kdyby je linkovalo vic soubeznych kroku zaroven, nektery by nahodne selhal.
PROGRAMS = ("lawQuotes", "lawReferences", "RuleChanges")

# Vypise testy sady tak, jak je prijima jeji prikazova radka.
LISTING = """import importlib, sys, unittest
sys.path.insert(0, sys.argv[1])
def names(suite):
    for item in suite:
        yield from names(item) if isinstance(item, unittest.TestSuite) else [".".join(item.id().split(".")[-2:])]
print(*names(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module(sys.argv[2]))), sep="\\n")
"""


@dataclass(frozen=True)
class Step:
    label: str
    command: tuple
    folder: Path = ROOT
    # Pocet testu, ktere ma krok spustit. Nastroje mimo unittest ho nemaji a vypise se cely jejich vystup.
    tests: int = None


def listed(suite, folder=ROOT / "tests"):
    """Vsechny testy sady. Chyba pri nacteni nebo prazdna sada kontrolu zastavi."""
    result = subprocess.run([*ISOLATED.get(suite, PYTHON), "-c", LISTING, folder, suite], cwd=ROOT, capture_output=True, text=True)
    names = result.stdout.split()
    if result.returncode or not names or len(names) != len(set(names)):
        raise SystemExit(f"Sadu {suite} nejde načíst.\n{result.stderr}")
    return names


def suite_steps(suite, parts=1, folder=ROOT / "tests"):
    command = (*ISOLATED.get(suite, PYTHON), os.path.relpath(folder / f"{suite}.py", ROOT))
    names = listed(suite, folder)
    if parts == 1:
        return [Step(suite, command, tests=len(names))]
    # Sousedni testy byvaji podobne dlouhe, proto je rozdavame stridave.
    chunks = [chunk for i in range(parts) if (chunk := names[i::parts])]
    return [Step(f"{suite} {i}/{len(chunks)}", (*command, *chunk), tests=len(chunk)) for i, chunk in enumerate(chunks, 1)]


def steps(scope, jobs):
    suites = DOCUMENTATION if scope == "dokumentace" else SUITES + DOCUMENTATION
    with ThreadPoolExecutor(jobs) as pool:
        groups = list(pool.map(lambda suite: suite_steps(suite, PARTS.get(suite, 1)), suites))
    # Dlouhe casti zacnou prvni, kratke kontroly na konci vyplni volna mista.
    result = [step for suite, group in zip(suites, groups) if suite in PARTS for step in group]
    if scope == "vse":
        result += [Step(" ".join(tool), (*PYTHON, "tools/" + tool[0], *tool[1:])) for tool in TOOLS]
        result += [Step(name, ("lake", "env", "lean", f"../tests/{name}"), ROOT / "model") for name in LEAN]
    return result + [step for suite, group in zip(suites, groups) if suite not in PARTS for step in group]


def run(step):
    """Vrati duvod selhani nebo None, vystup a dobu behu."""
    start = time.monotonic()
    result = subprocess.run(step.command, cwd=step.folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    output = result.stdout.decode("utf-8", "replace")
    reason = f"návratový kód {result.returncode}" if result.returncode else None
    if step.tests is not None and not reason:
        ran = int((re.findall(r"^Ran (\d+) tests? in", output, re.M) or [0])[-1])
        if ran != step.tests:
            reason = f"proběhlo {ran} testů z {step.tests}"
    return reason, output, time.monotonic() - start


def check(todo, jobs):
    failed, seconds, start = [], 0, time.monotonic()
    with ThreadPoolExecutor(jobs) as pool:
        running = {pool.submit(run, step): step for step in todo}
        try:
            for future in as_completed(running):
                step = running[future]
                reason, output, spent = future.result()
                seconds += spent
                tests = f", testů {step.tests}" if step.tests is not None else ""
                print(f"{'CHYBA' if reason else 'ok':5}  {spent:6.1f} s  {step.label}{tests}", flush=True)
                if reason:
                    failed.append((step, reason))
                    print(f"{output}\n{step.label}: {reason}\n  {shlex.join(map(str, step.command))}\n", flush=True)
                elif step.tests is None and output.strip():
                    print(output.rstrip(), flush=True)
        except KeyboardInterrupt:
            pool.shutdown(cancel_futures=True)
            raise SystemExit("Kontrola přerušena.") from None
    print(f"\nKroků {len(todo)}, testů {sum(step.tests or 0 for step in todo)}, chyb {len(failed)}. "
          f"Trvání {time.monotonic() - start:.0f} s, za sebou by to bylo {seconds:.0f} s.")
    for step, reason in failed:
        print(f"  {step.label}: {reason}")
    return bool(failed)


def main():
    parser = argparse.ArgumentParser(description="Souběžně spustí testy a kontroly nad sestaveným modelem.")
    parser.add_argument("rozsah", choices=("vse", "dokumentace"))
    # Vic nez sest procesu na beznem pocitaci zdrzuje ostatni praci a testy terminalu maji casove limity.
    parser.add_argument("--soubezne", type=int, metavar="N", default=min(6, os.cpu_count() or 1), help="počet souběžných kroků, výchozí %(default)s")
    args = parser.parse_args()
    if args.soubezne < 1:
        parser.error("--soubezne: zadejte aspoň 1")
    subprocess.run(["lake", "-q", "build", *PROGRAMS], cwd=ROOT / "model", check=True)
    return check(steps(args.rozsah, args.soubezne), args.soubezne)


if __name__ == "__main__":
    sys.exit(main())
