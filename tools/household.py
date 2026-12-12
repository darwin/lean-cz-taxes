#!/usr/bin/env python3
import copy
from itertools import product
import json
from pathlib import Path
import re

from cli_help import CliParser
from model_cli import annual_options, money_json, run_model
from report import citation

KEYS = {"rok", "korekce", "osoby", "deti", "uroky", "spoluprace"}
INTEREST = ("uroky", "urokyMesicu", "urokyStare", "urokyStareMesicu", "urokyDomacnostMesicu")
EQUAL = "rovným dílem"


def read_household(data):
    unknown = set(data) - KEYS
    if unknown:
        raise ValueError(f"neznámé klíče: {', '.join(sorted(unknown))}")
    people = data.get("osoby")
    if not isinstance(people, list) or len(people) != 2 or not all(isinstance(p, dict) for p in people):
        raise ValueError("osoby musí být seznam dvou variant")
    children, interest, cooperation = data.get("deti", []), data.get("uroky"), data.get("spoluprace")
    for i, person in enumerate(people):
        if children and "deti" in person.get("osobni", {}):
            raise ValueError(f"osoby[{i}].osobni.deti: děti domácnosti patří do společného seznamu deti")
        if interest is not None and set(INTEREST + ("urokyPodilPoLimitu",)) & set(person.get("odpocty", {})):
            raise ValueError(f"osoby[{i}].odpocty: úroky domácnosti patří do společného objektu uroky")
        if cooperation is not None and "spoluprace" in person:
            raise ValueError(f"osoby[{i}].spoluprace: podíl spolupráce patří do společného objektu spoluprace")
    if interest is not None and (not isinstance(interest, dict) or set(interest) - set(INTEREST)):
        raise ValueError(f"uroky smí obsahovat jen: {', '.join(INTEREST)}")
    if cooperation is not None:
        if set(cooperation) - {"vlastnik", "mesicu", "podily"} or cooperation.get("vlastnik") not in (1, 2):
            raise ValueError("spoluprace vyžaduje vlastnik 1 nebo 2 a smí obsahovat mesicu a podily")
        shares = cooperation.get("podily", list(range(0, 51, 10)))
        if not shares or not all(isinstance(s, int) and not isinstance(s, bool) and s >= 0 for s in shares):
            raise ValueError("spoluprace.podily musí být seznam nezáporných celých procent")
    names = [p.get("nazev", f"osoba {i + 1}") for i, p in enumerate(people)]
    if names[0] == names[1]:
        raise ValueError("osoby musí mít různé názvy")
    return {**annual_options(data), "osoby": people, "nazvy": names, "deti": children, "uroky": interest,
            "spoluprace": cooperation}


def row_amount(text):
    return int(text.replace(" ", ""))


def allowed_interest(household):
    """Odpocet uroku jedineho uplatnujiciho po zakonnem omezeni. Urci ho model ze dvou pomocnych variant."""
    wage = 10 ** 8
    with_interest, without = run_model({**annual_options(household), "varianty": [
        {"zamestnani": wage, "odpocty": household["uroky"]}, {"zamestnani": wage}]})["varianty"]
    label = "nezdanitelne casti § 15"
    return row_amount(with_interest["radky"][label]) - row_amount(without["radky"][label])


def allocations(household):
    """Vsechna rozdeleni: kazde dite u jednoho z manzelu, uroky u jednoho nebo rovnym dilem, podil spoluprace."""
    kids = list(product((0, 1), repeat=len(household["deti"]))) or [()]
    interest = [0, 1, EQUAL] if household["uroky"] is not None else [None]
    shares = (household["spoluprace"].get("podily", list(range(0, 51, 10)))
              if household["spoluprace"] is not None else [0])
    return [{"deti": list(k), "uroky": i, "podil": s} for s in sorted(set(shares)) for i in interest for k in kids]


def scenario(household, allocation, limit):
    """Varianty jedne domacnosti pro dane rozdeleni. Pri spolupraci je manzel vnoren do varianty vlastnika."""
    people = copy.deepcopy(household["osoby"])
    for i, person in enumerate(people):
        person["nazev"] = household["nazvy"][i]
        mine = []
        for order, (child, parent) in enumerate(zip(household["deti"], allocation["deti"]), 1):
            if parent == i:
                # Poradi se urcuje za vsechny deti domacnosti dohromady, at je uplatni kdokoli.
                mine.append({"poradi": child.get("poradi", order), **{k: v for k, v in child.items() if k != "poradi"}})
        if mine:
            person.setdefault("osobni", {})["deti"] = mine
        if allocation["uroky"] == i:
            person.setdefault("odpocty", {}).update(household["uroky"])
        elif allocation["uroky"] == EQUAL:
            # Podil se zadava v celych Kc, lichou korunu neuplatni nikdo.
            person.setdefault("odpocty", {}).update(household["uroky"], urokyPodilPoLimitu=limit // 2)
    if allocation["podil"] == 0:
        return people
    owner = household["spoluprace"]["vlastnik"] - 1
    months = household["spoluprace"].get("mesicu", 12)
    people[owner]["spoluprace"] = {"podilProcent": allocation["podil"], "mesicu": months, "manzel": people[1 - owner]}
    return [people[owner]]


def assess(household):
    """Vysledky vsech rozdeleni. Nepripustne rozdeleni nese chybu modelu misto castek."""
    limit = allowed_interest(household) if household["uroky"] is not None else 0
    options = allocations(household)
    results = []
    # Jeden podil spoluprace je jedno volani modelu, aby nepripustny podil neshodil ostatni.
    for share in sorted({o["podil"] for o in options}):
        group = [o for o in options if o["podil"] == share]
        variants = [v for o in group for v in scenario(household, o, limit)]
        try:
            assessed = run_model({**annual_options(household), "varianty": variants})["varianty"]
        except ValueError as error:
            # Poradi varianty v davce je vnitrni udaj, zprava modelu zustava.
            reason = re.sub(r"^chyba: (\$\.varianty\[\d+\]\.)?", "", str(error))
            results += [dict(o, chyba=reason) for o in group]
            continue
        for k, o in enumerate(group):
            pair = assessed[2 * k:2 * k + 2]
            owner = household["spoluprace"]["vlastnik"] - 1 if share else 0
            order = pair if owner == 0 else pair[::-1]
            cash = [v["castky"]["tokPoOdvodech"] for v in order]
            results.append(dict(o, osoby=[v["castky"]["odvody"] for v in order],
                                odvody=sum(v["castky"]["odvody"] for v in order),
                                tokPoOdvodech=None if None in cash else sum(cash)))
    return limit, results


def describe(household, option):
    names = household["nazvy"]
    interest = option["uroky"]
    return {"deti": [names[parent] for parent in option["deti"]],
            "uroky": None if interest is None else interest if interest == EQUAL else names[interest],
            "podilSpoluprace": option["podil"]}


def conditions(household, option, limit):
    """Podminky, ktere nejlepsi rozdeleni prebira ze vstupu, podle dokladu modelu."""
    receipt = run_model({**annual_options(household), "varianty": scenario(household, option, limit)}, "--json")
    found = []
    for name in sorted({name for v in receipt["varianty"] for name in v["deklarace"]}):
        users = ", ".join(v["nazev"] for v in receipt["varianty"] if name in v["deklarace"])
        found += [f"`{name}` ({users}): {citation(q)}" for q in receipt["pravidla"][name] if q["druh"] == "input"]
    return found


def split(household):
    limit, results = assess(household)
    valid = sorted((r for r in results if "chyba" not in r), key=lambda r: r["odvody"])
    if not valid:
        raise ValueError("žádné rozdělení není přípustné: " + results[0]["chyba"])
    lowest = valid[0]["odvody"]
    rows = [dict(describe(household, r), odvody=r["odvody"], osoby=r["osoby"], tokPoOdvodech=r["tokPoOdvodech"],
                 odstup=r["odvody"] - lowest) for r in valid]
    rejected = [dict(describe(household, r), chyba=r["chyba"]) for r in results if "chyba" in r]
    return {"rok": household["rok"], "osoby": household["nazvy"], "rozdeleni": rows, "nepripustna": rejected,
            "podminky": conditions(household, valid[0], limit)}


def amount(value):
    return f"{value:,}".replace(",", " ")


def text(result, limit=None):
    def label(row):
        parts = []
        if row["deti"]:
            parts.append("děti: " + ", ".join(row["deti"]))
        if row["uroky"] is not None:
            parts.append("úroky: " + row["uroky"])
        if row["podilSpoluprace"]:
            parts.append(f"spolupráce {row['podilSpoluprace']} %")
        return "; ".join(parts) or "bez rozdělovaných položek"
    rows = result["rozdeleni"] if limit is None else result["rozdeleni"][:limit]
    lines = [f"Rozdělení v domácnosti za rok {result['rok']} ({' a '.join(result['osoby'])}), odvody domácnosti v Kč", ""]
    lines += [f"{i}. {label(r)}: {amount(r['odvody'])} (odstup {amount(r['odstup'])})" for i, r in enumerate(rows, 1)]
    if len(rows) < len(result["rozdeleni"]):
        lines.append(f"… a dalších {len(result['rozdeleni']) - len(rows)} rozdělení")
    if result["nepripustna"]:
        lines += ["", "Nepřípustná rozdělení:"]
        lines += sorted({f"- {label(r)}: {r['chyba']}" for r in result["nepripustna"]})
    lines += ["", "Podmínky, které nejlepší rozdělení přebírá ze vstupu:"]
    lines += [f"- {c}" for c in result["podminky"]] or ["- žádné"]
    return "\n".join(lines)


def main():
    parser = CliParser(description="Porovnat odvody při různém rozdělení dětí, úroků a spolupráce mezi manžele.",
                       epilog="Podrobnosti najdete v doc/plany.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="samostatné zadání v JSON")
    parser.add_argument("--json", action="store_true", help="výsledek v JSON")
    parser.add_argument("--nejvyse", type=int, help="počet vypsaných rozdělení v textovém výstupu")
    args = parser.parse_args()
    try:
        result = split(read_household(json.loads(args.soubor.read_text(encoding="utf-8-sig"))))
    except (ValueError, OSError) as error:
        parser.exit(1, f"chyba: {error}\n")
    print(money_json(result) if args.json else text(result, args.nejvyse))


if __name__ == "__main__":
    main()
