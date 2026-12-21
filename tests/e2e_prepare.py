#!/usr/bin/env python3
"""Oddelene pracovni adresare pro vybrane zkousky a profily. Klienty nespoustime."""

import argparse
from datetime import date
from pathlib import Path
import shlex
import shutil
import tempfile

from e2e_index import E2E, VISITS, assignments, read_json
from fixtures import ROOT
from model_cli import MODEL_BIN, MODEL


def client(profile):
    model, effort = profile["model"], profile["effort"]
    if profile["agent"] == "Codex CLI":
        return ["codex", "--model", model, "-c", f'model_reasoning_effort="{effort}"']
    if profile["agent"] == "Claude Code":
        return ["claude", "--model", model, "--effort", effort]
    raise ValueError(f"Neznámý klient {profile['agent']}")


def prepare(root, cases, profiles):
    # Zadani vcetne odpovedi zustava u vedouciho zkousky. Ani prilohy zatim nepredavame.
    for number in cases:
        for slug, profile in profiles.items():
            folder = root / number / slug
            for visit in VISITS:
                work = folder / visit
                work.mkdir(parents=True)
                for name in ("skills/cz-taxes", "doc/gramatika"):
                    shutil.copytree(ROOT / name, work / name)
                for source in (ROOT / "berne", ROOT / "cz-tax", MODEL / "lakefile.toml", MODEL_BIN):
                    link = work / source.relative_to(ROOT)
                    link.parent.mkdir(parents=True, exist_ok=True)
                    link.symlink_to(source)
            yield folder, shlex.join(client(profile))


def main():
    profiles = read_json(E2E / "profily.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="+", type=lambda n: n.zfill(4), choices=assignments(), metavar="NNNN")
    parser.add_argument("--profil", action="append", choices=profiles, help="Výchozí jsou všechny profily.")
    args = parser.parse_args()
    selected = {name: profiles[name] for name in args.profil or profiles}
    temp = ROOT / ".tmp"
    temp.mkdir(exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix=f"{date.today()}-e2e-", dir=temp))
    for folder, command in prepare(root, dict.fromkeys(args.cases), selected):
        print(f"{folder.relative_to(ROOT)}  {command}")
    print("Obě návštěvy začínají bez podkladů. Předání popisuje tests/e2e/postup.md.")


if __name__ == "__main__":
    main()
