"""Cteni ukazek v dokumentaci a sdilenych testovacich podkladech."""

import re

from . import ROOT

FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")


def scenario_documents():
    """Koren pro nacitani podkladu a cesta ke scenari nebo jeho casti."""
    for root in (ROOT / "examples", ROOT / "tests/fixtures"):
        for path in sorted(root.rglob("*.md")):
            yield root, path


def blocks(text):
    """Vraci cislo radku, jazyk a obsah. Prozu vraci po radcich s jazykem None."""
    lines = iter(enumerate(text.splitlines(), 1))
    for number, line in lines:
        match = FENCE.fullmatch(line)
        if not match:
            yield number, None, line
            continue
        fence, tag = match.groups()
        content = []
        end = re.compile(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*")
        for _, line in lines:
            if end.fullmatch(line):
                break
            content.append(line)
        else:
            raise ValueError(f"Řádek {number}, neuzavřený blok {fence}")
        yield number, tag.strip(), "\n".join(content)
