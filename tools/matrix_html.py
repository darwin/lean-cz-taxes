"""Pruzkum celych variant v HTML zprave. Tabulka i prepinace jsou v souboru hotove, skript jen prepina vybranou kombinaci."""

from html import escape

from matrix_report import LOSS, SITUATIONS, UNEVEN, findings, notes, purpose_text
from model_cli import money_json
from presentation import display, signed, unbroken

# Vic moznosti jedne otazky uz se vedle sebe nevejde, proto z nich bude rozbalovaci seznam.
BUTTONS = 6
# Vic sloupcu s nazvy voleb uz je tesnych, tabulku pak otocime, pokud je situaci min.
COLUMNS = 5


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
    caption = f"<span>{escape(path)}</span>" if path else ""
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
        cells[key(cell.picks)] = entry = dict(plans=plans(cell), note=unbroken(outcome.verdict(cell)))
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


def table(head, rows, foot="", kind=""):
    titles = "".join(f'<th scope="col">{escape(title)}</th>' for title in head)
    body = "".join(f'<tr><th scope="row">{escape(name)}</th>{"".join(cells)}</tr>' for name, cells in rows)
    return f'<div class="grid"><table class="matrix{kind}"><thead><tr>{titles}</tr></thead><tbody>{body}</tbody>{foot}</table></div>'


def losses(outcome):
    """Nejvetsi ztrata kazde volby. Nejmene riskantni je zvyraznena, pokud na volbe zalezi."""
    safest = [] if outcome.tied() else [column for column, loss in outcome.loss.items() if loss == min(outcome.loss.values())]
    return {column: f'<td{" class=best" if column in safest else ""}>{display(outcome.loss.get(column))}</td>'
            for column in outcome.choices} if outcome.loss else {}


def grid(outcome, link):
    """Situace v radcich a volby ve sloupcich. Tabulku s mnoha volbami a malo situacemi otocime."""
    situations, choices = outcome.situations, outcome.choices
    if len(situations) == 1 or len(choices) == 1:
        rows = [(name, [cell_html(outcome, *place, link), f"<td>{delta}</td>"]) for place, name, delta in outcome.listing()]
        return table(["Volba" if len(choices) > 1 else "Situace", purpose_text(outcome), "Proti základu"], rows)
    risk = losses(outcome)
    if len(choices) > max(COLUMNS, len(situations)):
        rows = [(outcome.choice(column), [*(cell_html(outcome, row, column, link) for row in situations), *([risk[column]] if risk else [])])
                for column in choices]
        return table(["Volba", *map(outcome.situation, situations), *([LOSS] if risk else [])], rows)
    rows = [(outcome.situation(row), [cell_html(outcome, row, column, link) for column in choices]) for row in situations]
    foot = f'<tfoot><tr><th scope="row">{LOSS}</th>{"".join(risk.values())}</tr></tfoot>' if risk else ""
    return table(["Situace", *map(outcome.choice, choices)], rows, foot)


def effects(outcome):
    """Kolik ktera zmena prida sama a mezi cim se to pohybuje s ostatnimi. Pod krajni castkou stoji, kdy nastane."""
    rows = []
    for item in outcome.contributions():
        cells = [f"<td>{signed(item.alone)}</td>"]
        for found in (item.least, item.most):
            when = f"<small>{escape(' + '.join(found[1]))}</small>" if found and item.least[0] != item.most[0] else ""
            cells.append(f"<td>{signed(found[0]) if found else '—'}{when}</td>")
        rows.append((item.name, cells))
    return (f'<section id="effects" class="survey"><h2>Kolik která změna přidá <small>{escape(purpose_text(outcome))} v Kč</small></h2>'
            f'{table(["Změna", "Sama", "S ostatními nejméně", "S ostatními nejvíc"], rows)}</section>') if rows else ""


def results(outcome, link, subject=""):
    """Tabulka vsech kombinaci a zavery z ni. `link` vede bez skriptu na rozpis kombinace."""
    best = any(outcome.top(*place) for place in outcome.grid)
    hint = "Tučně je nejlepší volba" + (" v každé situaci" if len(outcome.situations) > 1 else "") if best else ""
    unit = " · ".join(filter(None, [subject, purpose_text(outcome) + " v Kč"]))
    parts = [f'<div class="heading"><h2>Všechny kombinace <small>{escape(unit)}</small></h2><small>{hint}</small></div>']
    rows = grid(outcome, link)
    if len(outcome.situations) > SITUATIONS:
        rows = f"<details><summary>Všech {len(outcome.situations)} situací</summary>{rows}</details>"
        if risk := losses(outcome):
            parts.append(table(["Volba", LOSS], [(outcome.choice(column), [cell]) for column, cell in risk.items()]))
    parts.append(rows)
    for part in findings(outcome, outcome.decision()):
        parts.append(f"<p>{escape(unbroken(part))}</p>" if isinstance(part, str) else
                     table(part[0], [(name, [f"<td>{escape(text)}</td>" for text in rest]) for name, *rest in part[1]], kind=" text"))
    refused = [unbroken(" · ".join(filter(None, entry))) for entry in outcome.rejected()]
    if outcome.uneven:
        refused.append(UNEVEN)
    if refused:
        parts.append(f'<div class="refused"><b>Nejde spočítat</b><ul>{"".join(f"<li>{escape(text)}</li>" for text in refused)}</ul></div>')
    parts.extend(f"<p><small>{escape(note)}</small></p>" for note in notes(outcome))
    parts.append('<details id="paste" hidden><summary>Vložit vybranou kombinaci do scénáře</summary><pre></pre></details>')
    return f'<section id="survey" class="survey">{"".join(parts)}</section>'
