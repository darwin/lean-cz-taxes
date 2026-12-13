"""Terminalove prehledy pro cz-tax nad stejnymi daty jako strojove vystupy."""

from decimal import Decimal

import years
from model_cli import money_json
from scenarios import leaves


def display(value):
    """Cisla zobrazi stejne jako v zapisu scenare, vcetne presnych haleru."""
    if value is None:
        return "—"
    if type(value) in (int, Decimal):
        return format(value, ",f" if isinstance(value, Decimal) else ",d").replace(",", " ").replace(".", ",")
    return money_json(value)


def position(site):
    return f"{site['soubor']}:{site['radek']}:{site['sloupec']}"


def location(site, status=True):
    details = [position(site)]
    if status and site.get("stav") == "odhad":
        details.append("odhad")
    if site.get("zdroj"):
        details.append(site["zdroj"])
    if site.get("potvrzeno"):
        details.append("potvrzeno " + site["potvrzeno"])
    return ", ".join(details)


def diagnostic(term, error):
    blocks = []
    for i, issue in enumerate(error.issues):
        field = issue.get("pole")
        missing = issue["druh"] == "chybi" and error.owners
        message = f"Chybí hodnota {field}" if missing else issue["zprava"]
        lines = [term.pair("Chyba", message, "error")]
        if field and not missing:
            lines.append(term.pair("Pole", field, "dim"))
        if error.owners:
            lines.append(term.pair("Oddíl", ", ".join(error.owners[i]), "dim"))
        lines.append(term.pair("Místo", position(issue), "dim", "accent"))
        if issue.get("zdroj"):
            lines.append(term.pair("Zdroj", issue["zdroj"], "dim"))
        blocks.append("\n".join(lines))
    if error.owners:
        blocks.append(term.line("Doplňte hodnotu místo otazníku."))
    if error.ready:
        blocks.append(term.line("Pro zpracování hotových variant použijte --ready.", "accent"))
    return "\n\n".join(blocks)


def pending(term, entries):
    blocks = []
    # Nejprve oddily s otaznikem, pak odhady a nakonec uzavrene oddily.
    for entry in sorted(entries, key=lambda e: (not e["chybi"], not e["odhady"])):
        name = entry.get("nazev") or entry.get("prevzato", {}).get("varianta")
        heading = (name + "  ·  " if name else "") + str(entry["rok"])
        rows, styles = [], {}
        for key, label, style in (("chybi", "Chybí", "error"), ("odhady", "Odhad", "warn")):
            for site in entry[key]:
                styles[len(rows), 0] = style
                styles[len(rows), 2] = "dim"
                rows.append([label, site["pole"], position(site), site.get("zdroj", "—")])
        if not rows:
            blocks.append(term.pair(heading, "Bez označených odhadů a otazníků.", "bold", "ok"))
        else:
            blocks.append(term.line(heading, "bold") + "\n"
                          + term.table(["Stav", "Pole", "Místo", "Zdroj"], rows, styles=styles))
    return "\n\n".join(blocks)


def notices(term, control):
    """Spojime opakovana upozorneni, vzdy se zachovanim dotcenych osob nebo let."""
    lines = []
    for entry in control.get("vynechane", []):
        fields = ", ".join(f"{e['pole']} ({location(e)})" for e in entry["chybi"])
        lines.append(term.pair("Vynecháno", f"{entry['nazev']} · chybí {fields}", "warn"))
    grouped = {}
    series = len({v["rok"] for v in control["polozky"]}) > 1
    for note in control["upozorneni"]:
        key = (note["id"], note["pole"], note["zprava"], note["druh"])
        grouped.setdefault(key, []).append(str(note["rok"]) if series else note["nazev"])
    for (code, field, message, kind), owners in grouped.items():
        who = ", ".join(owners)
        if code == "vstup.odhad":
            lines.append(term.pair("Odhad", f"{field} · {who}", "warn"))
        else:
            label = "Předpoklad" if kind == "predpoklad" else "Omezení"
            lines.append(term.pair(label, f"{who} · {field} · {message}", "warn"))
    return "\n".join(lines)


def check(term, info, control):
    summary = "Roky " + ", ".join(map(str, info["roky"])) if "roky" in info else (
        f"Rok {info['rok']}, počet variant {len(info['varianty'])}.")
    if control["srovnatelne"]:
        status = term.pair("✓ V pořádku.", summary, "ok")
    else:
        status = term.pair("Omezené srovnání", summary, "warn")
    return "\n\n".join(filter(None, (status, notices(term, control))))


def show(term, data, groups, document):
    def fields(values, sources):
        topics = {}
        for key, value in leaves(values):
            topic = key.partition(".")[0] if "." in key else "Základní údaje"
            topics.setdefault(topic, []).append((key, value, sources.get(key)))
        for topic, entries in topics.items():
            lines = [term.line(topic, "bold")]
            for key, value, site in entries:
                shown = str(value) if key in ("rok", "odhad.pravidlaRoku") else display(value)
                estimate = site and site.get("stav") == "odhad"
                lines.append(term.pair(key, shown, "accent", "warn" if estimate else ""))
                if site:
                    lines.append(term.line("  ↳ " + location(site), "warn" if estimate else "dim"))
            yield "\n".join(lines)

    blocks = list(fields({k: data[k] for k in ("rok", "korekce", "odhad") if k in data}, data["puvod"]))
    if document.skipped:
        blocks.append(term.line("Vynechané varianty · " + ", ".join(e["nazev"] for e in document.skipped), "warn"))
    for group, section in zip(groups, document.sections):
        header = "Rok " + section.name if document.series else "Varianta " + section.name
        blocks.append(term.line(header, "accent"))
        if section.imported:
            blocks.append(term.line(years.reference_label(section.imported), "dim"))
        values = {**section.options.as_object(), **group["vstup"]}
        values.pop("nazev", None)
        blocks.extend(fields(values, group["puvod"]))
        for transfer in group.get("prenosy", []):
            blocks.append(term.pair(transfer["pole"], f"z roku {transfer['puvod']} · {transfer['zdroj']}", "dim"))
        blocks.extend(term.line(note, "warn") for note in group.get("poznamky", []))
    return "\n\n".join(blocks)
