#!/usr/bin/env python3
import copy
from datetime import date, timedelta
from decimal import Decimal
from itertools import product
import json
from pathlib import Path

from cli_help import CliParser
from model_cli import annual_options, money_json, single_person_batch
from scenario_names import convert_fields

KEYS = {"rok", "korekce", "denProdeje", "denDalsihoRoku", "trzba", "nakupy", "varianta"}
LOT_KEYS = {"nazev", "nabyti", "porizovaciCena", "trzniCena", "vydaje"}
# Vyber zkousi kazdou podmnozinu nakupu, pocet proto omezujeme.
MAX_LOTS = 10


def read_plan(data):
    unknown = set(data) - KEYS
    if unknown:
        raise ValueError(f"neznámé klíče: {', '.join(sorted(unknown))}")
    year = data.get("rok", 2026)
    lots = data.get("nakupy")
    if not isinstance(lots, list) or not lots or len(lots) > MAX_LOTS:
        raise ValueError(f"nakupy musí být seznam 1 až {MAX_LOTS} nákupů")
    names = []
    for i, lot in enumerate(lots):
        if not isinstance(lot, dict) or set(lot) - LOT_KEYS:
            raise ValueError(f"nakupy[{i}] smí obsahovat jen: {', '.join(sorted(LOT_KEYS))}")
        for key in ("nabyti", "porizovaciCena", "trzniCena"):
            if key not in lot:
                raise ValueError(f"nakupy[{i}].{key} je povinné")
        names.append(lot.get("nazev", f"nákup {i + 1}"))
    if len(set(names)) != len(names):
        raise ValueError("nakupy musí mít různé názvy")
    try:
        day = date.fromisoformat(data["denProdeje"])
        later = date.fromisoformat(data.get("denDalsihoRoku", f"{year + 1}-01-02"))
    except (KeyError, TypeError, ValueError):
        raise ValueError("denProdeje a denDalsihoRoku musí být data ve tvaru RRRR-MM-DD") from None
    if day.year != year or later.year != year + 1:
        raise ValueError("denProdeje patří do roku výpočtu a denDalsihoRoku do roku následujícího")
    target = data.get("trzba", 0)
    if not isinstance(target, int) or isinstance(target, bool) or target < 0:
        raise ValueError("trzba musí být nezáporné celé Kč")
    return {**annual_options(data), "den": day, "pozdeji": later, "trzba": target, "nakupy": lots, "nazvy": names,
            "varianta": convert_fields(data.get("varianta", {}), "varianta", "$.varianta")}


def with_sales(base, lots, day, keep_existing=True):
    """Varianta doplnena o prodej danych nakupu za odhadnutou trzni cenu k danemu dni."""
    variant = copy.deepcopy(base)
    other = variant.setdefault("ostatni", {})
    sold = list(other.get("akcie", [])) if keep_existing else []
    sold += [{"nabyti": lot["nabyti"], "prevod": day.isoformat(), "trzba": lot["trzniCena"],
              "porizovaciCena": lot["porizovaciCena"], "vydaje": lot.get("vydaje", 0)} for lot in lots]
    if sold:
        other["akcie"] = sold
    else:
        other.pop("akcie", None)
    return variant


def subset_taxes(plan, year, day, keep_existing):
    """Zmena odvodu proti variante bez prodeje pro kazdou podmnozinu nakupu. Vse spocita jedno volani modelu."""
    lots = plan["nakupy"]
    subsets = list(product((False, True), repeat=len(lots)))
    variants = [with_sales(plan["varianta"], [lot for lot, sold in zip(lots, s) if sold], day, keep_existing)
                for s in subsets]
    assessed = single_person_batch(dict(annual_options(plan), rok=year, varianty=variants))["varianty"]
    base = assessed[0]["castky"]["odvody"]
    return {s: v["castky"]["odvody"] - base for s, v in zip(subsets, assessed)}, assessed


def plan_sales(plan):
    lots, names, year = plan["nakupy"], plan["nazvy"], plan["rok"]
    taxes, assessed = subset_taxes(plan, year, plan["den"], True)
    nothing = (False,) * len(lots)
    everything = (True,) * len(lots)
    # Posledni den pred splnenim doby drzby urcuje model, osvobozen je prevod az den po nem.
    existing = len(plan["varianta"].get("ostatni", {}).get("akcie", []))
    anniversaries = assessed[-1]["meze"]["vyrociAkcii"][existing:]
    # Hranici vypisuje model jen u varianty s cennymi papiry, bez nich zbyva cely limit.
    reserve = next((h["rezerva"] for h in assessed[0]["hranice"] if h["id"] == "cennePapiry"),
                   assessed[0]["meze"]["cennePapiry"])
    rows = []
    for i, lot in enumerate(lots):
        alone = tuple(j == i for j in range(len(lots)))
        first = date.fromisoformat(anniversaries[i]) + timedelta(days=1)
        rows.append({"nazev": names[i], "nabyti": lot["nabyti"], "prvniDenOsvobozeni": first.isoformat(),
                     "splnenoKeDniProdeje": first <= plan["den"], "trzniCena": lot["trzniCena"],
                     "danPriSamostatnemProdeji": taxes[alone]})

    def proceeds(selection):
        return sum(lot["trzniCena"] for lot, sold in zip(lots, selection) if sold)

    def describe(selection):
        return [names[i] for i, sold in enumerate(selection) if sold]
    result = {"rok": year, "denProdeje": plan["den"].isoformat(), "pozadovanaTrzba": plan["trzba"],
              "rezervaRocnihoUhrnu": reserve, "nakupy": rows,
              "vseNajednou": {"trzba": proceeds(everything), "dan": taxes[everything]}}
    enough = [s for s in taxes if proceeds(s) >= plan["trzba"] and s != nothing]
    if not enough:
        result["vyber"] = None
        return result
    choice = min(enough, key=lambda s: (taxes[s], proceeds(s), sum(s)))
    result["vyber"] = {"nakupy": describe(choice), "trzba": proceeds(choice), "dan": taxes[choice]}
    try:
        later, _ = subset_taxes(plan, year + 1, plan["pozdeji"], False)
    except ValueError as error:
        result["presKonecRoku"] = {"chyba": str(error).removeprefix("chyba: ")}
        return result
    # Kazdy nakup se proda letos, pristi rok, nebo vubec. Dan obou let se scita.
    splits = [(now, next_) for now in taxes for next_ in later
              if not any(a and b for a, b in zip(now, next_)) and any(next_)
              and proceeds(now) + proceeds(next_) >= plan["trzba"]]
    if splits:
        now, next_ = min(splits, key=lambda p: (taxes[p[0]] + later[p[1]], proceeds(p[0]) + proceeds(p[1]), sum(p[1])))
        result["presKonecRoku"] = {
            "letos": describe(now), "pristiRok": describe(next_), "denDalsihoRoku": plan["pozdeji"].isoformat(),
            "trzba": proceeds(now) + proceeds(next_), "dan": taxes[now] + later[next_],
            "usporaProtiVyberu": taxes[choice] - taxes[now] - later[next_]}
    return result


def amount(value):
    text = f"{int(value):,}" if value == int(value) else f"{value:,.2f}"
    return text.replace(",", " ").replace(".", ",")


def text(result):
    lines = [f"Prodej akcií ke dni {result['denProdeje']}, požadovaná tržba {amount(result['pozadovanaTrzba'])} Kč", ""]
    lines += [f"Rezerva ročního úhrnu příjmů z cenných papírů před prodejem: {amount(result['rezervaRocnihoUhrnu'])} Kč", ""]
    for r in result["nakupy"]:
        state = "splněno" if r["splnenoKeDniProdeje"] else "nesplněno"
        lines.append(f"- {r['nazev']} (nabytí {r['nabyti']}): osvobozen od {r['prvniDenOsvobozeni']}, ke dni prodeje {state}, "
                     f"tržní cena {amount(r['trzniCena'])} Kč, daň při samostatném prodeji {amount(r['danPriSamostatnemProdeji'])} Kč")
    lines += ["", f"Prodej všech nákupů najednou: tržba {amount(result['vseNajednou']['trzba'])} Kč, "
                  f"daň {amount(result['vseNajednou']['dan'])} Kč"]
    choice = result["vyber"]
    if choice is None:
        lines.append("Zadané nákupy požadovanou tržbu nepokryjí.")
        return "\n".join(lines)
    lines.append(f"Nejnižší daň pro požadovanou tržbu: {', '.join(choice['nakupy'])} "
                 f"(tržba {amount(choice['trzba'])} Kč, daň {amount(choice['dan'])} Kč)")
    split = result.get("presKonecRoku")
    if split and "chyba" in split:
        lines.append(f"Rozdělení přes konec roku nelze spočítat: {split['chyba']}")
    elif split:
        lines.append(f"Rozdělení přes konec roku: letos {', '.join(split['letos']) or 'nic'}, "
                     f"{split['denDalsihoRoku']} {', '.join(split['pristiRok'])} "
                     f"(tržba {amount(split['trzba'])} Kč, daň {amount(split['dan'])} Kč, "
                     f"úspora {amount(split['usporaProtiVyberu'])} Kč)")
    return "\n".join(lines)


def main():
    parser = CliParser(description="Zjistit, kdy jsou akcie osvobozené, a porovnat daň z prodeje různých nákupů.",
                       epilog="Podrobnosti najdete v doc/plany.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="samostatné zadání v JSON")
    parser.add_argument("--json", action="store_true", help="výsledek v JSON")
    args = parser.parse_args()
    try:
        result = plan_sales(read_plan(json.loads(args.soubor.read_text(encoding="utf-8-sig"), parse_float=Decimal)))
    except (ValueError, OSError) as error:
        parser.exit(1, f"chyba: {str(error).removeprefix('chyba: ')}\n")
    print(money_json(result) if args.json else text(result))


if __name__ == "__main__":
    main()
