"""Prosty text a terminalove prehledy pro alenka nad stejnymi daty jako strojove vystupy."""

from collections import Counter

import review
import years
from model_cli import form_notes, money_json
from presentation import (HEADERS, calculation, change_text, component_changes, correction_status,
                          correction_value, display, money, more_or_less, numeric, purpose_label, settlement, signed, summary_line,
                          tax_base_change)
from scenario_fields import displayed_changes, displayed_fields
from scenario_ledgers import LABELS
from scenario_names import field_path
from scenario_reader import pointer, position


def location(site, status=True):
    """U zmenene hodnoty pokracuje vlastni misto zapisem zmeny, hodnotou pred ni a mistem v zakladu."""
    details = [position(site)]
    change = site.get("zmena", {})
    if status and site.get("stav") == "odhad":
        details.append("odhad")
    if site.get("zdroj"):
        details.append(site["zdroj"])
    if confirmed := change.get("potvrzeno") if change else site.get("potvrzeno"):
        details.append("potvrzeno " + confirmed)
    if "presne" in change:
        details.append("přesně " + display(change["presne"]))
    if change:
        details.append(f"{change_text(change)} z {location(change['puvod'], status)}")
    return ", ".join(details)


def diagnostic(term, error, control=None):
    blocks = []
    if control:
        # Pri prisne kontrole zachovame vsechna mista, ale spolecny duvod vysvetlime jednou.
        grouped = {}
        blocking = (n for n in control["upozorneni"] if n["druh"] != "predpoklad")
        for issue, note in zip(error.issues, blocking):
            owner = f"{note['rok']} / {note['nazev']}"
            field = review.notice_field(control, note["pole"])
            grouped.setdefault((note["zprava"], field), []).append(f"{owner} · {position(issue)}")
        for (message, field), places in grouped.items():
            lines = [term.pair("Chyba", message, "error"), term.pair("Pole", field, "dim")]
            lines.extend(term.pair("Místo", place, "dim", "accent") for place in places)
            blocks.append("\n".join(lines))
        assumptions = [n for n in control["upozorneni"] if n["druh"] == "predpoklad"]
        blocks.append(notices(term, dict(control, upozorneni=assumptions)))
        return "\n\n".join(filter(None, blocks))
    for i, issue in enumerate(error.issues):
        field = issue.get("pole")
        missing = issue.get("stav") == "chybi" and error.owners
        message = f"Chybí hodnota {issue.get('zadano', field)}" if missing else issue["zprava"]
        lines = [term.pair("Chyba", message, "error")]
        mark = pointer(issue)
        if mark and len(mark[0]) <= term.columns:
            lines.extend([term.line(mark[0], "bold"), term.line(mark[1], "error")])
        elif field and not missing:
            lines.append(term.pair("Pole", field, "dim"))
        if error.owners:
            lines.append(term.pair("Oddíl", ", ".join(error.owners[i]), "dim"))
        if "soubor" in issue:
            lines.append(term.pair("Místo", position(issue), "dim", "accent"))
        blocks.append("\n".join(lines))
    if error.owners and any(issue.get("stav") == "chybi" for issue in error.issues):
        blocks.append(term.line("Doplňte hodnotu místo otazníku."))
    if error.ready:
        blocks.append(term.line("Pro zpracování hotových variant použijte --pripravene.", "accent"))
    return "\n\n".join(blocks)


def pending_label(site):
    if choices := site.get("moznosti"):
        amounts = " nebo ".join(str(x) for x in choices)
        if site.get("otazka") == "foreignCredit.rounding":
            return f"{site['pole']} · {display(site['uhrn'])} Kč → {amounts} Kč"
        return f"{site['pole']} · z {display(site['uhrn'])} Kč potvrďte {amounts} Kč"
    return site["pole"]


def broker_totals(group):
    broker = group.get("broker", {})
    for key, row in zip(broker.get("prodeje", []), broker.get("vstup", {}).get("ostatni", {}).get("akcie", [])):
        yield (f"Prodej {key} · tržba {display(row['trzba'])} Kč · nákup {display(row['porizovaciCena'])} Kč"
               f" · poplatky {display(row['vydaje'])} Kč")
    for total in broker.get("soucty", []):
        ids = ", ".join(total["udalosti"])
        yield (f"Stát {total['stat']} · {ids} · příjem {display(total['prijemKc'])} Kč"
               f" · srážka {display(total['danKc'])} Kč")


PENDING_GROUPS = ("chybi", "odhady", "otevreneVyklady", "posledniPotvrzeni")


def pending_name(entry):
    return entry.get("nazev") or entry.get("prevzato", {}).get("varianta")


def pending_groups(entries, document):
    """Dedene udaje se shodnym mistem, otazkou i vypoctenymi moznostmi spojime za rok."""
    by_site = {}
    for entry, section in zip(entries, document.sections):
        subjects = section.subjects or document.data.get("subjekty")
        name = pending_name(entry)
        for key in PENDING_GROUPS:
            for site in entry.get(key, []):
                site = dict(site, pole=field_path(site["pole"], subjects, czech=True))
                ref = (entry["rok"], key, money_json(site))
                by_site.setdefault(ref, (site, []))[1].append(name)
    groups = {}
    for (year, key, _), (site, names) in by_site.items():
        group = groups.setdefault((year, tuple(names)), dict(rok=year, nazev=", ".join(filter(None, names)),
                                                             chybi=[], odhady=[], otevreneVyklady=[], posledniPotvrzeni=[]))
        group[key].append(site)
    closed = [e for e in entries if not any(e.get(k) for k in PENDING_GROUPS)]
    return [*groups.values(), *closed]


def plain_pending(entries):
    lines = []
    for entry in entries:
        title = pending_name(entry)
        lines.append(str(entry["rok"]) + (" / " + title if title else ""))
        for key, label in (("chybi", "Chybí"), ("odhady", "Odhad")):
            for site in entry[key]:
                lines.append(f"  {label} – {pending_label(site)} ({location(site, status=False)})")
        for site in entry.get("otevreneVyklady", []):
            lines.append(f"  Výklad – {pending_label(site)}. {site['zprava']}")
        for site in entry.get("posledniPotvrzeni", []):
            lines.append(f"  Potvrzeno – {site['pole']} ({location(site)})")
        if not any(entry.get(k) for k in PENDING_GROUPS):
            lines.append("  Bez označených odhadů a otazníků.")
    return "\n".join(lines)


def pending(term, entries, document):
    entries = pending_groups(entries, document)
    if not term:
        return plain_pending(entries)
    blocks = []
    # Nejprve oddily s otaznikem, pak odhady a nakonec uzavrene oddily.
    for entry in sorted(entries, key=lambda e: (not e["chybi"], not e["odhady"])):
        name = pending_name(entry)
        heading = (name + "  ·  " if name else "") + str(entry["rok"])
        rows, styles = [], {}
        for key, label, style in (("chybi", "Chybí", "error"), ("odhady", "Odhad", "warn")):
            for site in entry[key]:
                styles[len(rows), 0] = style
                styles[len(rows), 2] = "dim"
                rows.append([label, pending_label(site), position(site), site.get("zdroj", "—")])
        for site in entry.get("otevreneVyklady", []):
            rows.append(["Výklad", pending_label(site), position(site), site["zprava"]])
        for site in entry.get("posledniPotvrzeni", []):
            rows.append(["Potvrzeno " + site["potvrzeno"], site["pole"], position(site), site.get("zdroj", "—")])
        if not rows:
            blocks.append(term.pair(heading, "Bez označených odhadů a otazníků.", "bold", "ok"))
        else:
            blocks.append(term.line(heading, "bold") + "\n"
                          + term.table(["Stav", "Pole", "Místo", "Zdroj"], rows, styles=styles))
    return "\n\n".join(blocks)


def owners(entries):
    return ", ".join(name + (" / " + subject if subject else "") for name, subject in entries)


def notices(term, control, describe=owners):
    """Spojime opakovana upozorneni, vzdy se zachovanim dotcenych osob nebo let. Pruzkum popise skupinu kombinaci najednou."""
    lines = []
    for entry in control.get("vynechane", []):
        reason = review.skipped_reason(entry, lambda e: f"{review.notice_field(control, e['pole'])} ({location(e)})")
        lines.append(term.pair("Vynecháno", f"{entry['nazev']} · {reason}", "warn"))
    grouped = {}
    series = len({v["rok"] for v in control["polozky"]}) > 1
    for note in control["upozorneni"]:
        key = (note["id"], review.notice_field(control, note["pole"]), note["zprava"], review.notice_label(note))
        subject = control["polozky"][note["index"]].get("subjekt")
        grouped.setdefault(key, []).append((str(note["rok"]) if series else note["nazev"], subject))
    for (code, field, message, label), entries in grouped.items():
        who = describe(entries)
        if code == "vstup.odhad":
            lines.append(term.pair("Odhad", f"{field} · {who}", "warn"))
        elif code.startswith("pausalni.") and "subjekt" not in control["polozky"][0]:
            lines.append(term.pair(who, message, "accent" if code == "pausalni.uhrada" else "warn"))
        else:
            heading = "Omezení" if label == "Neúplné" else label
            lines.append(term.pair(heading, f"{who} · {field} · {message}", "warn"))
    return "\n".join(lines)


def check(term, info, control):
    summary = "Roky " + ", ".join(map(str, info["roky"])) if "roky" in info else (
        f"Rok {info['rok']}, počet variant {len(info['varianty'])}.")
    if not term:
        prefix = "V pořádku. " if control["srovnatelne"] else "Vstup lze spočítat jen v omezeném rozsahu. "
        if surveys := info.get("pruzkumy"):
            summary += " Dostupné průzkumy (--pruzkum) · " + ", ".join(surveys)
        return review.with_warnings(prefix + summary, control)
    summary += "  ·  " + (LABELS.get(control["ucel"]) or purpose_label(control))
    if control["srovnatelne"]:
        status = term.pair("✓ V pořádku.", summary, "ok")
    else:
        status = term.pair("Omezené srovnání", summary, "warn")
    surveys = term.pair("Průzkumy (--pruzkum)", ", ".join(info["pruzkumy"])) if "pruzkumy" in info else ""
    return "\n\n".join(filter(None, (status, notices(term, control), surveys)))


INPUT_TOPICS = {"osvc": "Samostatná činnost", "pojistne": "Pojistné", "odpocty": "Odpočty",
                "platbyDane": "Platby daně", "rocniZuctovani": "Roční zúčtování", "osobni": "Osobní údaje",
                "tok": "Peněžní tok", "pausalniRezim": "Paušální režim", "odhad": "Parametry roku"}


def shown_fields(term, values, sources, names=None):
    """Nazvy, hodnoty a puvod jsou pro oba vypisy stejne. Jen v terminalu radime pole podle temat."""
    topics = {}
    for path, key, value in displayed_fields(values, sources, names):
        site = sources.get(path)
        shown = str(value) if key in ("rok", "odhad.pravidlaRoku") else display(value)
        if not term:
            suffix = f"  ({location(site)})" if site else ""
            yield f"  {key} = {shown}{suffix}"
            continue
        topic = key.partition(".")[0] if "." in key else "Základní údaje"
        lines = topics.setdefault(topic, [])
        estimate = site and site.get("stav") == "odhad"
        lines.append(term.pair(key, shown, "accent", "warn" if estimate else ""))
        if site:
            lines.append(term.line("  ↳ " + location(site), "warn" if estimate else "dim"))
    for topic, lines in topics.items():
        yield "\n".join([term.line(INPUT_TOPICS.get(topic, topic), "bold"), *lines])


def show(term, data, document):
    version = f"Verze scénáře {data['verzeScenare']}"
    blocks = [term.line(version, "dim") if term else version]
    root = {k: data[k] for k in ("rok", "korekce", "odhad") if k in data}
    blocks.extend(shown_fields(term, root, data["puvod"]))
    if document.skipped:
        names = ", ".join(e["nazev"] for e in document.skipped)
        blocks.append(term.line("Vynechané varianty · " + names, "warn") if term else "Vynechané varianty – " + names)
    groups = data["roky" if document.series else "varianty"]
    for group, section in zip(groups, document.sections):
        header = "Rok " + section.name if document.series else section.name
        if term and not document.series:
            header = "Varianta " + header
        blocks.append(term.line(header, "accent") if term else header)
        if section.imported:
            label = years.reference_label(section.imported)
            blocks.append(term.line(label, "dim") if term else "  " + label)
        values = {**section.options.as_object(), **group["vstup"]}
        values.pop("nazev", None)
        blocks.extend(shown_fields(term, values, group["puvod"], section.table_names))
        for text in broker_totals(group):
            blocks.append(term.line(text, "accent") if term else "  " + text)
        for transfer in group.get("prenosy", []):
            key, year, source = transfer["pole"], transfer["puvod"], transfer["zdroj"]
            blocks.append(term.pair(key, f"z roku {year} · {source}", "dim") if term else f"  ↳ {key} z roku {year} ({source})")
        for note in group.get("poznamky", []):
            blocks.append(term.line(note, "warn") if term else f"  {note}")
    return ("\n\n" if term else "\n").join(blocks)


def summary_table(term, records, control, totals=None):
    """Hlavni sloupec vybira kontrola ucelu. Neuplne odvody ani tok nevydavame za vysledek."""
    series = totals is not None
    target = review.PURPOSES[control["ucel"]][0]
    amounts = HEADERS
    combined = target in ("odvody", "tokPoOdvodech")
    keys = [k for k in amounts if k == target or (combined and any(v["castky"].get(k) is not None for v in records))]
    flags = review.statuses(control)
    estimates = any("Odhad" in labels for labels in flags)
    labeled = series and (any(flags) or any(v.get("prevzato") for v in records))
    headers = (["Rok"] if series else []) + (["Varianta"] if not series or labeled else [])
    headers += [amounts[k] for k in keys]
    first = len(headers) - len(keys)
    focus = first + keys.index(target)
    rows, styles = [], {}

    def cells(values, complete):
        return [numeric(values.get(k)) if complete or k not in ("odvody", "tokPoOdvodech") else "—" for k in keys]

    for i, (record, item) in enumerate(zip(records, control["polozky"])):
        label = record.get("prevzato", {}).get("varianta", "") if series else item["nazev"]
        if flags[i]:
            label = " · ".join(filter(None, (label, *flags[i])))
            styles[i, first - 1] = "warn"
        prefix = ([str(record["rok"])] if series else []) + ([label or "—"] if not series or labeled else [])
        values = {**record["castky"], target: item["hodnota"]}
        rows.append(prefix + cells(values, item["uplne"]))
    if series and target in totals:
        if estimates:
            styles[len(rows), 1] = "warn"
        prefix = ["Celkem"] + (["S odhadem" if estimates else ""] if labeled else [])
        rows.append(prefix + cells(totals, control["uplne"]))
    compact = [*range(first), focus]
    if target == "tokPoOdvodech" and "odvody" in keys:
        compact.insert(-1, first + keys.index("odvody"))
    if combined and not control["uplne"] and "danPoBonusu" in keys:
        compact.insert(first, first + keys.index("danPoBonusu"))
    return term.table(headers, rows, right=range(first, len(headers)), focus=focus, compact=compact,
                      total=series and target in totals, styles=styles)


def amount_details(term, amounts, complete=True):
    rows = [[label, numeric(amounts[key])] for key, label in years.AMOUNTS.items()
            if amounts[key] is not None and (complete or key not in ("odvody", "tokPoOdvodech"))]
    return term.table(["Položka", "Kč"], rows, right=(1,))


def estimate(term, result):
    if not (values := result.get("odhad")):
        return ""
    return term.pair("Parametry odhadu", f"průměrná mzda {display(values['prumernaMzda'])} Kč, "
                     f"minimální mzda {display(values['minimalniMzda'])} Kč, "
                     f"rozhodný příjem dohody {display(values['rozhodnyPrijemDohody'])} Kč", "warn")


def run(term, result, control, detail, surveys=()):
    records = result["varianty"]
    mode = correction_status(result)
    blocks = [term.line(f"Rok {result['rok']}  ·  {purpose_label(control)}  ·  v Kč", "bold"),
              term.pair("Průzkumy (--pruzkum)", ", ".join(surveys)) if surveys else "",
              summary_table(term, records, control), notices(term, control), estimate(term, result)]
    for v in records:
        for note in form_notes(v, correction_value):
            blocks.append(term.pair(v["nazev"], note, "warn"))
    blocks.append(term.line(mode + ("" if detail else "  ·  Rozpis přes --detail"), "dim"))
    blocks.extend(breakdown(term, result, control, detail))
    return "\n\n".join(filter(None, blocks))


def breakdown(term, result, control, detail):
    """Rozpis kazde varianty. Bez --detail jen vyporadani dane, kdyz se na nej uzivatel pta."""
    records, blocks = result["varianty"], []
    coverage = review.annual(result, "odvody")["polozky"] if detail else control["polozky"]
    for v, item, scope in zip(records, control["polozky"], coverage):
        source = result["vstup"]["varianty"][item["oddil"]]
        if (detail or control["ucel"] == "doplatek") and "spoluprace" not in source:
            rows = settlement(v, source)
            if rows:
                blocks.append(term.line(v["nazev"], "accent") + "\n" +
                              term.table(["Vypořádání DPFO", "Částka"], rows, right=(1,), total=True))
        if detail:
            lines = [term.line(v["nazev"], "accent"), amount_details(term, v["castky"], scope["uplne"])]
            if "zaklad" in v and scope["srovnatelne"] and any(
                    b["nazev"] == v["zaklad"] and b["srovnatelne"] for b in coverage):
                delta = v["rozdilProtiZakladu"]
                lines.append(term.pair("Proti variantě", v["zaklad"]))
                lines.append(term.pair("Rozdíl odvodů v Kč", signed(delta["odvody"])))
                cash = delta["tokPoOdvodech"]
                lines.append(term.pair("Zbude", "—" if cash is None else more_or_less(cash)))
            for group, rows in calculation(v, scope["uplne"]):
                lines.append(term.table([group, "Hodnota"], rows, right=(1,)))
            blocks.append("\n".join(lines))
    return blocks


def plain_diff(comparisons, control):
    purpose = control["ucel"]
    field, label = review.PURPOSES[purpose]
    lines = []
    for c in comparisons:
        lines.append(f"{c['nazev']} proti variantě {c['zaklad']}")
        for change in c["zmeny"]:
            lines.append(f"  {change['pole']}: {display(change['pred'])} → {display(change['po'])}")
        if not c["srovnatelne"]:
            lines.append("  Nelze porovnat odvody ani to, kolik zbude." if purpose in ("odvody", "tok")
                         else f"  Nelze porovnat ({label}).")
            continue
        delta = c["rozdily"][0]
        if purpose not in ("tok", "odvody"):
            lines.append(f"  {label}, rozdíl {money(delta[field])}")
            if "ucast" in delta:
                lines.append(f"  účast na pojištění {delta['ucast']['pred'] or '—'} → {delta['ucast']['po'] or '—'}")
        else:
            cash = delta["tokPoOdvodech"]
            detail = "nelze porovnat, kolik zbude" if cash is None else f"zbude {more_or_less(cash)}"
            lines.append(f"  rozdíl odvodů {money(delta['odvody'])}, {detail}")
    return review.with_warnings("\n".join(lines) or "Žádná odvozená varianta.", control)


def diff(term, computed, comparisons, control, detail):
    comparisons = [dict(pair, zmeny=list(displayed_changes(pair["zmeny"]))) for pair in comparisons]
    if not term:
        return plain_diff(comparisons, control)
    year = computed["rok"]
    records = {v["nazev"]: v for v in computed["varianty"]}
    target = review.PURPOSES[control["ucel"]][0]
    keys = ["odvody", "tokPoOdvodech"] if target in ("odvody", "tokPoOdvodech") and any(
        c["rozdily"] and c["rozdily"][0]["tokPoOdvodech"] is not None for c in comparisons) else [target]
    headers = ["Varianta", "Proti variantě"] + (["Δ odvody", "Δ zbude"] if len(keys) == 2 else ["Rozdíl"])
    focus = 2 + keys.index(target)
    rows, styles, extra = [], {}, []
    for i, change in enumerate(comparisons):
        name, base = change["nazev"], change["zaklad"]
        row = [name, base]
        if change["srovnatelne"]:
            delta = change["rozdily"][0]
            row.extend(signed(delta[key]) for key in keys)
            estimate = any(review.notice_label(n) == "Odhad" for n in change["upozorneni"])
            if detail or len(comparisons) <= 3:
                extra.append(term.line(summary_line(name, base, control["ucel"], delta.get(target), estimate)))
            if "ucast" in delta:
                status = delta["ucast"]
                extra.append(term.pair(name, f"účast na pojištění {status['pred'] or '—'} → {status['po'] or '—'}"))
        else:
            row.extend(["—"] * len(keys))
            row[focus] = "Nesrovnatelné"
            styles[i, focus] = "warn"
        rows.append(row)
        if detail:
            fields = [[c["pole"], display(c["pred"]), display(c["po"])] for c in change["zmeny"]]
            extra.append(term.line(f"{name} proti variantě {base}", "bold") + "\n"
                         + (term.table(["Pole", "Před", "Po"], fields, right=(1, 2)) or "Žádné změny polí."))
            if change["srovnatelne"] and (tax := tax_base_change(records[base], records[name])):
                extra.append(term.line(tax))
            if change["srovnatelne"] and control["ucel"] in ("tok", "odvody"):
                breakdown = component_changes(records[base], records[name])
                if breakdown:
                    extra.append(term.table(["Složka v Kč", "Před", "Po", "Rozdíl"], breakdown,
                                            right=(1, 2, 3), focus=3, total=True))
    blocks = [term.line(f"Rozdíly {year}  ·  {purpose_label(control)}  ·  v Kč", "bold"),
              term.table(headers, rows, right=(2, 3), focus=focus, compact=() if detail else (0, 1, focus), styles=styles)
              or "Žádná odvozená varianta.", notices(term, control), *extra]
    if not detail and comparisons:
        blocks.append(term.line("Změny jednotlivých polí zobrazí --detail.", "dim"))
    return "\n\n".join(filter(None, blocks))


TRANSFER_COLUMNS = {
    "Ztráta na vstupu": ("drivejsiZtraty",),
    "Zálohy DPFO": ("platbyDane.ostatniDanoveZalohy",),
    "Důchodové": ("pojistne.duchodoveZalohy.prehled.danovyZaklad", "pojistne.duchodoveZalohy.dosavadniZaloha"),
    "Zdravotní": ("pojistne.zdravotniZalohy.prehled.vymerovaciZaklad", "pojistne.zdravotniZalohy.dosavadniZaloha"),
}


def transfer_table(term, records):
    """Kazdy puvod ma vlastni radek, i kdyz se v jednom roce sejde vice ztrat nebo zaloh."""
    groups = {}
    for record in records:
        for entry in record["prenosy"]:
            group = groups.setdefault((record["rok"], entry["puvod"]), {})
            field = entry["pole"]
            if field.startswith("drivejsiZtraty[") and field.endswith("].zustatek"):
                field = "drivejsiZtraty"
            group.setdefault(field, Counter())[years.cell(entry["hodnota"])] += 1
    if not groups:
        return ""
    used = {field for group in groups.values() for field in group}
    columns = {name: fields for name, fields in TRANSFER_COLUMNS.items() if used.intersection(fields)}
    # Novy druh prenosu ukazeme pod puvodnim nazvem, dokud nema vlastni sloupec.
    for field in sorted(used.difference(*columns.values())):
        columns[field] = (field,)

    def cell(group, fields):
        if not any(field in group for field in fields):
            return "—"
        parts = []
        for field in fields:
            values = group.get(field, {})
            parts.append(" + ".join(f"{n} × {v}" if n > 1 else v for v, n in values.items()) or "—")
        return " / ".join(parts)

    rows = [[f"{source} → {target}", *(cell(group, fields) for fields in columns.values())]
            for (target, source), group in sorted(groups.items())]
    headers = ["Roky přenosu", *columns]

    def narrow():
        blocks = []
        for origin, *values in rows:
            lines = [term.line(origin, "accent")]
            lines.extend(term.pair(key, value, "dim") for key, value in zip(columns, values) if value != "—")
            blocks.append("\n".join(lines))
        return "\n\n".join(blocks)

    title = "Přenosy v Kč"
    if any(len(fields) == 2 for fields in columns.values()):
        title += "  ·  U pojistného je vlevo základ, vpravo dosavadní záloha."
    table = term.table(headers, rows, right=range(1, len(headers)), focus=0, narrow=narrow)
    return term.line(title, "bold") + "\n" + table


def series(term, result, detail):
    records, control = result["roky"], result["kontrola"]
    period = f"{records[0]['rok']}–{records[-1]['rok']}"
    blocks = [term.line(f"Roky {period}  ·  {purpose_label(control)}  ·  v Kč", "bold"),
              summary_table(term, records, control, result["soucet"]), notices(term, control)]
    if not detail:
        blocks.append(transfer_table(term, records))
    for record in records:
        lines = []
        for view in record.get("pouziteVyklady", []):
            lines.append(term.line(f"Hypotéza {view['nazev']} · {view['id']} · pohyby kontraktů {view['tokKontraktu']} Kč"))
        if detail:
            lines.append(amount_details(term, record["castky"]))
            lines.append(term.pair("Lhůta přiznání v měsících", str(record["lhutaPriznani"])))
            lines.extend(term.line(line) for line in years.details(record))
        lines.extend(term.line(note, "warn") for note in form_notes(record, correction_value))
        lines.extend(term.line(note, "warn") for note in record["poznamky"])
        if lines:
            blocks.append("\n".join([term.line(f"Rok {record['rok']}", "bold"), *lines]))
    if detail:
        blocks.append(term.line("Součet za celé období", "bold") + "\n" + amount_details(term, result["soucet"]))
    else:
        blocks.append(term.line("Lhůty, ztráty a zdroje přenosů zobrazí --detail.", "dim"))
    return "\n\n".join(filter(None, blocks))


def comparison(term, diff, intro, details):
    from snapshots import result_label
    lines = [term.line(intro[0], "bold")]
    for message, key in zip(intro[1:3], ("shodaVstupu", "shodaVysledku")):
        lines.append(term.line(message, "ok" if diff[key] else "warn"))
    lines.extend(term.line(note, "warn") for note in intro[3:])
    blocks = ["\n".join(lines)]
    groups = {"vstupy": "Vstupní pole", "udaje": "Původ a jistota", "vysledky": "Výsledky osob",
              "prehled": "Přehled let", "prenosy": "Přenosy", "kontrola": "Rozsah odpovědi",
              "model": "Model", "podklady": "Podklady", "predpisy": "Znění předpisů",
              "pravidla": "Citace", "vety": "Věty", "vyklady": "Výklady", "podrobnosti": "Podrobnosti"}
    counts = [[title, str(len(diff[key]))] for key, title in groups.items() if diff.get(key)]
    if counts:
        blocks.append(term.table(["Oblast", "Změněné položky"], counts, right=(1,)))
    if details is not None:
        blocks.extend(term.line(line) for line in details)
    else:
        for record in diff["vysledky"]:
            state = {"pridano": " · přidáno", "odebrano": " · odebráno"}.get(record.get("stav"), "")
            blocks.append(term.line(result_label(record) + state, "bold"))
            if not state:
                rows = []
                for item in record.get("castky", []):
                    before, after = item.get("pred"), item.get("po")
                    delta = after - before if type(before) is int and type(after) is int else None
                    rows.append([years.AMOUNTS.get(item["pole"], item["pole"]),
                                 numeric(before), numeric(after), signed(delta)])
                if rows:
                    blocks.append(term.table(["Částka v Kč", "Před", "Po", "Rozdíl"], rows, right=(1, 2, 3), focus=3))
        if counts:
            blocks.append(term.line("Všechny změny zobrazí --detail.", "dim"))
    return "\n\n".join(blocks)
