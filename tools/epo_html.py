"""Samostatny navod nebo kontrola EPO bez sitovych pozadavku."""

from html import escape
from itertools import groupby
from pathlib import Path

from epo import formatted
from epo_fields import INPUT, MANUAL
from epo_transfer import STATES
from epo_xml import encode
from presentation import signed

HERE = Path(__file__).parent


def asset(name):
    return (HERE / name).read_text(encoding="utf-8")


def checkbox(label):
    return f'<input type="checkbox" aria-label="{escape(label)}">'


def item(row, check):
    title = escape(row["nazev"])
    number = escape(row["radek"])
    state = row["stav"] if check else {INPUT: "input", MANUAL: "manual"}.get(row["akce"], "result")
    tag = STATES[state] if check else row["akce"]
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
    notes = "".join(f'<p class="notice">{escape(text)}</p>' for text in data["omezeni"] + data["poznamky"])
    groups = []
    for section, rows in groupby(data["radky"], lambda r: r["oddil"]):
        items = "".join(item(r, check) for r in rows)
        groups.append(f"<section><h2>{escape(section)}</h2>{items}</section>")
    manual = "".join(f'<label class="task extra">{checkbox(text)}<span>{escape(text)}</span></label>'
                     for text in data["rucne"])
    label = "Jen neshody" if check else "Jen k vyplnění"
    title = f"{data['formular']} · {data['rok']} · {escape(data['varianta'])}"
    return f"""<!doctype html>
<html lang="cs"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{report} · {title}</title><style>{asset('epo.css')}</style></head>
<body><main><header><div class="kicker"><b>cz-tax</b> {title}</div>
<h1>{headline}</h1><p>{intro}</p>{notes}</header>
<div id="bar" hidden><label><input id="filter" type="checkbox">{label}</label>
<label><input id="pending" type="checkbox">Jen zbývající</label>
<progress aria-label="Dokončené kroky" max="1" value="0"></progress><output id="count"></output></div>
<p id="empty" hidden>V tomto výběru už nejsou další položky.</p>
{''.join(groups)}<section><h2>Ruční kontrola</h2>{manual}</section>
<footer>Pracovní přehled · Nic se neodesílá. Zaškrtnutí platí jen do obnovení stránky.</footer>
<div id="message" role="status"></div></main><script>{asset('epo.js')}</script></body></html>"""
