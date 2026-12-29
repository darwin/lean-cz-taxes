#!/usr/bin/env python3
import copy
from decimal import Decimal
from pathlib import Path
import re

import review
from cli_help import CliParser
from contract_history import reconcile
from model_cli import annual_options, cell_value, form_notes, money_json, read_with_document, run_model, single_person_batch
from presentation import LABELS, display
from progress import silent, track
from scenario_names import InputFields, field_path, year_names
from year_transfers import PersonalTransfers, due_advances, prior_losses

YEAR_KEYS = {"rok", "varianta", "zmeny", "mesicPrehledu", "odhad", "lhutaPriznani"}
AMOUNTS = dict(LABELS, zdravotni="zdravotní OSVČ", duchodove="důchodové OSVČ", obzp="zdravotní OBZP",
               socialniZamestnance="sociální zaměstnance", zdravotniZamestnance="zdravotní zaměstnance",
               odvody="odvody celkem", tokPoOdvodech="zbude po odvodech")


def expand(rows):
    """Rok se zmenami prevezme vstup predchoziho roku. Dedeni pocita Lean, puvodni nazvy poli pripojime k vysledku."""
    written = [row["varianta"] if "varianta" in row else row["zmeny"] for row in rows]
    if not any("zmeny" in row for row in rows):
        return written
    query = {"roky": [{k: row[k] for k in ("rok", "varianta", "zmeny") if k in row} for row in rows]}
    values = run_model(query, "rozbal", parse_float=Decimal)
    return [InputFields(own, fields.paths) if isinstance(fields, InputFields) else own for own, fields in zip(values, written)]


def read_years(data, notes=None, *, comparing=False):
    years = data.get("roky") if isinstance(data, dict) else None
    if not isinstance(years, list) or len(years) < 2 or set(data) - {"roky", "korekce"}:
        raise ValueError("vstup musí být objekt s polem roky o aspoň dvou letech")
    rows = []
    for i, entry in enumerate(years):
        if not isinstance(entry, dict) or set(entry) - YEAR_KEYS:
            raise ValueError(f"roky[{i}] smí obsahovat jen: {', '.join(sorted(YEAR_KEYS))}")
        if type(entry.get("rok")) is not int:
            raise ValueError(f"roky[{i}].rok musí být celé číslo")
        if ("varianta" in entry) == ("zmeny" in entry):
            raise ValueError(f"roky[{i}] musí obsahovat právě jedno z polí varianta a zmeny")
        if i == 0 and "zmeny" in entry:
            raise ValueError("první rok musí obsahovat pole varianta")
        key = "varianta" if "varianta" in entry else "zmeny"
        if not isinstance(entry[key], dict):
            raise ValueError(f"roky[{i}].{key} musí být objekt")
        if i and entry["rok"] != years[i - 1]["rok"] + 1:
            raise ValueError("roky musí následovat bezprostředně po sobě")
        term = entry.get("lhutaPriznani", 3)
        if type(term) is not int or term not in (3, 4, 6):
            raise ValueError(f"roky[{i}].lhutaPriznani musí být 3, 4 nebo 6 měsíců")
        month = entry.get("mesicPrehledu")
        if month is not None and (type(month) is not int or month not in range(1, 13)):
            raise ValueError(f"roky[{i}].mesicPrehledu musí být měsíc 1 až 12")
        rows.append(year_names(entry, i))
    result = []
    for i, (entry, own) in enumerate(zip(rows, expand(rows))):
        selected = own.get("volbaVykladu")
        if (("volbaVykladu" in own and (not isinstance(selected, dict) or set(selected) != {"kontrakty"}))
                or (isinstance(own.get("ostatni"), dict) and "skupinyDerivatu" in own["ostatni"])):
            raise ValueError(f"roky[{i}]: skupiny derivátů a výklady vyžadují samostatný rok.")
        result.append({**annual_options(data), "rok": entry["rok"], "vlastni": copy.deepcopy(own),
                       "mesicPrehledu": entry.get("mesicPrehledu"), "lhutaPriznani": entry.get("lhutaPriznani", 3),
                       "odhad": entry.get("odhad")})
    return reconcile(result, notes, comparing=comparing)


def annual_query(entry, variant):
    query = dict(annual_options(entry), varianty=[variant])
    if entry["odhad"] is not None:
        query["odhad"] = entry["odhad"]
    return query


def annual_model(query):
    """Doklad roku obsahuje i puvodni castky z vypisu brokera."""
    return run_model(query, parse_float=Decimal)


def assess(entry, variant, calculate=annual_model):
    """Rok bez vyhlasenych parametru se pocita s predpokladem a vysledek ho nese."""
    data = single_person_batch(annual_query(entry, variant), calculate)
    return dict(data["varianty"][0], odhad=data.get("odhad"))


def losses(rows):
    return [{"rok": year, "uplatneno": cell_value(used), "proDalsiRok": cell_value(remaining)}
            for year, _, remaining, used in prior_losses(rows)]


def carry(previous, variant, year, month, pending, term, *, employer=False, payers=None):
    """Doplni vstup a vrati prenosy, poznamky a platby splatne az v dalsim roce."""
    transfers = PersonalTransfers(previous, variant, year)
    transfers.losses()
    advances, later = due_advances(previous, year, pending, term)
    transfers.tax_advances(advances, employer)
    transfers.regime_entry()
    transfers.savings(payers)
    transfers.insurance(month)
    return transfers.carried, transfers.notes, later


def prepare_year(entry, previous, pending):
    """Prenosy doplnime do kopie. Pri dalsim prepoctu zaciname ze stejneho zadani."""
    variant = copy.deepcopy(entry["vlastni"])
    carried, notes = [], []
    if previous is not None:
        carried, notes, pending = carry(previous, variant, entry["rok"], entry["mesicPrehledu"], pending,
                                        entry["lhutaPriznani"])
    record = dict(rok=entry["rok"], lhutaPriznani=entry["lhutaPriznani"], vstup=variant,
                  historie=entry.get("historie", []), prenosy=carried, poznamky=notes)
    return record, pending


def compute(years, notify=silent, calculate=annual_model):
    results, pending = [], []
    for entry in track(years, "Počítám roky", notify):
        record, pending = prepare_year(entry, results[-1] if results else None, pending)
        try:
            record["vysledek"] = assess(entry, record["vstup"], calculate)
        except ValueError as error:
            raise ValueError(f"rok {entry['rok']}: {str(error).removeprefix('chyba: ')}") from None
        results.append(record)
    return results


def annual_summary(record):
    result = record["vysledek"]
    row = dict(rok=record["rok"], lhutaPriznani=record["lhutaPriznani"],
               castky={k: result["castky"].get(k) for k in AMOUNTS}, ztraty=losses(result["radky"]),
               korekce=result["korekce"], omezeniKorekci=result["omezeniKorekci"],
               prenosy=record["prenosy"], poznamky=record["poznamky"], vstup=record["vstup"])
    if result.get("odhad"):
        row["odhad"] = result["odhad"]
    if record.get("historie"):
        row["historie"] = record["historie"]
    for key in ("pouziteVyklady", "broker"):
        if key in result:
            row[key] = result[key]
    return row


def summary(results):
    years = [annual_summary(record) for record in results]
    total = {}
    for key in AMOUNTS:
        values = [y["castky"][key] for y in years]
        # Tok lze secist jen tehdy, kdyz ho zna kazdy rok. Ostatni castky chybeji v letech, kterych se netykaji.
        missing = any(v is None for v in values) if key == "tokPoOdvodech" else all(v is None for v in values)
        total[key] = None if missing else sum(v or 0 for v in values)
    return {"roky": years, "soucet": total}


def evaluate(entries, purpose, document, notify=silent):
    """Stejny vystup a stejna upozorneni pro oba prikazy nad radou let."""
    records = compute(entries, notify)
    result = summary(records)
    control = review.series(records, purpose)
    if document:
        review.annotate(control, document.notes())
        for entry, row in zip(entries, result["roky"]):
            if row.get("pouziteVyklady") and entry.get("zdroje"):
                origin = {k: v for k, v in entry["zdroje"].items() if k.startswith(("broker.", "volbaVykladu."))}
                row["pouziteVyklady"] = [dict(v, puvod=origin) for v in row["pouziteVyklady"]]
        for row, section in zip(result["roky"], document.sections):
            if section.imported:
                row["prevzato"] = section.imported
    result["kontrola"] = control
    return result


def shift(years, field, value, origin):
    """Presune castku pole z roku puvodu do roku nasledujiciho a porovna odvody obou let."""
    field = field_path(field)
    index = next((i for i, y in enumerate(years) if y["rok"] == origin), None)
    if index is None or index + 1 >= len(years):
        raise ValueError("--z-roku musí být rok, po kterém následuje další rok výpočtu")
    moved = copy.deepcopy(years)
    for entry, sign in ((moved[index], -1), (moved[index + 1], 1)):
        parent = entry["vlastni"]
        *path, key = field.split(".")
        for part in path:
            parent = parent.setdefault(part, {})
        if sign < 0 and key not in parent:
            raise ValueError(f"v roce {entry['rok']} chybí pole {field_path(field, czech=True)}, není co přesunout")
        parent[key] = parent.get(key, 0) + sign * value
        if parent[key] < 0:
            raise ValueError(f"přesun by v roce {entry['rok']} dal záporné pole {field_path(field, czech=True)}")
    before, after = summary(compute(years)), summary(compute(moved))
    return {"pole": field, "castka": value, "zRoku": origin,
            "roky": [{"rok": b["rok"], "odvodyPred": b["castky"]["odvody"], "odvodyPo": a["castky"]["odvody"],
                      "rozdil": a["castky"]["odvody"] - b["castky"]["odvody"]}
                     for b, a in zip(before["roky"], after["roky"])],
            "rozdilCelkem": after["soucet"]["odvody"] - before["soucet"]["odvody"]}


def cell(value):
    if isinstance(value, dict):
        return f"{value['citatel']}/{value['jmenovatel']}"
    return "-" if value is None else display(value)


def reference_label(info):
    kind = "snímek" if info["typ"] == "snimek" else "scénář"
    return f"Převzato – {kind} {info['soubor']}, varianta {info['varianta']}"


def details(y):
    lines = []
    if "prevzato" in y:
        lines.append("- " + reference_label(y["prevzato"]))
    if y.get("odhad"):
        e = y["odhad"]
        lines.append(f"- odhad podle pravidel období {e['pravidlaRoku']}: průměrná mzda {cell(e['prumernaMzda'])} Kč, "
                     f"minimální mzda {cell(e['minimalniMzda'])} Kč (předpoklad)")
    lines += [f"- {c['pole']} = {cell(c['hodnota'])} Kč, původ rok {c['puvod']} ({c['zdroj']})" for c in y["prenosy"]]
    lines += [f"- Ztráta {loss['rok']}, uplatněno {cell(loss['uplatneno'])} Kč, "
              f"do dalšího roku {cell(loss['proDalsiRok'])} Kč" for loss in y["ztraty"]]
    return lines


def text(result, moved=None):
    years = result["roky"]
    width = max(len(v) for v in AMOUNTS.values())
    lines = [" | ".join(["".ljust(width)] + [(str(y["rok"]) + (" odhad" if y.get("odhad") else "")).rjust(12) for y in years]
                        + ["součet".rjust(12)])]
    for key, label in AMOUNTS.items():
        if all(y["castky"][key] is None for y in years):
            continue
        lines.append(" | ".join([label.ljust(width)] + [cell(y["castky"][key]).rjust(12) for y in years]
                                + [cell(result["soucet"][key]).rjust(12)]))
    lines.append("Lhůty přiznání v měsících – " + ", ".join(f"{y['rok']} ({y['lhutaPriznani']})" for y in years))
    for y in years:
        if any(y.get(k) for k in ("prevzato", "ztraty", "prenosy", "poznamky", "odhad", "korekce", "omezeniKorekci")):
            lines += ["", f"Rok {y['rok']}"]
        lines.extend(details(y))
        lines += [f"- {note}" for note in form_notes(y)]
        lines += [f"- {note}" for note in y["poznamky"]]
    if moved:
        lines += ["", f"Přesun {cell(moved['castka'])} Kč v poli {moved['pole']} z roku {moved['zRoku']} do roku {moved['zRoku'] + 1}"]
        lines += [f"- {r['rok']}: odvody {cell(r['odvodyPred'])} → {cell(r['odvodyPo'])} Kč ({r['rozdil']:+,} Kč)".replace(",", " ")
                  for r in moved["roky"]]
        lines.append(f"- celkem {moved['rozdilCelkem']:+,} Kč".replace(",", " "))
    return "\n".join(lines)


def main():
    parser = CliParser(description="Spočítat navazující roky včetně přenesených ztrát a záloh.",
                       epilog="Podrobnosti najdete v doc/vstup/roky.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="řada let v Markdownu nebo JSON")
    parser.add_argument("--json", action="store_true", help="výsledek v JSON")
    parser.add_argument("--presun", nargs=2, metavar=("POLE", "CASTKA"), help="např. osvc.zivnost 100000")
    parser.add_argument("--z-roku", type=int, help="rok, ze kterého se částka přesouvá do roku následujícího")
    review.add_options(parser)
    args = parser.parse_args()
    if args.presun and not re.fullmatch(r"[0-9]+", args.presun[1]):
        parser.error("--presun vyžaduje pole a částku v celých Kč, například osvc.zivnost 100000")
    try:
        data, document = read_with_document(args.soubor)
        years = read_years(data)
        result = evaluate(years, args.ucel, document)
        control = result["kontrola"]
        if args.strict:
            review.require(control)
        moved = None
        if args.presun:
            moved = shift(years, args.presun[0], int(args.presun[1]), args.z_roku if args.z_roku is not None else years[0]["rok"])
    except (ValueError, OSError) as error:
        parser.exit(1, f"chyba: {str(error).removeprefix('chyba: ')}\n")
    if args.json:
        print(money_json(dict(result, presun=moved) if moved else result))
    else:
        print(review.present(text(result, moved), control))


if __name__ == "__main__":
    main()
