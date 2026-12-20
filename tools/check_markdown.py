#!/usr/bin/env python3
"""Spolecny vyber dokumentace pro rumdl, kontrolu odkazu a spustitelne priklady."""

import argparse
import json
import subprocess
import sys

from model_cli import MODEL, MODEL_LIBS, ROOT


def documents():
    yield from sorted(ROOT.glob("*.md"))
    yield from sorted(MODEL.glob("*.md"))
    for folder in MODEL_LIBS:
        yield from sorted((MODEL / folder).rglob("*.md"))
    results = ROOT / "tests/e2e/vysledky"
    for folder in ("doc", "backlog", "examples", "skills", "tools", "tests", "validation"):
        for path in sorted((ROOT / folder).rglob("*.md")):
            # Soubory predane agentem uchovavame po bajtech, i kdyz obsahuji chybu.
            if path.is_relative_to(results) and len(path.relative_to(results).parts) > 3:
                continue
            yield path
    # Generovana zneni v sources/esbirka overuje source_manifest.py podle SHA-256.
    yield from sorted((ROOT / "sources").glob("*.md"))


def run(command, *args, capture=False):
    return subprocess.run(
        ["rumdl", command, "--config", ".rumdl.toml", "--deny-config-warnings", *args],
        cwd=ROOT, check=True, text=True, stdout=subprocess.PIPE if capture else None,
    ).stdout


def reflow(files):
    # Reflow muze prelamat i odkazy, ktere bezna kontrola prijima.
    # Predame mu jen soubory se skutecnym nalezem MD013.
    issues = run("check", "-q", "--enable", "MD013", "--fail-on", "never",
                 "--show-full-path", "--output-format", "json", "--", *files, capture=True)
    paths = sorted({item["file"] for item in json.loads(issues)} & set(files))
    if paths:
        run("fmt", "--preflight", "--config", "MD013.reflow=true", "--fixable", "MD013", "--", *paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("--fmt", action="store_true")
    args = parser.parse_args()
    try:
        actual = subprocess.check_output(["rumdl", "--version"], text=True).strip()
    except FileNotFoundError:
        actual = None
    if actual != f"rumdl {args.version}":
        sys.exit(f"Je potřeba rumdl {args.version} v PATH. Viz doc/vyvoj.md.")
    files = [str(path) for path in documents()]
    if args.fmt:
        reflow(files)
    run("check", "-q", "--", *files)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
