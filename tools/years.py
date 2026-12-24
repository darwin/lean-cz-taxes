#!/usr/bin/env python3
import copy
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import re

import review
from cli_help import CliParser
from model_cli import (EMPLOYMENT_INPUTS, annual_options, cell_value, form_notes, money_json,
                       read_with_document, run_model, single_person_batch)
from presentation import LABELS, display
from progress import silent, track
from scenario_names import InputFields, field_path, year_names

YEAR_KEYS = {"rok", "varianta", "zmeny", "mesicPrehledu", "odhad", "lhutaPriznani"}
AMOUNTS = dict(LABELS, zdravotni="zdravotní OSVČ", duchodove="důchodové OSVČ", obzp="zdravotní OBZP",
               socialniZamestnance="sociální zaměstnance", zdravotniZamestnance="zdravotní zaměstnance",
               odvody="odvody celkem", tokPoOdvodech="tok po odvodech")
# Pole, ktera patri jen svemu roku. Do dalsiho roku se nededi, plni je prenos nebo vstup toho roku.
YEARLY = (("povinnePojistne",), ("pojistne", "ulevaHlavniMesicu"), ("pojistne", "ulevaVedlejsiMesicu"),
          ("pojistne", "ulevaZdravotniMesicu"), ("broker",), ("drivejsiZtraty",), ("platbyDane",), ("rocniZuctovani",), ("tok",),
          ("osvc", "prechod"), ("kapital", "splaceni"), ("ostatni", "derivaty"), ("ostatni", "skupinyDerivatu"),
          ("ostatni", "akcie"), ("ostatni", "podily"), ("ostatni", "nemovitosti"), ("ostatni", "kryptoPrevody"),
          ("ostatni", "prijateDary"), ("volbaVykladu",), ("prace", "potvrzeni"), ("prace", "vraceno"),
          ("pausalniRezim", "zaplaceneZalohy"), ("pausalniRezim", "oznamenePasmo"),
          ("pojistne", "duchodoveZalohy"), ("pojistne", "zdravotniZalohy"))


def amount(cell):
    """Castka z radku tabulky. Pomlcka znamena, ze radek pro variantu neplati."""
    if cell in (None, "-"):
        return None
    if isinstance(cell, dict):
        return Fraction(cell["citatel"], cell["jmenovatel"])
    return Fraction(cell.replace(" ", "").replace(",", ".") if isinstance(cell, str) else cell)


def merge(base, patch):
    """Zmeny proti predchozimu roku: objekty se spojuji, null pole odebere."""
    result = copy.deepcopy(base)
    for key, value in patch.items():
        if value is None:
            result.pop(key, None)
        elif isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return InputFields(result, patch.paths) if isinstance(patch, InputFields) else result


def carry_interest(fields, source_year, prefix=""):
    """Urokum z roku 2020 zachovame i po zmene nazvu pole puvodni limit a odkaz na podklad."""
    if source_year == 2020 and isinstance(fields, dict):
        for old, new in (("uroky", "urokyStare"), ("urokyMesicu", "urokyStareMesicu")):
            if prefix + old in fields:
                value = fields.pop(prefix + old)
                if value or prefix + new not in fields:
                    fields[prefix + new] = value


def inherited(variant, source_year):
    # Cesty k vypisu predchoziho roku nepatri k letosnimu zadani.
    result = copy.deepcopy(dict(variant))
    carry_interest(result.get("odpocty"), source_year)
    for path in YEARLY:
        parent = result
        for key in path[:-1]:
            parent = parent.get(key, {})
        # Chybny typ skupiny ponechame rocni kontrole s cestou k poli.
        if isinstance(parent, dict):
            parent.pop(path[-1], None)
    for claim in savings_claims(result.get("prace")):
        claim.pop("zaProsinec", None)
    return result


def savings_claims(parent):
    # Chybny typ ponechame rocni kontrole.
    claims = parent.get("prispevekNaSporeni") if isinstance(parent, dict) else None
    return [claim for claim in claims if isinstance(claim, dict)] if isinstance(claims, list) else []


def december_savings(previous, claims, payers=None):
    """§ 3 odst. 3 zakona c. 324/2025 Sb.: prispevek za prosinec se plati v lednu a cerpa az letosni limit osvobozeni."""
    for slip in (previous.get("prace") or {}).get("vyplaty", []):
        value = slip.get("prispevekNaSporeni", {}).get("castka")
        if slip["mesic"] != 12 or not value:
            continue
        payer = slip["platce"] if payers is None else payers[slip["platce"]]
        yield value, payer, next((claim for claim in claims if claim.get("platce") == payer), None)


def read_years(data, notes=None, *, comparing=False):
    years = data.get("roky") if isinstance(data, dict) else None
    if not isinstance(years, list) or len(years) < 2 or set(data) - {"roky", "korekce"}:
        raise ValueError("vstup musí být objekt s polem roky o aspoň dvou letech")
    result = []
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
        entry = year_names(entry, i)
        own = entry["varianta"] if "varianta" in entry else merge(
            inherited(result[-1]["vlastni"], result[-1]["rok"]), entry["zmeny"])
        selected = own.get("volbaVykladu")
        if (("volbaVykladu" in own and (not isinstance(selected, dict) or set(selected) != {"kontrakty"}))
                or (isinstance(own.get("ostatni"), dict) and "skupinyDerivatu" in own["ostatni"])):
            raise ValueError(f"roky[{i}]: skupiny derivátů a výklady vyžadují samostatný rok.")
        result.append({**annual_options(data), "rok": entry["rok"], "vlastni": copy.deepcopy(own),
                       "mesicPrehledu": month, "lhutaPriznani": term, "odhad": entry.get("odhad")})
    from contracts import reconcile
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


def prior_losses(rows):
    """Skutecne vyuziti i zustatek cteme z vysledku, nikoli z pozadavku uplatnit."""
    for label, value in rows.items():
        if label.startswith("ztrata ") and label.endswith(": pro dalsi rok"):
            year = int(label.split()[1].rstrip(":"))
            yield year, label, value, rows[f"ztrata {year}: uplatneno"]


def losses(rows):
    return [{"rok": year, "uplatneno": cell_value(used), "proDalsiRok": cell_value(remaining)}
            for year, _, remaining, used in prior_losses(rows)]


def carry(previous, variant, year, month, pending, term, *, employer=False, payers=None):
    """Doplni do varianty hodnoty z predchoziho roku. Vraci seznam prenosu a poznamky, co prenest neslo."""
    carried, notes = [], []
    source, rows, payments = previous["rok"], previous["vysledek"]["radky"], previous["vysledek"]["platby"]

    def record(field, value, origin, row):
        carried.append({"pole": field, "hodnota": value, "puvod": origin, "zdroj": row})

    def group(parent, key, prefix=""):
        # Pri prenosu cteme tyto objekty jeste pred kontrolou rocniho vstupu.
        value = parent.get(key, {})
        if not isinstance(value, dict):
            raise ValueError(f"rok {year}: $.varianty[0].{prefix}{key} musí být objekt")
        return value

    # § 34 odst. 1: zustatky drivejsich ztrat a letosni ztrata, v poradi od nejstarsi.
    losses = [(year, amount(value), label) for year, label, value, _ in prior_losses(rows) if amount(value)]
    if amount(rows.get("nevyuzita letosni ztrata")):
        losses.append((source, amount(rows["nevyuzita letosni ztrata"]), "nevyuzita letosni ztrata"))
    if losses and "drivejsiZtraty" in variant:
        notes.append("drivejsiZtraty jsou zadány ručně, ztráty z předchozích let se nepřenášejí")
    elif losses:
        variant["drivejsiZtraty"] = []
        for origin, value, label in sorted(losses):
            # Ztrata se v priznani uvadi v celych Kc, zlomek koruny proto nepreneseme.
            whole = int(value)
            variant["drivejsiZtraty"].append({"rok": origin, "zustatek": whole, "uplatnit": whole})
            record(f"drivejsiZtraty[{len(variant['drivejsiZtraty']) - 1}].zustatek", whole, origin, label)

    # Stejne obdobi jako v platebnim kalendari. Pozdejsi splatnosti pockaji na dalsi rok.
    advances, later = list(pending), []
    amounts = {a["mesic"]: a["castka"] for a in payments.get("zalohyDalsiObdobi") or []}
    if amounts:
        query = {"rok": source, "lhutaPriznani": previous["lhutaPriznani"], "dalsiLhutaPriznani": term}
        if previous["vysledek"].get("odhad"):
            query["odhad"] = previous["vysledek"]["odhad"]
        for due in run_model(query, "terminy")["zalohyDane"]:
            m = due["mesic"]
            if m in amounts:
                target = advances if int(due["den"][:4]) == year else later
                target.append((source, amounts[m], m))
    if advances:
        employed = employer or any(key in variant for key in EMPLOYMENT_INPUTS)
        paid = group(variant, "platbyDane") if "platbyDane" in variant else None
        if "pausalniRezim" in variant:
            notes.append(f"Zálohy podle § 38a za {year} se do paušálního režimu nepřenášejí. "
                         "Při nesplnění § 7a zadejte skutečné úhrady v pausalniRezim.zaplaceneZalohy.")
        elif paid is not None and "ostatniDanoveZalohy" in paid:
            notes.append("platbyDane.ostatniDanoveZalohy jsou zadány ručně, zálohy podle § 38a se nepřenášejí")
        elif paid is None and employed:
            notes.append("zálohy podle § 38a nepřeneseny: u zaměstnání chybí platbyDane.srazeneZalohy")
        else:
            total = sum(value for _, value, _ in advances)
            # Bez zamestnani zadne srazene zalohy nejsou, objekt plateb proto zalozime se znamou nulou.
            variant.setdefault("platbyDane", {"srazeneZalohy": 0})["ostatniDanoveZalohy"] = total
            for origin, value, due in advances:
                record("platbyDane.ostatniDanoveZalohy", value, origin, f"zaloha § 38a splatna v mesici {due}")

    # V propojenem planu patri uplatneni prava primo osobe a platce je ID firmy.
    linked = payers is not None
    prefix = "" if linked else "prace."
    for value, payer, claim in december_savings(previous["vysledek"], savings_claims(variant if linked else variant.get("prace")), payers):
        if claim is None:
            notes.append(f"povinný příspěvek na spoření za prosinec {source} ({value} Kč) nepřenesen: "
                         f"{prefix}prispevekNaSporeni nemá v roce {year} plátce {payer}")
        elif "zaProsinec" in claim:
            notes.append(f"{prefix}prispevekNaSporeni.zaProsinec plátce {payer} je zadán ručně, příspěvek z roku {source} se nepřenáší")
        else:
            claim["zaProsinec"] = value
            record(f"{prefix}prispevekNaSporeni.zaProsinec", value, source, "příspěvek na spoření za prosinec")

    # Prehledy za predchozi rok urcuji zalohy obou pojistnych od mesice po podani.
    business = "osvc" in variant and "pausalniRezim" not in variant
    insurance = group(variant, "pojistne")
    worked = payments["duchodoveMesicuVykonu"]
    active = previous["vstup"].get("pojistne", {}).get("zdravotniZalohy", {}).get("cinnost")
    # Obe pojistna deli zaklad mesici, v nichz cinnost aspon zcasti trvala.
    # Rozpis zdravotnich zaloh je vyjmenuje, jinak je zna duchodove pojistne.
    months = len(active) if active is not None else worked
    schedules = (
        ("duchodoveZalohy", "danovyZaklad", "dilci zaklad § 7", "duchodoveZalohy", worked),
        ("zdravotniZalohy", "vymerovaciZaklad", "zdravotni: vymerovaci zaklad § 3a", "zdravotniZalohy",
         12 if months is None else months))
    for key, base_key, row, paid_key, months in schedules:
        base = amount(rows.get(row))
        if not business or base is None or not months:
            continue
        if "prehled" in group(insurance, key, "pojistne."):
            notes.append(f"pojistne.{key}.prehled je zadán ručně, základ z roku {source} se nepřenáší")
            continue
        if month is None:
            notes.append(f"pojistne.{key} nepřeneseny: chybí mesicPrehledu roku {year}")
            continue
        schedule = variant.setdefault("pojistne", {}).setdefault(key, {})
        # Prehled uvadi zaklad v celych Kc, zaporny zaklad se do prehledu nepise.
        whole = max(int(base), 0)
        schedule["prehled"] = {"mesic": month, base_key: whole, "mesicuVykonu": int(months)}
        record(f"pojistne.{key}.prehled.{base_key}", whole, source, row)
        if key == "zdravotniZalohy" and active is None and worked is None:
            notes.append(f"pojistne.{key}.prehled předpokládá činnost po celý rok {source}")
        last = (payments.get(paid_key) or [None])[-1]
        if "dosavadniZaloha" not in schedule and last is not None:
            schedule["dosavadniZaloha"] = last
            record(f"pojistne.{key}.dosavadniZaloha", last, source, f"{key}: zaloha za prosinec")
    return carried, notes, later


def compute(years, notify=silent, calculate=annual_model):
    results, pending = [], []
    for entry in track(years, "Počítám roky", notify):
        variant = copy.deepcopy(entry["vlastni"])
        carried, notes = [], []
        if results:
            carried, notes, pending = carry(results[-1], variant, entry["rok"], entry["mesicPrehledu"], pending, entry["lhutaPriznani"])
        try:
            outcome = assess(entry, variant, calculate)
        except ValueError as error:
            raise ValueError(f"rok {entry['rok']}: {str(error).removeprefix('chyba: ')}") from None
        results.append({"rok": entry["rok"], "lhutaPriznani": entry["lhutaPriznani"],
                        "vstup": variant, "historie": entry.get("historie", []), "prenosy": carried, "poznamky": notes, "vysledek": outcome})
    return results


def summary(results):
    years = [{"rok": r["rok"], "lhutaPriznani": r["lhutaPriznani"], "castky": {k: r["vysledek"]["castky"].get(k) for k in AMOUNTS},
              "ztraty": losses(r["vysledek"]["radky"]),
              "korekce": r["vysledek"]["korekce"], "omezeniKorekci": r["vysledek"]["omezeniKorekci"],
              "prenosy": r["prenosy"], "poznamky": r["poznamky"], "vstup": r["vstup"],
              **({"odhad": r["vysledek"]["odhad"]} if r["vysledek"].get("odhad") else {})} for r in results]
    for y, r in zip(years, results):
        if r.get("historie"):
            y["historie"] = r["historie"]
        for key in ("pouziteVyklady", "broker"):
            if key in r["vysledek"]:
                y[key] = r["vysledek"][key]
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
