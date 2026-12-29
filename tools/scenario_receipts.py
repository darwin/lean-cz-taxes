"""Spolecny vypocet s doklady pro snimky a pro porovnani vykladu pres vice let."""

from decimal import Decimal

from model_cli import build_receipt, run_model, with_quotes
from progress import track
import review
import years


def calculate(data, purpose, strict, notes, notify):
    """Zachyti take ucinnou podobu vstupu po vsech prenosech."""
    computed = []
    quotes = None

    def capture(query):
        # Vsechny roky rady pouzivaji stejny sestaveny model a soubor citaci.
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
        control = review.compared(expanded, purpose)
        result = {"vstup": expanded["vstup"]}
    review.annotate(control, notes)
    if strict:
        review.require(control)
    receipts = [build_receipt(row, quotes, notes[i:i+1] if notes and "roky" in data else notes)
                for i, row in enumerate(track(computed, "Připravuji doklady", notify))]
    return dict(result, kontrola=control, doklady=receipts)
