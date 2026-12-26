"""Srovnani vsech kombinaci pruzkumu. Vysledky spocital model, tady je jen porovname podle situaci a voleb."""

from collections import namedtuple
from functools import reduce
from itertools import combinations
from operator import and_, or_

from linked import PURPOSES
from presentation import conditions, correction_status, display, signed
from terminal import Terminal, safe

# Ucely, u kterych je lepsi vyssi castka. U dani, pojistneho a doplatku je lepsi nizsi.
GAINS = ("tok", "vyplaty", "vysledek")
# Vetsi tabulka uz neni prehledna, bez --detail z ni zustane jen to, na cem volba zavisi.
SITUATIONS = 40
HEADERS = 4
# Takhle model oznaci vysledek druhe spolupracujici osoby.
SECOND = " (manzel)"
# O kolik vysledek zmeni jedna moznost. `least` a `most` jsou rozdil a ostatni zapnute moznosti, `against` prvni hodnota pole.
Contribution = namedtuple("Contribution", "name against alone least most", defaults=(None, None))


def quoted(name):
    return f"„{name}“"


def listed(names):
    names = list(map(quoted, names))
    return " a ".join(filter(None, [", ".join(names[:-1]), names[-1]]))


class Outcome:
    """Radky jsou situace, sloupce volby. Klicem obou je poradi vybranych moznosti, None znamena beze zmeny."""

    def __init__(self, document, control, subject=None):
        self.matrix, self.subject = document.matrix, subject
        self.rate(document.sections, control)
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
                items.setdefault(sections[item["oddil"]].name, []).append((i, item["hodnota"]))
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
        """Kombinace scitaji obe spolupracujici osoby. Pokud to nejde, vysvetli to prehled sam."""
        return dict(control, upozorneni=[n for n in control["upozorneni"] if n["id"] != "osoby.spoluprace"])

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

    def situation(self, picks):
        axes = self.axes(True)
        if texts := self.labels(picks, axes):
            both = len(axes) == len(texts) == 2 and all(len(axis.options) == 1 for axis in axes)
            return "obojí" if both else " + ".join(texts)
        return "beze změny" if sum(len(axis.options) for axis in axes) == 1 else "nic z toho"

    def answer(self, axis, i):
        """Odpoved v tabulce, ktera ma okolnost v zahlavi."""
        return "ne" if i is None else "ano" if len(axis.options) == 1 and not axis.path else self.matrix.answer(axis, i)

    def choice(self, picks):
        return " + ".join(self.labels(picks, self.axes(False))) or self.matrix.base.name

    def listing(self):
        """Bez voleb nebo bez okolnosti staci seznam. Misto v mrizce, popis kombinace a rozdil proti zakladu."""
        base = self.values.get(self.matrix.base.name)
        for (row, column), cell in self.grid.items():
            value = self.value(cell)
            delta = signed(value - base) if value is not None and base is not None and cell.section else "—"
            yield (row, column), self.choice(column) if len(self.choices) > 1 else self.situation(row), delta

    def describe(self, cells):
        """Nejkratsi popis skupiny kombinaci. Zustane jen to, bez ceho by popisu vyhovela i kombinace mimo skupinu."""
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
        return "; ".join(found[:HEADERS]) + (f" a dalších {len(found) - HEADERS}" if len(found) > HEADERS else "")

    def pattern(self, pattern):
        if not pattern:
            return "všechny kombinace"
        axes = self.matrix.axes
        present = [self.matrix.option_text(axes[i], pick) for i, pick in sorted(pattern.items()) if pick is not None]
        absent = [name for i, pick in sorted(pattern.items()) if pick is None for name in axes[i].options]
        return " ".join(filter(None, [" + ".join(present), "bez " + listed(absent) if absent else ""]))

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
        others = " nebo ".join(quoted(self.choice(other)) for other in self.best[row] if other != column)
        if column in self.best[row]:
            return f"{quoted(self.choice(column))} vychází{place} nejlépe" + (f", stejně jako {others}." if others else ".")
        gap = self.gain(self.value(self.grid[row, self.best[row][0]]), self.value(cell))
        return f"O {display(gap)} Kč lépe vychází{place} {others}."

    def rejected(self):
        """Duvody nepripustnych kombinaci, kazdy jednou."""
        groups = {}
        for cell in self.matrix.cells:
            for issue in cell.issues:
                groups.setdefault((issue.get("pole", ""), issue["zprava"]), []).append(cell)
        return [(self.describe(cells), field, message) for (field, message), cells in groups.items()]

    def notable(self, decision):
        """Kombinace, ktere stoji za dalsi rozbor. Nejlepsi volba v nejjednodussi situaci kazdeho rozhodnuti."""
        if len(self.choices) < 2:
            return []
        chosen = decision[0] if decision else range(len(self.axes(True)))
        simplest = {}
        for row in self.best:
            simplest.setdefault(tuple(row[i] for i in chosen), row)
        return [self.grid[row, self.best[row][0]] for row in simplest.values()]

    def focus(self):
        """Jmena kombinaci, u kterych se vyplati i pomalejsi rozbor. Vedle zakladu ty, ktere stoji za dalsi rozbor."""
        cells = self.notable(self.decision())
        return list(dict.fromkeys([self.matrix.base.name, *(self.name(cell) for cell in (cells if len(cells) <= HEADERS else cells[:1]))]))

    def start(self):
        """Kombinace, kterou zprava ukaze jako prvni. Nejlepsi volba, dokud nic z okolnosti nenastalo."""
        return next((self.grid[row, self.best[row][0]] for row in self.best), None) if len(self.choices) > 1 else (
            next((cell for cell in self.matrix.cells if not cell.issues), None))

    def headers(self, decision):
        """Hlavicky kombinaci, ktere stoji za dalsi rozbor. Jsou-li uz ve scenari, nabidneme nejlepsi volbu posledni situace."""
        last = [self.grid[row, self.best[row][0]] for row in list(self.best)[-1:]] if len(self.choices) > 1 else (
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


def grid(term, outcome):
    """Situace v radcich a volby ve sloupcich, na uzkem terminalu naopak. Bez voleb a bez okolnosti prosty seznam."""
    label, situations, choices = purpose_text(outcome), outcome.situations, outcome.choices
    if len(situations) == 1 or len(choices) == 1:
        starred = any(outcome.top(*key) for key in outcome.grid)
        entries = list(outcome.listing())
        rows = [[name, cell_text(outcome, *key, starred), delta] for key, name, delta in entries]
        styles = {(r, 1): "ok" for r, (key, _, _) in enumerate(entries) if outcome.top(*key)}
        return term.table(["Volba" if len(choices) > 1 else "Situace", label, "Proti základu"], rows, right=(1, 2), styles=styles)

    best = {key for key in outcome.grid if outcome.top(*key)}
    starred = {column for _, column in best}
    texts = {(row, column): cell_text(outcome, row, column, column in starred) for row in situations for column in choices}
    losses = {column: display(outcome.loss.get(column)) for column in choices}

    def upright(narrow):
        rows = [[outcome.situation(row), *(texts[row, column] for column in choices)] for row in situations]
        if outcome.loss:
            rows.append([LOSS, *(losses[column] + ("  " if column in starred else "") for column in choices)])
        styles = {(r, c): "ok" for r, row in enumerate(situations) for c, column in enumerate(choices, 1) if (row, column) in best}
        return term.table(["Situace", *map(outcome.choice, choices)], rows, right=range(1, len(choices) + 1), total=bool(outcome.loss),
                          styles=styles, folded=True, narrow=narrow)

    def turned():
        last = [LOSS] if outcome.loss else []
        rows = [[outcome.choice(column), *(texts[row, column] for row in situations), *(losses[column] for _ in last)]
                for column in choices]
        styles = {(r, c): "ok" for r, column in enumerate(choices) for c, row in enumerate(situations, 1) if (row, column) in best}
        return term.table(["Volba", *map(outcome.situation, situations), *last], rows, right=range(1, len(situations) + 2),
                          styles=styles, folded=True, narrow=summary)

    def summary():
        rows = [[outcome.situation(row), " nebo ".join(map(outcome.choice, outcome.best[row])),
                 display(outcome.value(outcome.grid[row, outcome.best[row][0]]))] if row in outcome.best else
                [outcome.situation(row), "nelze porovnat" if row in outcome.possible else "nelze", "—"] for row in situations]
        return "\n\n".join(filter(None, [term.table(["Situace", "Nejlepší volba", label], rows, right=(2,)), risks(term, outcome)]))
    return upright(turned)


def risks(term, outcome):
    """Nejvetsi ztrata kazde volby, kdyz se na sirokou tabulku nedostane."""
    if not outcome.loss:
        return ""
    return term.table(["Volba", LOSS], [[outcome.choice(column), display(outcome.loss.get(column))] for column in outcome.choices], right=(1,))


def findings(outcome, decision):
    """Na cem nejlepsi volba zavisi a ktera volba nejmene riskuje, kdyz se musite rozhodnout predem. Vety, pripadne tabulka
    jako dvojice hlavicky a radku."""
    if len(outcome.choices) < 2 or (len(outcome.possible) < 2 and not outcome.tied()):
        return
    if outcome.tied():
        yield "Na volbě nezáleží, výsledek je vždy stejný."
        return
    if decision is None:
        yield "Nejlepší volbu nejde určit ve všech situacích. Chybí v nich úplné a srovnatelné výsledky."
        return
    chosen, groups = decision
    axes = [outcome.axes(True)[i] for i in chosen]

    def best(columns):
        return " nebo ".join(quoted(outcome.choice(column)) for column in columns)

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
        if len(groups) > SITUATIONS:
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
    def table(head, rows, line="---:"):
        lines = [head, ["---", *(line for _ in head[1:])], *rows]
        return "\n".join("| " + " | ".join(cell.replace("|", "\\|") for cell in line) + " |" for line in lines)

    def amount(row, column):
        text = cell_text(outcome, row, column, False)
        return f"**{text}**" if outcome.top(row, column) else text

    several, purpose = len(outcome.choices) > 1, purpose_text(outcome)
    if len(outcome.situations) == 1 or not several:
        head = ["Volba" if several else "Situace", purpose, "Proti základu"]
        rows = [[name, amount(*key), delta] for key, name, delta in outcome.listing()]
    else:
        head = ["Situace", *map(outcome.choice, outcome.choices)]
        rows = [[outcome.situation(row), *(amount(row, column) for column in outcome.choices)] for row in outcome.situations]
        if outcome.loss:
            rows.append([LOSS, *(display(outcome.loss.get(column)) for column in outcome.choices)])
    decision = outcome.decision()
    best = " Tučně je nejlepší volba." if any(outcome.top(*key) for key in outcome.grid) else ""
    yield from (f"## {outcome.matrix.name}", f"Základ je {quoted(outcome.matrix.base.name)}. {purpose} v Kč.{best}", table(head, rows))
    yield from (part if isinstance(part, str) else table(*part, line="---") for part in findings(outcome, decision))
    if rows := list(effects(outcome)):
        yield table(EFFECTS, rows)
    lines = [" · ".join(filter(None, ("Nelze", *entry))) for entry in outcome.rejected()]
    if lines := [*lines, *([UNEVEN] if outcome.uneven else []), *notes(outcome)]:
        yield "\n".join("- " + line for line in lines)
    if headers := outcome.headers(decision):
        yield "Pro další práci s kombinací vložte do scénáře:"
        yield "\n".join(["```berne", *map(safe, "\n".join(headers).splitlines()), "```"])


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
    label = PURPOSES[outcome.purpose][1]
    return label[0].upper() + label[1:]


def overview(term, outcome, year, detail):
    """Tabulka, z ceho volba vychazi, nepripustne kombinace a hlavicka pro navrat do scenare."""
    matrix = outcome.matrix
    heading = [matrix.name, str(year), outcome.subject, purpose_text(outcome), "v Kč"]
    decision = outcome.decision()
    blocks = [term.line("  ·  ".join(filter(None, heading)), "bold") + "\n" + term.pair("Základ", matrix.base.name, "dim")]
    large = len(outcome.situations) > SITUATIONS and len(outcome.choices) > 1 and not detail
    if large:
        blocks.append(risks(term, outcome))
        blocks.append(term.line(f"Všech {len(outcome.situations)} situací vypíše --detail.", "dim"))
    else:
        blocks.append(grid(term, outcome))
        # Seznam pro uzky terminal hvezdicky nema.
        if " *" in blocks[-1]:
            blocks.append(term.line("* nejlepší výsledek" + (" v dané situaci" if len(outcome.situations) > 1 else ""), "dim"))
    blocks.append(advice(term, outcome, decision))
    if (rows := list(effects(outcome))) and (len(rows) <= SITUATIONS or detail):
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
    groups = {}
    for record in result["varianty"]:
        for note in conditions(record):
            groups.setdefault(note, []).append((record["nazev"], None))
    blocks.extend(term.pair(outcome.owners(entries), note, "warn") for note, entries in groups.items())
    blocks.append(term.line(correction_status(result) + ("" if detail else "  ·  Rozpis přes --detail"), "dim"))
    return "\n\n".join(filter(None, blocks))


def linked(term, outcome, result, detail):
    import scenario_views as views
    term = term or Terminal(150, False)
    blocks = [*overview(term, outcome, result["rok"], detail), views.notices(term, result["kontrola"], outcome.owners)]
    if not detail:
        blocks.append(term.line("Další částky, změny a převody zobrazí --detail.", "dim"))
    return "\n\n".join(filter(None, blocks))
