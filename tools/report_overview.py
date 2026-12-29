"""Vychozi prehled rocni zpravy, srovnani variant a prepinani kombinaci pruzkumu."""

from collections import defaultdict

import matrix_html
import review
from model_cli import form_notes, money_json
from presentation import (HEADERS, LABELS, amount_label, capitalized, correction_status, correction_value,
                          display, paid_cash, signed)
from report_components import escape
from scenario_names import field_path

COLORS = {"danPoBonusu": "tax", "zdravotni": "health", "duchodove": "pension"}


def composition(amounts, coverage, index, purpose):
    complete = coverage["polozky"][index]["uplne"]
    notes = ""
    if not complete and purpose not in ("tok", "odvody"):
        notes = "".join(f'<p class="small">{escape(n["zprava"])}</p>' for n in coverage["upozorneni"]
                        if n["index"] == index and n["druh"] == "chybi")
    parts = [(COLORS.get(k, "other"), capitalized(name), amounts[k]) for k, name in LABELS.items()
             if k not in ("odvody", "tokPoOdvodech") and amounts[k] is not None]
    positive = complete and all(x >= 0 for _, _, x in parts) and sum(x for _, _, x in parts) == amounts["odvody"]
    segments, legend = [], []
    for color, name, value in parts:
        style = f"background:var(--{color})"
        if positive and value:
            segments.append(f'<span style="{style};flex:{int(value)}"></span>')
        legend.append(f'<div class="metric"><dt><span class="dot" style="{style}"></span>{name}</dt>'
                      f'<dd>{display(value)} Kč</dd></div>')
    total = display(amounts["odvody"]) + " Kč" if complete else "Neúplné"
    bar = f'<div class="stack" aria-hidden="true">{"".join(segments)}</div>' if segments else ""
    amount = "" if purpose == "odvody" else f'<strong>{total}</strong>'
    return (f'<div class="composition"><div class="split"><h2>Složení odvodů</h2>{amount}</div>'
            f'{bar}<dl>{"".join(legend)}</dl>{notes}</div>')


def warnings(control, people):
    """Duvody vynechani jsou viditelne i pri sbalenem seznamu odhadu. U pruzkumu popiseme skupinu kombinaci najednou."""
    lines = []
    skipped = control.get("vynechane", [])
    for entry in skipped:
        reason = review.skipped_reason(entry, lambda issue: f'<code>{escape(field_path(issue["pole"], czech=True))}</code>')
        lines.append(f'<li>Ze srovnání je vynecháno zadání „{escape(entry["nazev"])}“ – {reason}.</li>')
    grouped = defaultdict(list)
    estimates = defaultdict(list)
    for n in control["upozorneni"]:
        if n["id"] == "vstup.odhad":
            estimates[n["index"]].append(field_path(n["pole"], czech=True))
        elif not n["id"].startswith("pausalni."):
            grouped[n["zprava"], n["id"], field_path(n["pole"], czech=True)].append(n["nazev"])
    for (message, code, field), names in grouped.items():
        who = "" if len(names) == len(control["polozky"]) else f"<b>{escape(people.who(names))}</b> · "
        lines.append(f"<li>{who}{escape(message)} <code>{escape(code)} · {escape(field)}</code></li>")
    if estimates:
        entries = [(control["polozky"][i]["nazev"], ", ".join(keys)) for i, keys in estimates.items()]
        if people.outcome:
            groups = defaultdict(list)
            for name, keys in entries:
                groups[keys].append(name)
            entries = [(people.who(names), keys) for keys, names in groups.items()]
        fields = "".join(f"<li>{escape(name)} · {escape(keys)}</li>" for name, keys in entries)
        count = len(estimates)
        unit = "varianta" if count == 1 else "varianty" if count < 5 else "variant"
        lines.append(f'<li><details><summary>Odhadované vstupy ({count} {unit})'
                     f'</summary><ul>{fields}</ul></details></li>')
    if not lines:
        return ""
    limited = not (people.outcome.complete() if people.outcome else control["srovnatelne"]) or skipped
    title = "Omezené srovnání" if limited else "Předpoklady výpočtu"
    return f'<aside class="notice"><b>{title}</b><ul>{"".join(lines)}</ul></aside>'


def flags(labels):
    return "".join(f' <small class="flag" title="{escape(reason)}">{label.lower()}</small>'
                   for label, reason in labels.items())


def comparison(receipt, order, bases, statuses):
    control, records = receipt["kontrola"], receipt["varianty"]
    items, purpose = control["polozky"], control["ucel"]
    target = review.PURPOSES[purpose][0]
    keys = [k for k in ("danPoBonusu", "zdravotni", "duchodove", "odvody")
            if k != target and any(v["castky"][k] is not None for v in records)] + [target]
    origins = set(bases.values())
    common = len(origins) == 1
    hint = ""
    if common:
        origin, = origins
        hint = f'Rozdíl vůči variantě „{escape(items[origin]["nazev"])}“'
    elif origins:
        hint = "Každý rozdíl se vztahuje k uvedené výchozí variantě."
    body = ['<section class="comparison"><div class="split"><h2>Srovnání variant <small>v Kč</small></h2>',
            f'<small>{hint}</small></div><div class="panel"><table><thead><tr><th scope="col">Varianta</th>']
    for k in keys:
        if k != target:
            body.append(f'<th scope="col" class="component">{HEADERS[k]}</th>')
        elif items[order[0]]["srovnatelne"]:
            direction, arrow = ("descending", "↓") if purpose == "tok" else ("ascending", "↑")
            body.append(f'<th scope="col" aria-sort="{direction}">{HEADERS[k]}&nbsp;<span aria-hidden="true">{arrow}</span></th>')
        else:
            body.append(f'<th scope="col">{HEADERS[k]}</th>')
    if bases:
        body.append('<th scope="col">Rozdíl</th>')
    body.append("</tr></thead><tbody>")
    for i in order:
        item = items[i]
        name = escape(item["nazev"])
        tag = flags(statuses[i])
        if not item["srovnatelne"] and "Mimo pořadí" not in statuses[i]:
            tag += ' <small class="flag">mimo pořadí</small>'
        style = ' class="chosen"' if i == order[0] else ""
        body.append(f'<tr data-index="{i}"{style}><th scope="row"><a href="#result-{i}">{name}</a>{tag}</th>')
        for k in keys:
            value = item["hodnota"] if k == target else records[i]["castky"][k]
            if (not item["uplne"] and k == target) or (k == "odvody" and not receipt["pokryti"]["polozky"][i]["uplne"]):
                value = None
            css = "focus" if k == target else "component"
            body.append(f'<td class="{css}">{display(value)}</td>')
        if bases:
            diff = '<small>základ</small>' if i in origins else "—"
            if i in bases:
                base = items[bases[i]]
                diff = signed(item["hodnota"] - base["hodnota"])
                if not common:
                    diff += f'<small>vůči „{escape(base["nazev"])}“</small>'
                if "Odhad" in statuses[bases[i]] and "Odhad" not in statuses[i]:
                    diff += '<small class="flag">rozdíl je odhad</small>'
            body.append(f'<td class="delta">{diff}</td>')
        body.append("</tr>")
    body.append("</tbody></table></div></section>")
    return "".join(body)


def consultation(receipt, bases, hint="<small>Tabulka výše zachová původní rozdíly.</small>"):
    """Pro dvojici a tisk preneseme presna cisla jako retezce, vcetne zapornych sald."""
    def exact(value):
        return str(value) if isinstance(value, int) else format(value, "f")

    control = receipt["kontrola"]
    purpose = control["ucel"]
    plans = []
    for i, (item, record) in enumerate(zip(control["polozky"], receipt["varianty"])):
        alerts = [n for n in control["upozorneni"] if n["index"] == i]
        notes = [*(field_path(n["pole"], czech=True) + " · " + n["zprava"] for n in alerts),
                 *form_notes(record, correction_value)]
        amounts = {}
        if receipt["pokryti"]["polozky"][i]["srovnatelne"]:
            amounts = {k: exact(v)
                       for k, v in record["castky"].items() if k in LABELS and v is not None}
        value, base = item["hodnota"], bases.get(i)
        # U neuplne castky zname jen rozdil proti primemu zakladu.
        change = None if base is None or item["uplne"] else exact(value - control["polozky"][base]["hodnota"])
        plans.append(dict(name=item["nazev"], base=base, notes=notes, amounts=amounts, change=change,
                          value=exact(value) if item["srovnatelne"] else None,
                          estimate=any(review.notice_label(n) == "Odhad" for n in alerts)))
    data = dict(plans=plans, purpose=purpose, label=amount_label(control), labels=HEADERS,
                mode=correction_status(receipt), skipped=len(control.get("vynechane", [])))
    return (f'<section id="pair" data-plans="{escape(money_json(data))}" hidden>'
            '<div class="split"><h2>Vlastní porovnání</h2>'
            '<button type="button" id="brief-print">Tisk pro konzultaci</button></div>'
            '<div class="pair-controls"><label for="reference">Porovnat výběr s variantou</label>'
            f'<select id="reference"></select>{hint}</div>'
            '<div id="pair-output" aria-live="polite" aria-atomic="true"></div></section>')


def refused_cards(outcome):
    """Kombinace, kterou nejde spocitat, nema zaznam ani rozpis, jen duvod."""
    for i, cell in enumerate(outcome.matrix.cells):
        if cell.issues:
            yield (f'<div class="hero" data-index="n{i}" hidden><div class="lead"><h2>{escape(cell.section.name)}</h2><strong>Nelze</strong></div>'
                   f'<div class="composition"><h2>Proč</h2><p>{escape(outcome.reasons(cell))}</p></div></div>')


def survey_switches(outcome):
    """Nazev pruzkumu a prepinace nad vysledkem, ktery meni."""
    refused = {cell.picks: f"n{i}" for i, cell in enumerate(outcome.matrix.cells) if cell.issues}

    def plans(cell):
        return [refused[cell.picks]] if cell.issues else [str(i) for i in outcome.records[outcome.name(cell)]]

    return (f'<section id="question"><div class="split"><h2>{escape(outcome.matrix.name)}</h2>'
            f'<small>Základ „{escape(outcome.matrix.base.name)}“</small></div>{matrix_html.switches(outcome, plans)}</section>')


def overview(receipt, order, bases, mode, people):
    outcome = people.outcome
    control, records = receipt["kontrola"], receipt["varianty"]
    items, purpose = control["polozky"], control["ucel"]
    notices = outcome.notices(control) if outcome else control
    statuses = review.statuses(notices)
    flat = {}
    for n in control["upozorneni"]:
        if n["id"] == "pausalni.uhrada":
            cash = paid_cash(records[n["index"]], compact=True)
            flat[n["index"]] = f'<p>{escape(cash)}</p>'
    # Dve spolupracujici osoby patri k jedine kombinaci, proto je ukazeme spolecne.
    shown = [i for i in order if items[i]["oddil"] == items[order[0]]["oddil"]] if outcome else order[:1]
    body = [warnings(notices, people), survey_switches(outcome) if outcome else "",
            '<div aria-live="polite" aria-atomic="true">']
    for i in order:
        item = items[i]
        value, label = item["hodnota"], amount_label(control)
        if purpose == "doplatek" and value is not None:
            label = "Přeplatek DPFO" if value < 0 else "Doplatek DPFO"
            value = abs(value)
        total = f'{display(value)} <span>Kč</span>' if item["uplne"] else "Neúplné"
        note = mode if item["srovnatelne"] else "Mimo pořadí"
        if i in bases:
            base = items[bases[i]]
            delta = item["hodnota"] - base["hodnota"]
            note = f'<b>{signed(delta)} Kč</b> vůči variantě „{escape(base["nazev"])}“'
            if purpose == "doplatek":
                note = "Změna salda " + note
            if "Odhad" in statuses[bases[i]] and "Odhad" not in statuses[i]:
                note += " (rozdíl je odhad)"
        elif outcome and outcome.joint and (both := outcome.values.get(outcome.section(i))) is not None:
            note = f"Obě osoby dohromady <b>{display(both)} Kč</b>"
        tag = flags(statuses[i])
        hidden = "" if i in shown else " hidden"
        body.append(f'<div class="hero" data-index="{i}"{hidden}><div class="lead">'
                    f'<h2>{escape(item["nazev"])}{tag} <span>· {label}</span></h2>'
                    f'<strong>{total}</strong><p>{note}</p>{flat.get(i, "")}</div>'
                    f'{composition(records[i]["castky"], receipt["pokryti"], i, purpose)}</div>')
    if outcome:
        body.extend(refused_cards(outcome))
    body.append("</div>")
    if outcome:
        body.append(matrix_html.results(outcome, lambda cell: "" if cell.issues else f"#result-{outcome.records[outcome.name(cell)][0]}"))
        body.append(matrix_html.effects(outcome))
    elif len(items) > 1:
        body.append(comparison(receipt, order, bases, statuses))
    body.append(consultation(receipt, bases, "") if outcome else consultation(receipt, bases))
    return "".join(body)
