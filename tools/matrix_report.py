"""Srovnani vsech kombinaci pruzkumu. Vysledky spocital model, tady je jen porovname podle situaci a voleb."""

from itertools import combinations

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
        self.compare()

    def rate(self, sections, control):
        """Vysledek kombinace, u dvou spolupracujicich osob jejich soucet. Neuplny nebo nesrovnatelny zustane prazdny."""
        items = {}
        for i, item in enumerate(control["polozky"]):
            if item.get("subjekt") == self.subject:
                self.purpose = item.get("ucel", control["ucel"])
                items.setdefault(sections[item["oddil"]].name, []).append((i, item["hodnota"]))
        blocked = {n["index"] for n in control["upozorneni"] if n["druh"] != "predpoklad" and n["id"] != "osoby.spoluprace"}
        persons = {len(rows) for rows in items.values()}
        self.uneven, self.joint = len(persons) > 1, persons == {2}
        self.values = {name: sum(value for _, value in rows) for name, rows in items.items()
                       if not self.uneven and not any(i in blocked or value is None for i, value in rows)}

    def part(self, cell, situation):
        return tuple(i for axis, i in zip(self.matrix.axes, cell.picks) if axis.situation == situation)

    def name(self, cell):
        return cell.section.name if cell.section else self.matrix.base.name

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

    def choice(self, picks):
        return " + ".join(self.labels(picks, self.axes(False))) or self.matrix.base.name

    def describe(self, cells):
        """Nejkratsi popis skupiny kombinaci. Zustane jen to, bez ceho by popisu vyhovela i kombinace mimo skupinu."""
        found, rest = [], list(cells)
        group = {cell.picks for cell in rest}

        def matching(pattern):
            return [cell for cell in self.matrix.cells if all(cell.picks[i] == pick for i, pick in pattern.items())]

        while rest:
            pattern = dict(enumerate(rest[0].picks))
            for i in sorted(pattern, key=lambda i: rest[0].picks[i] is not None):
                shorter = {k: pick for k, pick in pattern.items() if k != i}
                if all(cell.picks in group for cell in matching(shorter)):
                    pattern = shorter
            same = matching(pattern)
            found.append(self.pattern(pattern, same))
            covered = {cell.picks for cell in same}
            rest = [cell for cell in rest if cell.picks not in covered]
        return "; ".join(found[:HEADERS]) + (f" a dalších {len(found) - HEADERS}" if len(found) > HEADERS else "")

    def pattern(self, pattern, cells):
        if not pattern:
            return "všechny kombinace"
        if len(cells) == 1 and not cells[0].section:
            return self.matrix.base.name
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

    def rejected(self):
        """Duvody nepripustnych kombinaci, kazdy jednou."""
        groups = {}
        for cell in self.matrix.cells:
            for issue in cell.issues:
                groups.setdefault((issue.get("pole", ""), issue["zprava"]), []).append(cell)
        return [(self.describe(cells), field, message) for (field, message), cells in groups.items()]

    def headers(self, decision):
        """Kombinace, ktere stoji za dalsi rozbor. Nejlepsi volba v nejjednodussi situaci kazdeho rozhodnuti, jinak ta posledni."""
        if len(self.choices) > 1:
            chosen = decision[0] if decision else range(len(self.axes(True)))
            simplest = {}
            for row in self.best:
                simplest.setdefault(tuple(row[i] for i in chosen), row)
            cells = [self.grid[row, self.best[row][0]] for row in simplest.values()]
            last = [self.grid[row, self.best[row][0]] for row in list(self.best)[-1:]]
        else:
            cells, last = [], [cell for cell in self.matrix.cells if self.value(cell) is not None][-1:]
        fresh = self.fresh(cells) or self.fresh(last)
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
                entry["chyba"] = " ".join(": ".join(filter(None, (issue.get("pole"), issue["zprava"]))) for issue in cell.issues)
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
        return result


def cell_text(outcome, row, column, starred):
    """Hvezdicka je vedle barvy videt i v ulozenem textu. Ostatni castky v tomtez sloupci pod ni zustanou zarovnane."""
    cell = outcome.grid.get((row, column))
    if cell is None:
        return "—"
    if cell.issues:
        return "nelze"
    text = display(outcome.value(cell))
    return text + (" *" if column in outcome.best.get(row, ()) else "  ") if starred else text


def grid(term, outcome):
    """Situace v radcich a volby ve sloupcich, na uzkem terminalu naopak. Bez voleb a bez okolnosti prosty seznam."""
    label, situations, choices = purpose_text(outcome), outcome.situations, outcome.choices
    if len(situations) == 1 or len(choices) == 1:
        base = outcome.values.get(outcome.matrix.base.name)
        starred = len(choices) > 1 and bool(outcome.best) and not outcome.tied()
        rows, styles = [], {}
        for key, cell in outcome.grid.items():
            value = outcome.value(cell)
            if starred and key[1] in outcome.best.get(key[0], ()):
                styles[len(rows), 1] = "ok"
            rows.append([outcome.choice(key[1]) if len(choices) > 1 else outcome.situation(key[0]),
                         cell_text(outcome, *key, starred),
                         signed(value - base) if value is not None and base is not None and cell.section else "—"])
        return term.table(["Volba" if len(choices) > 1 else "Situace", label, "Proti základu"], rows, right=(1, 2), styles=styles)

    best = {(row, column) for row, columns in outcome.best.items() for column in columns} if not outcome.tied() else set()
    starred = {column for _, column in best}
    texts = {(row, column): cell_text(outcome, row, column, column in starred) for row in situations for column in choices}
    losses = {column: display(outcome.loss.get(column)) for column in choices}
    title = "Nejvyšší možná ztráta"

    def upright(narrow):
        rows = [[outcome.situation(row), *(texts[row, column] for column in choices)] for row in situations]
        if outcome.loss:
            rows.append([title, *(losses[column] + ("  " if column in starred else "") for column in choices)])
        styles = {(r, c): "ok" for r, row in enumerate(situations) for c, column in enumerate(choices, 1) if (row, column) in best}
        return term.table(["Situace", *map(outcome.choice, choices)], rows, right=range(1, len(choices) + 1), total=bool(outcome.loss),
                          styles=styles, folded=True, narrow=narrow)

    def turned():
        last = [title] if outcome.loss else []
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
    return term.table(["Volba", "Nejvyšší možná ztráta"], [[outcome.choice(column), display(outcome.loss.get(column))]
                                                          for column in outcome.choices], right=(1,))


def advice(term, outcome, decision):
    """Na cem nejlepsi volba zavisi a ktera volba nejmene riskuje, kdyz se musite rozhodnout predem."""
    if len(outcome.choices) < 2:
        return ""
    if outcome.tied():
        return term.line("Na volbě nezáleží, výsledek je vždy stejný.")
    if len(outcome.possible) < 2:
        return ""
    if decision is None:
        return term.line("Nejlepší volbu nejde určit ve všech situacích. Chybí v nich úplné a srovnatelné výsledky.", "warn")
    chosen, groups = decision
    axes = [outcome.axes(True)[i] for i in chosen]

    def best(columns):
        return " nebo ".join(quoted(outcome.choice(column)) for column in columns)

    if not chosen:
        return term.line(f"Ve všech situacích vychází nejlépe {best(groups[()])}.", "ok")
    if len(axes) == 1 and not axes[0].path and len(axes[0].options) == 1:
        blocks = [term.line(f"Nejlepší volba závisí jen na tom, jestli nastane {quoted(axes[0].options[0])}. "
                            f"Pokud ano, vychází nejlépe {best(groups[(0,)])}. Pokud ne, {best(groups[(None,)])}.")]
    elif len(groups) == len(outcome.possible):
        blocks = [term.line("Nejlepší volba závisí na všech okolnostech.")]
    else:
        names = [outcome.matrix.path_text(axis) if axis.path else " nebo ".join(axis.options) for axis in axes]
        rows = [[*("ne" if i is None else outcome.matrix.option_text(axis, i) for axis, i in zip(axes, key)), best(columns)]
                for key, columns in groups.items()]
        blocks = [term.line("Nejlepší volba závisí jen na těchto okolnostech."), term.table([*names, "Nejlepší volba"], rows, folded=True)]
    if outcome.loss:
        safest = min(outcome.loss, key=outcome.loss.get)
        blocks.append(term.line(f"Když se musíte rozhodnout předem, nejméně riskujete s volbou {quoted(outcome.choice(safest))}. "
                                f"Proti nejlepší volbě v dané situaci můžete ztratit nejvýš {display(outcome.loss[safest])} Kč."))
    return "\n".join(blocks)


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
    if outcome.joint:
        blocks.append(term.line("Částky jsou součtem za obě spolupracující osoby.", "dim"))
    if outcome.uneven:
        blocks.append(term.pair("Omezení", "Některé kombinace počítají dvě spolupracující osoby, jiné jen jednu. "
                                "Pro srovnání použijte domácnost v propojeném plánu.", "warn"))
    lines = refusals(term, outcome)
    lines.extend(term.line(f"{quoted(name)} vychází z variant{'y' if len(needed) == 1 else ''} {listed(needed)}, zkouší se proto jen "
                           f"s {'ní' if len(needed) == 1 else 'nimi'}.", "dim") for name, needed in matrix.dependent())
    blocks.append("\n".join(lines))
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
