#!/usr/bin/env python3
"""Mereni samostatnych spusteni nad syntetickymi scenari. Vystup scenare se neuklada."""

from statistics import median
import subprocess
from time import perf_counter

from model_cli import ROOT

SAMPLE = "examples/scenare/osvc.md"
CASES = [
    ("--help",), ("katalog", "varianta", "osvc.vydaje", "--json"),
    ("check", SAMPLE), ("run", SAMPLE, "--json"), ("run", SAMPLE, "--json", "--souhrn"), ("diff", SAMPLE),
    ("run", "examples/scenare/spolecnik.md", "--subjekt", "jan", "--json"),
    ("run", "examples/scenare/spolecnik.md", "--subjekt", "jan", "--json", "--souhrn"),
    ("years", "examples/denik/vyhled.md", "--ucel", "odvody"),
    ("report", SAMPLE, "--html"),
]


def measure(args):
    start = perf_counter()
    run = subprocess.run([ROOT / "cz-tax", *args], cwd=ROOT, stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, check=True)
    return perf_counter() - start, len(run.stdout)


if __name__ == "__main__":
    print("Medián ze tří spuštění včetně startu procesu")
    for args in CASES:
        times, sizes = zip(*(measure(args) for _ in range(3)))
        print(f"{round(1000 * median(times)):>6} ms  {int(median(sizes)):>9} B  cz-tax {' '.join(args)}", flush=True)
