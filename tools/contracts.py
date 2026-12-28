"""Udalosti derivatu po dedeni. Prubeh pozice, prepocty a vyrazeni urcuje Lean."""

from decimal import Decimal

from contract_history import people
from model_cli import money_json, run_model
from scenario_names import original_path
from scenario_reader import ScenarioError
from years import read_years


def readable(message):
    """Vypis pro cloveka uvadi pole pod nazvem ze scenare. Vnitrni cesta zustava v JSON."""
    return message.replace("$.broker", "investicniVypis")


def broker_message(message, entries, index, owner, series):
    """Samostatna kontrola zacina v $.broker. Kazde hlaseni spojime s jeho vlastnim polem."""
    def locate(line):
        if not line.startswith("$.broker"):
            return line
        path = line[2:].partition(":")[0].partition(" ")[0]
        source = index
        if series and path.startswith("broker.kontrakty."):
            # Sdilena udalost patri do jedineho zdrojoveho roku.
            event = path.split(".", 3)[2]
            for record in entries[index].get("historie", ()):
                if owner == record["subjekt"] and event == record["udalost"]:
                    source = next(i for i, entry in enumerate(entries) if entry["rok"] == record["puvod"])
                    break
        entry = entries[source]
        root = f"roky[{source}]" if series else f"$.varianty[{source}]"
        if "udaje" in entry["vlastni"]:
            root += f".udaje.{owner}"
        written = original_path(people(entry)[owner], path)
        return root + line[1:] + (f" (cesta {written})" if written else "")

    return "\n".join(locate(line) for line in message.removeprefix("chyba: ").split("\n"))


def skipped_message(item, entries, index, owner, series):
    """Cestu k oprave urcuje duvod vyrazeni, nikoli ID celeho kontraktu."""
    reason = item["duvod"]
    if not reason.startswith("$."):
        event, sep, _ = reason.partition(": ")
        if sep and event.partition(".")[0] in item["udalosti"]:
            reason = "$.broker.kontrakty." + reason
        else:
            reason = "$.broker.kontrakty: " + reason
    return broker_message(f"{reason.rstrip('.')} (kontrakt {item['kontrakt']}).", entries, index, owner, series)


def checks(data, notes, subjects, *, include_cash=False, strict_errors=None):
    series = "roky" in data
    if series:
        entries = read_years({k: v for k, v in data.items() if k != "druh"}, notes, comparing=True)
    else:
        variants = [dict(row, nazev=row.get("nazev", f"varianta {i}")) for i, row in enumerate(data["varianty"], 1)]
        values = run_model(dict(varianty=variants), "rozbal", parse_float=Decimal)
        entries = [dict(rok=data.get("rok", 2026), vlastni=row, zdroje=notes[i] if notes else {})
                   for i, row in enumerate(values)]
    yield from check_entries(entries, linked=data.get("druh") == "propojeny", series=series, subjects=subjects,
                             include_cash=include_cash, strict_errors=strict_errors)


def check_entries(entries, *, linked, series, subjects=(), include_cash=False, strict_errors=None):
    """Pracujeme nad rozbalenymi vstupy vcetne puvodu udalosti z jinych let."""
    for i, entry in enumerate(entries):
        for key, who in people(entry).items():
            broker = who.get("broker", {})
            if subjects and key not in subjects:
                continue
            has_cash = any(k in broker for k in ("zustatky", "pohyby", "mezisoucty", "posouzeni")) or broker.get("overitHotovost")
            if "kontrakty" not in broker and "konecnePozice" not in broker and not (include_cash and has_cash):
                continue
            prefix = (key + "." if linked else "") + "broker."
            origin = {path: site for path, site in entry.get("zdroje", {}).items() if path.startswith(prefix)}
            try:
                audit = run_model(dict(rok=entry["rok"], broker=broker), "kontrakty", parse_float=Decimal)
            except ValueError as error:
                raise ValueError(broker_message(str(error), entries, i, key, series)) from None
            if strict_errors is not None:
                strict_errors.extend(skipped_message(v, entries, i, key, series) for v in audit["vynechane"])
                cash = audit["hotovost"]
                strict_errors.extend(broker_message(m, entries, i, key, series) for m in cash["chyby"] + cash["kPosouzeni"])
            yield dict(rok=entry["rok"], nazev=entry["vlastni"].get("nazev", str(entry["rok"])),
                       subjekt=key, puvod=origin, historie=entry.get("historie", []), **audit)


def partial(data, both, purpose, notes, subjects, skipped):
    """Castecny vysledek uchova puvodni radky i ve snimku. Zadny danovy odhad za neuplny druh."""
    results = list(checks(data, notes, subjects, include_cash=True))
    if not any(r["vynechane"] or r.get("prubezny") for r in results):
        return None
    period = results[0]["rok"]
    if period != results[-1]["rok"]:
        period = f"{period}–{results[-1]['rok']}"
    return dict(druh="vyklady", rok=period, obeKorekce=both, doklady=[], vetve=[], rozdily=[],
                neuplneKontrakty=results, celkem=None,
                kontrola=dict(ucel="dan" if purpose == "auto" else purpose, srovnatelne=False, uplne=False,
                              vynechane=list(skipped), polozky=[], upozorneni=[]))


def cash_lines(cash):
    def amounts(row):
        return {k: format(v, "f") if isinstance(v, Decimal) else v for k, v in row.items()}

    status = {"souhlasi": "souhlasí", "nesouhlasi": "nesouhlasí", "neovereno": "neověřeno"}[cash["stav"]]
    yield f"Kontrola hotovosti · {status}"
    for row in map(amounts, cash["ucty"]):
        yield (f"{row['ucet']} · {row['mena']} · počátek {row['pocatek']} + {row['prijmy']} − {row['vydaje']} "
               f"= {row['vypocteno']} · výpis {row['konec']} · rozdíl {row['rozdil']}")
    for row in map(amounts, cash.get("mezisoucty", [])):
        kinds = " + ".join(row["druhy"]) if "druhy" in row else row["druh"]
        yield (f"  {row['ucet']} · {row['mena']} · {kinds} · součet {row['vypocteno']} "
               f"· výpis {row['castka']} · rozdíl {row['rozdil']}")
    yield from map(readable, cash["chyby"] + cash["kPosouzeni"])


def inspect(document, args):
    errors = []
    try:
        result = list(checks(document.data, document.notes(), args.subjekt, include_cash=True,
                             strict_errors=errors if args.strict else None))
    except ValueError as error:
        raise document.model_error(error) from None
    if not result:
        who = "U vybrané osoby zadejte" if args.subjekt else "Zadejte"
        raise ValueError(f"{who} investicniVypis.kontrakty nebo investicniVypis.zustatky.")
    if errors:
        raise ScenarioError(*(issue for message in dict.fromkeys(errors)
                             for issue in document.model_error(message).issues))
    if args.json:
        return money_json(dict(rok=document.data.get("rok"), varianty=result))
    lines = []
    for row in result:
        lines.append(f"{row['rok']} · {row['nazev']} · {row['subjekt']} · pohyby kontraktů podle výpisu v Kč")
        interim = row.get("prubezny", False)
        date = row["vypisDo"] if interim else f"31. 12. {row['rok']}"
        if interim:
            lines.append(f"  Průběžný výpis do {date} · roční výsledek neurčen")
        lines.extend("  " + line for line in cash_lines(row["hotovost"]))
        if not (row["pozice"] or row["vynechane"]):
            continue
        for p in row["pozice"]:
            ends = ", ".join(part["uzavreni"] or "otevřeno" for part in p["casti"])
            lines.append(f"  {p['kontrakt']} · {p['otevreni']} → {ends} · tok {p['tok']}")
            balance = p["zbyvaKVypisu" if interim else "zbyvaNaKonciRoku"]
            if balance or len(p["casti"]) > 1:
                trace = " → ".join(f"{r['udalost']} ({r['zbyva']})" for r in p["prubeh"])
                lines.append(f"    Zůstatky · {trace} · k {date} zbývá {balance}")
        for skipped in row["vynechane"]:
            lines.append(f"  Vynecháno {skipped['kontrakt']} ({', '.join(skipped['udalosti'])}) · {readable(skipped['duvod'])}")
        lines.append(f"  Dílčí tok {row['dilciTok']} · celkem neurčeno" if row["celkem"] is None
                     else f"  Celkem {row['celkem']}")
    return "\n".join(lines)
