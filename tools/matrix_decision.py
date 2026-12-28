"""Porovnani hotovych vysledku pruzkumu. Radek je situace, sloupec je volba."""

from decimal import Decimal
from itertools import combinations
from typing import NamedTuple, Optional, Union

# U dani, pojistneho a doplatku je lepsi nizsi castka.
GAINS = ("tok", "vyplaty", "vysledek")


class Decision(NamedTuple):
    """Cisla rozhodujicich okolnosti a nejlepsi volby spolecne vsem situacim se stejnou odpovedi."""

    axes: list
    groups: dict


def gain(purpose, value, base):
    """O kolik je vysledek lepsi nez jiny."""
    return value - base if purpose in GAINS else base - value


def rank(rows, choices, purpose):
    """Nepripustne kombinace v radku chybeji. Pripustna kombinace bez hodnoty brani porovnani celeho radku."""
    optimum = max if purpose in GAINS else min
    possible, best, loss = [], {}, {}
    targets = {}
    for row, values in rows.items():
        if not values:
            continue
        possible.append(row)
        if None in values.values():
            continue
        top = optimum(values.values())
        targets[row] = top
        best[row] = [column for column in choices if values.get(column) == top]

    # Nejvetsi ztratu volby lze vycislit, jen kdyz ji lze porovnat s nejlepsi v kazde mozne situaci.
    if len(best) == len(possible):
        for column in choices:
            if all(column in rows[row] for row in possible):
                loss[column] = max(gain(purpose, targets[row], rows[row][column]) for row in possible)
    return possible, best, loss


def shared_choices(best, chosen):
    """Prunik nejlepsich voleb zachova poradi, ve kterem je uvadi scenar."""
    groups = {}
    for row, winners in best.items():
        key = tuple(row[i] for i in chosen)
        if key in groups:
            groups[key] = [column for column in groups[key] if column in winners]
        else:
            groups[key] = list(winners)
    return groups


def decide(choices, possible, best):
    """Nejmensi vyber okolnosti, podle kterych jde urcit nejlepsi volbu."""
    if len(choices) < 2 or not best or len(best) < len(possible):
        return None
    common = shared_choices(best, ())
    if common[()]:
        return Decision([], common)
    # Okolnost, bez ktere to nejde, patri do kazdeho vyberu.
    axes = range(len(possible[0]))
    needed = [i for i in axes if not all(shared_choices(best, [j for j in axes if j != i]).values())]
    others = [i for i in axes if i not in needed]
    for count in range(len(others) + 1):
        for more in combinations(others, count):
            chosen = sorted((*needed, *more))
            groups = shared_choices(best, chosen)
            if all(groups.values()):
                return Decision(chosen, groups)


def shortlist(choices, best, loss, limit, keep):
    """Volby s nejmensi moznou ztratou a z kazde situace aspon jedna nejlepsi. Pri shode rozhoduje poradi."""
    if len(choices) <= limit:
        return choices
    ranked = sorted(choices, key=lambda column: (column not in loss, loss.get(column, 0)))
    position = {column: n for n, column in enumerate(ranked)}
    chosen = {*ranked[:keep], *(min(columns, key=position.get) for columns in best.values())}
    return [column for column in ranked if column in chosen]


class Bound(NamedTuple):
    value: Union[int, Decimal]
    together: list


class Contribution(NamedTuple):
    name: str
    against: str
    alone: Optional[Union[int, Decimal]]
    least: Optional[Bound]
    most: Optional[Bound]


def differences(values, start, index, count):
    """Pro kazdou moznost zmenime jen jeji osu. Ostatni odpovedi zustanou stejne."""
    changes = [{} for _ in range(count)]
    for picks, value in values.items():
        option = picks[index]
        if option is None or option == start[index] or value is None:
            continue
        rest = (*picks[:index], start[index], *picks[index + 1:])
        before = values.get(rest)
        if before is not None:
            changes[option][rest] = value - before
    return changes


def bounds(matrix, start, changes):
    """Pri shode uvedeme situaci s nejmene dalsimi zmenami, pak prvni podle poradi ve scenari."""
    if not changes:
        return None, None
    simple = sorted(changes, key=lambda rest: sum(i != j for i, j in zip(rest, start)))

    def bound(rest):
        together = [matrix.option_text(axis, i) for axis, i, j in zip(matrix.axes, rest, start) if i != j]
        return Bound(changes[rest], together)

    return bound(min(simple, key=changes.get)), bound(max(simple, key=changes.get))


def contributions(matrix, values):
    """Prinos kazde moznosti samostatne a s jinymi zmenami. Pole porovnavame s jeho prvni hodnotou."""
    if len(matrix.axes) < 2:
        return
    start = tuple(0 if axis.path else None for axis in matrix.axes)
    for k, axis in enumerate(matrix.axes):
        options = differences(values, start, k, len(axis.options))
        for option, changes in enumerate(options):
            if not changes:
                continue
            alone = changes.pop(start, None)
            least, most = bounds(matrix, start, changes)
            against = matrix.option_text(axis, 0) if axis.path else ""
            yield Contribution(matrix.option_text(axis, option), against, alone, least, most)
