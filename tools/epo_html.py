"""Samostatny navod nebo kontrola EPO bez sitovych pozadavku."""

from html import escape
from itertools import groupby
from pathlib import Path

from epo import formatted
from epo_form import Form, annotation
from epo_transfer import STATES
from epo_xml import SHORT_FORMS, encode
from presentation import signed

HERE = Path(__file__).parent


def asset(name):
    return (HERE / name).read_text(encoding="utf-8")


def checkbox(label):
    return f'<input type="checkbox" aria-label="{escape(label)}">'


def item(row, check):
    title = escape(row["nazev"])
    number = escape(row["radek"])
    state, tag = annotation(row)
    label = f'Ř. {row["radek"]} · {row["nazev"]}'
    detail = escape(row["xml"])
    if row["puvod"]:
        detail = escape(row["puvod"]) + " · " + detail
    note = escape(row.get("duvod", ""))
    if note:
        note = f'<p class="reason">{note}</p>'
    amount = formatted(row, "scenar")
    value = f'<strong>{amount}</strong>'
    if check:
        diff = row["rozdil"]
        delta = "" if diff is None else f'<small>Rozdíl {signed(diff)} {row["jednotka"]}</small>'
        value = (f'<span><small>Scénář</small>{value}</span>'
                 f'<span><small>EPO</small><strong>{formatted(row, "epo")}</strong>{delta}</span>')
    elif state == "input" and not isinstance(row["scenar"], str):
        raw = encode(row["scenar"]).replace(".", ",")
        value += (f'<button type="button" class="copy" data-copy="{raw}" '
                  f'aria-label="Kopírovat {amount}">Kopírovat</button>')
    return f"""<div class="task {state}">
{checkbox(label)}<span class="number">{number}</span>
<div class="field"><details><summary>{title}</summary><small>{detail}</small></details>{note}</div>
<div class="amount">{value}</div><span class="badge">{tag}</span></div>"""


def render(data):
    check = "pocty" in data
    report = "Kontrola přiznání" if check else "Jak vyplnit přiznání"
    headline = report
    if check:
        headline = "Pokryté řádky souhlasí" if data["ok"] else "Co zkontrolovat v přiznání"
        intro = " · ".join(f"{label} {data['pocty'][key]}" for key, label in STATES.items())
        intro += ". Rozdíl počítáme jako EPO − scénář."
    else:
        intro = "Vyplňte vstupy, spusťte přepočet v EPO a porovnejte výsledky. Kliknutím na název zobrazíte původ."
    notes = "".join(f'<p class="notice">{escape(text)}</p>' for text in data["omezeni"])
    groups = []
    for section, rows in groupby(data["radky"], lambda r: r["oddil"]):
        items = "".join(item(r, check) for r in rows)
        groups.append(f"<section><h2>{escape(section)}</h2>{items}</section>")
    manual = "".join(f'<label class="task extra">{checkbox(text)}<span>{escape(text)}</span></label>'
                     for text in data["rucne"])
    label = "Jen neshody" if check else "Jen k vyplnění"
    title = f"{data['formular']} · {data['rok']} · {escape(data['varianta'])}"
    links, sheet = Form(data).render()
    short = data["formular"] in SHORT_FORMS
    form_title = "Daň z příjmů fyzických osob" + (" ze závislé činnosti" if short else "")
    remark = "".join(f'<p class="note">{escape(text)}</p>' for text in data["poznamky"])
    quick = "Další neshoda" if check else "Další vstup"
    tip = ("V poli s rozdílem je nahoře hodnota z XML a dole hodnota ze scénáře. Kliknutím zobrazíte podrobnosti." if check else
           "Tužka označuje vstup. Klikněte na částku pro kopírování nebo kontrolu původu.")
    summary = intro if check else "Částky jsou v Kč. Počet měsíců a sazby mají vlastní pole."
    warnings = (f'<a href="#warnings">Upozornění ({len(data["omezeni"])})</a>' if notes else "")
    form_class = "short" if short else "full"
    return f"""<!doctype html>
<html lang="cs"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{report} · {title}</title><style>{asset('epo.css')}{asset('epo_form.css')}</style></head>
<body><div id="toolbar" hidden>
<div class="brand">Berně<span> / EPO</span></div>
<div class="views" role="group" aria-label="Zobrazení">
<button id="form-view" type="button">Formulář</button><button id="list-view" type="button">Přehled</button></div>
<span class="variant">{warnings}{title}</span>
<button id="next-field" type="button">{quick} ↓</button><button id="print" type="button">Tisk</button>
</div>
<main><p class="privacy"><strong>Soukromá zpráva</strong> · Soubor obsahuje i údaje ze skrytých polí a podrobností formuláře.</p>
<div id="worksheet" hidden>
<nav aria-label="Části formuláře"><div class="nav-title">Elektronický formulář</div>
<div id="links">{links}<a href="#manual">Ruční kontrola</a></div>
<div class="key"><b>{headline}</b><p>{summary}</p><p>{tip}</p>
<p>Prázdná pole slouží k orientaci. Otazník označuje údaj k ručnímu ověření.</p>{remark}</div></nav>
<div class="document"><div class="form-title"><h1>{form_title}</h1><span>Pracovní náhled · {data['rok']}</span></div>
<div class="print-title">Berně · {report} · {title}</div>
<div id="warnings">{notes}</div>
<div class="paper {form_class}">{sheet}</div></div></div>
<div id="list"><header><div class="kicker">{title}</div>
<h1>{headline}</h1><p>{intro}</p>{notes}{remark}</header>
<div id="bar" hidden><label><input id="filter" type="checkbox">{label}</label>
<label><input id="pending" type="checkbox">Jen zbývající</label>
<progress aria-label="Dokončené kroky" max="1" value="0"></progress><output id="count"></output></div>
<p id="empty" hidden>V tomto výběru už nejsou další položky.</p>
{''.join(groups)}</div><section id="manual"><h2>Ruční kontrola</h2>{manual}</section>
<footer>Pracovní přehled · Nic se neodesílá. Zaškrtnutí platí jen do obnovení stránky.</footer>
<dialog id="detail" aria-labelledby="detail-title">
<div class="dialog-top"><h2 id="detail-title">Detail řádku</h2>
<button type="button" id="close">Zavřít ×</button></div><div id="detail-row"></div>
<div id="message" role="status"></div></dialog></main><script>{asset('epo.js')}</script></body></html>"""
