"""Soukrome snimky vypoctu a jejich porovnani bez cteni cest prevzatych ze snimku."""

from decimal import Decimal
import hashlib

from model_cli import build_receipt, money_json, run_model, with_quotes
from private_files import read_private
from progress import silent, track
import review
import scenario_ledgers
from scenario_names import input_names
from scenario_reader import model_path_error
from scenarios import compile_document
from snapshot_diff import amendments, changes, differences, references
from snapshot_format import (LEDGER_SCHEMAS, LINKED_SCHEMA, LINKED_YEARS_SCHEMA, SCHEMA, VIEWS_SCHEMA,
                             digest, law_digests, load, load_bytes, parse, save, seal, version)
from snapshot_rows import documents, rows
import years


def read_input(path, root=None, names=(), ready=False, survey=None, views=False):
    if path.suffix.lower() == ".json":
        if names or ready or survey is not None:
            raise ValueError("Výběr variant pro snímek vyžaduje scénář v Markdownu.")
        raw = read_private(path)
        return input_names(parse(raw)), {path.name: hashlib.sha256(raw).hexdigest()}, None
    files = {}
    document = compile_document(path, root, files, names=names, ready=ready, survey=survey, views=views)
    return document.data, files, document


def calculate(data, purpose, strict, notes, notify):
    """Zachyti take ucinnou podobu vstupu po vsech prenosech."""
    computed = []
    quotes = None

    def capture(query):
        # Vsechny roky snimku pouzivaji stejny sestaveny model a soubor citaci.
        nonlocal quotes
        if quotes is None:
            result, quotes = with_quotes(query)
        else:
            result = run_model(query, parse_float=Decimal)
        computed.append(result)
        return result

    if isinstance(data, dict) and "roky" in data:
        entries = years.read_years(data, notes)
        if notes:
            notes = [entry["zdroje"] for entry in entries]
        records = years.compute(entries, notify, capture)
        control = review.series(records, purpose)
        result = years.summary(records)
    else:
        notify("Počítám varianty")
        expanded = capture(data)
        control = review.annual(expanded, purpose)
        result = {"vstup": expanded["vstup"]}
    review.annotate(control, notes)
    if strict:
        review.require(control)
    receipts = [build_receipt(row, quotes, notes[i:i+1] if notes and "roky" in data else notes)
                for i, row in enumerate(track(computed, "Připravuji doklady", notify))]
    return dict(result, kontrola=control, doklady=receipts)


def selected_ledger(data, views, both):
    """Neslucitelne volby odmitneme pred nactenim modelu."""
    if both and not views:
        raise ValueError("Pro --obe-korekce zadejte také --vyklady.")
    ledger = scenario_ledgers.standalone(data)
    if views and ledger:
        label = scenario_ledgers.LABELS[ledger]
        raise ValueError(f"{label[0].upper() + label[1:]} nemá výklady k porovnání. Vynechte --vyklady.")
    return ledger


def create(data, files, purpose="auto", strict=False, notes=None, notify=silent, subjects=(),
           *, views=False, both=False, skipped=(), replay=False):
    """Kazdy druh vypoctu urcuje i format sveho snimku."""
    ledger = selected_ledger(data, views, both)
    # Stary snimek porovnavame podle overeneho vstupu vcetne drive ignorovanych null.
    original = data
    data = input_names(data, replay=replay)
    notify("Ověřuji verzi modelu")
    model = version()
    linked = isinstance(data, dict) and data.get("druh") == "propojeny"
    if views:
        from interpretations import calculate as compare_views
        notify("Porovnávám výklady")
        schema = VIEWS_SCHEMA
        result = compare_views(data, both, purpose, strict, notes, skipped, subjects)
    elif linked:
        if "roky" in data:
            from linked_years import calculate as calculate_linked
            schema = LINKED_YEARS_SCHEMA
        else:
            from linked import calculate as calculate_linked
            schema = LINKED_SCHEMA
        result = calculate_linked(data, purpose, subjects, strict, notes, detailed=True)
    elif subjects or purpose in review.LINKED_PURPOSES:
        raise ValueError("Tento výběr vyžaduje propojený plán.")
    elif ledger:
        schema = LEDGER_SCHEMAS[ledger]
        result = scenario_ledgers.module(ledger).checked(data, purpose, notes)
    else:
        schema = SCHEMA
        result = calculate(data, purpose, strict, notes, notify)

    notify("Ověřuji otisky")
    laws = law_digests(documents(result))
    if model != version(recheck=True):
        raise ValueError("Model se během výpočtu změnil. Zopakujte výpočet nad jednou verzí.")
    rows(result)  # Jmena vystupnich osob musi byt jednoznacna uz pri ulozeni.
    return seal(schema, model, files, original if replay else data, laws, result,
                subjects=subjects if linked else None, notes=notes)


def recalculate(old, notify):
    """Pouzijeme jen overeny vstup a volby. Ze snimku neprebirame prikazy ani cesty k souborum."""
    saved = old["vysledek"]
    try:
        return create(old["vstup"], {}, saved["kontrola"]["ucel"],
                      notes=old.get("udaje"), notify=notify, subjects=old.get("subjekty", []),
                      views=old["schema"] == VIEWS_SCHEMA, both=saved.get("obeKorekce", False),
                      skipped=saved["kontrola"].get("vynechane", []), replay=True)
    except ValueError as error:
        if "neznámý výklad" in str(error):
            raise ValueError(f"Přepočet nedostupný. Původní doklad zůstává ve snímku. {error}") from None
        raise


def compare(old, new=None, notify=silent, *, summary=False):
    replay = new is None
    if replay:
        new = recalculate(old, notify)
    if old["schema"] != new["schema"]:
        raise ValueError("Srovnávejte dva snímky stejného druhu plánu.")
    notify("Porovnávám snímky")
    diff = differences(old, new, replay=replay)
    return comparison_summary(old, new, diff) if summary else diff


def comparison_summary(old, new, diff):
    """Zmenu dokladu oddelime od zmeny castek. U obou stran zachovame ucel a omezeni srovnani."""
    def side(snapshot):
        return {"verzeAlenky": snapshot["model"].get("verzeAlenky"), "kontrola": snapshot["vysledek"]["kontrola"]}

    counts = {key: len(items) for key, items in diff.items() if isinstance(items, list) and items}
    keys = ("rok", "nazev", "subjekt", "otazka", "id", "rezim", "stav", "castky", "platby")
    amounts = [{key: row[key] for key in keys if key in row} for row in diff["vysledky"]
               if "castky" in row or "platby" in row or "stav" in row]
    return {"schema": "cz-tax.snapshot-summary/1", "prepocet": diff["prepocet"],
            "shodaVstupu": diff["shodaVstupu"], "shodaVysledku": diff["shodaVysledku"],
            "pred": side(old), "po": side(new), "poctyZmen": counts, "castkyAPlatby": amounts,
            "nedostupne": diff.get("nedostupne", [])}


def introduction(diff):
    lines = ["Přepočet uloženého vstupu" if diff["prepocet"] else "Porovnání dvou snímků"]
    lines.append("Přeložený vstup se shoduje." if diff["shodaVstupu"] else "Přeložený vstup se změnil.")
    lines.append("Výsledek včetně dokladů se shoduje." if diff["shodaVysledku"]
                 else "Výsledek nebo doklad se změnil.")
    if diff.get("nedostupne"):
        lines.append("Přepočet nedostupný pro " + ", ".join(diff["nedostupne"]) + ". Doklad zůstává ve snímku.")
    elif diff["shodaVstupu"] and not diff["shodaVysledku"]:
        if any("castky" in v or "platby" in v for v in diff["vysledky"]):
            lines.append("Při stejném zadání se změnily částky nebo platby. Porovnejte níže uvedené řádky a pravidla.")
        else:
            lines.append("Částky i platby zůstaly stejné. Rozdíl je v podrobnostech výsledku nebo dokladu.")
    if diff["model"] and not diff["shodaVstupu"]:
        lines.append("Změnil se i model. Pro oddělení jeho vlivu přepočítejte původní snímek příkazem snimek porovnej bez druhého souboru.")
    if diff["podklady"] and diff["shodaVstupu"]:
        lines.append("Změnily se podklady, ale přeložené údaje zůstaly stejné.")

    return lines


def result_label(row):
    name = f"{row['rok']} / {row['nazev']}"
    return f"{name} / {row['id']} / {row['rezim']}" if "rezim" in row else name


def details(diff):
    lines = []

    def show(item):
        def side(key):
            return money_json(item[key]) if key in item else "—"
        return f"{item['pole']}  {side('pred')} → {side('po')}"

    for entry in diff["model"]:
        lines.append("Model / " + show(entry))
    for entry in diff["vstupy"]:
        kind = "Vazba" if entry in diff.get("vazby", []) else "Vstup"
        lines.append(kind + " / " + show(entry))
    for entry in diff["udaje"]:
        lines.append("Původ a jistota / " + show(entry))
    for entry in diff["prehled"]:
        title = "Rozhodnutí" if entry["pole"].startswith(("zaver.", "rozhodnuti.", "skupiny.")) else "Přehled let"
        lines.append(title + " / " + show(entry))
    for entry in diff.get("podrobnosti", []):
        lines.append("Podrobnosti / " + show(entry))
    for section, label in (("podklady", "Podklady"), ("predpisy", "Znění předpisů"), ("pravidla", "Citace"),
                           ("vety", "Věty"), ("vyklady", "Výklady"), ("prenosy", "Přenosy mezi roky"),
                           ("kontrola", "Rozsah odpovědi")):
        if diff[section]:
            lines.append(label + "  " + ", ".join(item["pole"] for item in diff[section]))
    for v in diff["vysledky"]:
        status = {"pridano": " (přidáno)", "odebrano": " (odebráno)"}.get(v.get("stav"), "")
        lines.append(result_label(v) + status)
        for section, title in (("castky", "Částky v Kč"), ("platby", "Platby"), ("radky", "Řádky"),
                               ("korekce", "Korekce"), ("deklarace", "Deklarace"), ("vyklady", "Výklady"),
                               ("pouziteVyklady", "Použité výklady"), ("vetev", "Větev")):
            for entry in v.get(section, []):
                change = ""
                if section == "castky" and all(type(entry.get(k)) is int for k in ("pred", "po")):
                    change = f" ({entry['po'] - entry['pred']:+d} Kč)"
                lines.append(f"  {title} / {show(entry)}{change}")
    return lines


def explanation(diff):
    return "\n".join(introduction(diff) + details(diff))


def execute_snapshot(args, data, files, document, term, notify):
    # V propojenem planu patri cil pruzkumu jedinemu subjektu, vyber tu proto nechame na vypoctu.
    purpose = document.purpose(args.ucel) if document and (args.vyklady or not document.linked) else args.ucel
    try:
        result = create(data, files, purpose, args.strict, document.notes() if document else None, notify, args.subjekt,
                        views=args.vyklady, both=args.obe_korekce, skipped=document.skipped if document else ())
    except ValueError as error:
        if document and model_path_error(error):
            raise document.model_error(error) from None
        raise
    if args.out is None:
        return money_json(result)
    notify("Ukládám snímek")
    save(args.out, result)
    if term:
        from scenario_views import notices
        summary = result["vysledek"]["kontrola"]
        if document and document.skipped:
            summary = dict(summary, vynechane=document.skipped)
        return "\n\n".join(filter(None, (term.pair("✓ Uloženo", args.out, "ok"), notices(term, summary))))
    return money_json({"ok": True, "otisk": result["otisk"]}) if args.json else f"Snímek uložen do {args.out}."


def execute_compare(args, term, notify):
    notify("Ověřuji snímky")
    try:
        diff = compare(load(args.file), load(args.other) if args.other else None, notify, summary=args.souhrn)
    except (KeyError, AttributeError, IndexError, TypeError):
        raise ValueError("Snímek nemá požadovanou strukturu.") from None
    if term:
        from scenario_views import comparison
        return comparison(term, diff, introduction(diff), details(diff) if args.detail else None)
    return money_json(diff) if args.json else explanation(diff)
