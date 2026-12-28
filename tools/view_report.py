"""Text, Markdown a samostatne HTML nad hotovymi vysledky porovnani vykladu."""

import re

from contracts import cash_lines, readable
from linked_report import best
from presentation import correction_value
import proofs
from report_components import PRIVATE, TOOLBAR, asset, brand, details, escape, model_identity, styles, table
import review
from view_branches import personal
from view_descriptions import description, money


def mode(row):
    return "s korekcemi" if row["korekce"] == "formulare" else "bez korekcí"


def label(row):
    names = [row["nazev"]] + [item["nazev"] for item in row.get("shodneVyklady", [])]
    return f"{' = '.join(names)} {mode(row)}" + (" (uložená volba)" if row.get("ulozeno") else "")


def survey_sections(result):
    for audit in result.get("neuplneKontrakty", []):
        lines = [f"Dílčí pohyby kontraktů {money(audit['dilciTok'])} · celková daň neurčena"]
        if audit.get("prubezny"):
            lines.insert(0, f"Průběžný výpis do {audit['vypisDo']}")
        if "hotovost" in audit:
            lines.extend(cash_lines(audit["hotovost"]))
        lines.extend(f"Vynecháno {row['kontrakt']} ({', '.join(row['udalosti'])}) · {readable(row['duvod'])}"
                     for row in audit["vynechane"])
        yield f"{audit['rok']} · {audit['nazev']} · {audit['subjekt']}", lines
    for summary in result.get("zavery", []):
        docs = [d for d in result["doklady"] if d["korekce"] == summary["korekce"]]
        outcomes = {"jediny": f"Jediný společný vítěz · {summary['jedinySpolecny']}",
                    "rozdil": "Výklady mají různé vítěze bez společné možnosti.",
                    "remiza": "Remíza. Společné možnosti · " + ", ".join(summary["spolecni"]),
                    "nesplnitelne": "Alespoň v jedné větvi nikdo nesplní cíl.",
                    "neuplne": "Neúplné porovnání. Společného vítěze nelze určit."}
        lines = [outcomes[summary["stav"]]]
        if summary["uplne"]:
            lines.append(" · ".join(f"{title} {'ano' if summary[key] else 'ne'}" for title, key in (
                ("shoda částek", "shodaCastek"), ("shoda pořadí", "shodaPoradi"),
                ("shoda vítězů", "shodaVitezu"))))
        for d in docs:
            goal = d["rozhodnuti"]
            outcome = ", ".join(goal["vitezove"]) or ("nikdo nesplní cíl" if goal["uplne"] else "není známo, kolik zbude")
            lines.append(f"{d['nazev']} ({d['id']}, revize {d['revize']}) · {outcome}")
        yield "Rozhodnutí " + mode(summary), lines
    for doc in result["doklady"]:
        if doc.get("pruzkum"):
            yield f"{doc['pruzkum']} · {label(doc)}", list(best(doc))


def warnings_for(control):
    warnings = list(dict.fromkeys(review.warnings(control)))
    if not control["srovnatelne"]:
        warnings.insert(0, "Porovnání je neúplné. Nelze rozhodnout o shodě všech požadovaných větví.")
    elif any(review.notice_label(n) in ("Odhad", "Neověřená korekce") for n in control["upozorneni"]):
        warnings.insert(0, "Výsledky jsou podmíněné odhadem nebo neověřenou korekcí.")
    return warnings


def summaries(result, detail=True):
    purpose, branches = result["kontrola"]["ucel"], result["vetve"]
    groups = {}
    for row in branches:
        rows, notes = groups.setdefault(row["varianta"], ([], []))
        if "duvod" in row:
            notes.append(f"{label(row)} · {row['duvod']}")
            continue
        values = [label(row), money(row["hodnota"])]
        if ref := row.get("protiZakladu"):
            values[1] += f" · proti „{ref['varianta']}“ {money(ref['rozdil'])}"
        if purpose != "dan":
            values.append(money(row["danPoBonusu"]))
        if "zapocet" in row:
            values.append(money(row["zapocet"]))
        rows.append(values)
    unchanged = set()
    for diff in result["rozdily"]:
        a, b = branches[diff["pred"]], branches[diff["po"]]
        if not detail and not (diff["rozdil"] or diff.get("rozdilZapoctu") or diff["zmenaZtrat"]):
            unchanged.add(a["varianta"])
            continue
        if diff["osa"] == "vyklad":
            title = f"{a['nazev']} → {b['nazev']} {mode(b)}"
        else:
            title = f"{a['nazev']} · vliv korekcí"
        line = f"{title} · rozdíl {money(diff['rozdil'])}"
        if "rozdilZapoctu" in diff:
            line += f" · změna zápočtu {money(diff['rozdilZapoctu'])}"
        if diff["zmenaZtrat"]:
            line += " · liší se zůstatky ztrát"
        groups[a["varianta"]][1].append(line)
    for name in unchanged:
        if not groups[name][1]:
            groups[name][1].append("Rozdíl ve všech srovnatelných dvojicích je 0 Kč.")
    if result.get("celkem"):
        groups.update(summaries(dict(kontrola=result["kontrola"], vetve=result["celkem"],
                                     rozdily=result["rozdilyCelkem"]), detail))
    return groups


def descriptions(result, detail=True):
    compact = {}
    for b in result["vetve"]:
        if "doklad" not in b:
            continue
        doc = result["doklady"][b["doklad"]]
        row = personal(doc, b["sloupec"], b["subjekt"])
        lines = [text for view in row.get("pouziteVyklady", []) for text in description(view, detail, doc.get("subjekty"))]
        if not detail:
            if lines:
                compact.setdefault(b["varianta"], {}).update(dict.fromkeys(lines))
            continue
        for key, value in b["ztraty"].items():
            if value is not None and (value or key.startswith("ztrata ")):
                title = (f"Ztráta {key.split(':')[0].split()[-1]} pro další rok" if key.startswith("ztrata ")
                         else "Nevyužitá letošní ztráta")
                lines.append(f"{title} · {money(value)}")
        for change in row["korekce"]:
            lines.append(f"{change['id']} · {correction_value(change['presne'])} → "
                         f"{correction_value(change['podleFormulare'])} · {change['duvod']}")
        if lines:
            yield f"{b['varianta']} · {label(b)}", lines
    for name, items in compact.items():
        yield f"{name} · předpoklady", items


def html(result, title, headers, groups, warnings, surveys):
    def listing(items):
        return "<ul>" + "".join(f"<li>{escape(item)}</li>" for item in items) + "</ul>"

    css = styles()
    lines = ['<!doctype html><html lang="cs"><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">',
             f'<title>{title} · Alenka</title><style>{css}</style><body><header><div class="bar">',
             f'{brand()}<h1><span>{title}</span></h1>{TOOLBAR}</div></header><main>', PRIVATE]
    for heading, items in surveys:
        lines.append(f"<section><h2>{escape(heading)}</h2>{listing(items)}</section>")
    for name, (rows, notes) in groups.items():
        lines.append(f"<section><h2>{escape(name)}</h2>")
        if rows:
            lines.append(f'<div class="panel">{table(headers, rows)}</div>')
        lines.append(listing(notes) + "</section>")
    if warnings:
        lines.append(f'<aside class="notice"><b>Rozsah a předpoklady</b>{listing(warnings)}</aside>')
    parts = [details(heading, listing(items)) for heading, items in descriptions(result)]
    if result["doklady"]:
        parts.append(details(proofs.TITLE, listing(proofs.lines(*result["doklady"])), anchor="proofs"))
    if parts:
        lines.extend(['<section class="groups"><h2>Doklady jednotlivých větví</h2>', *parts, '</section>'])
    return "\n".join(lines + [f"</main><footer>{model_identity()}</footer><script>", asset("report_theme.js"),
                              "</script></body></html>"])


def render(result, style="text", detail=True):
    title = f"Porovnání výkladů · {result['rok']}"
    control = result["kontrola"]
    purpose = review.PURPOSES[control["ucel"]][1]
    grouped = all(b["otazka"] == "derivatives.grouping" for b in result["vetve"])
    headers = ["Seskupení" if grouped else "Výklad", review.beside_amount(purpose)]
    if control["ucel"] != "dan":
        headers.append("daň po bonusu")
    if any("zapocet" in b for b in result["vetve"]):
        headers.append("zápočet § 38f")
    groups = summaries(result, detail)
    if not detail:
        # Predpoklady jsou jiz v popisu vykladu. Ostatni upozorneni ponechame.
        ids = {b["id"] for b in result["vetve"] if "doklad" in b}
        control = dict(control, upozorneni=[n for n in control["upozorneni"] if n["id"] not in ids])
    warnings = warnings_for(control)
    surveys = list(survey_sections(result))
    if style == "html":
        return html(result, title, headers, groups, warnings, surveys)
    md = style == "markdown"
    def safe(text):
        return re.sub(r"([\\`*_[\]<>|])", r"\\\1", text) if md else text
    lines = [("# " if md else "") + title]

    def section(heading, items):
        lines.extend(["", ("## " if md else "") + safe(heading), ""])
        lines.extend("- " + safe(item) for item in items)

    for heading, items in surveys:
        section(heading, items)
    for name, (rows, notes) in groups.items():
        values = [f"{row[0]} · {row[1]}" + "".join(f" · {k} {v}" for k, v in zip(headers[2:], row[2:])) for row in rows]
        section(f"{name} · {purpose}", values + notes)
    if warnings:
        section("Rozsah a předpoklady", warnings)
    for heading, items in descriptions(result, detail):
        section(heading, items)
    if not detail and result["doklady"]:
        lines.extend(["", "Rozpis, zdroje a původ polí zobrazíte volbou --detail."])
    if md and result["doklady"]:
        section(proofs.TITLE, proofs.lines(*result["doklady"]))
    return "\n".join(lines)
