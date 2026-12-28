"""Spolecne rozvrzeni seznamu a tabulky pruzkumu v terminalu, Markdownu a HTML."""

from typing import NamedTuple

from presentation import display, signed
from scenario_matrix import joined


# Vetsi tabulka uz neni prehledna. Bez --detail z ni zustane jen to, na cem volba zavisi, a nekolik nejlepsich voleb.
LONG, SHORT = 40, 10


class Labels:
    """Nazvy situaci nebo voleb. Kazde pole ma vlastni sloupec, varianty jeden spolecny."""

    def __init__(self, matrix, *, situation):
        self.matrix = matrix
        self.situation = situation
        self.axes = [axis for axis in matrix.axes if axis.situation == situation]
        fields = [i for i, axis in enumerate(self.axes) if axis.path]
        self.columns = fields if fields and len(fields) == len(self.axes) else [None, *fields]

    @property
    def heads(self):
        common = "Situace" if self.situation else "Volba"
        return [common if i is None else self.matrix.path_text(self.axes[i]) for i in self.columns]

    def named(self, picks):
        """Zapnute varianty, bez hodnot poli."""
        pairs = [(axis, i) for axis, i in zip(self.axes, picks) if not axis.path]
        names = [axis.options[i] for axis, i in pairs if i is not None]
        if not self.situation:
            return " + ".join(names) or self.matrix.base.name
        single = all(len(axis.options) == 1 for axis, _ in pairs)
        if names:
            return "obojí" if single and len(names) == len(pairs) == 2 else " + ".join(names)
        return "beze změny" if single and len(pairs) == 1 else "nic z toho"

    def text(self, picks):
        """Volba hodnot poli bez jedine varianty zacina zakladem, aby se od ostatnich lisila."""
        variants = [i for axis, i in zip(self.axes, picks) if not axis.path]
        if len(variants) == len(self.axes):
            return self.named(picks)
        start = [self.matrix.base.name] if not self.situation and set(variants) == {None} else []
        return joined([*start, *self.matrix.option_texts(self.axes, picks)])

    def entries(self, picks):
        return [self.named(picks) if i is None else self.matrix.answer(self.axes[i], picks[i]) for i in self.columns]


class Listing(NamedTuple):
    heads: list
    rows: list


def listing(outcome, choices):
    """Bez voleb nebo bez okolnosti staci seznam. U kazde kombinace je rozdil proti zakladu."""
    if len(outcome.situations) > 1 and len(outcome.choices) > 1:
        return None
    by_choice = len(outcome.choices) > 1
    labels = outcome.choice_labels if by_choice else outcome.situation_labels
    rows = []
    for row in outcome.situations:
        for column in choices:
            cell = outcome.grid[row, column]
            value = outcome.value(cell)
            delta = signed(value - outcome.base) if value is not None and outcome.base is not None and cell.section else "—"
            rows.append(((row, column), labels.entries(column if by_choice else row), delta))
    return Listing(labels.heads, rows)


class Layout(NamedTuple):
    """Sloupce s popisem radku, spolecny nadpis, nazvy sloupcu s castkami a souradnice jejich bunek."""

    heads: list
    group: str
    titles: list
    rows: list


def layout(outcome, choices, *, turned, grouped=True):
    """Situace v radcich a volby ve sloupcich, u otocene tabulky naopak."""
    down, across = (choices, outcome.situations) if turned else (outcome.situations, choices)
    left, top = outcome.situation_labels, outcome.choice_labels
    if turned:
        left, top = top, left
    # Nad hodnotami jedineho pole staci jeho cesta jednou.
    alone = grouped and top.columns == [0]
    titles = [top.entries(picks)[0] if alone else top.text(picks) for picks in across]
    rows = []
    for picks in down:
        places = [(other, picks) if turned else (picks, other) for other in across]
        rows.append((left.entries(picks), places))
    return Layout(left.heads, top.heads[0] if alone else "", titles, rows)


def cell_amount(outcome, cell):
    if cell is None:
        return "—"
    if cell.issues:
        return "nelze"
    return display(outcome.value(cell))


def omitted(outcome, large, short):
    """Pocty situaci a voleb, ktere se do zkracene tabulky nevesly."""
    parts = []
    if large:
        parts.append(f"{display(len(outcome.situations))} situací")
    if short:
        parts.append(f"{display(len(outcome.choices))} voleb")
    return " a ".join(parts)
