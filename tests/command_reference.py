#!/usr/bin/env python3
"""Tabulky prikazu podle parseru cz-tax a skutecnych behu nad verejnymi scenari."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess

from fixtures import ROOT
from fixtures.scenario import EXAMPLES

from completion import branches, options
from scenario_cli import command_parser

PAGE = ROOT / "doc/prikazy.md"
# ID ma smysl jen v propojenem planu. Jinde overime odmitnuti vyberu.
SAMPLES = (
    ("Roční DPFO", "osvc", "jan"),
    ("Propojený rok", "rucne", "atelier"),
    ("Řada let", "roky", "jan"),
    ("Propojená řada", "roky-holdingu", "most"),
    ("Samostatná DPH", "dph", "jan"),
)
TRIALS = ("pending", "check", "check --ready", "check --subjekt", "compile", "show",
          "run", "diff", "report", "years", "dph", "dph --formy", "snapshot")
# Chyba prikladu nebo sestaveni nesmi vygenerovat dalsi pomlcku.
UNSUPPORTED = ("použijte příkaz years.", "použijte příkaz run.", "Pro roční plán použijte run.",
               "použijte příkaz dph.", "vyžaduje evidenci v poli dph", "vyžaduje roční scénář",
               "vyžadují propojený plán", "Pro --formy vyberte samostatnou evidenci DPH.")

# Vychozi vystup nelze vycist ze syntaxe. U noveho prikazu musi autor doplnit jeho vyznam.
OUTPUTS = {
    "init": "Šablona v Markdownu nebo seznam šablon",
    "katalog": "Přehled polí", "pending": "Otazníky, odhady a otevřené volby",
    "check": "Kontrola vstupů a rozsahu", "compile": "Vždy vstupní JSON", "show": "Rozbalené vstupy a původ",
    "run": "Roční výsledek", "diff": "Rozdíly", "report": "Zpráva v Markdownu",
    "years": "Roční výsledky a přenosy", "kontrakty": "Pozice, platby před daní a zůstatky účtů",
    "vyklady": "Porovnání výkladů", "dph": "Evidence a výpočet DPH",
    "epo guide": "Návod pro EPO", "epo export": "Soubor XML a potvrzení", "epo check": "Kontrola XML",
    "snapshot": "Snímek v JSON, s `--out` potvrzení", "compare": "Rozdíly snímků",
    "build": "Výpis sestavení modelu", "doctor": "Kontrola instalace", "completion": "Skript pro shell",
}


def trial(argv):
    """Prikazy z pevne nabidky nic neukladaji, vystup zustava v pameti."""
    proc = subprocess.run([ROOT / "cz-tax", *argv], cwd=ROOT, text=True, encoding="utf-8",
                          capture_output=True, timeout=90)
    if proc.returncode == 1 and any(reason in proc.stderr for reason in UNSUPPORTED):
        return "—"
    if proc.returncode:
        raise ValueError(f"{' '.join(argv)}\n{proc.stderr}")
    if "--json" in argv:
        json.loads(proc.stdout)
    elif "--html" in argv and not proc.stdout.lower().startswith("<!doctype html>"):
        raise ValueError(f"Chybí HTML pro {' '.join(argv)}")
    return "ano"


def matrix(commands):
    jobs = []
    for row in TRIALS:
        command, *args = row.split()
        flags = options(commands[command])
        for _, name, subject in SAMPLES:
            extra = [subject] if "--subjekt" in args else []
            output = [flag for flag in ("--json", "--html") if flag in flags][:1]
            jobs.append([command, str((EXAMPLES / (name + ".md")).relative_to(ROOT)), *args, *extra, *output])
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(trial, jobs))
    labels = [f"[{title}](../examples/scenare/{name}.md)" for title, name, _ in SAMPLES]
    lines = ["| Příkaz | " + " | ".join(labels) + " |", "| --- |" + " ---: |" * len(labels)]
    for i, row in enumerate(TRIALS):
        cells = results[i * len(labels):(i + 1) * len(labels)]
        label = f"{row} ID" if row.endswith("--subjekt") else row
        lines.append(f"| `{label}` | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def argument(action):
    if action.metavar:
        return action.metavar
    if action.choices:
        return "{" + ",".join(action.choices) + "}"
    return action.dest.upper()


def catalogue(parser, commands):
    common = set(options(parser)) - {"--version"}
    children = {name.replace(":", " "): child for name, child in branches(commands)
                if not any(isinstance(a, argparse._SubParsersAction) for a in child._actions)}
    if children.keys() != OUTPUTS.keys():
        raise ValueError(f"Doplňte výstupy příkazů {sorted(children.keys() ^ OUTPUTS.keys())}")
    lines = ["| Příkaz a argumenty | Výsledek | Volby |", "| --- | --- | --- |"]
    for name, output in OUTPUTS.items():
        usage = [name]
        flags = []
        for action in children[name]._actions:
            if not action.option_strings:
                value = argument(action)
                usage.append(f"[{value}]" if action.nargs == "?" else value)
                continue
            for flag in action.option_strings:
                if flag.startswith("--") and flag not in common:
                    item = flag if action.nargs == 0 else f"{flag} {argument(action)}"
                    if action.required:
                        usage.append(item)
                    else:
                        flags.append(f"`{item}`")
        lines.append(f"| `{' '.join(usage)}` | {output} | {', '.join(flags) or '—'} |")
    return "\n".join(lines)


def render():
    parser, commands = command_parser()
    text = PAGE.read_text(encoding="utf-8")
    for tag, content in (("scenare", matrix(commands)), ("volby", catalogue(parser, commands))):
        start, end = f"<!-- {tag} -->\n", f"\n<!-- /{tag} -->"
        before, tail = text.split(start)
        _, after = tail.split(end)
        text = before + start + "\n" + content + "\n" + end + after
    return text


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="obnovit tabulky v doc/prikazy.md")
    if cli.parse_args().write:
        PAGE.write_text(render(), encoding="utf-8")
    else:
        print(render(), end="")
