"""Cteni ukazek v dokumentaci a sdilenych testovacich podkladech."""

from itertools import groupby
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


# Podporovane jsou odkazy Markdownu v textu, ATX nadpisy a pojmenovane kotvy.
LINK = re.compile(r'\[[^\]]*\]\((<[^>]+>|(?:[^()\s]|\([^)]*\))+)(?:\s+"[^"]*")?\)')
ANCHOR = re.compile(r'<a\s+(?:name|id)="([^"]+)"')
REFERENCE = re.compile(r" {0,3}\[[^\]]+\]:\s+(<[^>]+>|\S+)")
AUTOLINK = re.compile(r"<(https?://[^>\s]+)>")


def links(text):
    """Popisek odkazu muze pokracovat na dalsim radku tehoz odstavce."""
    for prose, lines in groupby(blocks(text), lambda row: row[1] is None and bool(row[2].strip())):
        if not prose:
            continue
        rows = list(lines)
        paragraph = "\n".join(line for _, _, line in rows)
        for match in LINK.finditer(paragraph):
            yield rows[paragraph.count("\n", 0, match.start())][0], match[1]
        for number, _, line in rows:
            if definition := REFERENCE.match(line):
                yield number, definition[1]
            else:
                for url in AUTOLINK.findall(line):
                    yield number, url


def anchors(text):
    names = set()
    for _, tag, line in blocks(text):
        if tag is not None:
            continue
        names.update(ANCHOR.findall(line))
        heading = re.match(r"^#{1,6}\s+(.+)", line)
        if heading:
            title = LINK.sub(lambda m: m[0][1:m[0].index("]")], heading[1]).strip()
            base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            name = base
            index = 0
            while name in names:
                index += 1
                name = f"{base}-{index}"
            names.add(name)
    return names
