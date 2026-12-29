#!/usr/bin/env python3
"""Tabulky prikazu podle parseru alenka a skutecnych behu nad verejnymi scenari."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess

from fixtures import ROOT
from fixtures.scenario import EXAMPLES

from cli_parser import command_parser
from completion import branches, options
from epo import form_periods

PAGE = ROOT / "doc/prikazy.md"
# ID ma smysl jen v propojenem planu. Jinde overime odmitnuti vyberu.
SAMPLES = (
    ("Roční DPFO", "osvc", "jan"),
    ("Propojený rok", "rucne", "atelier"),
    ("Řada let", "roky", "jan"),
    ("Propojená řada", "roky-holdingu", "most"),
    ("Samostatná DPH", "dph", "jan"),
    ("Nemovitosti", "nemovitosti", "jan"),
)
TRIALS = ("otazky", "over", "over --pripravene", "over --subjekt", "preloz", "ukaz",
          "spocitej", "porovnej", "zprava", "roky", "dph", "dph --formy", "nemovitosti", "prehled",
          "dukaz", "snimek vytvor")
# Chyba prikladu nebo sestaveni nesmi vygenerovat dalsi pomlcku.
UNSUPPORTED = ("použijte příkaz roky.", "použijte příkaz spocitej.", "Pro roční plán použijte spocitej.",
               "použijte příkaz dph.", "použijte příkaz nemovitosti.", "vyžaduje evidenci v poli", "vyžaduje roční scénář",
               "vyžadují propojený plán", "Plán nemá osobu se zdravotním pojistným OSVČ.", "evidence patří do vlastního scénáře",
               "Pro --formy vyberte samostatnou evidenci DPH.", "Důkaz umí jen roční varianty")

# Vychozi vystup nelze vycist ze syntaxe. U noveho prikazu musi autor doplnit jeho vyznam.
OUTPUTS = {
    "zaloz": "Šablona v Markdownu nebo seznam šablon",
    "katalog": "Přehled polí", "otazky": "Otazníky, odhady a otevřené volby",
    "over": "Kontrola vstupů a rozsahu", "preloz": "Vždy vstupní JSON", "ukaz": "Rozbalené vstupy a původ",
    "spocitej": "Roční výsledek", "porovnej": "Rozdíly", "zprava": "Zpráva v Markdownu",
    "roky": "Roční výsledky a přenosy", "kontrakty": "Pozice, platby před daní a zůstatky účtů",
    "vyklady": "Porovnání výkladů", "dph": "Evidence a výpočet DPH",
    "nemovitosti": "Daň z nemovitých věcí podle listů přiznání",
    "prehled": "Řádky přehledu pro zdravotní pojišťovnu",
    "dukaz": "Potvrzené výsledky a části bez důkazu, s `--vystup` i soubor Leanu",
    "epo navod": "Návod pro EPO", "epo export": "Soubor XML a potvrzení", "epo over": "Kontrola XML",
    "epo prepocitej": "Přepočet podaných přiznání",
    "epo anonymizuj": "XML pro přepočet pod jménem Josef Novák",
    "snimek vytvor": "Snímek v JSON, s `--vystup` potvrzení", "snimek porovnej": "Rozdíly snímků",
    "sestav": "Výpis sestavení modelu", "diagnostika": "Kontrola instalace", "doplnovani": "Skript pro shell",
}


def trial(argv):
    """Prikazy z pevne nabidky nic neukladaji, vystup zustava v pameti."""
    proc = subprocess.run([ROOT / "alenka", *argv], cwd=ROOT, text=True, encoding="utf-8",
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
        path, *parameters = row.split(" --")
        args = ["--" + flag for flag in parameters]
        flags = options(commands[path])
        for _, name, subject in SAMPLES:
            extra = [subject] if "--subjekt" in args else []
            output = [flag for flag in ("--json", "--html") if flag in flags][:1]
            jobs.append([*path.split(), str((EXAMPLES / (name + ".md")).relative_to(ROOT)), *args, *extra, *output])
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


def catalogue(parser, children, names):
    common = set(options(parser)) - {"--version", "--json"}
    if children.keys() != OUTPUTS.keys():
        raise ValueError(f"Doplňte výstupy příkazů {sorted(children.keys() ^ OUTPUTS.keys())}")
    lines = ["| Příkaz a argumenty | Anglicky | Výsledek | Volby |", "| --- | --- | --- | --- |"]
    aliases = set()
    for name, output in OUTPUTS.items():
        usage = [name]
        flags = []
        for action in children[name]._actions:
            if not action.option_strings:
                value = argument(action)
                usage.append({"?": f"[{value}]", "+": f"{value}…", "*": f"[{value}…]"}.get(action.nargs, value))
                continue
            flag, *alternatives = action.option_strings
            if flag in common or not flag.startswith("--"):
                continue
            aliases.update((flag, alt) for alt in alternatives)
            item = flag if action.nargs == 0 else f"{flag} {argument(action)}"
            if action.required:
                usage.append(item)
            else:
                flags.append(f"`{item}`")
        english = names[children[name]][-1]
        lines.append(f"| `{' '.join(usage)}` | `{english}` | {output} | {', '.join(flags) or '—'} |")
    table = ["| Česky | Anglicky |", "| --- | --- |"]
    table.extend(f"| `{cs}` | `{en}` |" for cs, en in sorted(aliases))
    return "\n".join(lines), "\n".join(table)


def render():
    parser, commands = command_parser()
    # Stejny parser muze mit i dve ruzne dlouhe cesty (snimek vytvor, snapshot).
    names = {}
    for path, child in branches(commands):
        if not any(isinstance(a, argparse._SubParsersAction) for a in child._actions):
            names.setdefault(child, []).append(path.replace(":", " "))
    children = {paths[0]: child for child, paths in names.items()}
    usage, aliases = catalogue(parser, children, names)
    forms = ["| Rok scénáře | Plné přiznání | Zkrácené přiznání pro zaměstnance |", "| --- | --- | --- |"]
    forms.extend(f"| {years} | `{full}` | `--formular {short}` |" for years, full, short in form_periods())
    text = PAGE.read_text(encoding="utf-8")
    for tag, content in (("scenare", matrix(children)), ("epo", "\n".join(forms)), ("volby", usage), ("aliasy", aliases)):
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
