#!/usr/bin/env python3
import copy
import json
from pathlib import Path

from cli_help import CliParser
from model_cli import annual_options, money_json, run_model, single_person_batch
from presentation import flat_failures, grouped

KEYS = {"rok", "korekce", "predchoziRok", "odhad", "skutecneVydaje"}
ALLOWED = "pausalni: pripustna pasma § 2a/5"
# Odstup hledame nejvyse do teto zmeny odhadu, dal uz o stejny odhad nejde.
SEARCH_LIMIT = 2_000_000


def read_plan(data):
    if not isinstance(data, dict) or set(data) - KEYS:
        raise ValueError(f"vstup smí obsahovat jen: {', '.join(sorted(KEYS))}")
    if data.get("rok") == 2020:
        raise ValueError("Paušální režim je dostupný od roku 2021")
    for key in ("predchoziRok", "odhad"):
        if not isinstance(data.get(key), dict) or not isinstance(data[key].get("osvc"), dict):
            raise ValueError(f"{key}.osvc je povinný objekt s příjmy ze samostatné činnosti")
    if set(data["predchoziRok"]) - {"nazev", "osvc", "kapital"}:
        raise ValueError("predchoziRok smí obsahovat jen nazev, osvc a kapital")
    if "pausalniRezim" in data["odhad"]:
        raise ValueError("odhad nesmí obsahovat pausalniRezim, pásma zkouší nástroj sám")
    actual = data.get("skutecneVydaje")
    if actual is not None and (not isinstance(actual, int) or isinstance(actual, bool) or actual < 0):
        raise ValueError("skutecneVydaje musí být nezáporné celé Kč")
    return {**annual_options(data), "predchozi": data["predchoziRok"], "odhad": data["odhad"], "skutecne": actual}


def admissible(plan, previous):
    """§ 2a odst. 1 pism. b) a odst. 4: pasma, jejichz rozhodne prijmy predchozi rok neprekrocil."""
    incomes = {k: v for k, v in previous["osvc"].items() if k not in ("vydaje", "skutecneVydaje", "prechod", "prvniEvidenceTrzeb")}
    single = plan.get("rok", 2026) < 2023
    probe = {**previous, "osvc": incomes, "pausalniRezim": {"pasmo": 1 if single else 3}}
    rows = run_model(dict(annual_options(plan), varianty=[probe]))["varianty"][0]["radky"]
    if single:
        return [1] if rows["pausalni: splnen prijmovy limit § 2a/1"] == "ano" else []
    row = rows[ALLOWED]
    return [] if row == "-" else [int(band) for band in row.split(", ")]


def options(plan, bands, estimate=None, actual=None):
    """Zpusoby zdaneni odhadu. Kazdy je varianta rocniho vypoctu a pocita je jedno volani modelu."""
    estimate = plan["odhad"] if estimate is None else estimate
    actual = plan["skutecne"] if actual is None else actual
    flat = copy.deepcopy(estimate)
    flat["osvc"].pop("skutecneVydaje", None)
    flat["osvc"]["vydaje"] = "pausal"
    variants = [("výdaje paušálem", flat)]
    if actual is not None:
        ordinary = copy.deepcopy(flat)
        ordinary["osvc"].update(vydaje="skutecne", skutecneVydaje=actual)
        variants.append(("skutečné výdaje", ordinary))
    for band in bands:
        regime = copy.deepcopy(flat)
        regime["pausalniRezim"] = {"pasmo": band}
        variants.append(("paušální režim" if plan.get("rok", 2026) < 2023 else f"paušální režim, {band}. pásmo", regime))
    assessed = single_person_batch({**annual_options(plan), "varianty": [dict(v, nazev=name) for name, v in variants]})["varianty"]
    result = []
    for (name, _), outcome in zip(variants, assessed):
        # I nulove pojistne musi byt vysledkem vypoctu, jinak srovnavame ruzne soucty.
        missing = [field for key, field in (("zdravotni", "zdravotniMinimumMesicu"),
                                           ("duchodove", "duchodoveHlavniMesicu nebo duchodoveVedlejsiMesicu"))
                   if outcome["castky"][key] is None]
        if missing:
            raise ValueError("pro srovnání odvodů doplňte do odhad.pojistne " + " a ".join(missing))
        rows = outcome["radky"]
        entry = {"nazev": name, "odvody": outcome["castky"]["odvody"]}
        if name.startswith("paušální režim"):
            entry["danRovnaPausalni"] = rows["pausalni: dan rovna pausalni § 7a/1"] == "ano"
            if not entry["danRovnaPausalni"]:
                entry["duvody"] = rows["pausalni: duvody § 7a"]
        result.append(entry)
    return result


def best(entries):
    """Nejnizsi odvody. Pasmo s nesplnenym § 7a se zdani bezne, volbou tedy neni. Pri shode vyhraje drivejsi."""
    eligible = [e for e in entries if e.get("danRovnaPausalni", True)]
    return min(eligible, key=lambda e: e["odvody"])["nazev"]


def margin(plan, bands, field, winner):
    """O kolik Kc se smi pole odhadu pohnout dolu a nahoru, nez se zmeni nejlepsi volba."""
    def at(value):
        if field == "skutecneVydaje":
            return best(options(plan, bands, actual=value))
        estimate = copy.deepcopy(plan["odhad"])
        estimate["osvc"][field.split(".")[1]] = value
        return best(options(plan, bands, estimate=estimate))
    current = plan["skutecne"] if field == "skutecneVydaje" else plan["odhad"]["osvc"][field.split(".")[1]]
    result = {"pole": field, "hodnota": current}
    for direction, key in ((-1, "dolu"), (1, "nahoru")):
        # Nejdriv najdeme po zdvojovani kroku hodnotu s jinou volbou, pak hranici dohledame pulenim.
        step, same, other = 1, current, None
        end = max(current + direction * SEARCH_LIMIT, 0)
        while same != end:
            # Posledni krok zkratime, aby hledani doslo az na konec slibeneho rozsahu.
            value = max(current - step, end) if direction < 0 else min(current + step, end)
            if at(value) != winner:
                other = value
                break
            same = value
            step *= 2
        if other is None:
            result[key] = None
            continue
        while abs(other - same) > 1:
            middle = (other + same) // 2
            if at(middle) == winner:
                same = middle
            else:
                other = middle
        result[key] = {"odstup": abs(same - current), "posledniSeStejnouVolbou": same, "potom": at(other)}
    return result


def decide(plan):
    bands = admissible(plan, plan["predchozi"])
    entries = options(plan, bands)
    winner = best(entries)
    lowest = next(e["odvody"] for e in entries if e["nazev"] == winner)
    for e in entries:
        e["rozdilProtiNejlepsi"] = e["odvody"] - lowest
    fields = [f"osvc.{k}" for k in ("zivnost", "remeslo", "jine", "najemObchodni")
              if plan["odhad"]["osvc"].get(k, 0) > 0]
    if plan["skutecne"] is not None:
        fields.append("skutecneVydaje")
    notice = run_model({"rok": plan["rok"]}, "terminy")["oznameniPausalnihoRezimu"]
    # Odhad je samostatny rok. Uprava zakladu za rok pred vstupem v nem byt nemuze.
    before = plan["rok"] - 1
    notes = [f"Vstup do paušálního režimu zvyšuje i základ daně za rok {before} o nezaplacené pohledávky (§ 23 odst. 8). "
             "Odvody výše to nezahrnují."] if bands else []
    return {"rok": plan["rok"], "pripustnaPasma": bands, "volby": entries, "nejlepsi": winner,
            "odstupy": [margin(plan, bands, field, winner) for field in fields], "lhutaOznameni": notice, "poznamky": notes}


def text(result):
    bands = ", ".join(str(b) for b in result["pripustnaPasma"]) or "žádné"
    single = result["rok"] < 2023
    label = ("Příjmy předchozího roku " + ("splňují limit." if result["pripustnaPasma"] else "přesahují limit.")
             if single else f"Pásma přípustná podle příjmů předchozího roku: {bands}")
    lines = [f"Zdanění odhadu roku {result['rok']}", "", label, ""]
    for e in result["volby"]:
        state = "" if e.get("danRovnaPausalni", True) else f" · § 7a nesplněn ({flat_failures(e['duvody'])}), zdaní se běžně"
        mark = " ← nejnižší odvody" if e["nazev"] == result["nejlepsi"] else f" (+{grouped(e['rozdilProtiNejlepsi'])} Kč)"
        lines.append(f"- {e['nazev']}: {grouped(e['odvody'])} Kč{mark}{state}")
    lines.append("")
    for m in result["odstupy"]:
        parts = []
        for key, label in (("dolu", "dolů"), ("nahoru", "nahoru")):
            side = m[key]
            parts.append(f"{label} beze změny" if side is None else
                         f"{label} o {grouped(side['odstup'])} Kč, potom {side['potom']}")
        lines.append(f"Odstup pole {m['pole']} ({grouped(m['hodnota'])} Kč): {'; '.join(parts)}")
    notice = result["lhutaOznameni"]
    moved = f", posun z {notice['puvodni']}" if notice["posun"] else ""
    change = "" if single else " nebo o změně pásma"
    lines += ["", f"Oznámení o vstupu do paušálního režimu{change} pro rok {result['rok']}: "
                  f"do {notice['den']} ({notice['ustanoveni']}{moved})", *result["poznamky"]]
    return "\n".join(lines)


def main():
    parser = CliParser(description="Porovnat výdaje procentem, skutečné výdaje a přípustná pásma paušálního režimu pro další rok.",
                       epilog="Podrobnosti najdete v doc/vstup/pausalni-rezim.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="samostatné zadání v JSON")
    parser.add_argument("--json", action="store_true", help="výsledek v JSON")
    args = parser.parse_args()
    try:
        result = decide(read_plan(json.loads(args.soubor.read_text(encoding="utf-8-sig"))))
    except (ValueError, OSError) as error:
        parser.exit(1, f"chyba: {str(error).removeprefix('chyba: ')}\n")
    print(money_json(result) if args.json else text(result))


if __name__ == "__main__":
    main()
