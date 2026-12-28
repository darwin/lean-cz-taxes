"""Vysledek pruzkumu spolecny pro rocni vypocet a vybrany subjekt propojeneho planu."""

from functools import cached_property

import matrix_decision
from matrix_groups import HEADERS, Groups
from matrix_table import LONG, SHORT, Labels
from presentation import advance_gap


def ordered(picks):
    """Zaklad predchazi jednotlivym odpovedim na kazdou otazku."""
    return sorted(set(picks), key=lambda key: tuple(-1 if i is None else i for i in key))


def suggested(cells):
    """Pokud by doporucenych kombinaci bylo moc, uvedeme jen prvni."""
    return cells if len(cells) <= HEADERS else cells[:1]


class Outcome:
    """Radky jsou situace, sloupce volby. Klicem obou je poradi vybranych moznosti, None znamena beze zmeny."""

    def __init__(self, document, control, subject=None, base=None):
        """`base` je kontrola zakladu pruzkumu, ktery sam mezi kombinace nepatri."""
        self.matrix, self.subject = document.matrix, subject
        self.situation_labels = Labels(self.matrix, situation=True)
        self.choice_labels = Labels(self.matrix, situation=False)
        self.rate(document.sections, control)
        self.base = base["hodnota"] if base and base["srovnatelne"] else self.values.get(self.matrix.base.name)
        cells = self.matrix.cells
        self.grid = {(self.part(cell, True), self.part(cell, False)): cell for cell in cells}
        self.situations = ordered(row for row, _ in self.grid)
        self.choices = ordered(column for _, column in self.grid)
        rows = {row: self.admissible(row) for row in self.situations}
        self.possible, self.best, self.loss = matrix_decision.rank(rows, self.choices, self.purpose)

    def rate(self, sections, control):
        """Vysledek kombinace, u dvou spolupracujicich osob jejich soucet. Neuplny nebo nesrovnatelny zustane prazdny."""
        items = control["polozky"]
        self.sections = {}
        self.records = {}
        for i, item in enumerate(items):
            if item.get("subjekt") != self.subject:
                continue
            self.purpose = item.get("ucel", control["ucel"])
            # V propojenem planu ma kombinace jedinou polozku. Radky, ktere rozbalil model, vlastni oddil nemaji.
            name = item["nazev"] if self.subject else sections[item["oddil"]].name
            self.sections[i] = name
            self.records.setdefault(name, []).append(i)

        self.values = {}
        persons = {len(indices) for indices in self.records.values()}
        self.uneven, self.joint = len(persons) > 1, persons == {2}
        if self.uneven:
            return
        blocked = {n["index"] for n in control["upozorneni"] if n["druh"] != "predpoklad" and n["id"] != "osoby.spoluprace"}
        for name, indices in self.records.items():
            if not any(i in blocked or items[i]["hodnota"] is None for i in indices):
                self.values[name] = sum(items[i]["hodnota"] for i in indices)

    def part(self, cell, situation):
        return tuple(i for axis, i in zip(self.matrix.axes, cell.picks) if axis.situation == situation)

    def name(self, cell):
        return cell.section.name if cell.section else self.matrix.base.name

    def section(self, record):
        """Jmeno kombinace, ke ktere patri zaznam vypoctu. Zaznam druhe spolupracujici osoby ma jine jmeno."""
        return self.sections[record]

    def value(self, cell):
        return None if cell is None or cell.issues else self.values.get(self.name(cell))

    def notices(self, control):
        """Kombinace scitaji obe spolupracujici osoby. Pokud to nejde, vysvetli to prehled sam. Zustatek po uhrade pausalnich
        zaloh ma kazda kombinace jiny a uvede ho jeji rozpis, spolecny je jen rozdil zaloh proti odvodum."""
        return dict(control, upozorneni=[dict(n, zprava=advance_gap(n["zprava"])) if n["id"] == "pausalni.uhrada" else n
                                         for n in control["upozorneni"] if n["id"] != "osoby.spoluprace"])

    def complete(self):
        return all(self.value(cell) is not None for cell in self.matrix.cells if not cell.issues)

    def admissible(self, row):
        """Vysledky pripustnych kombinaci v poradi voleb. Chybejici castka zustava None."""
        return {column: self.value(cell) for column in self.choices
                if (cell := self.grid.get((row, column))) is not None and not cell.issues}

    @cached_property
    def highlights(self):
        """Kde na volbe nezalezi, zadnou nezvyraznujeme."""
        if len(self.choices) < 2 or self.tied():
            return set()
        return {(row, column) for row, columns in self.best.items() for column in columns}

    def top(self, row, column):
        return (row, column) in self.highlights

    @cached_property
    def contributions(self):
        values = {cell.picks: self.value(cell) for cell in self.matrix.cells}
        return tuple(matrix_decision.contributions(self.matrix, values))

    def tied(self):
        """Vsechny volby vychazeji ve vsech situacich stejne, neni co doporucit."""
        return len(self.choices) > 1 and len(self.loss) == len(self.choices) and not any(self.loss.values())

    @cached_property
    def safest(self):
        """Volby s nejmensi ztratou v nejhorsim pripade, v poradi scenare."""
        if not self.loss or self.tied():
            return []
        limit = min(self.loss.values())
        return [column for column, loss in self.loss.items() if loss == limit]

    @cached_property
    def decision(self):
        return matrix_decision.decide(self.choices, self.possible, self.best)

    def answer(self, axis, i):
        """Odpoved v tabulce, ktera ma okolnost v zahlavi."""
        return "ne" if i is None else "ano" if len(axis.options) == 1 and not axis.path else self.matrix.answer(axis, i)

    def shortlist(self, limit=LONG, keep=SHORT):
        return matrix_decision.shortlist(self.choices, self.best, self.loss, limit, keep)

    @cached_property
    def groups(self):
        """Podklady pro strucne popisy sestavime jen pro vystupy, ktere je potrebuji."""
        cells = {self.name(cell): cell for cell in self.matrix.cells if not cell.issues}
        return Groups(self.matrix, cells)

    def winners(self, columns):
        """Popis nejlepsich voleb. Pole, na jehoz hodnote pri shode nezalezi, vynecha."""
        axes = self.choice_labels.axes
        if len(columns) > 1 and len(axes) > 1 and any(axis.path for axis in axes):
            cells = (self.grid[row, column] for row in self.situations for column in columns if (row, column) in self.grid)
            return self.groups.patterns(cells)
        return list(map(self.choice_labels.text, columns))

    def reasons(self, cell):
        return " ".join(": ".join(filter(None, (issue.get("pole"), issue["zprava"]))) for issue in cell.issues)

    def winner(self, row):
        """Pri shode vybere volbu, ktera vychazi nejlepe i v ostatnich situacich tehoz rozhodnuti."""
        if self.decision is None:
            return row, self.grid[row, self.best[row][0]]
        key = tuple(row[i] for i in self.decision.axes)
        return key, self.grid[row, self.decision.groups[key][0]]

    @cached_property
    def notable(self):
        """Nejlepsi volba v nejjednodussi situaci kazdeho rozhodnuti."""
        found = {}
        if len(self.choices) > 1:
            for row in self.best:
                key, cell = self.winner(row)
                found.setdefault(key, cell)
        return list(found.values())

    def focus(self):
        """Zaklad a doporucene kombinace pro pomalejsi rozbor."""
        names = [self.matrix.base.name, *(self.name(cell) for cell in suggested(self.notable))]
        return list(dict.fromkeys(names))

    def start(self):
        """Kombinace, kterou zprava ukaze jako prvni."""
        if len(self.choices) > 1:
            return self.notable[0] if self.notable else None
        return next((cell for cell in self.matrix.cells if not cell.issues), None)

    def last(self):
        """Nahradni navrh, pokud uz jsou vsechny doporucene kombinace ve scenari."""
        if len(self.choices) == 1:
            return next((cell for cell in reversed(self.matrix.cells) if self.value(cell) is not None), None)
        if self.best:
            _, cell = self.winner(next(reversed(self.best)))
            return cell
        return None

    @staticmethod
    def fresh(cell):
        """Kombinace ma vlastni oddil, ale ve scenari jeste neni."""
        return bool(cell.section and not cell.variant)

    def headers(self):
        fresh = [cell for cell in self.notable if self.fresh(cell)]
        if not fresh:
            last = self.last()
            if last is not None and self.fresh(last):
                fresh.append(last)
        return [self.matrix.header(cell) for cell in suggested(fresh)]
