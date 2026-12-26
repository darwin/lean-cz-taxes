"""Vystup pro interaktivni terminal. Sirku merime pred pridanim barev."""

import os
import re
import unicodedata

NUMBER_TAIL = re.compile(r"\d{3}(?!\d)|Kč\b|%")
# Rovnitko drzi u sebe pole i jeho hodnotu.
EQUALS = re.compile(r"[+-]?= ")
# Dlouhou cestu k poli lze zalomit za teckou. Nazev sloupce i v mezere mimo castku, rovnitko patri k hodnote.
DOT = re.compile(r"(?<=\w\w\.)(?=[^\W\d_]{2})")
BREAK = re.compile(rf"(?<=\s)(?<!=\s)(?!(?<=\d\s)(?:{NUMBER_TAIL.pattern}))|{DOT.pattern}")


def safe(text):
    """Jmena, soubory a zdroje ze scenare nesmeji ridit terminal."""
    return "".join(c if c.isprintable() or c in "\u00a0\u202f" else ascii(c)[1:-1] for c in str(text))


def width(text):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1
               for c in text)


def wrap(text, columns):
    """Zalomime i dlouhe cesty, kombinacni znamenka nechame u predchoziho pismene."""
    if width(text) <= columns:
        return [text]
    lines = []
    start = space = fallback = used = 0
    for i, c in enumerate(text):
        if c == " ":
            # Mezeru uvnitr castky, pred jednotkou nebo u rovnitka pouzijeme jen v prilis uzkem sloupci.
            fallback = i
            before = text[i - 1:i]
            if not (before.isdecimal() and NUMBER_TAIL.match(text, i + 1) or before == "=" or EQUALS.match(text, i + 1)):
                space = i
        size = width(c)
        if used + size > columns and start < i:
            split = space if space > start else fallback
            if split > start:
                lines.append(text[start:split])
                start = split + 1
                used = width(text[start:i])
                if split == i:
                    continue
            else:
                lines.append(text[start:i])
                start = i
                used = 0
        used += size
    if start < len(text):
        lines.append(text[start:])
    return lines


def fold(title, columns):
    """Nazev sloupce na co nejmene radku, ktere se do sloupce vejdou."""
    lines = [""]
    for part in BREAK.split(title):
        if lines[-1] and width(lines[-1] + part.rstrip()) > columns:
            lines.append("")
        lines[-1] += part
    return [line.rstrip() for line in lines]


def columns(stream):
    try:
        n = int(os.environ.get("COLUMNS", "0"))
        if n > 0:
            return n
    except ValueError:
        pass
    try:
        return os.get_terminal_size(stream.fileno()).columns or 80
    except (AttributeError, OSError, ValueError):
        return 80


def terminal(stream, *, plain=False, no_color=False):
    if plain or not stream.isatty() or os.environ.get("TERM") == "dumb":
        return None
    return Terminal(columns(stream), not (no_color or os.environ.get("NO_COLOR")))


class Terminal:
    STYLES = {"accent": "1;34", "ok": "1;32", "warn": "1;33", "error": "1;31", "dim": "2", "bold": "1"}

    def __init__(self, columns, color):
        self.columns = columns
        self.color = color

    def paint(self, text, style):
        if self.color and style and text:
            return f"\033[{self.STYLES[style]}m{text}\033[0m"
        return text

    def line(self, text, style=""):
        return "\n".join(self.paint(part, style) for part in wrap(safe(text), self.columns))

    def block(self, text):
        """U vice radku podrzime odsazeni i na pokracovani dlouhych radku."""
        lines = []
        for line in text.split("\n"):
            body = line.lstrip(" ")
            indent = " " * min(len(line) - len(body), max(0, self.columns - 2))
            lines.extend(indent + part for part in wrap(safe(body), self.columns - len(indent)))
        return "\n".join(lines)

    def pair(self, label, value, style="bold", value_style=""):
        label = safe(label)
        value = safe(value)
        prefix = width(label) + 2
        available = self.columns - prefix
        if available < 16 and width(value) > available:
            return self.line(label, style) + "\n" + self.line(value, value_style)
        lines = wrap(value, available)
        start = self.paint(label, style) + "  "
        return start + ("\n" + " " * prefix).join(self.paint(part, value_style) for part in lines)

    def table(self, headers, rows, *, right=(), focus=None, compact=(), total=False, styles=None, narrow=None, folded=False,
              group=None):
        """Sloupce podle obsahu, uzsi vyber nebo svisle zaznamy bez zkraceni hodnot. Nazvy sloupcu smi mit s `folded` vic radku.
        `group` je spolecny nadpis a poradi posledniho sloupce, nad kterym konci."""
        if not rows:
            return ""
        rows = [[safe(cell) for cell in row] for row in rows]
        sizes = [max(width(header), *(width(row[i]) for row in rows)) for i, header in enumerate(headers)]
        styles = styles or {}

        def style(r, i):
            default = "accent" if i == focus else "bold" if r == -1 or (total and r == len(rows) - 1) else ""
            return styles.get((r, i), default)

        def length(indices):
            return sum(sizes[i] for i in indices) + 2 * (len(indices) - 1)

        indices = range(len(headers))
        if length(indices) > self.columns and compact:
            indices = compact
        titles = [[safe(header)] for header in headers]
        if folded and length(indices) > self.columns:
            least = [max(width(text) for text in (*(part.rstrip() for part in BREAK.split(title[0])), *(row[i] for row in rows)))
                     for i, title in enumerate(titles)]
            natural, limit = sizes, max(sizes)
            while limit and length(indices) > self.columns:
                limit -= 1
                sizes = [min(size, max(limit, low)) for size, low in zip(natural, least)]
            # Sloupec zuzime, dokud mu kvuli tomu nepribude radek nazvu.
            sizes = [next(n for n in range(low, size + 1) if len(fold(title[0], n)) <= len(fold(title[0], size)))
                     for title, low, size in zip(titles, least, sizes)]
            titles = [fold(title[0], size) for title, size in zip(titles, sizes)]
        if length(indices) > self.columns:
            if narrow is not None:
                return narrow()
            return "\n\n".join("\n".join(self.pair(headers[i], row[i], "dim", style(r, i))
                                         for i in indices) for r, row in enumerate(rows))

        def cell(r, i, value):
            space = " " * (sizes[i] - width(value))
            text = self.paint(value, style(r, i))
            return space + text if i in right else text + space

        bar = self.paint("─" * length(indices), "dim")
        lines = []
        if group:
            text, last = group
            edge = length(range(last + 1))
            lines.extend(" " * (edge - width(line)) + self.paint(line, "bold") for line in fold(safe(text), edge))
        for i in range(depth := max(map(len, titles))):
            heading = [([""] * (depth - len(title)) + title)[i] for title in titles]
            lines.append("  ".join(cell(-1, i, heading[i]) for i in indices).rstrip())
        for r, row in enumerate(rows):
            if r == 0 or (total and r == len(rows) - 1):
                lines.append(bar)
            lines.append("  ".join(cell(r, i, row[i]) for i in indices).rstrip())
        return "\n".join(lines)
