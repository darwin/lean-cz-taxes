"""Pruzkum v HTML zprave. Tabulka i prepinace jsou v souboru hotove, skript jen prepina vybranou kombinaci."""

from html import escape
import re

from matrix_report import LONG, LOSS, UNEVEN, amount_text, findings, notes, purpose_text
from model_cli import money_json
from presentation import display, signed, unbroken
from scenario_matrix import joined
from terminal import DOT

# Vic moznosti jedne otazky uz se vedle sebe nevejde, proto z nich bude rozbalovaci seznam.
BUTTONS = 6
# Vic sloupcu s nazvy voleb uz je tesnych, tabulku pak otocime, pokud je situaci min.
COLUMNS = 5


def breakable(text):
    """Castka i s rovnitkem zustane na jednom radku, cestu k poli smi prohlizec zalomit za teckou."""
    return "<wbr>".join(map(escape, DOT.split(re.sub(r"(?<==) ", "\u00a0", unbroken(text)))))


def key(picks):
    """Oznaceni kombinace spolecne pro tabulku, prepinace i skript."""
    return ",".join("" if i is None else str(i) for i in picks)


def question(outcome, k, axis, alone):
    """Jedina moznost je zaskrtavaci pole, vic moznosti prepinac. `alone` je jedina volba pruzkumu, bez ni plati zaklad."""
    matrix = outcome.matrix
    path = matrix.path_text(axis) if axis.path else ""
    options = [(i, matrix.answer(axis, i)) for i in range(len(axis.options))]
    if not path:
        if len(options) == 1 and not alone:
            return f'<label><input type="checkbox" data-axis="{k}" value="0">{escape(options[0][1])}</label>'
        options.insert(0, ("", matrix.base.name if alone else "nic z toho" if axis.situation else "beze změny"))
    caption = f"<span>{breakable(path)}</span>" if path else ""
    if len(options) > BUTTONS:
        rows = "".join(f'<option value="{i}">{escape(text)}</option>' for i, text in options)
        return f'<label class="list">{caption}<select data-axis="{k}">{rows}</select></label>'
    name = escape(path or " nebo ".join(text for _, text in options))
    rows = "".join(f'<label><input type="radio" name="axis-{k}" data-axis="{k}" value="{i}">{escape(text)}</label>' for i, text in options)
    return f'<div role="radiogroup" aria-label="{name}">{caption}{rows}</div>'


def switches(outcome, plans):
    """Prepinace vsech otazek. `plans` jsou zaznamy zpravy, ktere ke kombinaci patri. Bez skriptu zustanou skryte."""
    cells = {}
    for cell in outcome.matrix.cells:
        note, value = outcome.verdict(cell), outcome.value(cell)
        cells[key(cell.picks)] = entry = dict(plans=plans(cell), note=unbroken(note))
        if outcome.subject and value is not None:
            # Karty s castkami subjektu jsou v propojenem planu az pod tabulkou.
            entry["amount"] = unbroken(f"{amount_text(outcome)} {display(value)} Kč")
        if not cell.issues and outcome.fresh([cell]):
            entry["header"] = outcome.matrix.header(cell)
    groups = []
    for situation, title in ((True, "Co nastane"), (False, "Co zvolíte")):
        axes = [(k, axis) for k, axis in enumerate(outcome.matrix.axes) if axis.situation == situation]
        if axes:
            parts = "".join(question(outcome, k, axis, not situation and len(axes) == 1) for k, axis in axes)
            groups.append(f'<div class="question" role="group" aria-label="{title}"><b>{title}</b><div>{parts}</div></div>')
    return (f'<div id="switches" data-cells="{escape(money_json(cells))}" hidden>{"".join(groups)}'
            '<p id="verdict" role="status"></p></div>')


def cell_html(outcome, row, column, link):
    cell = outcome.grid.get((row, column))
    if cell is None:
        return "<td>—</td>"
    text = "nelze" if cell.issues else display(outcome.value(cell))
    href = link(cell)
    content = f'<a href="{href}">{text}</a>' if href else text
    return f'<td data-cell="{key(cell.picks)}"{" class=best" if outcome.top(row, column) else ""}>{content}</td>'


def table(names, titles, rows, foot="", kind="", group=None):
    """Sloupce `names` popisuji radek, `titles` jsou udaje. `group` je spolecny nadpis prvnich udaju a jejich pocet."""
    def heads(texts, attributes=""):
        return "".join(f'<th scope="col"{attributes}>{breakable(text)}</th>' for text in texts)

    if group:
        text, count = group
        span = ' rowspan="2"'
        head = (f'{heads(names, " class=name" + span)}<th scope="colgroup" colspan="{count}">{breakable(text)}</th>'
                f'{heads(titles[count:], span)}</tr><tr>{heads(titles[:count])}')
    else:
        head = heads(names, " class=name") + heads(titles)
    body = "".join("<tr>" + "".join(f'<th scope="row">{breakable(name)}</th>' for name in found) + "".join(cells) + "</tr>"
                   for found, cells in rows)
    if len(names) > 1:
        kind += " fields"
    return f'<div class="grid"><table class="matrix{kind}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody>{foot}</table></div>'


def losses(outcome):
    """Nejvetsi ztrata kazde volby. Nejmene riskantni je zvyraznena, pokud na volbe zalezi."""
    safest = [] if outcome.tied() else [column for column, loss in outcome.loss.items() if loss == min(outcome.loss.values())]
    return {column: f'<td{" class=best" if column in safest else ""}>{display(outcome.loss.get(column))}</td>'
            for column in outcome.choices} if outcome.loss else {}


def grid(outcome, link, choices):
    """Stejne rozvrzeni jako v terminalu. Volby patri do radku i tehdy, kdyz jich je mnoho a situaci malo."""
    names = outcome.heads(len(outcome.choices) == 1)
    if len(outcome.situations) == 1 or len(outcome.choices) == 1:
        rows = [(found, [cell_html(outcome, *place, link), f"<td>{delta}</td>"]) for place, found, delta in outcome.listing(choices)]
        return table(names, [amount_text(outcome), "Proti základu"], rows)
    turned = len(names) > 1 or len(choices) > max(COLUMNS, len(outcome.situations))
    plan, risk = outcome.layout(turned, choices), losses(outcome)
    rows = [(found, [cell_html(outcome, *place, link) for place in places]) for found, places in plan.rows]
    titles, foot = plan.titles, ""
    if risk and turned:
        titles, rows = [*titles, LOSS], [(found, [*cells, risk[column]]) for (found, cells), column in zip(rows, choices)]
    elif risk:
        foot = (f'<tfoot><tr><th scope="row" colspan="{len(plan.heads)}">{LOSS}</th>'
                f'{"".join(risk[column] for column in choices)}</tr></tfoot>')
    return table(plan.heads, titles, rows, foot, group=(plan.group, len(plan.titles)) if plan.group else None)


def effects(outcome):
    """Kolik ktera zmena prida sama a mezi cim se to pohybuje s ostatnimi. Pod krajni castkou stoji, kdy nastane."""
    rows = []
    for item in outcome.contributions():
        cells = [f"<td>{signed(item.alone)}</td>"]
        for found in (item.least, item.most):
            when = f"<small>{breakable(joined(found.together))}</small>" if found and item.least.value != item.most.value else ""
            cells.append(f"<td>{signed(found.value) if found else '—'}{when}</td>")
        rows.append(([item.name], cells))
    return (f'<section id="effects" class="survey"><h2>Kolik která změna přidá <small>{escape(amount_text(outcome))} v Kč</small></h2>'
            f'{table(["Změna"], ["Sama", "S ostatními nejméně", "S ostatními nejvíc"], rows)}</section>') if rows else ""


def results(outcome, link, subject=""):
    """Tabulka vsech kombinaci a zavery z ni. `link` vede bez skriptu na rozpis kombinace. Dlouha tabulka je sbalena
    a nahradi ji nejlepsi volby."""
    best = any(outcome.top(*place) for place in outcome.grid)
    choices, whole = outcome.shortlist(), grid(outcome, link, outcome.choices)
    large, short = len(outcome.situations) > LONG, len(choices) < len(outcome.choices)
    hint = "Tučně je nejlepší volba" + (" v každé situaci" if len(outcome.situations) > 1 else "") if best else ""
    unit = " · ".join(filter(None, [subject, purpose_text(outcome) + " v Kč"]))
    title = "Nejlepší volby" if short else "Všechny kombinace"
    parts = [f'<div class="heading"><h2>{title} <small>{escape(unit)}</small></h2><small>{hint}</small></div>']
    if short and not large:
        parts.append(grid(outcome, link, choices))
    elif large and (risk := losses(outcome)):
        parts.append(table(outcome.heads(False), [LOSS], [(outcome.entries(column, False), [risk[column]]) for column in choices]))
    if cut := [f"{display(len(found))} {name}" for found, name, less in (
            (outcome.situations, "situací", large), (outcome.choices, "voleb", short)) if less]:
        whole = f"<details><summary>Všech {' a '.join(cut)}</summary>{whole}</details>"
    parts.append(whole)
    for part in findings(outcome, outcome.decision()):
        parts.append(f"<p>{breakable(part)}</p>" if isinstance(part, str) else
                     table(part[0][:1], part[0][1:], [([name], [f"<td>{breakable(text)}</td>" for text in rest]) for name, *rest in part[1]],
                           kind=" text"))
    refused = [unbroken(" · ".join(filter(None, entry))) for entry in outcome.groups.rejected()]
    if outcome.uneven:
        refused.append(UNEVEN)
    if refused:
        parts.append(f'<div class="refused"><b>Nejde spočítat</b><ul>{"".join(f"<li>{escape(text)}</li>" for text in refused)}</ul></div>')
    parts.extend(f"<p><small>{escape(note)}</small></p>" for note in notes(outcome))
    parts.append('<details id="paste" hidden><summary>Vložit vybranou kombinaci do scénáře</summary><pre></pre></details>')
    return f'<section id="survey" class="survey">{"".join(parts)}</section>'
