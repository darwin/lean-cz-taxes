"""Samostatna HTML zprava. Data jsou vzdy text, skript a styly pochazeji jen z repozitare."""

from collections import defaultdict
from html import escape
from pathlib import Path

import review
from model_cli import form_notes
from presentation import HEADERS, LABELS, calculation, component_changes, correction_value, display, purpose_label, settlement, signed
from scenarios import leaves

HEADER = """
<header id="top"><div class="bar">
<div class="brand"><svg aria-hidden="true" viewBox="0 0 32 32">
<rect width="32" height="32" rx="8" fill="#08745b"/>
<path d="M8 24v-7m8 7V12m8 12V7" stroke="white" stroke-width="4"/></svg>cz-tax</div>
<nav><a href="#overview">Přehled</a><a href="#calculation">Výpočet</a>
<a href="#inputs">Podklady</a><a href="#rules">Pravidla</a></nav>
<div class="actions">
<button id="theme" aria-label="Tmavý režim" title="Tmavý režim" aria-pressed="false">
<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">
<circle cx="12" cy="12" r="5"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/></svg></button>
<button id="print" title="Vytisknout přehled a otevřené oddíly">
<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">
<path d="M6 8V3h12v5M6 17H3V8h18v9h-3M6 14h12v7H6zM16 11h2"/></svg>Tisk / PDF</button>
</div></div></header>"""

COLORS = {"danPoBonusu": "tax", "zdravotni": "health", "duchodove": "pension"}


def details(title, content, subtitle="", anchor="", opened=False):
    attrs = (f' id="{anchor}"' if anchor else "") + (" open" if opened else "")
    hint = f"<small>{escape(subtitle)}</small>" if subtitle else ""
    return (f"<details{attrs}><summary>{escape(title)}{hint}</summary>"
            f'<div class="inside">{content}</div></details>')


def table(headers, rows):
    head = "".join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = []
    for key, *cells in rows:
        rest = "".join(f"<td>{escape(v)}</td>" for v in cells)
        body.append(f'<tr><th scope="row">{escape(key)}</th>{rest}</tr>')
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
    return (f'<div class="card"><div class="split"><h3>Složení odvodů</h3><span class="total">{total}</span></div>'
            f'{bar}<dl>{"".join(legend)}</dl>{notes}</div>')


def overview(receipt):
    control, records = receipt["kontrola"], receipt["varianty"]
    items, purpose = control["polozky"], control["ucel"]
    target = review.PURPOSES[purpose][0]
    ranked = sorted((i for i, p in enumerate(items) if p["srovnatelne"]),
                    key=lambda i: items[i]["hodnota"], reverse=purpose == "tok")
    order = ranked + [i for i, p in enumerate(items) if not p["srovnatelne"]]
    bases = {items[i]["nazev"]: items[i] for i in ranked}
    multi = len(items) > 1
    picker = ""
    if multi:
        options = "".join(f'<option value="{i}">{escape(items[i]["nazev"])}</option>' for i in order)
        picker = f'<select id="variant" aria-label="Zobrazit variantu">{options}</select>'
    title = "Srovnání variant" if multi else "Výsledek výpočtu"
    mode = "Korekce podle formulářů" if receipt["korekce"] == "formulare" else "Bez korekcí"
    body = [f'<div class="eyebrow">Daňový přehled · {receipt["rok"]}</div>',
            f'<div class="split"><h1>{title}</h1>{picker}</div>']
    warnings = list(review.warnings(control))
    if warnings:
        text = "".join(f"<li>{escape(w)}</li>" for w in warnings)
        limited = not control["srovnatelne"] or control.get("vynechane")
        body.append('<div class="notice"><b>' + ("Omezené srovnání" if limited else "Předpoklady výpočtu")
                    + f'</b><ul>{text}</ul></div>')
    body.append('<div aria-live="polite">')
    for i in order:
        item, record = items[i], records[i]
        value, label = item["hodnota"], purpose_label(control)
        if purpose == "doplatek" and value is not None:
            label = "Přeplatek DPFO" if value < 0 else "Doplatek DPFO"
            value = abs(value)
        total = f'{display(value)} <span>Kč</span>' if item["uplne"] else "Neúplné"
        base = bases.get(record.get("zaklad"))
        note = mode if item["srovnatelne"] else "Mimo pořadí"
        if base and item["srovnatelne"]:
            delta = item["hodnota"] - base["hodnota"]
            note = f'<b>{signed(delta)} Kč</b> proti variantě {escape(base["nazev"])}'
            if purpose == "doplatek":
                note = "Změna salda " + note
        hidden = "" if i == order[0] else " hidden"
        body.append(f'<div class="hero" data-index="{i}"{hidden}><div class="card lead">'
                    f'<h3>{escape(item["nazev"])}</h3><div><span class="small">{label}</span>'
                    f'<strong>{total}</strong></div><p class="small">{note}</p></div>'
                    f'{composition(record["castky"], receipt["pokryti"], i, purpose)}</div>')
    body.append("</div>")
    if multi:
        keys = [k for k in ("danPoBonusu", "zdravotni", "duchodove", "odvody")
                if k != target and any(v["castky"][k] is not None for v in records)] + [target]
        headers = "".join(f'<th scope="col">{HEADERS[k]}</th>' for k in keys)
        body.append(f'<section><div class="split"><h2>Roční částky</h2><small>v Kč</small></div>'
                    f'<div class="panel"><table><thead><tr><th scope="col">Varianta</th>{headers}</tr></thead><tbody>')
        for i in order:
            item = items[i]
            name = escape(item["nazev"]) + ("" if item["srovnatelne"] else " · mimo pořadí")
            style = ' class="chosen"' if i == order[0] else ""
            body.append(f'<tr data-index="{i}"{style}><th scope="row"><a href="#result-{i}">{name}</a></th>')
            for k in keys:
                value = item["hodnota"] if k == target else records[i]["castky"][k]
                if (not item["uplne"] and k == target) or (k == "odvody" and not receipt["pokryti"]["polozky"][i]["uplne"]):
                    value = None
                css = "num focus" if k == target else "num"
                body.append(f'<td data-label="{HEADERS[k]}" class="{css}">{display(value)}</td>')
            body.append("</tr>")
        body.append(f'</tbody></table></div><p class="small">{mode} · Řazení podle sloupce „{HEADERS[target]}“.</p></section>')
    return "".join(body)


def evidence(receipt):
    inputs = receipt["vstup"]["varianty"]
    notes = receipt.get("podklady")
    seen = {}
    for i, variant in enumerate(inputs):
        values = dict(leaves(variant))
        record = next(v for v, item in zip(receipt["varianty"], receipt["kontrola"]["polozky"]) if item["oddil"] == i)
        name = variant.get("nazev", record["nazev"])
        base = seen.get(record.get("zaklad"))
        rows = []
        for field in sorted((values.keys() | (base or {}).keys()) - {"nazev"}):
            site = notes[i].get(field, {}) if notes else {}
            origin = [site.get("zdroj"), site.get("potvrzeno"), "odhad" if site.get("stav") == "odhad" else ""]
            value = display(values.get(field))
            if base and base.get(field) != values.get(field):
                value = display(base.get(field)) + " → " + value
            rows.append((field, value, " · ".join(filter(None, origin)) or "—"))
        seen[name] = values
        subtitle = f'Změny proti variantě {record["zaklad"]}' if base else ""
        content = table(["Pole", "Hodnota", "Podklad a potvrzení"], rows) if rows else "Bez zadaných polí."
        yield details(name, content, subtitle, f"source-{i}")


# Odkaz smi vest jen na citaci, kterou doklad skutecne pouzil pro danou variantu.
REFERENCES = {
    "Vypořádání DPFO": "CzLaw.Zdp.Dpfo.TaxPayments.balance",
    "Daň z příjmů": "CzLaw.Zdp.Dpfo.tax16",
    "Zdravotní pojistné": "CzLaw.ZdravotniPojistne.Osvc.premium",
    "Důchodové pojistné": "CzLaw.SocialniPojistne.Osvc.premiumFor",
    "Paušální režim": "CzLaw.Zdp.PausalniRezim.flatTax",
}


def heading(group, variant, links):
    rule = REFERENCES.get(group)
    title = f"<h3>{escape(group)}</h3>"
    if rule not in variant["deklarace"] or not links.get(rule):
        return title
    return title + '<p class="references">' + " · ".join(links[rule]) + "</p>"


def breakdown(receipt, links):
    items = receipt["kontrola"]["polozky"]
    bases = {}
    for i, (v, item) in enumerate(zip(receipt["varianty"], items)):
        index = item["oddil"]
        source = receipt["vstup"]["varianty"][index]
        parts = [f'<p class="links"><a href="#source-{index}">Ukázat podklady</a> · <a href="#laws">Použitá ustanovení</a></p>']
        if item["srovnatelne"] and receipt["pokryti"]["polozky"][i]["srovnatelne"]:
            base = bases.get(v.get("zaklad"))
            if base:
                changes = component_changes(base, v)
                if changes:
                    parts.append(f'<h3>Změna odvodů proti variantě {escape(base["nazev"])}</h3>'
                                 + table(["Složka v Kč", "Před", "Po", "Rozdíl"], changes))
            bases[v["nazev"]] = v
        rows = settlement(v, source) if "spoluprace" not in source else []
        if rows:
            parts.append(heading("Vypořádání DPFO", v, links) + table(["Položka", "Částka"], rows))
        for note in form_notes(v, correction_value):
            parts.append(f'<p class="notice">{escape(note)}</p>')
        for group, rows in calculation(v, receipt["pokryti"]["polozky"][i]["uplne"]):
            parts.append(heading(group, v, links) + table(["Řádek výpočtu", "Hodnota"], rows))
        yield details(v["nazev"], "".join(parts), "Rozpis částek", f"result-{i}", len(items) == 1)


def laws(receipt):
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
        people = ", ".join(v["nazev"] for v in receipt["varianty"] if set(names).intersection(v["deklarace"]))
        lines.append(f'<li id="rule-{i}"><b>{escape(section)}</b> · {escape(version)} · {escape(people)}<br>'
                     f'„{escape(text)}“<br><code>{escape(", ".join(names))}</code></li>')
    return details("Použitá ustanovení", '<ul>' + "".join(lines) + '</ul>', str(len(lines)), "laws"), links


def appendix(title, items, numbered):
    tag = "ol" if numbered else "ul"
    lines = []
    for item in items:
        pieces = escape(item).split("`")
        text = "".join(f"<code>{piece}</code>" if i % 2 else piece for i, piece in enumerate(pieces))
        lines.append(f"<li>{text}</li>")
    return details(title, f'<{tag}>{"".join(lines)}</{tag}>', str(len(items)))


def html(receipt, parts):
    year = int(receipt["rok"])
    css = Path(__file__).with_name("report.css").read_text(encoding="utf-8")
    script = Path(__file__).with_name("report.js").read_text(encoding="utf-8")
    citations, links = laws(receipt)
    body = [HEADER, '<main id="overview">', overview(receipt),
            '<section id="calculation"><h2>Jak vyšel výsledek</h2>', *breakdown(receipt, links), '</section>',
            '<section id="inputs"><h2>Podklady a změny vstupů</h2>', *evidence(receipt), '</section>',
            '<section id="rules"><h2>Pravidla a podrobnosti</h2>', citations]
    body.extend(appendix(*part) for part in parts if part[0] != "Rozsah a předpoklady")
    body.append('</section></main><footer><span>cz-tax · Výpočet podle zadaných podkladů</span>'
                '<a href="#top">Nahoru ↑</a></footer>')
    return (f'<!DOCTYPE html>\n<html lang="cs"><head><meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>Daňový přehled za rok {year} · cz-tax</title>\n<style>{css}</style></head>\n<body>\n'
            + "\n".join(body) + f'\n<script>{script}</script>\n</body></html>\n')
