"""Cesty k hodnotam scenare a porovnani vstupu pro terminal, JSON i zpravu."""

from collections import Counter
from difflib import SequenceMatcher
from itertools import chain
import re

from model_cli import money_json
from scenario_names import field_path, field_value


def within(path, parent):
    return path == parent or path.startswith(parent + ".")


def related(path, other):
    """Jedna z cest je soucasti druhe."""
    return within(path, other) or within(other, path)


def ancestors(path):
    while "." in path:
        path = path.rpartition(".")[0]
        yield path


def named_rows(labels, rows):
    """ID pojmenovaneho radku je soucasti cesty, ve vypisu ani v rozdilu uz nema vlastni pole."""
    for name, row in zip(labels, rows):
        yield name, {k: v for k, v in row.items() if k != "id"}


def leaves(value, path="", names=None, indexed=()):
    """Seznam je jedna hodnota. Pri vypisu vratime puvodni cesty k pojmenovanym i pomlckovym radkum."""
    if isinstance(value, dict) and value:
        for key, child in value.items():
            yield from leaves(child, f"{path}.{key}" if path else key, names, indexed)
    elif isinstance(value, list) and names and path in names and len(names[path]) == len(value):
        for name, row in named_rows(names[path], value):
            yield from leaves(row, f"{path}.{name}", names, indexed)
    elif isinstance(value, list) and path in indexed:
        for i, row in enumerate(value):
            yield from leaves(row, f"{path}[{i}]", names, indexed)
    else:
        yield path, value


def displayed_fields(value, positions, names=None, subjects=None):
    """Ve snimku jsou mista jen u polozek s poznamkou. Prvni radek ji mit nemusi."""
    indexed = {key[:m.start()] for key in positions for m in re.finditer(r"\[\d+\]", key)}
    for path, leaf in leaves(value, names=names, indexed=indexed):
        yield path, field_path(path, subjects, czech=True), field_value(path, leaf, subjects, czech=True)


def input_changes(before, after, *, skip_name=False):
    """V JSON zustane zmeneny seznam jako celek. Na radky ho rozdeli az vypis."""
    a, b = dict(leaves(before)), dict(leaves(after))
    return [{"pole": key, "pred": a.get(key), "po": b.get(key)}
            for key in sorted(a.keys() | b.keys())
            if not (skip_name and key == "nazev") and a.get(key) != b.get(key)]


def displayed_changes(changes, subjects=None, names=None):
    """Rozdil se pocita na vnitrnich datech. Ceske nazvy dosadime az pri vypisu, ze seznamu ukazeme jen zmenene radky."""
    for change in changes:
        for row in row_changes(change, names):
            path = row["pole"]
            yield dict(pole=field_path(path, subjects, czech=True),
                       pred=field_value(path, row["pred"], subjects, czech=True),
                       po=field_value(path, row["po"], subjects, czech=True))


def row_changes(change, names=None):
    """U seznamu radku staci zmenena pole a pridane nebo odebrane radky. Jinou hodnotu ukazeme celou."""
    path, sides = change["pole"], (change["pred"], change["po"])
    if not all(isinstance(rows, list) and rows and all(isinstance(row, dict) for row in rows) for rows in sides):
        yield change
        return
    for label, before, after in matched_rows(path, *sides, names):
        if before is None or after is None:
            yield dict(pole=path + label, pred=before, po=after)
            continue
        for inner in input_changes(before, after):
            yield from row_changes(dict(inner, pole=f"{path}{label}.{inner['pole']}"), names)


def matched_rows(path, before, after, names):
    """Jmena maji prednost, jen kdyz je zname pro vsechny radky na obou stranach."""
    if names:
        old_names, new_names = (known.get(path, ()) for known in names)
        if len(old_names) == len(before) and len(new_names) == len(after):
            old = dict(named_rows(old_names, before))
            new = dict(named_rows(new_names, after))
            for name in {**old, **new}:
                yield "." + name, old.get(name), new.get(name)
            return
    yield from changed_rows(before, after)


def changed_rows(before, after):
    """Radky beze jmena parujeme podle obsahu. Odebrany radek ma poradi z puvodniho seznamu, ostatni z noveho."""
    texts = [[money_json(row) for row in rows] for rows in (before, after)]
    for kind, i, end, j, stop in SequenceMatcher(None, *texts, autojunk=False).get_opcodes():
        if kind == "equal":
            continue
        pairs = {i + a: j + b for a, b in similar_rows(before[i:end], after[j:stop])}
        for a in range(i, end):
            yield (f"[{pairs[a]}]", before[a], after[pairs[a]]) if a in pairs else (f"[{a}]", before[a], None)
        yield from ((f"[{b}]", None, after[b]) for b in range(j, stop) if b not in pairs.values())


def similar_rows(before, after):
    """Dvojice radku se stejnou aspon polovinou poli. Drzime poradi, shoda ve vzacne hodnote vazi vic nez v bezne."""
    if len(before) * len(after) > 40_000:
        return zip(range(len(before)), range(len(after))) if len(before) == len(after) else ()
    old_rows, new_rows = ([{(key, money_json(value)) for key, value in row.items()} for row in rows]
                          for rows in (before, after))
    seen = Counter(chain(*old_rows, *new_rows))
    table = [[(0, ())] * (len(after) + 1)]
    for i, old in enumerate(old_rows):
        line = [(0, ())]
        for j, new in enumerate(new_rows):
            options = [table[-1][j + 1], line[j]]
            if 2 * len(old & new) >= max(len(old), len(new)):
                score, pairs = table[-1][j]
                options.append((score + sum(1 / seen[field] for field in old & new), (*pairs, (i, j))))
            line.append(max(options, key=lambda option: option[0]))
        table.append(line)
    return table[-1][-1][1]
