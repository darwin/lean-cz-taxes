"""Navaznost udalosti a jejich puvodu ve vypisech jednoho investora pres vice let."""

from copy import deepcopy

from scenario_names import InputFields, original_path


def people(entry):
    source = entry["vlastni"]
    people_by_id = source.get("udaje", {"poplatnik": source})
    if not isinstance(people_by_id, dict):
        raise ValueError(f"{entry['rok']} · udaje musí být objekt.")
    return people_by_id


def reconcile(entries, notes=None, *, comparing=False):
    """Spoji jen radky tehoz ID v dotcenych letech. Neprenasi rocni volby, soucty ani ztraty."""
    positions, identifiers, states = {}, {}, {}
    if notes and len(notes) != len(entries):
        raise ValueError("Počet podkladů neodpovídá počtu roků.")
    for i, entry in enumerate(entries):
        year = entry["rok"]
        if notes:
            entry["zdroje"] = dict(notes[i])
        for owner, person in people(entry).items():
            if not isinstance(person, dict) or not isinstance(person.get("broker"), dict):
                continue
            broker = person["broker"]
            closing = broker.get("konecnePozice", {})
            if not isinstance(closing, dict):
                raise ValueError(f"{year} / {owner} · investicniVypis.konecnePozice vyžaduje stavy podle ID kontraktu.")
            # Jen prosincovy konec roku doklada preneseni pozice do dalsiho obdobi.
            annual = "vypisDo" not in broker or broker["vypisDo"] == f"{year}-12-31"
            for contract, state in closing.items():
                periods = states.setdefault((owner, contract), [])
                periods.append(i)
                if annual and isinstance(state, dict) and state.get("mnozstvi") and i + 1 < len(entries):
                    periods.append(i + 1)
            events = broker.get("kontrakty", {})
            if not isinstance(events, dict):
                raise ValueError(f"{year} / {owner} · investicniVypis.kontrakty musí být objekt podle ID.")
            for key, raw in events.items():
                if not isinstance(raw, dict) or not isinstance(raw.get("kontrakt"), str):
                    raise ValueError(f"{year} / {owner} / {key} · chybí ID kontraktu.")
                row = deepcopy(raw)
                column = "broker.kontrakty." + key + "."
                prefix = (owner + "." if "udaje" in entry["vlastni"] else "") + column
                sources = {k: v for k, v in entry.get("zdroje", {}).items() if k.startswith(prefix)}
                fees = row.get("nakladyKontraktu", {})
                if not isinstance(fees, dict) or not all(isinstance(f, dict) for f in fees.values()):
                    raise ValueError(f"{year} / {key} · náklady uveďte podle ID.")
                for kind, token in [("událost", key)] + [("poplatek", k) for k in fees]:
                    old = identifiers.setdefault((owner, kind, token), year)
                    if old != year:
                        raise ValueError(f"{owner} · {kind} {token} se opakuje v letech {old} a {year}.")
                for payment in [row, *fees.values()]:
                    if "metodaKurzu" in broker:
                        payment.setdefault("metodaKurzu", broker["metodaKurzu"])
                positions.setdefault((owner, row["kontrakt"]), []).append((i, key, row, sources))
    for (owner, contract), rows in positions.items():
        years = {str(payment.get("den", ""))[:4] for _, _, row, _ in rows
                 for payment in [row, *row.get("nakladyKontraktu", {}).values()]}
        indices = [i for i, entry in enumerate(entries) if str(entry["rok"]) in years]
        indices.extend(states.get((owner, contract), []))
        first, last = min([rows[0][0], *indices]), max([rows[-1][0], *indices])
        if first == last:
            continue
        choices = set()
        for i in range(first, last + 1):
            entry = entries[i]
            person = people(entry).get(owner, {})
            if "broker" not in person:
                raise ValueError(f"{entry['rok']} / {owner} / {contract} · doložte výpis i za tento rok.")
            ledger = person["broker"].setdefault("kontrakty", {})
            selected = person.get("volbaVykladu", {})
            if not isinstance(selected, dict) or not isinstance(selected.get("kontrakty", ""), str):
                raise ValueError(f"{entry['rok']} / {owner} · očekávám textové ID v poli volbaVykladu.kontrakty.")
            choices.add(selected.get("kontrakty"))
            for origin, key, event, sources in rows:
                if i == origin:
                    continue
                source = people(entries[origin])[owner]
                if isinstance(source, InputFields) or isinstance(person, InputFields):
                    # I puvodni vnitrni nazev v jinem roce ma prednost pred nazvem letosniho vypisu.
                    if not isinstance(ledger, InputFields):
                        ledger = InputFields(ledger, {})
                        person["broker"]["kontrakty"] = ledger
                    ledger.paths[key] = original_path(source, "broker.kontrakty." + key)
                ledger[key] = deepcopy(event)
                if notes:
                    entry["zdroje"].update(sources)
                entry.setdefault("historie", []).append(dict(subjekt=owner, kontrakt=contract, udalost=key,
                                                            puvod=entries[origin]["rok"]))
        if not comparing and len(choices - {None}) > 1:
            raise ValueError(f"{owner} / {contract} · rozdílné volby by mohly plnění vynechat nebo použít dvakrát. "
                             "Zvolte stejný výklad v dotčených letech nebo spusťte vyklady.")
    return entries
