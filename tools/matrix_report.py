"""Srovnani vsech kombinaci pruzkumu. Vysledky spocital model, tady je jen porovname podle situaci a voleb."""

from collections import namedtuple
from functools import reduce
from itertools import combinations
from operator import and_, or_

from linked import PURPOSES
from presentation import advance_gap, capitalized, correction_status, display, signed
from review import beside_amount
from scenario_matrix import joined
from terminal import Terminal, safe

# Ucely, u kterych je lepsi vyssi castka. U dani, pojistneho a doplatku je lepsi nizsi.
GAINS = ("tok", "vyplaty", "vysledek")
# Vetsi tabulka uz neni prehledna. Bez --detail z ni zustane jen to, na cem volba zavisi, a nekolik nejlepsich voleb.
LONG, SHORT = 40, 10
HEADERS = 4
# Takhle model oznaci vysledek druhe spolupracujici osoby.
SECOND = " (manzel)"
# O kolik vysledek zmeni jedna moznost. `least` a `most` jsou rozdil a ostatni zapnute moznosti, `against` prvni hodnota pole.
Contribution = namedtuple("Contribution", "name against alone least most", defaults=(None, None))
# Rozvrzeni tabulky. `heads` jsou sloupce s popisem radku, `titles` sloupce s castkami a `group` cesta k poli, jehoz hodnoty
# v nich stoji. Kazdy radek ma svuj popis a mista v mrizce.
Layout = namedtuple("Layout", "heads group titles rows")


def quoted(name):
    return f"„{name}“"


def either(names):
    """Nekolik rovnocennych moznosti, z dlouheho vyctu jen prvni."""
    rest = len(names := list(names)) - HEADERS
    return " nebo ".join(names[:HEADERS]) + (f" a {'další' if rest < 5 else 'dalších'} {rest}" if rest > 0 else "")


def listed(names):
    names = list(map(quoted, names))
    return " a ".join(filter(None, [", ".join(names[:-1]), names[-1]]))


class Outcome:
    """Radky jsou situace, sloupce volby. Klicem obou je poradi vybranych moznosti, None znamena beze zmeny."""

    def __init__(self, document, control, subject=None, base=None):
        """`base` je kontrola zakladu pruzkumu, ktery sam mezi kombinace nepatri."""
        self.matrix, self.subject = document.matrix, subject
        self.rate(document.sections, control)
        self.base = base["hodnota"] if base and base["srovnatelne"] else self.values.get(self.matrix.base.name)
        cells = self.matrix.cells
        self.grid = {(self.part(cell, True), self.part(cell, False)): cell for cell in cells}
        self.situations, self.choices = (
            sorted({key[i] for key in self.grid}, key=lambda picks: [-1 if i is None else i for i in picks]) for i in (0, 1))
        # Skupina kombinaci je cislo, ve kterem ma kazda jeden bit. Popis tak vznikne rychle i u tisice kombinaci.
        self.bits, self.having = {cell.picks: 1 << n for n, cell in enumerate(cells)}, {}
        for picks, bit in self.bits.items():
            for item in enumerate(picks):
                self.having[item] = self.having.get(item, 0) | bit
        self.compare()

    def rate(self, sections, control):
        """Vysledek kombinace, u dvou spolupracujicich osob jejich soucet. Neuplny nebo nesrovnatelny zustane prazdny."""
        items = {}
        for i, item in enumerate(control["polozky"]):
            if item.get("subjekt") == self.subject:
                self.purpose = item.get("ucel", control["ucel"])
                # V propojenem planu ma kombinace jedinou polozku. Radky, ktere rozbalil model, vlastni oddil nemaji.
                name = item["nazev"] if self.subject else sections[item["oddil"]].name
                items.setdefault(name, []).append((i, item["hodnota"]))
        self.records = {name: [i for i, _ in rows] for name, rows in items.items()}
        blocked = {n["index"] for n in control["upozorneni"] if n["druh"] != "predpoklad" and n["id"] != "osoby.spoluprace"}
        persons = {len(rows) for rows in items.values()}
        self.uneven, self.joint = len(persons) > 1, persons == {2}
        self.values = {name: sum(value for _, value in rows) for name, rows in items.items()
                       if not self.uneven and not any(i in blocked or value is None for i, value in rows)}

    def part(self, cell, situation):
        return tuple(i for axis, i in zip(self.matrix.axes, cell.picks) if axis.situation == situation)

    def name(self, cell):
        return cell.section.name if cell.section else self.matrix.base.name

    def section(self, record):
        """Jmeno kombinace, ke ktere patri zaznam vypoctu. Zaznam druhe spolupracujici osoby ma jine jmeno."""
        return next(name for name, records in self.records.items() if record in records)

    def value(self, cell):
        return None if cell is None or cell.issues else self.values.get(self.name(cell))

    def notices(self, control):
        """Kombinace scitaji obe spolupracujici osoby. Pokud to nejde, vysvetli to prehled sam. Zustatek po uhrade pausalnich
        zaloh ma kazda kombinace jiny a uvede ho jeji rozpis, spolecny je jen rozdil zaloh proti odvodum."""
        return dict(control, upozorneni=[dict(n, zprava=advance_gap(n["zprava"])) if n["id"] == "pausalni.uhrada" else n
                                         for n in control["upozorneni"] if n["id"] != "osoby.spoluprace"])

    def complete(self):
        return all(self.value(cell) is not None for cell in self.matrix.cells if not cell.issues)

    def gain(self, value, base):
        """O kolik je vysledek lepsi nez jiny."""
        return value - base if self.purpose in GAINS else base - value

    def compare(self):
        """Nejlepsi volby v kazde situaci a nejvetsi ztrata kazde volby proti nim. Nepripustna kombinace neni na vyber,
        situace bez jedine pripustne volby nenastane."""
        self.best, self.loss = {}, {}
        self.possible = [row for row in self.situations if any(
            not self.grid[row, column].issues for column in self.choices if (row, column) in self.grid)]
        for row in self.possible:
            cells = {column: self.grid[row, column] for column in self.choices if (row, column) in self.grid}
            values = {column: self.value(cell) for column, cell in cells.items() if not cell.issues}
            if None not in values.values():
                top = (max if self.purpose in GAINS else min)(values.values())
                self.best[row] = [column for column, value in values.items() if value == top]
        for column in self.choices:
            gaps = []
            for row in self.possible:
                value = self.value(self.grid.get((row, column)))
                if value is None or row not in self.best:
                    break
                gaps.append(self.gain(self.value(self.grid[row, self.best[row][0]]), value))
            else:
                self.loss[column] = max(gaps)

    def top(self, row, column):
        """Nejlepsi volba v situaci. Kde na volbe nezalezi, zadnou nezvyraznujeme."""
        return len(self.choices) > 1 and not self.tied() and column in self.best.get(row, ())

    def contributions(self):
        """O kolik vysledek zmeni kazda moznost sama a o kolik nejmene a nejvic spolecne s jinymi. Pole nema stav beze zmeny,
        jeho dalsi hodnoty proto porovname s prvni. Moznost, kterou neni s cim porovnat, vynechame."""
        axes = self.matrix.axes
        start = tuple(0 if axis.path else None for axis in axes)
        values = {cell.picks: self.value(cell) for cell in self.matrix.cells}
        for k, axis in enumerate(axes if len(axes) > 1 else ()):
            for option in range(bool(axis.path), len(axis.options)):
                found = {}
                for picks, value in values.items():
                    rest = (*picks[:k], start[k], *picks[k + 1:])
                    before = values.get(rest)
                    if picks[k] == option and value is not None and before is not None:
                        found[rest] = value - before
                if not found:
                    continue
                alone = found.pop(start, None)
                # Pri shode uvedeme situaci s nejmene dalsimi zmenami.
                simple = sorted(found, key=lambda rest: sum(i != j for i, j in zip(rest, start)))
                ends = [(found[rest], [self.matrix.option_text(a, i) for a, i, j in zip(axes, rest, start) if i != j])
                        for rest in (min(simple, key=found.get), max(simple, key=found.get))] if found else []
                yield Contribution(self.matrix.option_text(axis, option), self.matrix.option_text(axis, 0) if axis.path else "", alone, *ends)

    def tied(self):
        """Vsechny volby vychazeji ve vsech situacich stejne, neni co doporucit."""
        return len(self.choices) > 1 and len(self.loss) == len(self.choices) and not any(self.loss.values())

    def decision(self):
        """Nejmensi vyber okolnosti, podle kterych jde urcit nejlepsi volbu, a volby spolecne vsem situacim, ktere se v nich
        shoduji. Okolnost, bez ktere to nejde, patri do kazdeho takoveho vyberu."""
        if len(self.choices) < 2 or not self.best or len(self.best) < len(self.possible):
            return None

        def shared(chosen):
            groups = {}
            for row in self.possible:
                key = tuple(row[i] for i in chosen)
                groups[key] = [column for column in groups.get(key, self.choices) if column in self.best[row]]
            return groups

        if self.tied():
            return [], {(): list(self.choices)}
        axes = range(len(self.situations[0]))
        needed = [i for i in axes if not all(shared([j for j in axes if j != i]).values())]
        others = [i for i in axes if i not in needed]
        for count in range(len(others) + 1):
            for more in combinations(others, count):
                chosen = sorted((*needed, *more))
                if all((groups := shared(chosen)).values()):
                    return chosen, groups

    def axes(self, situation):
        return [axis for axis in self.matrix.axes if axis.situation == situation]

    def labels(self, picks, axes):
        return [self.matrix.option_text(axis, i) for axis, i in zip(axes, picks) if i is not None]

    def named(self, picks, situation):
        """Zapnute varianty situace nebo volby, bez hodnot poli."""
        pairs = [(axis, i) for axis, i in zip(self.axes(situation), picks) if not axis.path]
        names = [axis.options[i] for axis, i in pairs if i is not None]
        if not situation:
            return " + ".join(names) or self.matrix.base.name
        single = all(len(axis.options) == 1 for axis, _ in pairs)
        if names:
            return "obojí" if single and len(names) == len(pairs) == 2 else " + ".join(names)
        return "beze změny" if single and len(pairs) == 1 else "nic z toho"

    def label(self, picks, situation):
        """Cely popis situace nebo volby. Volba hodnot poli bez jedine varianty zacina zakladem, aby se od ostatnich lisila."""
        axes = self.axes(situation)
        variants = [i for axis, i in zip(axes, picks) if not axis.path]
        if len(variants) == len(axes):
            return self.named(picks, situation)
        start = [self.matrix.base.name] if not situation and {*variants} == {None} else []
        return joined([*start, *self.labels(picks, axes)])

    def situation(self, picks):
        return self.label(picks, True)

    def choice(self, picks):
        return self.label(picks, False)

    def answer(self, axis, i):
        """Odpoved v tabulce, ktera ma okolnost v zahlavi."""
        return "ne" if i is None else "ano" if len(axis.options) == 1 and not axis.path else self.matrix.answer(axis, i)

    def columns(self, situation):
        """Sloupce, ktere popisuji situaci nebo volbu. Kazde pole ma vlastni, varianty spolecny s poradim None."""
        axes = self.axes(situation)
        fields = [i for i, axis in enumerate(axes) if axis.path]
        return fields if fields and len(fields) == len(axes) else [None, *fields]

    def heads(self, situation):
        axes, common = self.axes(situation), "Situace" if situation else "Volba"
        return [common if i is None else self.matrix.path_text(axes[i]) for i in self.columns(situation)]

    def entries(self, picks, situation):
        axes = self.axes(situation)
        return [self.named(picks, situation) if i is None else self.matrix.answer(axes[i], picks[i]) for i in self.columns(situation)]

    def layout(self, turned, choices, grouped=True):
        """Situace v radcich a volby ve sloupcich, otocena tabulka naopak. Nad hodnotami jedineho pole staci jeho cesta jednou."""
        down, across = (choices, self.situations) if turned else (self.situations, choices)
        alone = grouped and self.columns(turned) == [0]
        titles = [self.entries(picks, turned)[0] if alone else self.label(picks, turned) for picks in across]
        rows = [(self.entries(picks, not turned), [(other, picks) if turned else (picks, other) for other in across]) for picks in down]
        return Layout(self.heads(not turned), self.heads(turned)[0] if alone else "", titles, rows)

    def listing(self, choices):
        """Bez voleb nebo bez okolnosti staci seznam. Misto v mrizce, popis kombinace a rozdil proti zakladu."""
        several = len(self.choices) > 1
        for place in ((row, column) for row in self.situations for column in choices):
            cell = self.grid[place]
            value = self.value(cell)
            delta = signed(value - self.base) if value is not None and self.base is not None and cell.section else "—"
            yield place, self.entries(place[several], not several), delta

    def shortlist(self):
        """Volby s nejmensi moznou ztratou a z kazde situace aspon jedna nejlepsi. Bez uplnych vysledku rozhoduje poradi."""
        ranked = sorted(self.choices, key=lambda column: (column not in self.loss, self.loss.get(column, 0)))
        if len(ranked) <= LONG:
            return self.choices
        rank = {column: n for n, column in enumerate(ranked)}
        chosen = {*ranked[:SHORT], *(min(columns, key=rank.get) for columns in self.best.values())}
        return [column for column in ranked if column in chosen]

    def winners(self, columns):
        """Popis nejlepsich voleb. Pole, na jehoz hodnote pri shode nezalezi, vynecha."""
        axes = self.axes(False)
        if len(columns) > 1 and len(axes) > 1 and any(axis.path for axis in axes):
            return self.patterns([self.grid[row, column] for row in self.situations for column in columns if (row, column) in self.grid])
        return list(map(self.choice, columns))

    def describe(self, cells):
        """Strucny popis skupiny kombinaci."""
        found = self.patterns(cells)
        return "; ".join(found[:HEADERS]) + (f" a dalších {len(found) - HEADERS}" if len(found) > HEADERS else "")

    def patterns(self, cells):
        """Co maji kombinace spolecneho. Zustane jen to, bez ceho by popisu vyhovela i kombinace mimo skupinu."""
        found = []
        group = rest = reduce(or_, (self.bits[cell.picks] for cell in cells), 0)

        def matching(pattern):
            return reduce(and_, (self.having[item] for item in pattern.items()), (1 << len(self.bits)) - 1)

        while rest:
            picks = self.matrix.cells[(rest & -rest).bit_length() - 1].picks
            pattern = dict(enumerate(picks))
            for i in sorted(pattern, key=lambda i: picks[i] is not None):
                shorter = {k: pick for k, pick in pattern.items() if k != i}
                if not matching(shorter) & ~group:
                    pattern = shorter
            same = matching(pattern)
            found.append(self.matrix.base.name if same == self.bits.get((None,) * len(picks)) else self.pattern(pattern))
            rest &= ~same
        return found

    def pattern(self, pattern):
        if not pattern:
            return "všechny kombinace"
        axes = self.matrix.axes
        present = [self.matrix.option_text(axes[i], pick) for i, pick in sorted(pattern.items()) if pick is not None]
        absent = [name for i, pick in sorted(pattern.items()) if pick is None for name in axes[i].options]
        return " ".join(filter(None, [joined(present), "bez " + listed(absent) if absent else ""]))

    def owners(self, entries):
        """Popis variant z upozorneni. Zaklad pruzkumu poli sam mezi kombinace nepatri."""
        names = dict.fromkeys(name for name, _ in entries)
        cells = {self.name(cell): cell for cell in self.matrix.cells if not cell.issues}
        first = [cells[name] for name in names if name in cells]
        second = [cells[plain] for name in names if name not in cells and (plain := name.removesuffix(SECOND)) in cells]
        texts = [self.describe(first) if first else "", self.describe(second) + SECOND if second else ""]
        return ", ".join(filter(None, texts)) or ", ".join(names)

    def who(self, names):
        """Strucny popis variant, ktere maji neco spolecneho."""
        return self.owners([(name, None) for name in names])

    def reasons(self, cell):
        return " ".join(": ".join(filter(None, (issue.get("pole"), issue["zprava"]))) for issue in cell.issues)

    def verdict(self, cell):
        """Jak si volba vede proti ostatnim v teze situaci."""
        row, column = self.part(cell, True), self.part(cell, False)
        if cell.issues:
            return "Tuto kombinaci nejde spočítat."
        if len(self.choices) < 2 or row not in self.best:
            return ""
        place = " v této situaci" if len(self.situations) > 1 else ""
        name, found = quoted(self.choice(column)), [other for other in self.best[row] if other != column]
        if len(axes := self.axes(False)) > 1 and any(axis.path for axis in axes):
            # Cely popis vic poli je dlouhy. Staci nejblizsi volby a to, cim se od vybrane lisi.
            changes = [[(axis, old, i) for axis, old, i in zip(axes, column, other) if i != old] for other in found]
            name, found = "Tato volba", [self.change(change) for change in changes if len(change) == min(map(len, changes))]
        else:
            found = map(self.choice, found)
        others = either(map(quoted, found))
        if column in self.best[row]:
            return f"{name} vychází{place} nejlépe" + (f", stejně jako {others}." if others else ".")
        gap = self.gain(self.value(self.grid[row, self.best[row][0]]), self.value(cell))
        return f"O {display(gap)} Kč lépe vychází{place} {others}."

    def change(self, parts):
        """Cim se jina volba lisi od vybrane. Varianta, ktera v ni neni, ma pred sebou bez."""
        present = [self.matrix.option_text(axis, i) for axis, _, i in parts if i is not None]
        absent = [axis.options[old] for axis, old, i in parts if i is None]
        return " ".join(filter(None, [joined(present), "bez " + " a ".join(absent) if absent else ""]))

    def rejected(self):
        """Duvody nepripustnych kombinaci, kazdy jednou."""
        groups = {}
        for cell in self.matrix.cells:
            for issue in cell.issues:
                groups.setdefault((issue.get("pole", ""), issue["zprava"]), []).append(cell)
        return [(self.describe(cells), field, message) for (field, message), cells in groups.items()]

    def winner(self, row, decision):
        """Rozhodnuti, pod ktere situace patri, a jeho nejlepsi volba. Pri shode ta, ktera vychazi nejlepe i v ostatnich
        situacich tehoz rozhodnuti."""
        chosen, groups = decision or (range(len(row)), self.best)
        key = tuple(row[i] for i in chosen)
        return key, self.grid[row, groups[key][0]]

    def notable(self, decision):
        """Kombinace, ktere stoji za dalsi rozbor. Nejlepsi volba v nejjednodussi situaci kazdeho rozhodnuti."""
        found = {}
        for row in self.best if len(self.choices) > 1 else ():
            key, cell = self.winner(row, decision)
            found.setdefault(key, cell)
        return list(found.values())

    def focus(self):
        """Jmena kombinaci, u kterych se vyplati i pomalejsi rozbor. Vedle zakladu ty, ktere stoji za dalsi rozbor."""
        cells = self.notable(self.decision())
        return list(dict.fromkeys([self.matrix.base.name, *(self.name(cell) for cell in (cells if len(cells) <= HEADERS else cells[:1]))]))

    def start(self):
        """Kombinace, kterou zprava ukaze jako prvni. Nejlepsi volba, dokud nic z okolnosti nenastalo."""
        cells = self.notable(self.decision()) if len(self.choices) > 1 else (cell for cell in self.matrix.cells if not cell.issues)
        return next(iter(cells), None)

    def headers(self, decision):
        """Hlavicky kombinaci, ktere stoji za dalsi rozbor. Jsou-li uz ve scenari, nabidneme nejlepsi volbu posledni situace."""
        last = [self.winner(row, decision)[1] for row in list(self.best)[-1:]] if len(self.choices) > 1 else (
            [cell for cell in self.matrix.cells if self.value(cell) is not None][-1:])
        fresh = self.fresh(self.notable(decision)) or self.fresh(last)
        # Vsechny by prehled nezlepsily, hlavicky ostatnich kombinaci jsou v JSON.
        return [self.matrix.header(cell) for cell in (fresh if len(fresh) <= HEADERS else fresh[:1])]

    def fresh(self, cells):
        """Kombinace, ktere ve scenari jeste nejsou."""
        return [cell for cell in cells if cell.section and not cell.variant]

    def json(self):
        """Kazda kombinace zvlast, aby sla tabulka sestavit i jinak."""
        rows = []
        for (row, column), cell in self.grid.items():
            entry = dict(nazev=self.name(cell), kdyby=self.labels(row, self.axes(True)), volba=self.labels(column, self.axes(False)))
            if cell.issues:
                entry["chyba"] = self.reasons(cell)
            else:
                entry.update(hodnota=self.value(cell), nejlepsi=len(self.choices) > 1 and column in self.best.get(row, ()))
                if self.fresh([cell]):
                    entry["hlavicka"] = self.matrix.header(cell)
            rows.append(entry)
        result = dict(nazev=self.matrix.name, zaklad=self.matrix.base.name, ucel=self.purpose,
                      **({"subjekt": self.subject} if self.subject else {}), kombinace=rows)
        if len(self.choices) > 1:
            result["nejvyssiZtrata"] = [dict(volba=self.labels(column, self.axes(False)), hodnota=self.loss.get(column))
                                        for column in self.choices]
        if decision := self.decision():
            chosen, groups = decision
            axes = [self.axes(True)[i] for i in chosen]
            result["rozhoduje"] = [[self.matrix.option_text(axis, i) for i in range(len(axis.options))] for axis in axes]
            result["rozhodnuti"] = [dict(kdyby=self.labels(key, axes), volba=[self.labels(c, self.axes(False)) for c in columns])
                                    for key, columns in groups.items()]
        if changes := list(self.contributions()):
            result["prispevky"] = [dict(zmena=item.name, **({"proti": item.against} if item.against else {}), sama=item.alone, **{
                key: dict(hodnota=value, spolu=names) for key, (value, names) in (("nejmene", item.least), ("nejvice", item.most))}
                if item.least else {}) for item in changes]
        return result


def cell_text(outcome, row, column, starred):
    """Hvezdicka je vedle barvy videt i v ulozenem textu. Ostatni castky v tomtez sloupci pod ni zustanou zarovnane."""
    cell = outcome.grid.get((row, column))
    if cell is None:
        return "—"
    if cell.issues:
        return "nelze"
    text = display(outcome.value(cell))
    return text + (" *" if outcome.top(row, column) else "  ") if starred else text


def grid(term, outcome, choices):
    """Situace v radcich a volby ve sloupcich, na uzkem terminalu naopak. Volba popsana vic sloupci patri do radku vzdy.
    Bez voleb a bez okolnosti prosty seznam."""
    label, situations = amount_text(outcome), outcome.situations
    best = {place for place in outcome.grid if outcome.top(*place)}
    if len(situations) == 1 or len(outcome.choices) == 1:
        entries = list(outcome.listing(choices))
        heads = outcome.heads(len(outcome.choices) == 1)
        rows = [[*names, cell_text(outcome, *place, bool(best)), delta] for place, names, delta in entries]
        styles = {(r, len(heads)): "ok" for r, (place, _, _) in enumerate(entries) if place in best}
        return term.table([*heads, label, "Proti základu"], rows, right=(len(heads), len(heads) + 1), styles=styles, folded=True)

    def table(turned, narrow, loss=True):
        plan = outcome.layout(turned, choices)
        first, last = len(plan.heads), len(plan.heads) + len(plan.titles) - 1
        # Misto pro hvezdicku dostanou vsechny castky sloupce, ve kterem nektera je.
        starred = {place[not turned] for place in best}
        rows = [[*names, *(cell_text(outcome, *place, place[not turned] in starred) for place in places)] for names, places in plan.rows]
        styles = {(r, c): "ok" for r, (_, places) in enumerate(plan.rows) for c, place in enumerate(places, first) if place in best}
        losses = {column: display(outcome.loss.get(column)) for column in choices}
        extra = [LOSS] if turned and loss and outcome.loss else []
        if extra:
            rows = [[*row, losses[column]] for row, column in zip(rows, choices)]
        elif outcome.loss and not turned:
            rows.append([LOSS, *[""] * (first - 1), *(losses[column] + ("  " if column in starred else "") for column in choices)])
        return term.table([*plan.heads, *plan.titles, *extra], rows, right=range(first, last + 2), total=bool(outcome.loss) and not turned,
                          styles=styles, folded=True, narrow=narrow, group=(plan.group, last) if plan.group else None)

    def summary():
        rows = [[*outcome.entries(row, True), *([either(outcome.winners(outcome.best[row])),
                                                 display(outcome.value(outcome.grid[row, outcome.best[row][0]]))] if row in outcome.best else
                                                ["nelze porovnat" if row in outcome.possible else "nelze", "—"])] for row in situations]
        heads = [*outcome.heads(True), "Nejlepší volba", label]
        # Zaznamy se vsemi hodnotami poli by byly delsi nez tabulka, ktera se nevesla. Nejmene riskantni volbu uvedou zavery.
        rest = risks(term, outcome, choices, narrow=(lambda: "") if len(outcome.heads(False)) > 1 else None)
        return "\n\n".join(filter(None, [term.table(heads, rows, right=(len(heads) - 1,)), rest]))

    if len(outcome.heads(False)) > 1 or len(outcome.choices) > LONG:
        return table(True, lambda: table(True, lambda: table(False, summary), loss=False))
    return table(False, lambda: table(True, summary))


def risks(term, outcome, choices, narrow=None):
    """Nejvetsi ztrata kazde volby, kdyz se na sirokou tabulku nedostane."""
    if not outcome.loss:
        return ""
    heads = [*outcome.heads(False), LOSS]
    rows = [[*outcome.entries(column, False), display(outcome.loss.get(column))] for column in choices]
    return term.table(heads, rows, right=(len(heads) - 1,), folded=True, narrow=narrow)


def findings(outcome, decision):
    """Na cem nejlepsi volba zavisi a ktera volba nejmene riskuje, kdyz se musite rozhodnout predem. Vety, pripadne tabulka
    jako dvojice hlavicky a radku."""
    if len(outcome.choices) < 2 or not outcome.possible:
        return
    if outcome.tied():
        yield "Na volbě nezáleží, výsledek je vždy stejný."
        return
    if decision is None:
        yield ("Nejlepší volbu nejde určit ve všech situacích. Chybí v nich úplné a srovnatelné výsledky." if len(outcome.situations) > 1 else
               "Nejlepší volbu nejde určit. Některým kombinacím chybí úplný a srovnatelný výsledek.")
        return
    if len(outcome.possible) < 2:
        return
    chosen, groups = decision
    axes = [outcome.axes(True)[i] for i in chosen]

    def best(columns):
        return either(map(quoted, outcome.winners(columns)))

    if not chosen:
        yield f"Ve všech situacích vychází nejlépe {best(groups[()])}."
        return
    if len(axes) == 1 and not axes[0].path and len(axes[0].options) == 1:
        yield (f"Nejlepší volba závisí jen na tom, jestli nastane {quoted(axes[0].options[0])}. "
               f"Pokud ano, vychází nejlépe {best(groups[(0,)])}. Pokud ne, {best(groups[(None,)])}.")
    elif len(outcome.situations[0]) == 1:
        yield "Nejlepší volba se podle situace liší."
    elif len(groups) == len(outcome.possible):
        yield "Nejlepší volba závisí na všech okolnostech."
    else:
        names = [outcome.matrix.path_text(axis) if axis.path else " nebo ".join(axis.options) for axis in axes]
        if len(groups) > LONG:
            yield f"Nejlepší volba závisí jen na těchto okolnostech – {', '.join(names)}."
        else:
            yield "Nejlepší volba závisí jen na těchto okolnostech."
            yield ([*names, "Nejlepší volba"],
                   [[*(outcome.answer(axis, i) for axis, i in zip(axes, key)), best(columns)] for key, columns in groups.items()])
    if outcome.loss:
        safest = min(outcome.loss, key=outcome.loss.get)
        yield (f"Když se musíte rozhodnout předem, nejméně riskujete s volbou {quoted(outcome.choice(safest))}. "
               f"Proti nejlepší volbě v dané situaci můžete ztratit nejvýš {display(outcome.loss[safest])} Kč.")


def advice(term, outcome, decision):
    """Vety pod sebou, za tabulkou prazdny radek."""
    return "\n".join(term.line(part, "warn" if decision is None else "") if isinstance(part, str) else term.table(*part, folded=True) + "\n"
                     for part in findings(outcome, decision)).rstrip("\n")


def effects(outcome):
    """Radky prehledu, kolik ktera zmena prida. Rozsah s ostatnimi zmenami je jedine cislo, kdyz je vzdy stejny."""
    for item in outcome.contributions():
        ends = list(dict.fromkeys(signed(value) for value, _ in filter(None, (item.least, item.most))))
        yield [item.name, signed(item.alone), " až ".join(ends) or "—"]


def markdown(outcome):
    """Tabulka, zavery a hlavicky pro zpravu v Markdownu."""
    def table(head, rows, names=1):
        """Prvnich `names` sloupcu je popis, ostatni jsou castky."""
        lines = [head, ["---" if i < names else "---:" for i, _ in enumerate(head)], *rows]
        return "\n".join("| " + " | ".join(cell.replace("|", "\\|") for cell in line) + " |" for line in lines)

    def amount(row, column):
        text = cell_text(outcome, row, column, False)
        return f"**{text}**" if outcome.top(row, column) else text

    def combinations(choices):
        heads = outcome.heads(len(outcome.choices) == 1)
        if len(outcome.situations) == 1 or len(outcome.choices) == 1:
            rows = [[*names, amount(*place), delta] for place, names, delta in outcome.listing(choices)]
            return table([*heads, amount_text(outcome), "Proti základu"], rows, len(heads))
        turned = len(heads) > 1 or len(outcome.choices) > LONG
        plan = outcome.layout(turned, choices, grouped=False)
        rows = [[*names, *(amount(*place) for place in places)] for names, places in plan.rows]
        losses, extra = [display(outcome.loss.get(column)) for column in choices], []
        if outcome.loss and turned:
            rows, extra = [[*row, loss] for row, loss in zip(rows, losses)], [LOSS]
        elif outcome.loss:
            rows.append([LOSS, *[""] * (len(plan.heads) - 1), *losses])
        return table([*plan.heads, *plan.titles, *extra], rows, len(plan.heads))

    decision = outcome.decision()
    best = " Tučně je nejlepší volba." if any(outcome.top(*key) for key in outcome.grid) else ""
    choices = outcome.shortlist()
    count = display(len(outcome.choices))
    whole = [f"### Všech {count} voleb", combinations(outcome.choices)] if len(choices) < len(outcome.choices) else []
    if whole:
        best += f" Tabulka obsahuje jen nejlepší volby, všech {count} najdete na konci oddílu."
    base = quoted(outcome.matrix.base.name) + (f" s výsledkem {display(result)}" if (result := basis(outcome)) is not None else "")
    yield from (f"## {outcome.matrix.name} · {PURPOSES[outcome.purpose][1]}",
                f"Základ je {base}. Částky jsou v Kč.{best}", combinations(choices))
    yield from (part if isinstance(part, str) else table(*part, len(part[0])) for part in findings(outcome, decision))
    if rows := list(effects(outcome)):
        yield table(EFFECTS, rows)
    lines = [" · ".join(filter(None, ("Nelze", *entry))) for entry in outcome.rejected()]
    if lines := [*lines, *([UNEVEN] if outcome.uneven else []), *notes(outcome)]:
        yield "\n".join("- " + line for line in lines)
    if headers := outcome.headers(decision):
        yield "Pro další práci s kombinací vložte do scénáře:"
        yield "\n".join(["```alenka", *map(safe, "\n".join(headers).splitlines()), "```"])
    yield from whole


EFFECTS = ["Kolik změna přidá", "Sama", "S ostatními"]
LOSS = "Nejvyšší možná ztráta"
UNEVEN = ("Některé kombinace počítají dvě spolupracující osoby, jiné jen jednu. "
          "Pro srovnání použijte domácnost v propojeném plánu.")


def notes(outcome):
    """Vysvetlivky, bez kterych by cisla v tabulkach nebyla jednoznacna."""
    if any(axis.path and len(axis.options) > 1 for axis in outcome.matrix.axes) and len(outcome.matrix.axes) > 1:
        yield "Přehled změn porovnává hodnoty polí s první uvedenou."
    if outcome.joint:
        yield "Částky jsou součtem za obě spolupracující osoby."
    for name, needed in outcome.matrix.dependent():
        yield (f"{quoted(name)} vychází z variant{'y' if len(needed) == 1 else ''} {listed(needed)}, zkouší se proto jen "
               f"s {'ní' if len(needed) == 1 else 'nimi'}.")


def refusals(term, outcome):
    return [term.pair("Nelze", " · ".join(filter(None, (who, field, message))), "warn")
            for who, field, message in outcome.rejected()]


def check(term, outcome, year, control):
    """Rozsah pruzkumu bez vysledku, pro prikaz over."""
    import scenario_views as views
    term = term or Terminal(150, False)
    cells = outcome.matrix.cells
    refused = sum(bool(cell.issues) for cell in cells)
    summary = f"{outcome.matrix.name}, rok {year}, počet kombinací {len(cells)}" + (f", nepřípustných {refused}" if refused else "") + "."
    summary += "  ·  " + purpose_text(outcome)
    status = term.pair("V pořádku.", summary, "ok") if outcome.complete() else term.pair("Omezené srovnání", summary, "warn")
    return "\n\n".join(filter(None, [status, "\n".join(refusals(term, outcome)),
                                     views.notices(term, outcome.notices(control), outcome.owners)]))


def purpose_text(outcome):
    return capitalized(PURPOSES[outcome.purpose][1])


def amount_text(outcome):
    return capitalized(beside_amount(PURPOSES[outcome.purpose][1]))


def basis(outcome):
    """Vysledek zakladu, ktery u hodnot poli mezi kombinacemi neni. Jinak ho ukaze uz tabulka."""
    return outcome.base if outcome.matrix.fields else None


def overview(term, outcome, year, detail):
    """Tabulka, z ceho volba vychazi, nepripustne kombinace a hlavicka pro navrat do scenare."""
    matrix = outcome.matrix
    heading = [matrix.name, str(year), outcome.subject, purpose_text(outcome), "v Kč"]
    decision = outcome.decision()
    base = matrix.base.name + (f"  ·  {display(result)}" if (result := basis(outcome)) is not None else "")
    blocks = [term.line("  ·  ".join(filter(None, heading)), "bold") + "\n" + term.pair("Základ", base, "dim")]
    large = len(outcome.situations) > LONG and len(outcome.choices) > 1 and not detail
    choices = outcome.choices if detail else outcome.shortlist()
    if large:
        blocks.append(risks(term, outcome, choices))
    else:
        blocks.append(grid(term, outcome, choices))
        # Seznam pro uzky terminal hvezdicky nema.
        if " *" in blocks[-1]:
            blocks.append(term.line("* nejlepší výsledek" + (" v dané situaci" if len(outcome.situations) > 1 else ""), "dim"))
    short = len(choices) < len(outcome.choices)
    if cut := [f"{display(len(found))} {name}" for found, name, less in (
            (outcome.situations, "situací", large), (outcome.choices, "voleb", short)) if less]:
        blocks.append(term.line(("Tabulka obsahuje jen nejlepší volby. " if short else "") + f"Všech {' a '.join(cut)} vypíše --detail.", "dim"))
    blocks.append(advice(term, outcome, decision))
    if (rows := list(effects(outcome))) and (len(rows) <= LONG or detail):
        blocks.append(term.table(EFFECTS, rows, right=(1, 2), folded=True))
    if outcome.uneven:
        blocks.append(term.pair("Omezení", UNEVEN, "warn"))
    blocks.append("\n".join([*refusals(term, outcome), *(term.line(note, "dim") for note in notes(outcome))]))
    if headers := outcome.headers(decision):
        blocks.append(term.line("Pro další práci s kombinací vložte do scénáře", "dim") + "\n" +
                      "\n".join(safe(line) for header in headers for line in header.splitlines()))
    return list(filter(None, blocks))


def annual(term, outcome, result, control, detail):
    import scenario_views as views
    term = term or Terminal(150, False)
    blocks = [*overview(term, outcome, result["rok"], detail), views.notices(term, outcome.notices(control), outcome.owners),
              views.estimate(term, result)]
    blocks.append(term.line(correction_status(result) + ("" if detail else "  ·  Rozpis přes --detail"), "dim"))
    return "\n\n".join(filter(None, blocks))


def linked(term, outcome, result, detail):
    import scenario_views as views
    term = term or Terminal(150, False)
    blocks = [*overview(term, outcome, result["rok"], detail), views.notices(term, outcome.notices(result["kontrola"]), outcome.owners)]
    if not detail:
        blocks.append(term.line("Další částky, změny a převody zobrazí --detail.", "dim"))
    return "\n\n".join(filter(None, blocks))
