#!/usr/bin/env python3
"""Overi archiv HEAD bez rozbaleni. Na standardni vystup patri pouze text vydani pro GitHub."""

import argparse
from io import BytesIO
from pathlib import Path
import re
import stat
import subprocess
import sys
from urllib.parse import urljoin
from zipfile import BadZipFile, ZipFile

from fixtures import ROOT
from fixtures.markdown import LINK
from release_docs import REPOSITORY, check_documents, current_section, planned_version, release_tag

from doctor import project_version

REQUIRED = {"alenka", "README.md", "LICENSE", "CHANGELOG.md", "AGENTS.md", "CLAUDE.md", "model/lean-toolchain",
            "model/lakefile.toml", "model/lake-manifest.json", "model/Main.lean", "tools/scenario_cli.py",
            "doc/gramatika/katalog-v1.json", "doc/galerie.md", "sources/manifest.json",
            "skills/alenka-dane/SKILL.md", "examples/scenare/osvc.md"}


def unwrapped(text):
    """GitHub v popisu vydani zachova kazdy konec radku. Pokracovani odstavce a odrazky proto pripojime k zacatku."""
    result, code, continues = [], False, False
    for line in text.splitlines():
        start = line.lstrip()
        fence = start.startswith(("```", "~~~"))
        if continues and start and not fence and not re.match(r"[-*+] |\d+\. |[#>|]", start):
            result[-1] += " " + start
            continue
        result.append(line)
        code ^= fence
        continues = bool(start) and not code and not fence and start[0] not in "#>|"
    return "\n".join(result)


def release_notes(changelog, version):
    """Odkazy v popisu vydani musi vest na stejne zdroje, i kdyz se main zmeni."""
    tag = release_tag(version)
    section = current_section(version, changelog)
    base = f"{REPOSITORY}/blob/{tag}/CHANGELOG.md"

    def absolute(match):
        target = match[1].strip("<>")
        start = match.start(1) - match.start()
        return match[0][:start] + urljoin(base, target) + ")"

    return unwrapped(LINK.sub(absolute, section))


def check_archive(archive, tracked, root):
    """Projdeme i obsah souboru, vynechani nebo zamena pri exportu se musi projevit."""
    files = {item.filename for item in archive.infolist() if not item.is_dir()}
    if missing := (REQUIRED | tracked) - files:
        raise ValueError(f"V archivu chybí {min(missing)}.")
    if files - tracked:
        raise ValueError("Archiv obsahuje soubory mimo vybranou revizi.")
    for name in sorted(files):
        path = Path(name)
        if (path.parts[0] == "report" or set(path.parts) & {".lake", ".tmp", ".git", "__pycache__", ".venv"}
                or path.name in {".env", "alenka-model"} or path.suffix in {".olean", ".pyc", ".o", ".exe"}):
            raise ValueError(f"Do archivu nepatří {name}.")
        mode = archive.getinfo(name).external_attr >> 16
        if name == "alenka" and not mode & stat.S_IXUSR:
            raise ValueError("Příkaz alenka nemá v Gitu právo spuštění.")
        if name == "CLAUDE.md":
            if not stat.S_ISLNK(mode) or archive.read(name) != b"AGENTS.md":
                raise ValueError("CLAUDE.md má odkazovat na AGENTS.md.")
        elif stat.S_ISLNK(mode):
            raise ValueError(f"Neočekávaný symbolický odkaz {name}.")
        elif archive.read(name) != (root / path).read_bytes():
            raise ValueError(f"{name} se v archivu liší od místní kopie.")
    return len(files)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def first_release_transition(tag, pointed, head):
    """Vydana v2027.1 jeste na main vyzadovala -dev. Povolime jen primy prechod podle rozhodnuti 0083."""
    if tag != "v2027.1" or git("show", "-s", "--format=%P", head).decode().strip() != pointed:
        return False
    allowed = {
        ".github/workflows/check.yml", "tests/check_release.py", "tests/release_docs.py",
        "tests/test_environment.py", "tests/test_docs.py", "AGENTS.md", "CONTRIBUTING.md", "README.md",
        "skills/alenka-dane/SKILL.md", "doc/rychly-start.md", "doc/vyvoj.md", "doc/rozhodnuti/README.md",
        "doc/rozhodnuti/0059-2026-12-25-soubezna-kontrola.md", "doc/rozhodnuti/0074-2026-12-27-cislo-vydani.md",
        "doc/rozhodnuti/0082-2027-01-01-overeni-vydani.md", "doc/rozhodnuti/0083-2027-01-01-vetve.md",
    }
    changed = git("diff", "--no-renames", "--name-only", "-z", pointed, head).decode().split("\0")
    return all(name in allowed for name in changed if name)


def check_sources(expected, *, preview, on_main=False):
    if not (ROOT / ".git").exists():
        raise ValueError("Kontrolu vydání spusťte v repozitáři s Gitem.")
    if git("status", "--porcelain"):
        raise ValueError("Pracovní kopie má místní změny. Zkontrolujte git status --short.")
    head = git("rev-parse", "HEAD").decode().strip()
    if git("tag", "--list", expected):
        if preview:
            raise ValueError(f"Značka {expected} už existuje. Pro vývoj použijte novější číslo vydání.")
        pointed = git("rev-parse", f"refs/tags/{expected}^{{commit}}").decode().strip()
        if pointed != head and not (on_main and first_release_transition(expected, pointed, head)):
            raise ValueError(f"Značka {expected} už označuje jinou revizi.")
    elif on_main:
        raise ValueError(f"Na větvi main chybí značka vydání {expected}.")
    tracked = set(git("ls-files", "-z").decode().split("\0")) - {""}
    with ZipFile(BytesIO(git("archive", "--format=zip", "-1", head))) as archive:
        return head, check_archive(archive, tracked, ROOT)


def check(tag, *, preview=False, on_main=False):
    version = project_version()
    if on_main and (tag is not None or preview):
        raise ValueError("Kontrolu --main spusťte samostatně.")
    if preview and tag is not None:
        raise ValueError("Zkoušku --preview spusťte bez značky vydání.")
    expected = release_tag(planned_version(version) if preview else version)
    if tag is not None and tag != expected:
        raise ValueError(f"Značka {tag} neodpovídá verzi v model/lakefile.toml. Očekává se {expected}.")
    check_documents(version)
    head, count = check_sources(expected, preview=preview, on_main=on_main)
    label = "zkouška zdrojů" if preview else expected
    if on_main:
        label = f"main podle {expected}"
    print(f"Alenka {version} · {label} · {head} · v archivu ověřeno {count} souborů.", file=sys.stderr)
    if not preview and not on_main:
        return release_notes((ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), version)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", nargs="?", help="očekávaná značka vydání v Gitu")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true", help="zkouška vývojové verze bez výpisu textu vydání")
    mode.add_argument("--main", action="store_true", help="ověří stabilní verzi proti značce vydání")
    args = parser.parse_args()
    try:
        notes = check(args.tag, preview=args.preview, on_main=args.main)
        if notes is not None:
            print(notes)
    except (OSError, ValueError, BadZipFile, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
