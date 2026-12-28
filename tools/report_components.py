"""Spolecne prvky samostatnych HTML zprav. Uzivatelske udaje vkladame jako text."""

from html import escape as encode
from pathlib import Path

from presentation import unbroken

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
