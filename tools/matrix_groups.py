"""Strucne nazvy skupin kombinaci v upozornenich, v tabulkach a u nepripustnych variant."""

from functools import reduce
from operator import and_, or_

from scenario_matrix import joined

HEADERS = 4
# Takhle model oznaci vysledek druhe spolupracujici osoby.
SECOND = " (manzel)"


def quoted(name):
    return f"„{name}“"


def either(names):
    """Nekolik rovnocennych moznosti, z dlouheho vyctu jen prvni."""
    rest = len(names := list(names)) - HEADERS
    return " nebo ".join(names[:HEADERS]) + (f" a {'další' if rest < 5 else 'dalších'} {rest}" if rest > 0 else "")


def listed(names):
    names = list(map(quoted, names))
    return " a ".join(filter(None, [", ".join(names[:-1]), names[-1]]))


class Groups:
    """Kazde kombinaci patri jeden bit. Prunikem skupin vybereme kombinace splnujici nekolik podminek."""

    def __init__(self, matrix, by_name):
        self.matrix = matrix
        self.by_name = by_name
        self.bits = {cell.picks: 1 << n for n, cell in enumerate(matrix.cells)}
        self.all_bits = (1 << len(self.bits)) - 1
        self.base = self.bits.get((None,) * len(matrix.axes))
        self.having = {}
        for picks, bit in self.bits.items():
            for item in enumerate(picks):
                self.having[item] = self.having.get(item, 0) | bit

    def matching(self, pattern):
        return reduce(and_, (self.having[item] for item in pattern.items()), self.all_bits)

    def simplify(self, picks, group):
        """Postupne vynecha podminky, bez kterych popis stale plati jen pro kombinace ve skupine."""
        pattern = dict(enumerate(picks))
        for index in sorted(pattern, key=lambda i: picks[i] is not None):
            shorter = {k: pick for k, pick in pattern.items() if k != index}
            if not self.matching(shorter) & ~group:
                pattern = shorter
        return pattern

    def patterns(self, cells):
        """Popisy odvozujeme od prvni dosud nepopsane kombinace v poradi scenare."""
        group = remaining = reduce(or_, (self.bits[cell.picks] for cell in cells), 0)
        found = []
        while remaining:
            first = (remaining & -remaining).bit_length() - 1
            pattern = self.simplify(self.matrix.cells[first].picks, group)
            same = self.matching(pattern)
            found.append(self.matrix.base.name if same == self.base else self.pattern(pattern))
            remaining &= ~same
        return found

    def pattern(self, pattern):
        if not pattern:
            return "všechny kombinace"
        axes = self.matrix.axes
        present = [self.matrix.option_text(axes[i], pick) for i, pick in sorted(pattern.items()) if pick is not None]
        absent = [name for i, pick in sorted(pattern.items()) if pick is None for name in axes[i].options]
        return " ".join(filter(None, [joined(present), "bez " + listed(absent) if absent else ""]))

    def describe(self, cells):
        """Strucny popis skupiny kombinaci."""
        found = self.patterns(cells)
        return "; ".join(found[:HEADERS]) + (f" a dalších {len(found) - HEADERS}" if len(found) > HEADERS else "")

    def owners(self, entries):
        return self.who(name for name, _ in entries)

    def who(self, names):
        """U dvou spolupracujicich osob zachova oznaceni druhe. Zaklad pruzkumu poli nemusi byt mezi kombinacemi."""
        names = dict.fromkeys(names)
        cells = self.by_name
        first = [cells[name] for name in names if name in cells]
        second = [cells[plain] for name in names if name not in cells and (plain := name.removesuffix(SECOND)) in cells]
        texts = [self.describe(first) if first else "", self.describe(second) + SECOND if second else ""]
        return ", ".join(filter(None, texts)) or ", ".join(names)

    def rejected(self):
        """Duvody nepripustnych kombinaci, kazdy jednou."""
        groups = {}
        for cell in self.matrix.cells:
            for issue in cell.issues:
                groups.setdefault((issue.get("pole", ""), issue["zprava"]), []).append(cell)
        return [(self.describe(cells), field, message) for (field, message), cells in groups.items()]
