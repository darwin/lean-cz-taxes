#!/usr/bin/env python3
"""Overi verejne vety druhym jadrem. Nanoda je napsana v Rustu nezavisle na Leanu.

Lean vyveze vety se vsim, na cem stoji, vcetne pouzite casti standardni knihovny. Nanoda je overi od zacatku a odmitne
jiny nez standardni axiom. Odhali i vetu, kterou by do sestaveni vlozil metaprogram bez kontroly jadra. Oba programy jsou
soucasti distribuce Leanu. Kdyz overeni neprojde, nastroj najde vety, na kterych se to stalo."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

from certificate import AXIOMS
from model_cli import MODEL_BIN, run_lake

# Vsechny vety dohromady potrebuji asi 1 GB a desitky sekund. Dukaz, ktery nanoda nezvladne, by jinak zaplnil celou pamet.
MEMORY, LIMIT = 4000, 300


def distribution():
    return Path(run_lake("env", "lean", "--print-prefix", capture_output=True, text=True, check=True).stdout.strip()) / "bin"


def used_memory(process):
    size = subprocess.run(["ps", "-o", "rss=", "-p", str(process.pid)], capture_output=True, text=True).stdout.strip()
    return int(size or 0) / 1024


def checked(names, module="CzTax"):
    """Overi vety v jednom behu. Vrati pocet overenych deklaraci a duvod odmitnuti, jedno z nich je None."""
    programs = distribution()
    with tempfile.TemporaryDirectory() as folder:
        exported, config, log = (Path(folder) / name for name in ("vety.ndjson", "nastaveni.json", "vystup.txt"))
        with exported.open("wb") as target:
            # Na chybejici jmeno export jen upozorni a skoncil by uspesne.
            result = run_lake("env", programs / "leanexport", module, "--", *names, stdout=target, stderr=subprocess.PIPE,
                              env=dict(os.environ, LEAN_ABORT_ON_PANIC="1"))
        if result.returncode:
            return None, "Export se nepovedl. " + result.stderr.decode("utf-8", "replace").strip()[:500]
        config.write_text(json.dumps({
            "export_file_path": str(exported), "permitted_axioms": sorted(AXIOMS), "unpermitted_axiom_hard_error": True,
            "nat_extension": True, "string_extension": True, "num_threads": min(4, os.cpu_count() or 1),
            "pp_to_stdout": True, "print_success_message": True}), encoding="utf-8")
        with log.open("wb") as target:
            process = subprocess.Popen([programs / "nanoda_bin", config], stdout=target, stderr=subprocess.STDOUT)
        start, reason = time.monotonic(), None
        while process.poll() is None:
            time.sleep(0.1)
            if used_memory(process) > MEMORY:
                reason = f"Jádro potřebuje víc než {MEMORY} MB paměti."
            elif time.monotonic() - start > LIMIT:
                reason = f"Jádro nedoběhlo do {LIMIT} s."
            if reason:
                process.kill()
                process.wait()
                return None, reason
        output = log.read_text(encoding="utf-8", errors="replace").strip()
    count = re.search(r"Checked (\d+) declarations with no errors", output)
    if process.returncode or not count:
        return None, f"Jádro větu odmítlo. {output[:500]}"
    return int(count[1]), None


def rejected(theorems):
    """Vety, ktere neprojdou ani samostatne. Nejdriv hleda moduly, potom v nich jednotlive vety."""
    modules = defaultdict(list)
    for name, info in theorems.items():
        modules[info["modul"]].append(name)
    with ThreadPoolExecutor(4) as pool:
        def failing(groups):
            return [(group, reason) for group, (_, reason) in zip(groups, pool.map(checked, groups)) if reason]
        suspects = [name for group, _ in failing(list(modules.values())) for name in group]
        return [(name, reason) for [name], reason in failing([[name] for name in suspects])]


def main():
    parser = argparse.ArgumentParser(description="Ověří veřejné věty jádrem nanoda, které je napsané nezávisle na Leanu.")
    parser.add_argument("--veta", action="append", help="jen tato věta (celé jméno nebo jeho konec), lze opakovat")
    args = parser.parse_args()
    theorems = json.loads(subprocess.run([MODEL_BIN, "vety"], capture_output=True, check=True).stdout)
    if args.veta:
        theorems = {name: info for name, info in theorems.items() if any(f".{name}".endswith(f".{v}") for v in args.veta)}
        if not theorems:
            parser.error("--veta: takovou větu katalog nemá")
    count, reason = checked(list(theorems))
    if reason is None:
        print(f"Druhé jádro přijalo všechny vybrané věty. Vět {len(theorems)}, deklarací včetně použitých knihoven {count}.")
        return False
    print(reason)
    for name, reason in rejected(theorems):
        print(f"{name}: {reason}")
    return True


if __name__ == "__main__":
    raise SystemExit(main())
