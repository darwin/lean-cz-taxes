"""Srovnani vsech kombinaci pruzkumu. Vysledky spocital model, tady je jen porovname podle situaci a voleb."""

from linked_review import PURPOSES
import matrix_decision
from matrix_groups import either, listed, quoted
from matrix_table import LONG, cell_amount, layout, listing, omitted
from presentation import capitalized, correction_status, display, signed
from review import beside_amount
from scenario_matrix import joined
from terminal import Terminal, safe


def change(matrix, parts):
    """Cim se jina volba lisi od vybrane. Varianta, ktera v ni neni, ma pred sebou bez."""
    present = [matrix.option_text(axis, i) for axis, _, i in parts if i is not None]
    absent = [axis.options[old] for axis, old, i in parts if i is None]
    return " ".join(filter(None, [joined(present), "bez " + " a ".join(absent) if absent else ""]))


def alternatives(outcome, column, winners):
    """U vice poli staci nejblizsi volby a to, cim se od vybrane lisi."""
    labels = outcome.choice_labels
    others = [other for other in winners if other != column]
    if len(labels.axes) <= 1 or not any(axis.path for axis in labels.axes):
        return quoted(labels.text(column)), [labels.text(other) for other in others]
    changes = [[(axis, old, i) for axis, old, i in zip(labels.axes, column, other) if i != old] for other in others]
    closest = min(map(len, changes), default=0)
    return "Tato volba", [change(outcome.matrix, parts) for parts in changes if len(parts) == closest]


def verdict(outcome, cell):
    """Jak si volba vede proti ostatnim v teze situaci."""
    if cell.issues:
        return "Tuto kombinaci nejde spočítat."
    row, column = outcome.part(cell, True), outcome.part(cell, False)
    if len(outcome.choices) < 2 or row not in outcome.best:
        return ""
    place = " v této situaci" if len(outcome.situations) > 1 else ""
    winners = outcome.best[row]
    name, found = alternatives(outcome, column, winners)
    others = either(map(quoted, found))
    if column in winners:
        return f"{name} vychází{place} nejlépe" + (f", stejně jako {others}." if others else ".")
    gap = matrix_decision.gain(outcome.purpose, outcome.value(outcome.grid[row, winners[0]]), outcome.value(cell))
    return f"O {display(gap)} Kč lépe vychází{place} {others}."


def cell_text(outcome, row, column, starred):
    """Hvezdicka je vedle barvy videt i v ulozenem textu. Ostatni castky v tomtez sloupci pod ni zustanou zarovnane."""
    cell = outcome.grid.get((row, column))
    text = cell_amount(outcome, cell)
    if cell is None or cell.issues:
        return text
    return text + (" *" if outcome.top(row, column) else "  ") if starred else text


def grid(term, outcome, choices):
    """Situace v radcich a volby ve sloupcich, na uzkem terminalu naopak. Volba popsana vic sloupci patri do radku vzdy.
    Bez voleb a bez okolnosti prosty seznam."""
    label, situations = amount_text(outcome), outcome.situations
    best = outcome.highlights
    if single := listing(outcome, choices):
        heads, entries = single
        rows = [[*names, cell_text(outcome, *place, bool(best)), delta] for place, names, delta in entries]
        styles = {(r, len(heads)): "ok" for r, (place, _, _) in enumerate(entries) if place in best}
        return term.table([*heads, label, "Proti základu"], rows, right=(len(heads), len(heads) + 1), styles=styles, folded=True)

    def table(turned, narrow, loss=True):
        plan = layout(outcome, choices, turned=turned)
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
        rows = []
        for row in situations:
            names = outcome.situation_labels.entries(row)
            if row in outcome.best:
                winners = outcome.best[row]
                amount = outcome.value(outcome.grid[row, winners[0]])
                rows.append([*names, either(outcome.winners(winners)), display(amount)])
            else:
                rows.append([*names, "nelze porovnat" if row in outcome.possible else "nelze", "—"])
        heads = [*outcome.situation_labels.heads, "Nejlepší volba", label]
        # Zaznamy se vsemi hodnotami poli by byly delsi nez tabulka, ktera se nevesla. Nejmene riskantni volbu uvedou zavery.
        rest = risks(term, outcome, choices, narrow=(lambda: "") if len(outcome.choice_labels.heads) > 1 else None)
        return "\n\n".join(filter(None, [term.table(heads, rows, right=(len(heads) - 1,)), rest]))

    if len(outcome.choice_labels.heads) > 1 or len(outcome.choices) > LONG:
        return table(True, lambda: table(True, lambda: table(False, summary), loss=False))
    return table(False, lambda: table(True, summary))


def risks(term, outcome, choices, narrow=None):
    """Nejvetsi ztrata kazde volby, kdyz se na sirokou tabulku nedostane."""
    if not outcome.loss:
        return ""
    heads = [*outcome.choice_labels.heads, LOSS]
    rows = [[*outcome.choice_labels.entries(column), display(outcome.loss.get(column))] for column in choices]
    return term.table(heads, rows, right=(len(heads) - 1,), folded=True, narrow=narrow)


def findings(outcome):
    """Na cem nejlepsi volba zavisi a ktera volba nejmene riskuje, kdyz se musite rozhodnout predem. Vety, pripadne tabulka
    jako dvojice hlavicky a radku."""
    if len(outcome.choices) < 2 or not outcome.possible:
        return
    if outcome.tied():
        yield "Na volbě nezáleží, výsledek je vždy stejný."
        return
    if outcome.decision is None:
        yield ("Nejlepší volbu nejde určit ve všech situacích. Chybí v nich úplné a srovnatelné výsledky." if len(outcome.situations) > 1 else
               "Nejlepší volbu nejde určit. Některým kombinacím chybí úplný a srovnatelný výsledek.")
        return
    if len(outcome.possible) < 2:
        return
    chosen, groups = outcome.decision
    axes = [outcome.situation_labels.axes[i] for i in chosen]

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
    if outcome.safest:
        safest = outcome.safest[0]
        yield (f"Když se musíte rozhodnout předem, nejméně riskujete s volbou {quoted(outcome.choice_labels.text(safest))}. "
               f"Proti nejlepší volbě v dané situaci můžete ztratit nejvýš {display(outcome.loss[safest])} Kč.")


def advice(term, outcome):
    """Vety pod sebou, za tabulkou prazdny radek."""
    return "\n".join(term.line(part, "warn" if outcome.decision is None else "") if isinstance(part, str) else term.table(*part, folded=True) + "\n"
                     for part in findings(outcome)).rstrip("\n")


def effects(outcome):
    """Radky prehledu, kolik ktera zmena prida. Rozsah s ostatnimi zmenami je jedine cislo, kdyz je vzdy stejny."""
    for item in outcome.contributions:
        ends = list(dict.fromkeys(signed(bound.value) for bound in (item.least, item.most) if bound))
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
        if single := listing(outcome, choices):
            rows = [[*names, amount(*place), delta] for place, names, delta in single.rows]
            return table([*single.heads, amount_text(outcome), "Proti základu"], rows, len(single.heads))
        turned = len(outcome.choice_labels.heads) > 1 or len(outcome.choices) > LONG
        plan = layout(outcome, choices, turned=turned, grouped=False)
        rows = [[*names, *(amount(*place) for place in places)] for names, places in plan.rows]
        losses, extra = [display(outcome.loss.get(column)) for column in choices], []
        if outcome.loss and turned:
            rows, extra = [[*row, loss] for row, loss in zip(rows, losses)], [LOSS]
        elif outcome.loss:
            rows.append([LOSS, *[""] * (len(plan.heads) - 1), *losses])
        return table([*plan.heads, *plan.titles, *extra], rows, len(plan.heads))

    best = " Tučně je nejlepší volba." if outcome.highlights else ""
    choices = outcome.shortlist()
    count = display(len(outcome.choices))
    whole = [f"### Všech {count} voleb", combinations(outcome.choices)] if len(choices) < len(outcome.choices) else []
    if whole:
        best += f" Tabulka obsahuje jen nejlepší volby, všech {count} najdete na konci oddílu."
    base = quoted(outcome.matrix.base.name) + (f" s výsledkem {display(result)}" if (result := basis(outcome)) is not None else "")
    yield from (f"## {outcome.matrix.name} · {PURPOSES[outcome.purpose][1]}",
                f"Základ je {base}. Částky jsou v Kč.{best}", combinations(choices))
    yield from (part if isinstance(part, str) else table(*part, len(part[0])) for part in findings(outcome))
    if rows := list(effects(outcome)):
        yield table(EFFECTS, rows)
    lines = [" · ".join(filter(None, ("Nelze", *entry))) for entry in outcome.groups.rejected()]
    if lines := [*lines, *([UNEVEN] if outcome.uneven else []), *notes(outcome)]:
        yield "\n".join("- " + line for line in lines)
    if headers := outcome.headers():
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
            for who, field, message in outcome.groups.rejected()]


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
                                     views.notices(term, outcome.notices(control), outcome.groups.owners)]))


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
    if cut := omitted(outcome, large, short):
        blocks.append(term.line(("Tabulka obsahuje jen nejlepší volby. " if short else "") + f"Všech {cut} vypíše --detail.", "dim"))
    blocks.append(advice(term, outcome))
    if (rows := list(effects(outcome))) and (len(rows) <= LONG or detail):
        blocks.append(term.table(EFFECTS, rows, right=(1, 2), folded=True))
    if outcome.uneven:
        blocks.append(term.pair("Omezení", UNEVEN, "warn"))
    blocks.append("\n".join([*refusals(term, outcome), *(term.line(note, "dim") for note in notes(outcome))]))
    if headers := outcome.headers():
        blocks.append(term.line("Pro další práci s kombinací vložte do scénáře", "dim") + "\n" +
                      "\n".join(safe(line) for header in headers for line in header.splitlines()))
    return list(filter(None, blocks))


def annual(term, outcome, result, control, detail):
    import scenario_views as views
    term = term or Terminal(150, False)
    blocks = [*overview(term, outcome, result["rok"], detail), views.notices(term, outcome.notices(control), outcome.groups.owners),
              views.estimate(term, result)]
    blocks.append(term.line(correction_status(result) + ("" if detail else "  ·  Rozpis přes --detail"), "dim"))
    return "\n\n".join(filter(None, blocks))


def linked(term, outcome, result, detail):
    import scenario_views as views
    term = term or Terminal(150, False)
    blocks = [*overview(term, outcome, result["rok"], detail), views.notices(term, outcome.notices(result["kontrola"]), outcome.groups.owners)]
    if not detail:
        blocks.append(term.line("Další částky, změny a převody zobrazí --detail.", "dim"))
    return "\n\n".join(filter(None, blocks))
