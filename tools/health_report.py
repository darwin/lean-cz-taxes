"""Radky prehledu OSVC pro zdravotni pojistovnu z rocniho vypoctu."""

from decimal import Decimal
from fractions import Fraction

from model_cli import cell_value, money_json, run_model
from presentation import display
from terminal import Terminal

LABELS = {
    "3": "Daňový základ, řádek 37 přiznání", "12": "Daňový základ, příjmy − výdaje",
    "4": "Měsíce samostatné výdělečné činnosti", "5": "Z toho měsíce pojištění u této pojišťovny",
    "6": "Měsíce s minimálním vyměřovacím základem", "6a": "Březen až srpen 2020 s minimem",
    "6b": "Březen až srpen 2020 bez minima", "9": "Minimální vyměřovací základ", "14": "Vyměřovací základ", "16": "Pojistné",
    "40": "Průměrná záloha za rok 2020", "41": "Úhrn zaplacených záloh", "41a": "Zálohy považované za zaplacené",
    "43": "Přeplatek, se znaménkem minus doplatek", "51": "Nová záloha podle výpočtu"}
MONTHS = {"4", "5", "6", "6a", "6b"}


def reason(record, rows):
    """Proc z varianty prehled sestavit nejde."""
    if rows.get("pausalni: dan rovna pausalni § 7a/1") == "ano":
        return "Daň je rovna paušální dani, přehled se nepodává."
    if rows.get("zdravotni: pojistne OSVC § 2") is None:
        return "Varianta nepočítá zdravotní pojistné OSVČ. Doplňte pojistne.zdravotniMinimumMesicu nebo pojistne.zdravotniZalohy."
    if record["mesicuCinnosti"] is None:
        if rows.get("pausalni: dan rovna pausalni § 7a/1") is not None:
            return ("Po části roku v paušálním režimu neznáme měsíce činnosti pro řádky 4 a 6. Přehled počítá minimum jen za ně, "
                    "zákon za celý rok.")
        return "Pro řádek 4 doplňte měsíce činnosti do pojistne.zdravotniZalohy.cinnost."
    if not record["mesicuCinnosti"]:
        return "Varianta nemá žádný měsíc samostatné výdělečné činnosti, přehled se nepodává."
    return ""


def report(year, name, record):
    rows = {key: cell_value(value) if isinstance(value, str) else value for key, value in record["radky"].items()}
    if missing := reason(record, rows):
        return {"nazev": name, "duvod": missing}
    half = rows["zdravotni: 50 % zakladu § 7"]
    exact = 2 * (Fraction(half["citatel"], half["jmenovatel"]) if isinstance(half, dict) else Fraction(half))
    base = Decimal(exact.numerator) / exact.denominator
    premium, balance = rows["zdravotni: pojistne OSVC § 2"], record["platby"]["doplatekZdravotni"]
    credit = rows.get("zdravotni: zapoctene zalohy § 28c") or 0
    months, minimum = record["mesicuCinnosti"], rows["zdravotni: mesicu s minimem § 3a"]
    if minimum > months:
        return {"nazev": name, "duvod": "Měsíců s minimem je víc než měsíců činnosti."}
    entries = {"12" if year == 2020 else "3": base, "4": months, "5": months, "6": minimum}
    if year == 2020:
        if minimum != 12:
            return {"nazev": name, "duvod": "Za rok 2020 sestavíme přehled jen s minimem po celý rok."}
        entries.update({"6a": 6, "6b": 0})
    if balance is not None:
        entries["41"] = premium - balance - credit
    form = run_model({"rok": year, "radky": entries}, "prehled", parse_float=Decimal)
    if form["radky"]["16"] != premium or form["radky"].get("41a", 0) != credit:
        raise ValueError(f"{name}: řádky přehledu nesouhlasí s ročním výpočtem.")
    return {"nazev": name, **{key: form[key] for key in ("vydano", "radky", "novaZaloha")}}


def records(data, subjects):
    """Rocni zaznamy variant. V propojenem planu zvlast za kazdou osobu, ktera ma pojistne OSVC."""
    if data.get("druh") != "propojeny":
        if subjects:
            raise ValueError("--subjekt patří jen k propojenému plánu.")
        yield from ((record["nazev"], record) for record in run_model(data, parse_float=Decimal)["varianty"])
        return
    result = run_model(dict(data, pruzkumy=[]), "propojene", parse_float=Decimal)
    if unknown := [key for key in subjects if result["subjekty"].get(key, {}).get("druh") != "osoba"]:
        raise ValueError(f"V plánu není osoba {', '.join(unknown)}.")
    for variant in result["varianty"]:
        for key, person in variant.get("osoby", {}).items():
            if person.get("doklad") is None or subjects and key not in subjects:
                continue
            record = result["doklady"][person["doklad"]]
            if subjects or record["radky"].get("zdravotni: pojistne OSVC § 2") not in (None, "-"):
                yield f"{variant['nazev']} · {key}", record


def crowns(value):
    """Castka s halermi tak, jak ji ukazuje tiskopis. Polovina zakladu na halere muze mit i tisiciny."""
    whole, comma, cents = display(value).replace("-", "−").partition(",")
    return whole + comma + (cents.ljust(2, "0") if cents else "") + " Kč"


def render(data, term):
    term = term or Terminal(150, False)
    blocks = []
    for item in data["varianty"]:
        lines = [term.line(f"Přehled pro zdravotní pojišťovnu {data['rok']} · {item['nazev']}", "bold")]
        if "duvod" in item:
            blocks.append("\n".join([*lines, term.line(item["duvod"], "warn")]))
            continue
        rows = item["radky"]
        order = [key for key in LABELS if key in rows]
        table = [[key, LABELS[key], display(rows[key]) if key in MONTHS else crowns(rows[key])] for key in order]
        lines.append(term.table(["Ř.", "Položka", "Hodnota"], table, right=(2,)))
        if "43" in rows:
            due = -rows["43"]
            lines.append(term.line(f"Doplatek {display(due)} Kč" if due > 0 else f"Přeplatek {display(-due)} Kč" if due else
                                   "Bez doplatku i přeplatku", "accent"))
        else:
            lines.append(term.line("Řádky 41 a 43 doplní pojistne.zdravotniZalohy.zaplaceno.", "dim"))
        advance = item["novaZaloha"]
        lines.append(term.line(f"Nová záloha od měsíce podání {display(advance['sMinimem'] or advance['podleZakona']['sMinimem'])} Kč. "
                               f"Neplatí-li pro vás minimum, {display(advance['bezMinima'])} Kč."))
        if advance["bezMinima"] != advance["podleZakona"]["bezMinima"]:
            lines.append(term.line(f"Podle § 8 odst. 2 zákona vychází záloha bez minima {display(advance['podleZakona']['bezMinima'])} Kč, "
                                   "tiskopis ji počítá z daňového základu.", "warn"))
        if not item["vydano"]:
            lines.append(term.line(f"Tiskopis za rok {data['rok']} ještě nevyšel. Řádky odpovídají poslednímu vydanému, "
                                   "nejnižší nová záloha zákonu.", "warn"))
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def execute(args, document, term):
    data = document.data
    result = {"rok": data["rok"], "varianty": [report(data["rok"], name, record) for name, record in records(data, args.subjekt)]}
    if not result["varianty"]:
        raise ValueError("Plán nemá osobu se zdravotním pojistným OSVČ.")
    if all("duvod" in item for item in result["varianty"]):
        raise ValueError(result["varianty"][0]["duvod"])
    return money_json(result) if args.json else render(result, term)
