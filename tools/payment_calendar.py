#!/usr/bin/env python3
from pathlib import Path

from cli_help import CliParser
from model_cli import money_json, read_input, read_scenarios, run_model, single_person_batch
from presentation import row_value

TAX, EMPLOYER, PENSION, HEALTH = "správce daně", "poslední plátce mzdy", "správa sociálního zabezpečení", "zdravotní pojišťovna"


def whole(cell):
    return None if cell in (None, "-") else int(cell.replace(" ", ""))


def event(deadline, kind, recipient, amount=None, note=None):
    """Udalost kalendare. Posun lhuty na pracovni den prebira z modelu vcetne puvodniho dne."""
    result = {"den": deadline["den"], "udalost": kind, "prijemce": recipient, "castka": amount,
              "ustanoveni": deadline["ustanoveni"], "deklarace": deadline["deklarace"]}
    if deadline["posun"]:
        result["puvodniDen"] = deadline["puvodni"]
    if "podaniPrehledu" in deadline:
        actual, effective = deadline["podaniPrehledu"], deadline["rozhodnePodani"]
        result.update(podaniPrehledu=actual, rozhodnePodani=effective)
        if actual != effective:
            message = f"Po nesplnění § 7a se přehled z {actual} považuje za podaný {effective}."
            note = f"{message} {note}" if note else message
    if note:
        result["poznamka"] = note
    return result


def wage_settlement(settled, dates, notes):
    """Rocni zuctovani: zadost a jeho provedeni. Bez priznani jim vyporadani dane konci."""
    if {"bez zadosti", "poplatnik poda priznani"} & set(settled["prekazky"]):
        return []
    events = [event(dates["zadostRocniZuctovani"], "žádost o roční zúčtování a doklady", EMPLOYER)]
    if not settled["provedeno"]:
        notes.append("Zaměstnavatel roční zúčtování neprovede: " + row_value("", ", ".join(settled["prekazky"])) + ".")
        return events
    if dates["rocniZuctovani"]:
        events.append(event(dates["rocniZuctovani"], "provedení ročního zúčtování zaměstnavatelem", EMPLOYER))
    if settled["vyplaceno"]:
        notes.append(f"Z ročního zúčtování zaměstnavatel vyplatí {settled['vyplaceno']:,} Kč".replace(",", " ") +
                     " nejpozději při zúčtování mzdy za březen dalšího roku.")
    return events


def calendar(year, variant, assessed, filing_months, filed, next_filing=None):
    """Platby a podani jedne varianty: zalohy behem roku, priznani, prehledy a doplatky po jeho skonceni."""
    amounts, payments, rows = assessed["castky"], assessed["platby"], assessed["radky"]
    events, notes = [], []
    flat_tax = rows.get("pausalni: dan rovna pausalni § 7a/1") == "ano"
    in_regime = "pausalniRezim" in variant
    duty = rows.get("podat priznani § 38g", "chybi výsledek § 38g")
    settled = assessed.get("rocniZuctovani")
    no_return = not settled["podavaPriznani"] if settled else duty.startswith("ne (")
    query = {"rok": year, "lhutaPriznani": filing_months,
             "bezPriznani": no_return and not flat_tax, "nesplneniPausalu": in_regime and not flat_tax}
    if next_filing is not None:
        query["dalsiLhutaPriznani"] = next_filing
    if not flat_tax:
        query.update({key: day for key, day in filed.items() if day})
    dates = run_model(query, "terminy")

    if in_regime:
        monthly, months = whole(rows.get("pausalni: mesicni zaloha § 38lk")), whole(rows.get("pausalni: mesicu v rezimu § 7a/5" if year < 2023 else "pausalni: mesicu v rezimu § 7a/6"))
        if months == 12:
            events += [event(d, f"paušální záloha za {d['mesic']}. měsíc", TAX, monthly) for d in dates["pausalniZalohy"]]
        else:
            notes.append("Paušální zálohy nejsou rozepsány, režim netrval celý rok.")
        chosen = whole(rows.get("pausalni: zvolene pasmo § 2a/1"))
        final = whole(rows.get("pausalni: pasmo pausalni dane § 7a/6"))
        if flat_tax and final != chosen:
            change = f"za rok {year} ({chosen}. → {final}. pásmo)"
            notice = event(dates["oznameniJineVyse"], f"oznámení o jiné výši paušální daně {change}", TAX)
            kind = "splatnost doplatku paušální daně a pojistných" if final > chosen else "vyměření po snížení pásma"
            note = ("Přesná částka není známa. Rozdíl ročního výpočtu a záloh závisí na zaokrouhlení. "
                    "Ověřte předpis a skutečné platby u správce daně.")
            if final < chosen:
                note += " Den vyměření neurčuje den vrácení případného přeplatku."
            settlement = event(dates["vyporadaniPausalniDane"], f"{kind} {change}", TAX, note=note)
            for item in (notice, settlement):
                item.update(zaRok=year, zvolenePasmo=chosen, vyslednePasmo=final)
                events.append(item)
    for key, recipient, label in (("duchodoveZalohy", PENSION, "záloha na důchodové pojistné"),
                                  ("zdravotniZalohy", HEALTH, "záloha na zdravotní pojistné")):
        schedule = payments.get(key)
        if schedule:
            events += [event(d, f"{label} za {d['mesic']}. měsíc", recipient, value)
                       for d, value in zip(dates[key], schedule) if value]
        elif not in_regime and amounts.get("duchodove" if key == "duchodoveZalohy" else "zdravotni") is not None:
            notes.append(f"Zálohy nejsou rozepsány, chybí pojistne.{key}.")

    if settled:
        events += wage_settlement(settled, dates, notes)
    if not flat_tax and duty.startswith("chybi"):
        notes.append(f"Povinnost podat přiznání model neurčil ({duty}), kalendář s přiznáním počítá.")
    if not flat_tax and not no_return:
        events.append(event(dates["priznani"], "daňové přiznání", TAX))
        balance = payments.get("doplatekDane")
        if balance is None:
            events.append(event(dates["doplatekDane"], "roční daň před zápočtem záloh", TAX, amounts["danPoBonusu"],
                                "Bez platbyDane není doplatek znám, částka je celá roční daň po bonusu."))
        elif balance:
            events.append(event(dates["doplatekDane"], "doplatek daně" if balance > 0 else "přeplatek daně", TAX, balance))
    if not flat_tax:
        for annual, report, due, paid, recipient, label in (
                ("duchodove", "prehledDuchodove", "doplatekDuchodove", "doplatekDuchodove", PENSION, "důchodové pojistné"),
                ("zdravotni", "prehledZdravotni", "doplatekZdravotni", "doplatekZdravotni", HEALTH, "zdravotní pojistné")):
            if amounts.get(annual) is None:
                continue
            events.append(event(dates[report], f"přehled OSVČ ({label})", recipient))
            balance = payments.get(paid)
            if balance is None:
                events.append(event(dates[due], f"roční {label} před zápočtem záloh", recipient, amounts[annual],
                                    "Bez zaplacených záloh není doplatek znám, částka je celé roční pojistné."))
            elif balance:
                events.append(event(dates[due], f"doplatek na {label}" if balance > 0 else f"přeplatek na {label}",
                                    recipient, balance))
    advances = {a["mesic"]: a["castka"] for a in payments.get("zalohyDalsiObdobi") or []}
    if advances:
        notes.append(f"Zálohy vycházejí z daně za rok {year}. Lhůta přiznání za rok {year + 1} "
                     f"je v modelu {dates['dalsiLhutaPriznani']} měsíců. Před začátkem období může být splatná "
                     "záloha podle starší daně, kterou tento kalendář nezná.")
    events += [event(d, f"záloha na daň podle poslední známé daňové povinnosti ({d['mesic']}. měsíc)", TAX, advances[d["mesic"]])
               for d in dates["zalohyDane"] if d["mesic"] in advances]
    events.sort(key=lambda e: e["den"])
    return {"rok": year, "nazev": assessed["nazev"], "lhutaPriznani": filing_months,
            "dalsiLhutaPriznani": dates["dalsiLhutaPriznani"], "udalosti": events, "poznamky": notes,
            "oznameniPausalnihoRezimuDalsiRok": dates["oznameniPausalnihoRezimuDalsiRok"]}


def corporate(data):
    result = run_model(data, "dppo")
    term, amounts = result["obdobi"], result["vyuctovani"]
    events = [event(amounts["lhuta"], "Přiznání a doplatek DPPO", TAX, amounts["doplatek"])]
    events.extend(event(d, "Záloha DPPO", TAX, d["castka"],
                        None if d["nova"] else "Dosavadní poslední známá daň.") for d in amounts["zalohy"])
    return {"nazev": f"DPPO {term['od']} až {term['do']}", "obdobi": term,
            "udalosti": sorted(events, key=lambda x: x["den"]), "preplatek": amounts["preplatek"],
            "poznamky": ["Přeplatek nemá předpokládané datum vrácení."] if amounts["preplatek"] else []}


def text(result):
    lines = [f"Platební kalendář {result['nazev']}", ""] if "obdobi" in result else [
             f"Platební kalendář: {result['nazev']}, rok {result['rok']}, lhůta přiznání {result['lhutaPriznani']} měsíce"
             if result["lhutaPriznani"] < 5 else
             f"Platební kalendář: {result['nazev']}, rok {result['rok']}, lhůta přiznání {result['lhutaPriznani']} měsíců", ""]
    for e in result["udalosti"]:
        amount = "" if e["castka"] is None else f" {e['castka']:,} Kč".replace(",", " ")
        moved = f", posun z {e['puvodniDen']}" if "puvodniDen" in e else ""
        lines.append(f"{e['den']}  {e['udalost']}{amount} · {e['prijemce']} · {e['ustanoveni']}{moved}")
        if "poznamka" in e:
            lines.append(f"            {e['poznamka']}")
    lines += [""] + result["poznamky"] if result["poznamky"] else []
    if "obdobi" in result:
        return "\n".join(lines)
    notice = result["oznameniPausalnihoRezimuDalsiRok"]
    lines += ["", f"Oznámení o vstupu do paušálního režimu nebo o změně pásma pro rok {result['rok'] + 1}: do {notice['den']} "
                  f"({notice['ustanoveni']})"]
    return "\n".join(lines)


def main():
    parser = CliParser(description="Sestavit platební kalendář jedné varianty s daty, částkami, příjemci a právní oporou.",
                       epilog="Podrobnosti najdete v doc/nastroje.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="roční scénář v Markdownu nebo JSON")
    parser.add_argument("--dppo", action="store_true", help="firemní JSON se způsobem a dnem podání")
    parser.add_argument("--varianta", type=int, default=1, help="pořadí vstupní varianty od 1")
    parser.add_argument("--lhuta", type=int, choices=(3, 4, 6), default=3, help="lhůta přiznání v měsících (§ 136 daňového řádu)")
    parser.add_argument("--dalsi-lhuta", type=int, choices=(3, 4, 6), help="lhůta za další rok, výchozí jako --lhuta")
    parser.add_argument("--podani-prehledu-duchodove", metavar="RRRR-MM-DD",
                        help="skutečný den podání přehledu pro ČSSZ")
    parser.add_argument("--podani-prehledu-zdravotni", metavar="RRRR-MM-DD",
                        help="skutečný den podání přehledu pro zdravotní pojišťovnu")
    parser.add_argument("--json", action="store_true", help="výsledek v JSON")
    args = parser.parse_args()
    try:
        if args.dppo:
            result = corporate(read_input(args.soubor))
            print(money_json(result) if args.json else text(result))
            return
        options, variants = read_scenarios(args.soubor)
        if not 1 <= args.varianta <= len(variants):
            raise ValueError("--varianta je mimo rozsah")
        variant = variants[args.varianta - 1]
        outcome = single_person_batch(dict(options, varianty=[variant]))
        year, assessed = outcome["rok"], outcome["varianty"][0]
        result = calendar(year, variant, assessed, args.lhuta,
                          {"podaniPrehleduDuchodove": args.podani_prehledu_duchodove,
                           "podaniPrehleduZdravotni": args.podani_prehledu_zdravotni}, args.dalsi_lhuta)
    except (ValueError, OSError) as error:
        parser.exit(1, f"chyba: {str(error).removeprefix('chyba: ')}\n")
    print(money_json(result) if args.json else text(result))


if __name__ == "__main__":
    main()
