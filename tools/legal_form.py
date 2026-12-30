#!/usr/bin/env python3
from decimal import Decimal
import json
from pathlib import Path

from cli_help import CliParser
from model_cli import annual_options, money_json, run_model

ACTIVITIES = ("zivnost", "remeslo", "jine", "najemObchodni")
COMPANY = {"kRozdeleni", "vyplatitNejvyse", "polozky", "majetek", "ztraty"}
KEYS = COMPANY | {"dph", "rok", "korekce", "prijmy", "vydaje", "cinnost", "osobni", "nakladySro", "zdravotniPojisteniJinak"}
ASSUMPTIONS = [
    "OSVČ vykonává hlavní činnost po celý rok a platí zdravotní minimum ve všech měsících.",
    "Výdaje jsou daňově uznatelné v obou formách a v paušálním režimu se jen platí.",
    "Společnost má jediného společníka, který je jejím jediným zaměstnancem a nemá jiné příjmy.",
    "Podíl na zisku se vyplatí ve stejném roce do zadaných mezí a zadržený zisk zůstává firmě.",
    "Roční náklady na vedení společnosti snižují její zisk před mzdou.",
    "DPH, ručení a budoucí důchodové nároky zůstávají mimo srovnání.",
]
COVERED = ("Za společníka bez mzdy platí zdravotní pojištění stát, třeba za studenta nebo důchodce. "
           "Jinak vypněte zdravotniPojisteniJinak a výpočet odečte pojistné osoby bez zdanitelných příjmů.")
UNCOVERED = "Společník si v měsících bez mzdy platí zdravotní pojistné jako osoba bez zdanitelných příjmů."
TRADE = "Výdajový paušál a pásma počítáme pro živnost, která není řemeslná. Jinou činnost zadejte v poli cinnost."


def read_business(data, vat=None):
    unknown = set(data) - KEYS
    if unknown:
        raise ValueError(f"neznámé klíče: {', '.join(sorted(unknown))}")
    business = {**annual_options(data), "firma": {k: data[k] for k in sorted(COMPANY & data.keys())},
                "cinnost": data.get("cinnost", "zivnost"), "osobni": data.get("osobni"),
                "nakladySro": data.get("nakladySro", 0), "jinak": data.get("zdravotniPojisteniJinak", True)}
    if business["cinnost"] not in ACTIVITIES:
        raise ValueError(f"cinnost musí být jedna z: {', '.join(ACTIVITIES)}")
    if "dph" in data:
        if "prijmy" in data or "vydaje" in data:
            raise ValueError("Při zadání dph se příjmy i výdaje odvodí z dokladů. Vynechte roční součty.")
        evidence = data["dph"]
        if not isinstance(evidence, dict) or set(evidence) & {"rok", "plneni", "doklad"}:
            raise ValueError("dph musí být evidence plnění bez vlastního roku")
        if vat is None:
            vat = run_model({**evidence, "rok": business["rok"]}, "dph", parse_float=Decimal)
        if any(s["rezim"] not in ("zdanitelne", "mimoTuzemsko") for s in vat["prodeje"]):
            raise ValueError("Srovnání právních forem vyžaduje jen běžné zdanitelné prodeje a služby mimo tuzemsko.")
        cash = vat["penize"]["proRocniModel"]
        data = {**data, "prijmy": cash["prijmy"], "vydaje": cash["vydaje"]}
        business["dph"] = vat
    if "cinnost" not in data:
        business["predpoklad"] = TRADE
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
    ordinary = [variant("OSVČ výdajový paušál", {activity: income, "vydaje": "pausal"}, pojistne=premiums),
            variant("OSVČ skutečné výdaje", {activity: income, "vydaje": "skutecne", "skutecneVydaje": business["vydaje"]},
                    pojistne=premiums)]
    if business["rok"] < 2021 or ("dph" in business and not business["dph"]["pausalMoznyDleDph"]):
        return ordinary
    return ordinary + [
        variant("OSVČ paušální režim" if business["rok"] < 2023 else f"OSVČ paušální režim, {band}. pásmo", {activity: income}, pausalniRezim={"pasmo": band})
        for band in ((1,) if business["rok"] < 2023 else (1, 2, 3))]


def company_profit(business, income):
    if "dph" in business:
        cash = business["dph"]["penize"]["proRocniModel"]
        return cash["vynosy"] - cash["naklady"] - business["nakladySro"]
    return income - business["vydaje"] - business["nakladySro"]


def company_request(business, income, steps):
    profit = company_profit(business, income)
    request = {**business["firma"], "rok": business["rok"], "zisk": profit, "mesicu": 12, "mesicniMzda": 0, "hledatMzdu": True,
               "zdravotniPojisteniJinak": business["jinak"],
               # Pro konecne srovnani urci nejmensi mozny krok model podle dostupne mzdy.
               "krokMzdy": "auto" if steps is None else max(1, profit // 12 // steps)}
    if business["osobni"] is not None:
        request["osobni"] = business["osobni"]
    return request


def forms(business, incomes, steps=None):
    """Pro kazdy prijem seznam forem s cistou castkou. Vsechny prijmy spocitaji dve volani modelu."""
    width = len(self_employed(business, 0))
    scenarios = [v for income in incomes for v in self_employed(business, income)]
    assessed = run_model({**annual_options(business), "varianty": scenarios})["varianty"]
    profitable = [x for x in incomes if company_profit(business, x) >= 0]
    companies = dict(zip(profitable, run_model([company_request(business, x, steps) for x in profitable], "sro")))
    result = []
    for i, income in enumerate(incomes):
        rows = []
        for v in assessed[i * width:(i + 1) * width]:
            flat = v["radky"].get("pausalni: dan rovna pausalni § 7a/1")
            # Pasmo, ve kterem dan neni rovna pausalni dani nebo ktere model nahradil vyssim, se do srovnani nepocita.
            if flat is not None and (flat != "ano" or business["rok"] >= 2023 and not v["nazev"].endswith(
                    f"{v['radky']['pausalni: pasmo pausalni dane § 7a/6']}. pásmo")):
                continue
            rows.append({"forma": v["nazev"], "cistaCastka": v["castky"]["tokPoOdvodech"], "odvody": v["castky"]["odvody"]})
        company = companies.get(income)
        if company:
            search = company["hledani"]
            rows.append({"forma": "s.r.o. samá dividenda", "cistaCastka": search["samaDividenda"], "mesicniMzda": 0,
                         "ponechano": company["dividenda"]["retained"]})
            for point in search["body"][:1]:
                rows.append({"forma": "s.r.o. minimální mzda", "cistaCastka": point["cistaCastka"],
                             "mesicniMzda": point["mesicniMzda"], "ponechano": point["ponechano"]})
            if search["body"]:
                name = "s.r.o. nejvýhodnější mzda" if search["krok"] == 1 else "s.r.o. nejlepší vyzkoušená mzda"
                rows.append({"forma": name, "cistaCastka": search["cistaCastka"],
                             "mesicniMzda": search["mesicniMzda"], "krokMzdy": search["krok"],
                             "ponechano": search["vysledek"]["retained"]})
        if "dph" in business:
            cash = business["dph"]["penize"]
            for row in rows:
                if "ponechano" in row:
                    row["tokFirmyPoDaniAVyplate"] = cash["tok"] - company_profit(business, income) - business["nakladySro"] + row["ponechano"]
                else:
                    # Nahradime cisty zaklad penezniho toku skutecnymi platbami, vcetne DPH jen jednou.
                    row["cistaCastka"] += cash["tok"] - (income - business["vydaje"])
        result.append(rows)
    return result


def best(rows, company):
    amounts = [r["cistaCastka"] for r in rows if r["forma"].startswith("s.r.o.") == company]
    return max(amounts) if amounts else None


def leader(rows):
    own, firm = best(rows, False), best(rows, True)
    if firm == own:
        return "shoda"
    return "s.r.o." if firm is not None and firm > own else "OSVČ"


def wage_step(rows):
    return next((r["krokMzdy"] for r in rows if "krokMzdy" in r), 1)


def boundaries(business, lo, hi, step):
    """Sousedni prijmy, mezi kterymi se meni vyhodnejsi forma. Mezi body site hleda puleni po 63 bodech."""
    grid = list(range(lo, hi, step)) + [hi]
    state = dict(zip(grid, map(leader, forms(business, grid, 200))))
    found = []
    for a, b in zip(grid, grid[1:]):
        left, right = state[a], state[b]
        if left == right:
            continue
        while b - a > 1:
            inner = sorted({a + (b - a) * k // 64 for k in range(1, 64)} - {a, b})
            # Prvni bod, ve kterem se stav lisi od leveho kraje, zuzi interval.
            for x, wins in zip(inner, map(leader, forms(business, inner, 200))):
                if wins == left:
                    a = x
                else:
                    b = x
                    break
        before, after = forms(business, [a, b])
        if leader(before) == leader(after):
            continue
        found.append({"prijmyPred": a, "prijmyPo": b, "ziskPo": b - business["vydaje"] - business["nakladySro"],
                      "vyhravaPred": leader(before), "vyhravaPo": leader(after),
                      "krokMzdyPred": wage_step(before), "krokMzdyPo": wage_step(after),
                      "rozdilPo": best(after, True) - best(after, False),
                      "pred": {"osvc": best(before, False), "sro": best(before, True)},
                      "po": {"osvc": best(after, False), "sro": best(after, True)}})
    return found


def compare(business, upto=None, step=50000):
    if upto is not None and "dph" in business:
        raise ValueError("Pro různé příjmy s konkrétními doklady porovnejte samostatné varianty bez --hranice-do.")
    rows, = forms(business, [business["prijmy"]])
    top = max(r["cistaCastka"] for r in rows)
    winners = [r["forma"] for r in rows if r["cistaCastka"] == top]
    result = {"rok": business["rok"], "prijmy": business["prijmy"], "vydaje": business["vydaje"],
              "ziskSro": company_profit(business, business["prijmy"]),
              "formy": rows, "nejlepsi": "shoda" if leader(rows) == "shoda" else winners[0],
              "nejlepsiFormy": winners, "presneMzdy": wage_step(rows) == 1, "predpoklady": ASSUMPTIONS}
    if "dph" in business:
        vat = business["dph"]
        result["dph"] = {k: vat[k] for k in ("konecRoku", "pausalMoznyDleDph", "penize")}
        result["predpoklady"] = ASSUMPTIONS[:-1] + [
            "Obě formy mají stejnou historii plátcovství a stejná plnění. OSVČ používá inkaso a firma výnosy.",
            "Podíl je účetně rozdělitelný. Případný nedostatek peněz ukáže tok firmy po dani a výplatě.",
            "Registraci a daň v jiném státě evidence DPH nepočítá. Ručení a budoucí důchodové nároky zůstávají mimo srovnání."]
        if any(value != vat["penize"][key] for key, value in vat["penize"]["proRocniModel"].items()):
            result["predpoklady"].append("Roční daňový model zaokrouhluje součty na celé Kč. Tok zůstává v haléřích.")
        if business["rok"] >= 2021 and not vat["pausalMoznyDleDph"]:
            result["predpoklady"].append("Plátcovství nebo registrační povinnost vylučuje paušální daň.")
    if result["ziskSro"] < 0:
        result["predpoklady"] = [*result["predpoklady"], "Firma by skončila ve ztrátě, výplatu z ní proto srovnání neobsahuje."]
    if business["rok"] == 2020:
        result["predpoklady"] = [
            "OSVČ má celoroční hlavní činnost s minimem a úlevou na obou pojistných za březen až srpen.",
            "Výdaje jsou daňově uznatelné v obou formách. Paušální režim je dostupný od roku 2021.",
            *result["predpoklady"][2:]]
    if "predpoklad" in business:
        result["predpoklady"] = [*result["predpoklady"], business["predpoklad"]]
    # Radky s.r.o. chybeji, kdyz by firma skoncila ve ztrate.
    if any(r["forma"].startswith("s.r.o.") for r in rows):
        result["predpoklady"] = [*result["predpoklady"], COVERED if business["jinak"] else UNCOVERED]
    if upto is not None:
        result["hranice"] = {"od": business["prijmy"], "do": upto, "krok": step, "priblizne": True,
                             "zmeny": boundaries(business, business["prijmy"], upto, step)}
    return result


def text(result, term=None):
    from presentation import grouped, numeric
    fmt = numeric if term else grouped
    lines = [f"Rok {result['rok']}, příjmy {fmt(result['prijmy'])} Kč, výdaje {fmt(result['vydaje'])} Kč, "
             f"zisk s.r.o. před mzdou {fmt(result['ziskSro'])} Kč", ""]
    if "dph" in result:
        cash = result["dph"]["penize"]
        lines += [f"Fakturace {fmt(cash['fakturace'])} Kč, inkaso {fmt(cash['inkaso'])} Kč, "
                  f"odvod DPH {fmt(cash['odvedeno'])} Kč, vratka {fmt(cash['vraceno'])} Kč, "
                  + (f"přes OSS {fmt(cash['odvedenoOss'] - cash['vracenoOss'])} Kč, " if "odvedenoOss" in cash else "") +
                  f"tok před daní z příjmů a pojistným {fmt(cash['tok'])} Kč", ""]
    width = max(len(r["forma"]) for r in result["formy"])
    rows = []
    for r in sorted(result["formy"], key=lambda r: -r["cistaCastka"]):
        wage = f"  (mzda {fmt(r['mesicniMzda'])} Kč měsíčně)" if r.get("mesicniMzda") else ""
        if r.get("ponechano"):
            wage += f"  (ve firmě {fmt(r['ponechano'])} Kč)"
        if "tokFirmyPoDaniAVyplate" in r:
            wage += f"  (tok firmy {fmt(r['tokFirmyPoDaniAVyplate'])} Kč)"
        if r.get("krokMzdy", 1) > 1:
            wage += f"  (krok {fmt(r['krokMzdy'])} Kč)"
        if term:
            rows.append([r["forma"], fmt(r["cistaCastka"]), wage.strip() or "—"])
        else:
            lines.append(f"{r['forma']:<{width}} | {fmt(r['cistaCastka']):>12}{wage}")
    if term:
        intro = term.block("\n".join(lines))
        table = term.table(["Forma", "Čistá částka v Kč", "Podrobnosti"], rows, right=(1,), focus=1, folded=True)
        lines = []
    qualifier = "" if result["presneMzdy"] else " při porovnání vyzkoušených mezd"
    lines += ["", f"Nejvíce zbude{qualifier} u těchto možností – {', '.join(result['nejlepsiFormy'])}"]
    if "hranice" in result:
        span = result["hranice"]
        lines += ["", f"Změny výhodnější formy při příjmech {fmt(span['od'])} až {fmt(span['do'])} Kč a stejných výdajích:"]
        lines.append("Přibližné hledání může minout další změny mezi body sítě.")
        for c in span["zmeny"]:
            detail = ""
            if max(c["krokMzdyPred"], c["krokMzdyPo"]) > 1:
                detail = (f" (jen vyzkoušené mzdy, krok před {fmt(c['krokMzdyPred'])} Kč, "
                          f"po {fmt(c['krokMzdyPo'])} Kč)")
            lines.append(f"- při příjmu {fmt(c['prijmyPo'])} Kč (zisk {fmt(c['ziskPo'])} Kč) "
                         f"{c['vyhravaPred']} → {c['vyhravaPo']}{detail}, "
                         f"OSVČ {fmt(c['po']['osvc'])} Kč, s.r.o. {fmt(c['po']['sro'])} Kč")
        if not span["zmeny"]:
            lines.append("- průchod nenašel změnu výhodnější formy")
    lines += ["", "Předpoklady srovnání:"] + [f"- {a}" for a in result["predpoklady"]]
    rest = "\n".join(lines)
    return intro + "\n" + table + "\n" + term.block(rest) if term else rest


def main():
    parser = CliParser(description="Porovnat čistý výsledek stejného podnikání jako OSVČ a jako jednočlenná s.r.o.",
                       epilog="Podrobnosti najdete v doc/plany.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="samostatné zadání v JSON")
    parser.add_argument("--hranice-do", type=int, help="nejvyšší příjmy, do kterých se hledá změna výhodnější formy")
    parser.add_argument("--krok", type=int, default=50000, help="krok sítě příjmů pro hledání změn")
    parser.add_argument("--json", action="store_true", help="výsledek v JSON")
    args = parser.parse_args()
    try:
        business = read_business(json.loads(args.soubor.read_text(encoding="utf-8-sig"), parse_float=Decimal))
        if args.hranice_do is not None and (args.hranice_do <= business["prijmy"] or args.krok < 1):
            raise ValueError("--hranice-do musí převyšovat příjmy a krok musí být kladný")
        result = compare(business, args.hranice_do, args.krok)
    except (ValueError, OSError) as error:
        parser.exit(1, f"chyba: {error}\n")
    print(money_json(result) if args.json else text(result))


if __name__ == "__main__":
    main()
