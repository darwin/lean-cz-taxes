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
from snapshot_report import comparison, comparison_summary, details, explanation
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
        return comparison(term, diff, args.detail)
    return money_json(diff) if args.json else explanation(diff)
