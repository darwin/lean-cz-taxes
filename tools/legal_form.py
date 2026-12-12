#!/usr/bin/env python3
"""Polozi vedle sebe cistou castku ze stejneho podnikani jako OSVC a jako jednoclenna s.r.o."""

import argparse
import json
from pathlib import Path

from model_cli import annual_options, money_json, run_model

ACTIVITIES = ("zivnost", "remeslo", "jine", "najemObchodni")
KEYS = {"rok", "korekce", "prijmy", "vydaje", "cinnost", "osobni", "nakladySro", "zdravotniPojisteniJinak"}
ASSUMPTIONS = [
    "OSVČ vykonává hlavní činnost po celý rok a platí zdravotní minimum ve všech měsících.",
    "Výdaje jsou daňově uznatelné v obou formách a v paušálním režimu se jen platí.",
    "Společnost má jediného společníka, který je jejím jediným zaměstnancem a nemá jiné příjmy.",
    "Celý zisk společnosti po dani se vyplatí v témže roce jako podíl na zisku.",
    "Roční náklady na vedení společnosti snižují její zisk před mzdou.",
    "DPH, ručení, zadržený zisk a budoucí důchodové nároky zůstávají mimo srovnání.",
]


def read_business(data):
    unknown = set(data) - KEYS
    if unknown:
        raise ValueError(f"neznámé klíče: {', '.join(sorted(unknown))}")
    business = {**annual_options(data), "cinnost": data.get("cinnost", "zivnost"), "osobni": data.get("osobni"),
                "nakladySro": data.get("nakladySro", 0), "jinak": data.get("zdravotniPojisteniJinak", True)}
    if business["cinnost"] not in ACTIVITIES:
        raise ValueError(f"cinnost musí být jedna z: {', '.join(ACTIVITIES)}")
    for key in ("prijmy", "vydaje"):
        if not isinstance(data.get(key), int) or isinstance(data[key], bool) or data[key] < 0:
            raise ValueError(f"{key} musí být nezáporné celé Kč")
        business[key] = data[key]
    if not isinstance(business["nakladySro"], int) or business["nakladySro"] < 0:
        raise ValueError("nakladySro musí být nezáporné celé Kč")
    return business


def self_employed(business, income):
    """Varianty OSVC pro dany prijem: oba zpusoby vydaju a kazde pasmo pausalniho rezimu."""
    def variant(name, osvc, **rest):
        fields = {"nazev": name, "osvc": osvc, "tok": {"prijato": income, "zaplaceno": business["vydaje"]}, **rest}
        if business["osobni"] is not None:
            fields["osobni"] = business["osobni"]
        return fields
    activity = business["cinnost"]
    premiums = {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}
    return [variant("OSVČ výdajový paušál", {activity: income, "vydaje": "pausal"}, pojistne=premiums),
            variant("OSVČ skutečné výdaje", {activity: income, "vydaje": "skutecne", "skutecneVydaje": business["vydaje"]},
                    pojistne=premiums)] + [
        variant(f"OSVČ paušální režim, {band}. pásmo", {activity: income}, pausalniRezim={"pasmo": band})
        for band in (1, 2, 3)]


def company_request(business, income, steps):
    profit = income - business["vydaje"] - business["nakladySro"]
    request = {"rok": business["rok"], "zisk": profit, "mesicu": 12, "mesicniMzda": 0, "hledatMzdu": True,
               "zdravotniPojisteniJinak": business["jinak"],
               # Nejvyssi mzda z rozpoctu nepresahne dvanactinu zisku, krok proto omezi pocet zkousenych mezd.
               "krokMzdy": max(1, profit // 12 // steps)}
    if business["osobni"] is not None:
        request["osobni"] = business["osobni"]
    return request


def forms(business, incomes, steps=20000):
    """Pro kazdy prijem seznam forem s cistou castkou. Vsechny prijmy spocitaji dve volani modelu."""
    width = len(self_employed(business, 0))
    scenarios = [v for income in incomes for v in self_employed(business, income)]
    assessed = run_model({**annual_options(business), "varianty": scenarios})["varianty"]
    profitable = [x for x in incomes if x - business["vydaje"] - business["nakladySro"] >= 0]
    companies = dict(zip(profitable, run_model([company_request(business, x, steps) for x in profitable], "sro")))
    result = []
    for i, income in enumerate(incomes):
        rows = []
        for v in assessed[i * width:(i + 1) * width]:
            flat = v["radky"].get("pausalni: dan rovna pausalni § 7a/1")
            # Pasmo, ve kterem dan neni rovna pausalni dani nebo ktere model nahradil vyssim, se do srovnani nepocita.
            if flat is not None and (flat != "ano" or not v["nazev"].endswith(
                    f"{v['radky']['pausalni: pasmo pausalni dane § 7a/6']}. pásmo")):
                continue
            rows.append({"forma": v["nazev"], "cistaCastka": v["castky"]["tokPoOdvodech"], "odvody": v["castky"]["odvody"]})
        company = companies.get(income)
        if company:
            search = company["hledani"]
            rows.append({"forma": "s.r.o. samá dividenda", "cistaCastka": search["samaDividenda"], "mesicniMzda": 0})
            for point in search["body"][:1]:
                rows.append({"forma": "s.r.o. minimální mzda", "cistaCastka": point["cistaCastka"],
                             "mesicniMzda": point["mesicniMzda"]})
            if search["body"]:
                rows.append({"forma": "s.r.o. nejvýhodnější mzda", "cistaCastka": search["cistaCastka"],
                             "mesicniMzda": search["mesicniMzda"], "krokMzdy": search["krok"]})
        result.append(rows)
    return result


def best(rows, company):
    amounts = [r["cistaCastka"] for r in rows if r["forma"].startswith("s.r.o.") == company]
    return max(amounts) if amounts else None


def company_wins(rows):
    own, firm = best(rows, False), best(rows, True)
    return firm is not None and (own is None or firm > own)


def boundaries(business, lo, hi, step):
    """Sousedni prijmy, mezi kterymi se meni vyhodnejsi forma. Mezi body site hleda puleni po 63 bodech."""
    grid = list(range(lo, hi, step)) + [hi]
    state = dict(zip(grid, map(company_wins, forms(business, grid, 200))))
    found = []
    for a, b in zip(grid, grid[1:]):
        left, right = state[a], state[b]
        if left == right:
            continue
        while b - a > 1:
            inner = sorted({a + (b - a) * k // 64 for k in range(1, 64)} - {a, b})
            # Prvni bod, ve kterem se stav lisi od leveho kraje, zuzi interval.
            for x, wins in zip(inner, map(company_wins, forms(business, inner, 200))):
                if wins == left:
                    a = x
                else:
                    b = x
                    break
        before, after = forms(business, [a, b])
        found.append({"prijmyPred": a, "prijmyPo": b, "ziskPo": b - business["vydaje"] - business["nakladySro"],
                      "vyhravaPo": "s.r.o." if right else "OSVČ",
                      "rozdilPo": best(after, True) - best(after, False),
                      "pred": {"osvc": best(before, False), "sro": best(before, True)},
                      "po": {"osvc": best(after, False), "sro": best(after, True)}})
    return found


def compare(business, upto=None, step=50000):
    rows, = forms(business, [business["prijmy"]])
    top = max(rows, key=lambda r: r["cistaCastka"])
    result = {"rok": business["rok"], "prijmy": business["prijmy"], "vydaje": business["vydaje"],
              "ziskSro": business["prijmy"] - business["vydaje"] - business["nakladySro"],
              "formy": rows, "nejlepsi": top["forma"], "predpoklady": ASSUMPTIONS}
    if upto is not None:
        result["hranice"] = {"od": business["prijmy"], "do": upto, "krok": step,
                             "zmeny": boundaries(business, business["prijmy"], upto, step)}
    return result


def amount(value):
    return f"{value:,}".replace(",", " ")


def text(result):
    lines = [f"Rok {result['rok']}, příjmy {amount(result['prijmy'])} Kč, výdaje {amount(result['vydaje'])} Kč, "
             f"zisk s.r.o. před mzdou {amount(result['ziskSro'])} Kč", ""]
    width = max(len(r["forma"]) for r in result["formy"])
    for r in sorted(result["formy"], key=lambda r: -r["cistaCastka"]):
        wage = f"  (mzda {amount(r['mesicniMzda'])} Kč měsíčně)" if r.get("mesicniMzda") else ""
        lines.append(f"{r['forma']:<{width}} | {amount(r['cistaCastka']):>12}{wage}")
    lines += ["", f"Nejvíce zbude ve formě: {result['nejlepsi']}"]
    if "hranice" in result:
        span = result["hranice"]
        lines += ["", f"Změny výhodnější formy při příjmech {amount(span['od'])} až {amount(span['do'])} Kč a stejných výdajích:"]
        lines += [f"- od příjmů {amount(c['prijmyPo'])} Kč (zisk {amount(c['ziskPo'])} Kč) vyhrává {c['vyhravaPo']}: "
                  f"OSVČ {amount(c['po']['osvc'])} Kč, s.r.o. {amount(c['po']['sro'])} Kč" for c in span["zmeny"]]
        if not span["zmeny"]:
            lines.append("- v rozsahu se výhodnější forma nemění")
    lines += ["", "Předpoklady srovnání:"] + [f"- {a}" for a in result["predpoklady"]]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("soubor", type=Path)
    parser.add_argument("--hranice-do", type=int, help="nejvyšší příjmy, do kterých se hledá změna výhodnější formy")
    parser.add_argument("--krok", type=int, default=50000, help="krok sítě příjmů pro hledání změn")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        business = read_business(json.loads(args.soubor.read_text(encoding="utf-8-sig")))
        if args.hranice_do is not None and (args.hranice_do <= business["prijmy"] or args.krok < 1):
            raise ValueError("--hranice-do musí převyšovat příjmy a krok musí být kladný")
        result = compare(business, args.hranice_do, args.krok)
    except ValueError as error:
        parser.exit(1, f"chyba: {error}\n")
    print(money_json(result) if args.json else text(result))


if __name__ == "__main__":
    main()
