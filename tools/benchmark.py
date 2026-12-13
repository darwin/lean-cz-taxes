#!/usr/bin/env python3
"""Mereni samostatnych spusteni nad syntetickymi scenari. Vystup scenare se neuklada."""

from statistics import median
import subprocess
from time import perf_counter

from model_cli import ROOT

SAMPLE = "examples/scenare/osvc.md"
CASES = [
    ("check", SAMPLE), ("run", SAMPLE, "--json"), ("diff", SAMPLE),
    ("years", "examples/denik/vyhled.md", "--ucel", "odvody"),
    ("report", SAMPLE, "--html"),
]


def measure(args):
    start = perf_counter()
    subprocess.run([ROOT / "cz-tax", *args], cwd=ROOT, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, check=True)
    return perf_counter() - start


if __name__ == "__main__":
    print("Medián ze tří spuštění včetně startu procesu")
    for args in CASES:
        seconds = median(measure(args) for _ in range(3))
        print(f"{round(1000 * seconds):>6} ms  cz-tax {' '.join(args)}", flush=True)
