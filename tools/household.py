#!/usr/bin/env python3
import copy
from decimal import Decimal
from itertools import product
import json
from pathlib import Path
import re

from cli_help import CliParser
from model_cli import annual_only, annual_options, money_json, run_model
from report import citation
import review
from scenario_names import convert_fields

KEYS = {"rok", "korekce", "osoby", "deti", "uroky", "spoluprace"}
INTEREST = ("uroky", "urokyMesicu", "urokyStare", "urokyStareMesicu", "urokyDomacnostMesicu")
EQUAL = "rovným dílem"


def household_children(data):
    """Dite se zapise objektem jako v rocnim zadani, nebo jen priznakem ztpp."""
    children = data.get("deti", [])
    if not isinstance(children, list) or not all(isinstance(c, (dict, bool)) for c in children):
        raise ValueError("deti musí být seznam objektů s poli ztpp a mesice, nebo hodnot true a false pro ztpp")
    return [{"ztpp": c} if isinstance(c, bool) else c for c in children]


def read_household(data):
    if not isinstance(data, dict):
        raise ValueError("vstup musí být objekt s polem osoby")
    annual_only(data)
    unknown = set(data) - KEYS
    if unknown:
        raise ValueError(f"neznámé klíče: {', '.join(sorted(unknown))}")
    people = data.get("osoby")
    if not isinstance(people, list) or len(people) != 2 or not all(isinstance(p, dict) for p in people):
        raise ValueError("osoby musí být seznam dvou variant")
    people = [convert_fields(person, "varianta", f"$.osoby[{i}]") for i, person in enumerate(people)]
    children, interest, cooperation = household_children(data), data.get("uroky"), data.get("spoluprace")
    for i, person in enumerate(people):
        for key in ("osobni", "odpocty"):
            if not isinstance(person.get(key, {}), dict):
                raise ValueError(f"osoby[{i}].{key} musí být objekt")
        if children and "deti" in person.get("osobni", {}):
            raise ValueError(f"osoby[{i}].osobni.deti: děti domácnosti patří do společného seznamu deti")
        if interest is not None and set(INTEREST + ("urokyPodilPoLimitu",)) & set(person.get("odpocty", {})):
            raise ValueError(f"osoby[{i}].odpocty: úroky domácnosti patří do společného objektu uroky")
        if cooperation is not None and "spoluprace" in person:
            raise ValueError(f"osoby[{i}].spoluprace: podíl spolupráce patří do společného objektu spoluprace")
    if interest is not None and (not isinstance(interest, dict) or set(interest) - set(INTEREST)):
        raise ValueError(f"uroky smí obsahovat jen: {', '.join(INTEREST)}")
    if cooperation is not None:
        if (not isinstance(cooperation, dict) or set(cooperation) - {"vlastnik", "mesicu", "podily"}
                or cooperation.get("vlastnik") not in (1, 2)):
            raise ValueError("spoluprace vyžaduje vlastnik 1 nebo 2 a smí obsahovat mesicu a podily")
        shares = cooperation.get("podily", list(range(0, 51, 10)))
        if (not isinstance(shares, list) or not shares
                or not all(isinstance(s, int) and not isinstance(s, bool) and s >= 0 for s in shares)):
            raise ValueError("spoluprace.podily musí být seznam nezáporných celých procent")
    names = [p.get("nazev", f"osoba {i + 1}") for i, p in enumerate(people)]
    if names[0] == names[1]:
        raise ValueError("osoby musí mít různé názvy")
    return {**annual_options(data), "osoby": people, "nazvy": names, "deti": children, "uroky": interest,
            "spoluprace": cooperation}


def allowed_interest(household):
    """Stejny strop jako v propojenem planu, nezavisly na prijmech manzelu."""
    return run_model({**household["uroky"], "rok": household.get("rok", 2026)}, "uroky")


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
    if household["spoluprace"] is None:
        return people
    owner = household["spoluprace"]["vlastnik"] - 1
    if allocation["podil"] == 0:
        # Bez podilu manzel bez vlastni cinnosti nepodnika, jeho pojistne OSVC proto neplati.
        if "osvc" not in people[1 - owner]:
            people[1 - owner].pop("pojistne", None)
        return people
    months = household["spoluprace"].get("mesicu", 12)
    people[owner]["spoluprace"] = {"podilProcent": allocation["podil"], "mesicu": months, "manzel": people[1 - owner]}
    return [people[owner]]


def rejection(household, error, share):
    """Poradi varianty v davce je vnitrni udaj. Chybu priradime osobe ze zadani a kazdou uvedeme jednou."""
    lines = {}
    for line in str(error).removeprefix("chyba: ").splitlines():
        if place := re.match(r"\$\.varianty\[(\d+)\]\.", line):
            field, person = line[place.end():], int(place[1]) % 2
            if share:
                person = household["spoluprace"]["vlastnik"] - 1
                if field.startswith("spoluprace.manzel."):
                    field, person = field.removeprefix("spoluprace.manzel."), 1 - person
            line = field if field.startswith("spoluprace") else f"$.osoby[{person}].{field}"
        lines[line] = None
    return "\n".join(lines)


def assess(household):
    """Vysledky vsech rozdeleni. Nepripustne rozdeleni nese chybu modelu misto castek."""
    limit = allowed_interest(household) if household["uroky"] is not None else 0
    options = allocations(household)
    results = []
    missing = {}
    # Jeden podil spoluprace je jedno volani modelu, aby nepripustny podil neshodil ostatni.
    for share in sorted({o["podil"] for o in options}):
        group = [o for o in options if o["podil"] == share]
        query = {**annual_options(household), "varianty": [v for o in group for v in scenario(household, o, limit)]}
        try:
            data = run_model(query)
            assessed = data["varianty"]
        except ValueError as error:
            results += [dict(o, chyba=rejection(household, error, share)) for o in group]
            continue
        for notice in review.annual(dict(data, vstup=query), "odvody")["upozorneni"]:
            # Obe osoby secteme sami, chybejici castky ale v souctu nejsou videt.
            if notice["druh"] == "chybi":
                missing[notice["nazev"], notice["id"]] = {k: notice[k] for k in ("nazev", "pole", "zprava")}
        for k, o in enumerate(group):
            pair = assessed[2 * k:2 * k + 2]
            owner = household["spoluprace"]["vlastnik"] - 1 if share else 0
            order = pair if owner == 0 else pair[::-1]
            cash = [v["castky"]["tokPoOdvodech"] for v in order]
            results.append(dict(o, osoby=[v["castky"]["odvody"] for v in order],
                                odvody=sum(v["castky"]["odvody"] for v in order),
                                tokPoOdvodech=None if None in cash else sum(cash)))
    return limit, results, list(missing.values())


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
    limit, results, missing = assess(household)
    valid = sorted((r for r in results if "chyba" not in r), key=lambda r: r["odvody"])
    if not valid:
        raise ValueError("žádné rozdělení není přípustné: " + results[0]["chyba"])
    lowest = valid[0]["odvody"]
    rows = [dict(describe(household, r), odvody=r["odvody"], osoby=r["osoby"], tokPoOdvodech=r["tokPoOdvodech"],
                 odstup=r["odvody"] - lowest) for r in valid]
    rejected = [dict(describe(household, r), chyba=r["chyba"]) for r in results if "chyba" in r]
    return {"rok": household["rok"], "osoby": household["nazvy"], "rozdeleni": rows, "nepripustna": rejected,
            "upozorneni": missing, "podminky": conditions(household, valid[0], limit)}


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
    if result["upozorneni"]:
        lines += ["", "V odvodech chybí:"]
        lines += [f"- {n['nazev']} [{n['pole']}] {n['zprava']}" for n in result["upozorneni"]]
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
        result = split(read_household(json.loads(args.soubor.read_text(encoding="utf-8-sig"), parse_float=Decimal)))
    except (ValueError, OSError) as error:
        parser.exit(1, f"chyba: {str(error).removeprefix('chyba: ')}\n")
    print(money_json(result) if args.json else text(result, args.nejvyse))


if __name__ == "__main__":
    main()
