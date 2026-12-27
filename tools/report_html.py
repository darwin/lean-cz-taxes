"""Samostatna HTML zprava. Data jsou vzdy text, skript a styly pochazeji jen z repozitare."""

from collections import defaultdict
from html import escape as encode
from pathlib import Path
import re

import matrix_html
import proofs
import review
from model_cli import form_notes, money_json
from presentation import (HEADERS, LABELS, calculation, change_text, component_changes, conditions, correction_status,
                          correction_value, display, paid_cash, purpose_label, settlement, signed, tax_base_change, unbroken)
from scenario_changes import nearest
from scenario_names import field_path, field_value
from scenarios import input_changes, leaves, row_changes

HEADER = """
<header><div class="bar">
{brand}
<h1>Daňový přehled <span>{year}</span></h1>
<nav aria-label="Oddíly zprávy"><a href="#overview">Přehled</a><a href="#calculation">Výpočet</a>
<a href="#inputs">Podklady</a><a href="#rules">Pravidla</a></nav>
{toolbar}</div></header>"""

TOOLBAR = """<div class="sheet-tools">
<button id="theme" hidden aria-label="Tmavý režim" title="Tmavý režim" aria-pressed="false">
<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">
<circle cx="12" cy="12" r="5"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/></svg></button>
<button id="print" hidden title="Vytisknout přehled a otevřené oddíly">
<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">
<path d="M6 8V3h12v5M6 17H3V8h18v9h-3M6 14h12v7H6zM16 11h2"/></svg>Tisk / PDF</button>
</div>"""

PRIVATE = '<p class="privacy"><strong>Soukromá zpráva</strong> · Může obsahovat i skryté podklady a názvy zdrojů.</p>'


def asset(name):
    return Path(__file__).with_name(name).read_text(encoding="utf-8")


def brand(suffix="", *, show_version=True):
    from doctor import project_version
    extra = f'<span>{encode(suffix)}</span>' if suffix else ""
    name = f'<div class="brand-name">{asset("alenka.svg")}Alenka{extra}</div>'
    badge = ""
    if show_version and project_version().endswith("-dev"):
        badge = '<small class="dev">Vývojová verze</small>'
    return f'<div class="brand">{name}{badge}</div>'


def model_identity(*, include_program=False):
    """Prenositelny otisk vstupu Lake. Vyber ke sdileni uvadi navic program konkretniho uzivatele."""
    from doctor import project_version
    from model_cli import verified_model
    program, inputs = verified_model()
    parts = [f'<b>Alenka {encode(project_version())}</b>', f'<span>Zdroje modelu SHA-256 <code>{inputs}</code></span>']
    if include_program:
        parts.append(f'<span>alenka-model SHA-256 <code>{program}</code></span>')
    return '<div class="model-id">' + "".join(parts) + '</div>'


def theme():
    return asset("report_theme.css") + asset("report_identity.css")


def styles():
    return theme() + asset("report.css")


def themed(template):
    # Nahrady patri do sablony pred vlozenim jakychkoli uzivatelskych dat.
    return (template.replace("__THEME__", theme()).replace("__TOOLS__", TOOLBAR).replace("__BRAND__", brand())
            .replace("__MODEL__", model_identity()).replace("__CONTROLS__", asset("report_theme.js")))


def escape(text):
    """Text stranky. Castka s mezerami zustane i na konci radku pohromade."""
    return encode(unbroken(text))


COLORS = {"danPoBonusu": "tax", "zdravotni": "health", "duchodove": "pension"}


def details(title, content, subtitle="", anchor="", opened=False):
    attrs = (f' id="{anchor}"' if anchor else "") + (" open" if opened else "")
    hint = f"<small>{escape(subtitle)}</small>" if subtitle else ""
    return (f"<details{attrs}><summary>{escape(title)}{hint}</summary>"
            f'<div class="inside">{content}</div></details>')


def table(headers, rows, highlight=()):
    head = "".join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = []
    for key, *cells in rows:
        rest = "".join(f"<td>{escape(v)}</td>" for v in cells)
        attr = ' class="highlight"' if key in highlight else ""
        body.append(f'<tr{attr}><th scope="row">{escape(key)}</th>{rest}</tr>')
    return f'<table><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'


def composition(amounts, coverage, index, purpose):
    complete = coverage["polozky"][index]["uplne"]
    notes = ""
    if not complete and purpose not in ("tok", "odvody"):
        notes = "".join(f'<p class="small">{escape(n["zprava"])}</p>' for n in coverage["upozorneni"]
                        if n["index"] == index and n["druh"] == "chybi")
    parts = [(COLORS.get(k, "other"), name[0].upper() + name[1:], amounts[k]) for k, name in LABELS.items()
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


def warnings(control, outcome=None):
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
        elif n["id"] not in ("pausalni.pasmo", "pausalni.uhrada"):
            grouped[n["zprava"], n["id"], field_path(n["pole"], czech=True)].append(n["nazev"])
    for (message, code, field), names in grouped.items():
        who = "" if len(names) == len(control["polozky"]) else f"<b>{escape(outcome.who(names) if outcome else ', '.join(names))}</b> · "
        lines.append(f"<li>{who}{escape(message)} <code>{escape(code)} · {escape(field)}</code></li>")
    if estimates:
        entries = [(control["polozky"][i]["nazev"], ", ".join(keys)) for i, keys in estimates.items()]
        if outcome:
            groups = defaultdict(list)
            for name, keys in entries:
                groups[keys].append(name)
            entries = [(outcome.who(names), keys) for keys, names in groups.items()]
        fields = "".join(f"<li>{escape(name)} · {escape(keys)}</li>" for name, keys in entries)
        count = len(estimates)
        unit = "varianta" if count == 1 else "varianty" if count < 5 else "variant"
        lines.append(f'<li><details><summary>Odhadované vstupy ({count} {unit})'
                     f'</summary><ul>{fields}</ul></details></li>')
    if not lines:
        return ""
    limited = not (outcome.complete() if outcome else control["srovnatelne"]) or skipped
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
        value = item["hodnota"]
        plans.append(dict(name=item["nazev"], base=bases.get(i), notes=notes, amounts=amounts,
                          value=exact(value) if item["srovnatelne"] else None,
                          estimate=any(review.notice_label(n) == "Odhad" for n in alerts)))
    data = dict(plans=plans, purpose=purpose, label=purpose_label(control), labels=HEADERS,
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


def overview(receipt, order, bases, mode, outcome=None):
    control, records = receipt["kontrola"], receipt["varianty"]
    items, purpose = control["polozky"], control["ucel"]
    statuses = review.statuses(outcome.notices(control) if outcome else control)
    flat = {}
    for n in control["upozorneni"]:
        if n["id"] == "pausalni.uhrada":
            cash = paid_cash(records[n["index"]], compact=True)
            flat[n["index"]] = f'<p>{escape(cash)}</p>'
    # Dve spolupracujici osoby patri k jedine kombinaci, proto je ukazeme spolecne.
    shown = [i for i in order if items[i]["oddil"] == items[order[0]]["oddil"]] if outcome else order[:1]
    body = [warnings(outcome.notices(control), outcome) + survey_switches(outcome) if outcome else warnings(control),
            '<div aria-live="polite" aria-atomic="true">']
    for i in order:
        item = items[i]
        value, label = item["hodnota"], purpose_label(control)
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


def inherited_notes(notes, path):
    """Podklady tehoz pole v zakladu. Radek seznamu tam muze mit jine poradi, proto na nem nezalezi."""
    place = re.sub(r"\[\d+\]", "[]", path)
    return [{k: v for k, v in note.items() if k != "spolecnaCesta"} for key, note in notes.items()
            if re.match(re.escape(re.sub(r"\[\d+\]", "[]", key)) + r"(?![^.\[])", place)]


def evidence_note(notes, path, base=None):
    """Zneni zmeny, zdroj, potvrzeni a odhad. Seznam zapsany jedinou hodnotou je ma pro vsechny casti spolecne. Slozena
    varianta dojde od zakladu k hodnote i vic kroky. S jeho podklady `base` uvedeme vsechny, jinak jen posledni."""
    site = nearest(notes, path) or {}
    steps = [site]
    known = [] if base is None else inherited_notes(base, path)
    while base is not None and "zmena" in steps[0] and steps[0]["zmena"]["puvod"] not in known:
        steps.insert(0, steps[0]["zmena"]["puvod"])
    written = [" · ".join(filter(None, [change_text(step["zmena"]) if "zmena" in step else "", step.get("zdroj")])) for step in steps]
    return " · ".join(filter(None, [", ".join(filter(None, written)), site.get("potvrzeno"),
                                    "odhad" if site.get("stav") == "odhad" else ""]))


def evidence_fields(value, notes, path="", base=None):
    """Pole s hodnotou a podkladem. Radek seznamu je jedna polozka, na pole ho rozepiseme, jen kdyz se podklady lisi."""
    if isinstance(value, dict) and value:
        fields = [item for key, child in value.items()
                  for item in evidence_fields(child, notes, f"{path}.{key}" if path else key, base)]
        found = {note for _, _, note in fields}
        yield from [(path, value, *found)] if path.endswith("]") and len(found) == 1 else fields
    elif isinstance(value, list) and value and all(isinstance(row, dict) for row in value):
        for i, row in enumerate(value):
            yield from evidence_fields(row, notes, f"{path}[{i}]", base)
    else:
        yield path, value, evidence_note(notes, path, base)


def evidence_value(path, value):
    """Radek seznamu vypiseme stejne jako ve scenari, treba mesic = 4, castka = 45 000."""
    if isinstance(value, dict) and path.endswith("]"):
        return ", ".join(f"{key} = {display(child)}" for key, child in leaves(value))
    return display(field_value(path, value, czech=True))


def evidence_rows(variant, base, notes, inherited):
    """Nejdriv zmeny proti zakladu, pod nimi ostatni pole. Zmeneny radek seznamu ukazeme znovu cely."""
    changed, shown = [], set()
    for change in [] if base is None else input_changes(base, variant):
        for row in row_changes(change, ({}, {})):
            path = row["pole"]
            before = evidence_value(path, row["pred"])
            if row["po"] is None:
                # Poradi odebraneho radku plati v zakladu, v nove podobe seznamu uz ho muze mit jiny.
                changed.append((field_path(path, czech=True) + (" v základu" if path.endswith("]") else ""), f"{before} → —", ""))
                continue
            for key, value, note in evidence_fields(row["po"], notes, path, inherited):
                shown.add(key)
                changed.append((field_path(key, czech=True), f"{before if key == path else '—'} → {evidence_value(key, value)}", note))
    return changed, [(field_path(key, czech=True), evidence_value(key, value), note)
                     for key, value, note in evidence_fields(variant, notes) if key not in shown]


def evidence(receipt, order):
    inputs = receipt["vstup"]["varianty"]
    notes = receipt.get("podklady") or [{}] * len(inputs)
    seen = {}
    sources = []
    for i, variant in enumerate(inputs):
        record = next(v for v, item in zip(receipt["varianty"], receipt["kontrola"]["polozky"]) if item["oddil"] == i)
        name = variant.get("nazev", record["nazev"])
        base, inherited = seen.get(record.get("zaklad"), (None, None))
        values = {key: value for key, value in variant.items() if key != "nazev"}
        seen[name] = values, notes[i]
        changed, rest = evidence_rows(values, base, notes[i], inherited)
        rows = changed + rest
        subtitle = f'Změny proti variantě {record["zaklad"]}' if base is not None else ""
        headers = ["Pole", "Hodnota", "Podklad a potvrzení"]
        if not any(row[-1] for row in rows):
            headers.pop()
            rows = [row[:2] for row in rows]
        content = table(headers, rows, {row[0] for row in changed}) if rows else "Bez zadaných polí."
        sources.append(details(name, content, subtitle, f"source-{i}"))
    for index in dict.fromkeys(receipt["kontrola"]["polozky"][i]["oddil"] for i in order):
        yield sources[index]


# Odkaz smi vest jen na citaci, kterou doklad skutecne pouzil pro danou variantu.
REFERENCES = {
    "Vypořádání DPFO": "CzLaw.Zdp.Dpfo.TaxPayments.balance",
    "Daň z příjmů": "CzLaw.Zdp.Dpfo.tax16",
    "Slevy na pojistném": "CzLaw.SocialniPojistne.Zamestnanec.Discount.effective",
    "Zvýšená sazba pojistného": "CzLaw.SocialniPojistne.Zamestnanec.employerPremium",
    "Povinný příspěvek na spoření": "CzLaw.SporeniNaStari.PovinnyPrispevek.due",
    "Roční zúčtování": "CzLaw.Zdp.Mzdy.settle",
    "Zdravotní pojistné": "CzLaw.ZdravotniPojistne.Osvc.premium",
    "Důchodové pojistné": "CzLaw.SocialniPojistne.Osvc.premiumFor",
    "Paušální režim": "CzLaw.Zdp.PausalniRezim.flatTax",
}


def cash_note(record):
    text = paid_cash(record)
    return f'<p class="small">{escape(text)}</p>' if text else ""


def group_table(group, rows, variant, links):
    rule = REFERENCES.get(group)
    refs = ""
    if rule in variant["deklarace"] and links.get(rule):
        refs = '<p class="references">' + " · ".join(links[rule]) + "</p>"
    count = len(rows)
    unit = "řádek" if count == 1 else "řádky" if count < 5 else "řádků"
    highlight, note = (), ""
    if group == "Peněžní tok":
        highlight = ("Peněžní tok po DPFO a pojistném",)
        note = cash_note(variant)
    elif group == "Vypořádání DPFO":
        highlight = (rows[-1][0],)
    content = refs + table(["Řádek výpočtu", "Hodnota"], rows, highlight) + note
    return details(group, content, f"{count} {unit}", opened=bool(highlight))


def breakdown(receipt, links, order, bases):
    items = receipt["kontrola"]["polozky"]
    coverage = receipt["pokryti"]["polozky"]
    for i in order:
        v = receipt["varianty"][i]
        index = items[i]["oddil"]
        source = receipt["vstup"]["varianty"][index]
        parts = [f'<article id="result-{i}" data-source="{index}"><div class="split">'
                 f'<h2>Jak vyšel výsledek <span>· {escape(v["nazev"])}</span></h2>'
                 f'<p class="links"><a href="#source-{index}">Ukázat podklady</a><a href="#laws">Použitá ustanovení</a></p></div>']
        parts.extend(f'<p class="notice">{escape(note)}</p>' for note in [*conditions(v), *form_notes(v, correction_value)])
        if i in bases and (tax := tax_base_change(receipt["varianty"][bases[i]], v)):
            parts.append(f'<p class="small">{escape(tax)}</p>')
        primary, other = [], []
        rows = settlement(v, source) if "spoluprace" not in source else []
        if rows:
            primary.append(group_table("Vypořádání DPFO", rows, v, links))
        if i in bases and coverage[i]["srovnatelne"] and coverage[bases[i]]["srovnatelne"]:
            base = receipt["varianty"][bases[i]]
            changes = component_changes(base, v)
            if changes:
                primary.append(details(f'Změna odvodů proti variantě {base["nazev"]}',
                                       table(["Složka v Kč", "Před", "Po", "Rozdíl"], changes, ("Odvody",)), opened=True))
        for group, rows in calculation(v, coverage[i]["uplne"]):
            column = primary if group == "Peněžní tok" else other
            column.append(group_table(group, rows, v, links))
        columns = "paired" if len(primary) == 1 and other else "stacked"
        parts.append(f'<div class="{columns}"><div class="highlights">{"".join(primary)}</div>'
                     f'<div class="groups">{"".join(other)}</div></div></article>')
        yield "".join(parts)


def search_box(key, label, hint):
    return (f'<div class="search" hidden><label for="{key}">{label}</label>'
            f'<input type="search" id="{key}" placeholder="{hint}" autocomplete="off">'
            f'<output for="{key}" aria-live="polite"></output></div>')


def laws(receipt, who=", ".join):
    """Jedno zneni zobrazime jednou se vsemi pravidly, ktera se o nej opiraji."""
    sources = {}
    for name, quotes in sorted(receipt["pravidla"].items()):
        for q in quotes:
            if q["druh"] == "rule":
                key = (q["zneni"], q["ustanoveni"], q["text"])
                sources.setdefault(key, []).append(name)
    lines = []
    links = defaultdict(list)
    for i, ((version, section, text), names) in enumerate(sorted(sources.items())):
        for name in names:
            links[name].append(f'<a href="#rule-{i}">{escape(section)}</a>')
        people = who([v["nazev"] for v in receipt["varianty"] if set(names).intersection(v["deklarace"])])
        lines.append(f'<li id="rule-{i}"><b>{escape(section)}</b> · {escape(version)} · {escape(people)}<br>'
                     f'„{escape(text)}“<br><code>{escape(", ".join(names))}</code></li>')
    search = search_box("find", "Hledat v citacích", "Paragraf, text nebo varianta")
    return details("Použitá ustanovení", search + '<ul>' + "".join(lines) + '</ul>', str(len(lines)), "laws"), links


def appendix(title, items, numbered):
    tag = "ol" if numbered else "ul"
    lines = []
    for item in items:
        pieces = escape(item).split("`")
        text = "".join(f"<code>{piece}</code>" if i % 2 else piece for i, piece in enumerate(pieces))
        lines.append(f"<li>{text}</li>")
    anchor = "corrections" if title == "Korekce podle formulářů" else ""
    return details(title, f'<{tag}>{"".join(lines)}</{tag}>', str(len(items)), anchor)


def html(receipt, parts, outcome=None):
    year = int(receipt["rok"])
    css = styles() + (asset("matrix_report.css") if outcome else "")
    script = asset("report_theme.js") + (asset("matrix_report.js") if outcome else "") + asset("report.js")
    citations, links = laws(receipt, outcome.who) if outcome else laws(receipt)
    control = receipt["kontrola"]
    items = control["polozky"]
    ranked = sorted((i for i, p in enumerate(items) if p["srovnatelne"]),
                    key=lambda i: items[i]["hodnota"], reverse=control["ucel"] == "tok")
    order = ranked + [i for i, p in enumerate(items) if not p["srovnatelne"]]
    if outcome:
        # Poradi urcuje tabulka. Nahore je kombinace, od ktere je nejprirozenejsi zacit.
        first = outcome.records.get(outcome.name(cell), []) if (cell := outcome.start()) else []
        order = [*first, *(i for i in range(len(items)) if i not in first)]
    names = {items[i]["nazev"]: i for i in ranked}
    bases = {i: names[v["zaklad"]] for i, v in enumerate(receipt["varianty"])
             if items[i]["srovnatelne"] and v.get("zaklad") in names}
    mode = correction_status(receipt)
    mode_link = f'<a href="#corrections">{mode}</a>'
    body = [HEADER.format(brand=brand(), year=year, toolbar=TOOLBAR), '<main id="overview">', PRIVATE,
            overview(receipt, order, bases, mode_link, outcome),
            '<section id="calculation">', *breakdown(receipt, links, order, bases), '</section>',
            '<section id="inputs"><h2>Podklady a změny vstupů</h2>', *evidence(receipt, order), '</section>',
            '<section id="rules"><h2>Pravidla a podrobnosti</h2>', citations]
    for part in parts:
        if part[0] == proofs.TITLE:
            scope = receipt["rozsahDukazu"].values()
            intro = "".join(f"<p>{escape(line)}</p>" for line in scope)
            search = search_box("find-proof", "Hledat ve větách", "Deklarace, věta nebo soubor")
            rows = "".join(f"<li>{escape(line)}</li>" for line in part[1] if line not in scope)
            body.append(details(proofs.TITLE, intro + search + "<ul>" + rows + "</ul>", anchor="proofs"))
        elif part[0] != "Rozsah a předpoklady":
            body.append(appendix(*part))
    body.append(f'</section></main><footer><span>Výpočet podle zadaných podkladů · {mode_link}</span>'
                f'<a href="#top">Nahoru ↑</a>{model_identity()}</footer>')
    return (f'<!DOCTYPE html>\n<html lang="cs"><head><meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>Daňový přehled za rok {year} · Alenka</title>\n<style>{css}</style></head>\n<body id="top">\n'
            + "\n".join(body) + f'\n<script>{script}</script>\n</body></html>\n')
