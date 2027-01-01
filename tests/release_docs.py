#!/usr/bin/env python3
"""Oznaceni vydani v dokumentaci je soucasti zdroju. Funguje i v ZIPu a bez pripojeni."""

import argparse
import re
import sys

from fixtures import ROOT
from doctor import project_version

PAGES = ("README.md", "doc/README.md", "doc/rychly-start.md", "doc/galerie.md")
REPOSITORY = "https://github.com/darwin/lean-cz-taxes"


def badge(version):
    if version.endswith("-dev"):
        label, title, color = "vývoj", "Vývojová verze", "#ac4608"
    else:
        label, title, color = "stable", "Stabilní vydání", "#08745b"
    width = 48 + max(62, 8 * len(version) + 12)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="20" viewBox="0 0 {width} 20">
  <title>{title} {version}</title>
  <rect width="{width}" height="20" rx="4" fill="{color}"/>
  <path d="M4 0h44v20H4a4 4 0 0 1-4-4V4a4 4 0 0 1 4-4" fill="#34464c"/>
  <g fill="white" text-anchor="middle" font-family="Verdana,sans-serif" font-size="11">
    <text x="24" y="14">{label}</text>
    <text x="{(width + 48) // 2}" y="14">{version}</text>
  </g>
</svg>
"""


def current_section(version, changelog):
    """Rozpracovany oddil muze byt prazdny. Dokoncene vydani uz musi mit popis."""
    number = version.removesuffix("-dev")
    expected = f"Připravujeme {number}" if number != version else f"Alenka {number}"
    section = re.search(r"^## ([^\n]+)$(.*?)(?=^## |\Z)", changelog, re.M | re.S)
    if not section or section[1] != expected:
        raise ValueError(f"V CHANGELOG.md očekávám první oddíl „{expected}“.")
    body = section[2].strip()
    if not body and version == number:
        raise ValueError(f"V CHANGELOG.md chybí popis vydání {version}.")
    return body


def notice(version, changelog, page):
    """Ze stabilniho README vedeme na vyvoj, z vyvoje na stejnou stranku posledniho vydani."""
    if not version.endswith("-dev"):
        if page == "README.md":
            return (f"> [!NOTE]\n> **Toto je stabilní verze Alenky {version}.**\n"
                    f"> Vývoj probíhá na [větvi `dev`]({REPOSITORY}/tree/dev).\n")
        return ""
    text = f"> [!WARNING]\n> **Vývojová verze {version}**\n>\n"
    previous = re.search(r"^## Alenka ([1-9][0-9]{3}\.[1-9][0-9]*)$", changelog, re.M)
    if not previous:
        return (text + "> První stabilní vydání teprve připravujeme. Do té doby použijte větev `dev`.\n"
                "> Dokumentace i chování Alenky se mohou změnit.\n")
    stable = previous[1]
    if tuple(map(int, stable.split("."))) >= tuple(map(int, version.removesuffix("-dev").split("."))):
        raise ValueError(f"Připravovaná verze musí být novější než poslední vydání {stable}.")
    return (text + f"> Pro běžnou práci doporučujeme stabilní vydání **{stable}**.\n"
            f"> [Dokumentace {stable}]({REPOSITORY}/blob/v{stable}/{page}) ·\n"
            f"> [Stáhnout zdroje (ZIP)]({REPOSITORY}/archive/refs/tags/v{stable}.zip)\n")


def documents(version):
    if version == "?":
        raise ValueError("V model/lakefile.toml očekávám verzi YYYY.R.0-dev nebo YYYY.R.0.")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    current_section(version, changelog)
    result = {ROOT / "doc/obrazky/verze.svg": badge(version)}
    for page in PAGES:
        path = ROOT / page
        text = path.read_text(encoding="utf-8")
        start, end = "<!-- verze -->\n", "<!-- /verze -->"
        if text.count(start) != 1 or text.count(end) != 1 or text.index(start) >= text.index(end):
            raise ValueError(f"V {page} chybí jednoznačné místo pro označení verze.")
        result[path] = text[:text.index(start)] + start + notice(version, changelog, page) + text[text.index(end):]
    return result


def check_documents(version):
    for path, content in documents(version).items():
        if path.read_text(encoding="utf-8") != content:
            raise ValueError(f"V {path.relative_to(ROOT)} nesedí označení verze. Spusťte just update-previews.")


def planned_version(version):
    if not version.endswith("-dev"):
        raise ValueError(f"Na větvi dev očekávám vývojovou verzi s příponou -dev. Nalezena verze {version}.")
    return version.removesuffix("-dev")


def release_tag(version):
    if version == "?":
        raise ValueError("V model/lakefile.toml nastavte verzi YYYY.R.0 s číslem revize od 1.")
    if version.endswith("-dev"):
        raise ValueError(f"Alenka {version} je vývojová verze. Vydat lze jen stabilní verzi bez přípony -dev.")
    return f"v{version}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="Obnoví odznak a upozornění v dokumentaci.")
    mode.add_argument("--main", action="store_true", help="Ověří označení stabilního vydání na větvi main.")
    args = parser.parse_args()
    current = project_version()
    try:
        if args.main:
            release_tag(current)
            check_documents(current)
        else:
            for path, content in documents(current).items():
                if path.read_text(encoding="utf-8") != content:
                    path.write_text(content, encoding="utf-8")
    except ValueError as error:
        sys.exit(str(error))
