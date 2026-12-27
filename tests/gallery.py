#!/usr/bin/env python3
"""Galerie vznikne pouze z vyjmenovanych verejnych prikladu. Zadny prikaz neprebirame z Markdownu."""

import argparse
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
from string import Template
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from fixtures import ROOT
from fixtures.console import OSVC, PLAN
from fixtures.scenario import EXAMPLES
from doctor import project_version
from presentation import money
from report_html import asset, brand

GUIDE = ROOT / "doc/galerie.md"
ARCHIVE = GUIDE.with_suffix(".zip")
TEMPLATE = Path(__file__).with_name("fixtures") / "gallery.html"
EXPENSES = (OSVC, "--varianta", "Výdajový paušál", "--varianta", "Skutečné výdaje")
SURVEY = (EXAMPLES / "pruzkum.md", "--pruzkum", "Co mě letos čeká")
PAYOUTS = (EXAMPLES / "spolecnik.md", "--pruzkum", "Výplaty")
COMMANDS = {
    "osvc": ("zprava", *EXPENSES),
    "pruzkum": ("zprava", *SURVEY),
    "rodina": ("zprava", EXAMPLES / "dite.md", "--subjekt", "rodina", "--ucel", "dan"),
    "spolecnik": ("zprava", *PAYOUTS),
    "investor": ("zprava", EXAMPLES / "zapocet.md", "--vyklady", "--obe-korekce", "--ucel", "dan"),
    "priznani": ("epo", "navod", PLAN, "--varianta", "Skutečnost"),
}


def run(*args):
    return subprocess.check_output([ROOT / "alenka", *args], cwd=ROOT, encoding="utf-8", timeout=90)


def index():
    headings = re.findall(r"^## (.+?) · (.+)$", GUIDE.read_text(encoding="utf-8"), re.M)
    if len(headings) != len(COMMANDS):
        raise ValueError("Ke každé ukázce patří jedna otázka v doc/galerie.md.")
    links = []
    for name, (who, question) in zip(COMMANDS, headings):
        links.append(f'<a href="{name}.html"><span><small>{escape(who)}</small>{escape(question)}</span>'
                     '<span aria-hidden="true">→</span></a>')
    result = json.loads(run("over", *EXPENSES, "--ucel", "tok", "--striktni", "--json"))
    items = result["kontrola"]["polozky"]
    maximum = max(item["hodnota"] for item in items)
    bars = "".join(f'<div><span>{escape(item["nazev"])}</span><b>{money(item["hodnota"])}</b>'
                   f'<i style="width:{item["hodnota"] / maximum:.2%}"></i></div>' for item in items)
    template = Template(TEMPLATE.read_text(encoding="utf-8"))
    return template.substitute(brand=brand(), identity=asset("report_identity.css"), version=escape(project_version()),
                               year=result["rok"], featured=links[0], chart=bars, others="\n".join(links[1:]))


def demo(name):
    """Zpravy zustanou samostatne. Odkaz na rozcestnik patri jen do verejnych ukazek."""
    page = run(*COMMANDS[name], "--html")
    page = page.replace("Soukromá zpráva · Alenka</title>", "Galerie Alenky</title>")
    link = '<a href="index.html" style="color:inherit">← Galerie</a> · Vzorová data'
    page, count = re.subn(r"<(strong|span)>Soukromá zpráva</\1>", rf"<\1>{link}</\1>", page)
    if count != 1 or str(ROOT) in page or str(Path.home()) + "/" in page:
        raise ValueError(f"{name}.html: zkontrolujte záhlaví a cesty k podkladům.")
    return page


def pages():
    return {"index.html": index(), **{f"{name}.html": demo(name) for name in COMMANDS}}


def write():
    # Pevne casy a poradi. V testu porovnavame rozbalene soubory nezavisle na verzi zlib.
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        for path, body in pages().items():
            archive.writestr(ZipInfo(path), body.encode("utf-8"), compress_type=ZIP_DEFLATED)
    ARCHIVE.write_bytes(output.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", required=True, action="store_true", help="Obnoví doc/galerie.zip.")
    parser.parse_args()
    write()
