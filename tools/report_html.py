"""Samostatna HTML zprava. Data jsou vzdy text, skript a styly pochazeji jen z repozitare."""

from collections import defaultdict

import review
from model_cli import form_notes
from presentation import (calculation, component_changes, conditions, correction_status, correction_value,
                          paid_cash, settlement, tax_base_change)
from report_components import PRIVATE, TOOLBAR, asset, brand, details, escape, model_identity, styles, table
from report_evidence import evidence
from report_overview import overview

HEADER = """
<header><div class="bar">
{brand}
<h1>Daňový přehled <span>{year}</span></h1>
<nav aria-label="Oddíly zprávy"><a href="#overview">Přehled</a><a href="#calculation">Výpočet</a>
<a href="#inputs">Podklady</a><a href="#rules">Pravidla</a></nav>
{toolbar}</div></header>"""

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
    if group == "Kolik zbude":
        highlight = ("Zbude po DPFO a pojistném",)
        note = cash_note(variant)
    elif group == "Vypořádání DPFO":
        highlight = (rows[-1][0],)
    content = refs + table(["Řádek výpočtu", "Hodnota"], rows, highlight) + note
    return details(group, content, f"{count} {unit}", opened=bool(highlight))


def breakdown(receipt, links, order, bases):
    items = receipt["kontrola"]["polozky"]
    coverage = receipt["pokryti"]["polozky"]
    levies = {s.primary: s for s in review.annual_sections(receipt, receipt["pokryti"]) if s.comparable}
    # Vynechany pocet mesicu pausalniho rezimu zna jen kontrola, ve vysledku chybi.
    months = {n["index"]: [n["zprava"]] for n in receipt["kontrola"]["upozorneni"] if n["id"] == "pausalni.mesicu"}
    for i in order:
        v = receipt["varianty"][i]
        index = items[i]["oddil"]
        source = receipt["vstup"]["varianty"][index]
        parts = [f'<article id="result-{i}" data-source="{index}"><div class="split">'
                 f'<h2>Jak vyšel výsledek <span>· {escape(v["nazev"])}</span></h2>'
                 f'<p class="links"><a href="#source-{index}">Ukázat podklady</a><a href="#laws">Použitá ustanovení</a></p></div>']
        notes = [*conditions(v), *months.get(i, []), *form_notes(v, correction_value)]
        parts.extend(f'<p class="notice">{escape(note)}</p>' for note in notes)
        if i in bases and (tax := tax_base_change(receipt["varianty"][bases[i]], v)):
            parts.append(f'<p class="small">{escape(tax)}</p>')
        primary, other = [], []
        rows = settlement(v, source) if "spoluprace" not in source else []
        if rows:
            primary.append(group_table("Vypořádání DPFO", rows, v, links))
        if i in bases and i in levies:
            base = receipt["varianty"][bases[i]]
            changes = component_changes(base, v, complete=not levies[i].partial)
            if changes:
                condition = f'<p class="small">{review.SAME_WAGE}</p>' if levies[i].partial else ""
                primary.append(details(f'Změna odvodů proti variantě {base["nazev"]}',
                                       table(["Složka v Kč", "Před", "Po", "Rozdíl"], changes, ("Odvody",)) + condition, opened=True))
        for group, rows in calculation(v, coverage[i]["uplne"]):
            column = primary if group == "Kolik zbude" else other
            column.append(group_table(group, rows, v, links))
        columns = "paired" if len(primary) == 1 and other else "stacked"
        parts.append(f'<div class="{columns}"><div class="highlights">{"".join(primary)}</div>'
                     f'<div class="groups">{"".join(other)}</div></div></article>')
        yield "".join(parts)


def search_box(key, label, hint):
    return (f'<div class="search" hidden><label for="{key}">{label}</label>'
            f'<input type="search" id="{key}" placeholder="{hint}" autocomplete="off">'
            f'<output for="{key}" aria-live="polite"></output></div>')


def laws(receipt, who):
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


def appendix(part):
    tag = "ol" if part.numbered else "ul"
    lines = []
    for item in part.items:
        pieces = escape(item).split("`")
        text = "".join(f"<code>{piece}</code>" if i % 2 else piece for i, piece in enumerate(pieces))
        lines.append(f"<li>{text}</li>")
    anchor = "corrections" if part.role == "corrections" else ""
    return details(part.title, f'<{tag}>{"".join(lines)}</{tag}>', str(len(part.items)), anchor)


def appendices(receipt, sections):
    for part in sections:
        if part.role == "proofs":
            scope = receipt["rozsahDukazu"].values()
            intro = "".join(f"<p>{escape(line)}</p>" for line in scope)
            search = search_box("find-proof", "Hledat ve větách", "Deklarace, věta nebo soubor")
            rows = "".join(f"<li>{escape(line)}</li>" for line in part.items if line not in scope)
            yield details(part.title, intro + search + "<ul>" + rows + "</ul>", anchor="proofs")
        elif part.role != "scope":
            yield appendix(part)


def html(receipt, parts):
    outcome = parts.people.outcome
    receipt = parts.people.display(receipt)
    year = int(receipt["rok"])
    css = styles() + (asset("matrix_report.css") if outcome else "")
    script = asset("report_theme.js") + (asset("matrix_report.js") if outcome else "") + asset("report.js")
    citations, links = laws(receipt, parts.people.who)
    order = parts.comparison.display_order(outcome)
    bases = parts.comparison.bases
    mode = correction_status(receipt)
    mode_link = f'<a href="#corrections">{mode}</a>'
    body = [HEADER.format(brand=brand(), year=year, toolbar=TOOLBAR), '<main id="overview">', PRIVATE,
            overview(receipt, order, bases, mode_link, parts.people),
            '<section id="calculation">', *breakdown(receipt, links, order, bases), '</section>',
            '<section id="inputs"><h2>Podklady a změny vstupů</h2>', *evidence(receipt, order, parts.people.groups), '</section>',
            '<section id="rules"><h2>Pravidla a podrobnosti</h2>', citations,
            *appendices(receipt, parts.sections)]
    body.append(f'</section></main><footer><span>Výpočet podle zadaných podkladů · {mode_link}</span>'
                f'<a href="#top">Nahoru ↑</a>{model_identity()}</footer>')
    return (f'<!DOCTYPE html>\n<html lang="cs"><head><meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>Daňový přehled za rok {year} · Alenka</title>\n<style>{css}</style></head>\n<body id="top">\n'
            + "\n".join(body) + f'\n<script>{script}</script>\n</body></html>\n')
