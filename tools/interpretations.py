"""Porovnani uplnych rocnich dokladu. Alternativy, jejich podminky a castky dodava Lean."""

from decimal import Decimal
from html import escape
from itertools import combinations
from pathlib import Path
import re

import review
from model_cli import build_receipt, money_json, run_model
from presentation import correction_value
from years import prior_losses


def calculate(data, both, purpose, strict, notes=None, skipped=()):
    if not isinstance(data, dict) or "roky" in data or "druh" in data or purpose in review.LINKED_PURPOSES:
        raise ValueError("Výklady vyžadují samostatný rok a jednotlivce.")
    if skipped and strict:
        raise ValueError("Přísné porovnání vyžaduje všechny požadované varianty včetně těch s otazníky.")
    bundle = run_model(dict(vstup=data, obeKorekce=both), "--views", parse_float=Decimal)
    year = bundle["rok"]
    if purpose == "auto":
        purpose = "tok" if any(v["castky"]["tokPoOdvodech"] is not None
                               for b in bundle["vetve"] for v in b.get("data", {}).get("varianty", [])) else "odvody"
    branches, receipts = [], []
    control = dict(ucel=purpose, uplne=not skipped, srovnatelne=not skipped, polozky=[], upozorneni=[])
    if skipped:
        control["vynechane"] = list(skipped)
    for batch in bundle["vetve"]:
        meta = {k: batch[k] for k in ("id", "revize", "nazev", "korekce", "otazka")}
        meta["subjekt"] = "poplatnik"
        if reason := batch.get("mimoRozsah"):
            if strict:
                raise ValueError(reason)
            control["uplne"] = control["srovnatelne"] = False
            for name in batch["varianty"]:
                branches.append(dict(meta, rok=year, varianta=name, stav="mimoRozsah", duvod=reason))
            continue
        computed = batch["data"]
        checked = review.annual(computed, purpose)
        review.annotate(checked, notes)
        if strict:
            review.require(checked)
        receipt = build_receipt(computed, bundle["quotes"], notes)
        index = len(receipts)
        receipts.append(dict(receipt, vstup=computed["vstup"], kontrola=checked))
        control["uplne"] &= checked["uplne"]
        control["srovnatelne"] &= checked["srovnatelne"]
        start = len(control["polozky"])
        control["upozorneni"].extend(dict(n, index=start + n["index"], vyklad=meta["id"], korekce=meta["korekce"])
                                     for n in checked["upozorneni"])
        for i, item in enumerate(checked["polozky"]):
            row = receipt["varianty"][i]
            view, = row["pouziteVyklady"]
            control["polozky"].append(dict(item, vyklad=meta["id"], korekce=meta["korekce"]))
            losses = {key: value for _, key, value, _ in prior_losses(row["radky"]) if value is not None}
            current = "nevyuzita letosni ztrata"
            if row["radky"].get(current) is not None:
                losses[current] = row["radky"][current]
            branches.append(dict(meta, rok=year, varianta=item["nazev"],
                                 stav="spocteno" if item["srovnatelne"] else "neuplne",
                                 hodnota=item["hodnota"] if item["srovnatelne"] else None,
                                 danPoBonusu=row["castky"]["danPoBonusu"], ztraty=losses,
                                 ulozeno=view["ulozenaVolba"] == view["id"], doklad=index, sloupec=i))
    return dict(druh="vyklady", rok=year, obeKorekce=both, vetve=branches, doklady=receipts,
                rozdily=list(differences(branches)), kontrola=control)


def differences(branches):
    """Rozdil je vzdy mezi dvema vetvemi jedne varianty na jedine ose."""
    by_name = {}
    for i, row in enumerate(branches):
        if row["stav"] == "spocteno":
            by_name.setdefault(row["varianta"], []).append(i)
    for indices in by_name.values():
        for i, j in combinations(indices, 2):
            a, b = branches[i], branches[j]
            if a["korekce"] == b["korekce"]:
                axis = "vyklad"
            elif a["id"] == b["id"]:
                axis = "korekce"
                if a["korekce"] == "formulare":
                    a, b, i, j = b, a, j, i
            else:
                continue
            yield dict(osa=axis, pred=i, po=j, rozdil=b["hodnota"] - a["hodnota"],
                       zmenaZtrat=a["ztraty"] != b["ztraty"])


def money(value):
    return "neurčeno" if value is None else correction_value(value) + " Kč"


def description(view):
    """Totez prirazeni ve zprave pro jednu volbu i pro cele porovnani."""
    yield f"{view['nazev']} · {view['id']} · revize {view['revize']} · pracovní hypotéza"
    yield view["predpoklad"]
    yield from view["omezeni"]
    for source in view["zdroje"]:
        yield f"{source['rozsah']} {source['cesta']} ({source['overeno']})"
    for group in view["vstupy"]:
        yield (f"{group['id']} · {group['vymezeni']} · příjmy {money(group['prijmy'])}, "
               f"výdaje {money(group['vydaje'])}")
    for allocation in view["skupiny"]:
        yield (f"{' + '.join(allocation['vstupy'])} → příspěvek k § 10 {money(allocation['zaklad'])}, "
               f"neuplatněné výdaje {money(allocation['neuplatneneVydaje'])}")
    for field, site in view.get("puvod", {}).items():
        place = f"{site['soubor']}:{site['radek']}:{site['sloupec']}" if "soubor" in site else ""
        certainty = "odhad" if site.get("stav") == "odhad" else ""
        yield " · ".join(filter(None, (field, place, site.get("zdroj"), site.get("potvrzeno"), certainty)))


def mode(row):
    return "s korekcemi" if row["korekce"] == "formulare" else "bez korekcí"


def label(row):
    return f"{row['nazev']} {mode(row)}" + (" (uložená volba)" if row.get("ulozeno") else "")


def warnings_for(control):
    warnings = list(dict.fromkeys(review.warnings(control)))
    if not control["srovnatelne"]:
        warnings.insert(0, "Porovnání je neúplné. Nelze rozhodnout o shodě všech požadovaných větví.")
    elif any(n["id"] in ("vstup.odhad", "korekce.neoverena") for n in control["upozorneni"]):
        warnings.insert(0, "Výsledky jsou podmíněné odhadem nebo neověřenou korekcí.")
    return warnings


def summaries(result):
    purpose, branches = result["kontrola"]["ucel"], result["vetve"]
    groups = {}
    for row in branches:
        rows, notes = groups.setdefault(row["varianta"], ([], []))
        if row["stav"] == "mimoRozsah":
            notes.append(f"{label(row)} · {row['duvod']}")
            continue
        values = [label(row), money(row["hodnota"])]
        if purpose != "dan":
            values.append(money(row["danPoBonusu"]))
        rows.append(values)
    for diff in result["rozdily"]:
        a, b = branches[diff["pred"]], branches[diff["po"]]
        if diff["osa"] == "vyklad":
            title = f"{a['nazev']} → {b['nazev']} {mode(b)}"
        else:
            title = f"{a['nazev']} · vliv korekcí"
        line = f"{title} · rozdíl {money(diff['rozdil'])}"
        if diff["zmenaZtrat"]:
            line += " · liší se zůstatky ztrát"
        groups[a["varianta"]][1].append(line)
    return groups


def descriptions(result):
    for b in result["vetve"]:
        if "doklad" not in b:
            continue
        row = result["doklady"][b["doklad"]]["varianty"][b["sloupec"]]
        lines = list(description(row["pouziteVyklady"][0]))
        for key, value in b["ztraty"].items():
            if value is not None and (value or key.startswith("ztrata ")):
                title = (f"Ztráta {key.split(':')[0].split()[-1]} pro další rok" if key.startswith("ztrata ")
                         else "Nevyužitá letošní ztráta")
                lines.append(f"{title} · {money(value)}")
        for change in row["korekce"]:
            lines.append(f"{change['id']} · {correction_value(change['presne'])} → "
                         f"{correction_value(change['podleFormulare'])} · {change['duvod']}")
        yield f"{b['varianta']} · {label(b)}", lines


def render(result, style="text"):
    title = f"Porovnání výkladů · {result['rok']}"
    control = result["kontrola"]
    purpose = review.PURPOSES[control["ucel"]][1]
    headers = ["Seskupení", purpose] + (["daň po bonusu"] if control["ucel"] != "dan" else [])
    groups, warnings = summaries(result), warnings_for(control)
    if style == "html":
        from report_html import details, table

        def listing(items):
            return "<ul>" + "".join(f"<li>{escape(item)}</li>" for item in items) + "</ul>"

        css = Path(__file__).with_name("report.css").read_text(encoding="utf-8")
        lines = ['<!doctype html><html lang="cs"><meta charset="utf-8">',
                 '<meta name="viewport" content="width=device-width, initial-scale=1">',
                 f'<title>{title}</title><style>{css}</style><body><header><div class="bar">',
                 f'<span class="brand">cz-tax</span><h1>{title}</h1></div></header><main>']
        for name, (rows, notes) in groups.items():
            lines.append(f"<section><h2>{escape(name)}</h2>")
            if rows:
                lines.append(f'<div class="panel">{table(headers, rows)}</div>')
            lines.append(listing(notes) + "</section>")
        if warnings:
            lines.append(f'<aside class="notice"><b>Rozsah a předpoklady</b>{listing(warnings)}</aside>')
        parts = [details(heading, listing(items)) for heading, items in descriptions(result)]
        if parts:
            lines.extend(['<section class="groups"><h2>Doklady jednotlivých větví</h2>', *parts, '</section>'])
        return "\n".join(lines + ["</main></html>"])
    md = style == "markdown"
    def safe(text):
        return re.sub(r"([\\`*_[\]<>|])", r"\\\1", text) if md else text
    lines = [("# " if md else "") + title]

    def section(heading, items):
        lines.extend(["", ("## " if md else "") + safe(heading), ""])
        lines.extend("- " + safe(item) for item in items)

    for name, (rows, notes) in groups.items():
        values = [f"{row[0]} · {row[1]}" + (f" · {headers[2]} {row[2]}" if len(row) == 3 else "") for row in rows]
        section(f"{name} · {purpose}", values + notes)
    if warnings:
        section("Rozsah a předpoklady", warnings)
    for heading, items in descriptions(result):
        section(heading, items)
    return "\n".join(lines)


def execute(args, document):
    result = calculate(document.data, args.obe_korekce, args.ucel, args.strict, document.notes(), document.skipped)
    if args.command == "report":
        return render(result, "html" if args.html else "markdown")
    return money_json(result) if args.json else render(result)
