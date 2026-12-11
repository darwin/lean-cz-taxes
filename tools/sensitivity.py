#!/usr/bin/env python3
"""Porovna zmenu castky, zarazeni prijmu nebo podminky vstupu pomoci rocniho modelu."""

import argparse
from copy import deepcopy
from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path
import re
import sys

from model_cli import differences, read_scenarios, run_model

RECEIPTS = {"zamestnani", "zivnost", "remeslo", "jine", "najemObchodni", "prijmy", "cpPrijmy",
            "kryptoPrijmy", "prilezitostne", "ostatni", "trzba"}
BUSINESS = {"osvc.zivnost", "osvc.remeslo", "osvc.jine", "osvc.najemObchodni"}
EXPENSES = {"skutecneVydaje", "vydaje"}
DPFO = "CzLaw.Zdp.Dpfo."
SOCIAL = "CzLaw.SocialniPojistne.Osvc."


def field(value, path, create=False):
    if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9]*(?:(?:\.[a-zA-Z][a-zA-Z0-9]*)|(?:\[\d+\]))*", path):
        raise ValueError(f"Neplatná cesta {path}")
    parts = [int(x[1:-1]) if x.startswith("[") else x for x in re.findall(r"[a-zA-Z][a-zA-Z0-9]*|\[\d+\]", path)]
    for key in parts[:-1]:
        if create and isinstance(value, dict) and key not in value:
            value[key] = {}
        value = value[key]
    return value, parts[-1]


def number(value):
    if type(value) not in (int, float, Decimal):
        raise ValueError("Pole musí obsahovat částku")
    return Decimal(str(value))


def set_value(obj, path, value):
    parent, key = field(obj, path, create=True)
    if isinstance(value, Decimal):
        value = int(value) if value == value.to_integral_value() else float(value)
    parent[key] = value


def amounts(year, scenario):
    return run_model({"rok": year, "varianty": [scenario]})["varianty"]


def changes(a, b):
    if len(a) != len(b):
        raise ValueError("Změnil se počet poplatníků ve srovnání")
    return [dict(nazev=x["nazev"], rozdil=differences(x["castky"], y["castky"])) for x, y in zip(a, b)]


def change_amount(scenario, path, old, new, cash):
    altered = deepcopy(scenario)
    set_value(altered, path, new)
    parent, key = field(altered, path)
    if key in ("cpPrijmy", "kryptoPrijmy"):
        total = key[:-6] + "Uhrn"
        if total in parent:
            set_value(parent, total, number(parent[total]) + new - old)
    if cash == "auto":
        cash = "prijato" if key in RECEIPTS else "zaplaceno" if key in EXPENSES else "beze-zmeny"
    if "tok" in altered and cash != "beze-zmeny":
        set_value(altered, "tok." + cash, number(altered["tok"][cash]) + new - old)
    return altered


def compare_variant(year, scenario, args):
    base = amounts(year, scenario)
    first = base[0]
    limits = first["meze"]
    result = {"nazev": first["nazev"], "vychozi": first["castky"], "zmeny": [], "hranice": []}
    other = scenario.get("ostatni", {})
    paths = list(args.pole or [])
    if not paths and not args.presun and not args.podminka:
        paths.extend("ostatni." + k for k in ("cpPrijmy", "kryptoPrijmy", "prilezitostne") if k in other)
        paths.extend(f"ostatni.akcie[{i}].prevod" for i in range(len(other.get("akcie", []))))
        paths.extend(p for p in sorted(BUSINESS) if p.split(".")[1] in scenario.get("osvc", {}))
        if not paths and "zamestnani" in scenario:
            paths.append("zamestnani")
    for path in paths:
        parent, key = field(scenario, path)
        current = parent[key]
        step = args.krok
        candidates = []
        def variant(value, cash=args.tok):
            if isinstance(current, str):
                changed = deepcopy(scenario)
                set_value(changed, path, value)
                return changed
            return change_amount(scenario, path, number(current), number(value), cash)

        match = re.fullmatch(r"ostatni\.akcie\[(\d+)\]\.prevod", path)
        if match:
            start = date.fromisoformat(limits["vyrociAkcii"][int(match[1])])
            end = start + timedelta(days=1)
            if start.year == end.year == year:
                candidates.append((start.isoformat(), end.isoformat(), DPFO + "ShareSale.longHeld", "§ 4 odst. 1 písm. u)"))
        else:
            cur = number(current)
            for value in (cur-step, cur+step):
                if value >= 0:
                    after = amounts(year, variant(value))
                    result["zmeny"].append({"pole": path, "z": current, "na": str(value), "vysledky": changes(base, after)})
            tests = {"ostatni.cpPrijmy": ("cennePapiry", "cpUhrn", "securitiesExemptLimit", "§ 4 odst. 1 písm. t)"),
                     "ostatni.kryptoPrijmy": ("krypto", "kryptoUhrn", "cryptoExemptLimit", "§ 4 odst. 1 písm. zj)"),
                     "ostatni.prilezitostne": ("prilezitostne", "", "otherIncomeExemptLimit", "§ 10 odst. 3 písm. a)")}
            if path in tests:
                name, total, rule, law = tests[path]
                lo = number(limits[name]) - (number(other.get(total, current)) - cur)
                if lo >= 0:
                    candidates.append((int(lo) if lo == int(lo) else float(lo), int(lo+1) if lo==int(lo) else float(lo+1), DPFO + rule, law))
            if path in BUSINESS and limits["vedlejsiUcast"] is not None and not ({"spoluprace", "pausalniRezim"} & scenario.keys()) and limits["hledatUcast"]:
                def participates(n):
                    return amounts(year, variant(n, "beze-zmeny"))[0]["meze"]["vedlejsiUcast"]
                lo, hi = 0, max(1, int(cur))
                if participates(lo) is False:
                    while participates(hi) is False:
                        hi *= 2
                    while hi - lo > 1:
                        mid = (hi + lo) // 2
                        if participates(mid):
                            hi = mid
                        else:
                            lo = mid
                    candidates.append((lo, hi, SOCIAL + "participates", "§ 10 odst. 2 zákona č. 155/1995 Sb."))
        for lo, hi, rule, law in candidates:
            left, right = amounts(year, variant(lo)), amounts(year, variant(hi))
            deltas = changes(left, right)
            if any(v["rozdil"]["odvody"] for v in deltas):
                result["hranice"].append({"pole": path, "pred": lo, "po": hi, "ustanoveni": law,
                    "deklarace": rule, "predOdvody": left[0]["castky"]["odvody"], "poOdvody": right[0]["castky"]["odvody"],
                    "vysledky": deltas})
        found = [h for h in result["hranice"] if h["pole"] == path]
        if found:
            def distance(h):
                if match:
                    d = date.fromisoformat(current)
                    return min(abs((d-date.fromisoformat(h[k])).days) for k in ("pred", "po"))
                return min(abs(number(current)-number(h[k])) for k in ("pred", "po"))
            nearest = min(found, key=distance)
            nearest["nejblizsi"] = True
    for path in args.podminka:
        parent, key = field(scenario, path)
        if not isinstance(parent[key], bool):
            raise ValueError(f"{path} musí být pravdivostní hodnota")
        altered = deepcopy(scenario)
        set_value(altered, path, not parent[key])
        result["zmeny"].append({"podminka": path, "z": parent[key], "na": not parent[key],
                                 "vysledky": changes(base, amounts(year, altered))})
    for source, target in args.presun:
        if source == target:
            raise ValueError("Zdroj a cíl přesunu musí být různé")
        altered = deepcopy(scenario)
        parent, key = field(altered, source)
        total = number(parent[key])
        moved = total if args.castka_presunu is None else args.castka_presunu
        if not 0 < moved <= total:
            raise ValueError("Částka přesunu přesahuje dostupný příjem nebo není kladná")
        set_value(altered, source, total - moved)
        parent, key = field(altered, target, create=True)
        existing = parent.get(key, 0) if isinstance(parent, dict) else parent[key]
        set_value(altered, target, number(existing) + moved)
        result["zmeny"].append({"presun": [source, target], "castka": str(moved),
                                 "vysledky": changes(base, amounts(year, altered))})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("soubor", type=Path)
    parser.add_argument("--varianta", type=int, help="pořadí vstupní varianty od 1")
    parser.add_argument("--pole", action="append", help="např. osvc.zivnost nebo ostatni.akcie[0].prevod")
    parser.add_argument("--krok", type=Decimal, default=Decimal(1))
    parser.add_argument("--podminka", action="append", default=[])
    parser.add_argument("--presun", nargs=2, action="append", default=[])
    parser.add_argument("--castka-presunu", type=Decimal)
    parser.add_argument("--tok", choices=("auto", "prijato", "zaplaceno", "beze-zmeny"), default="auto")
    args = parser.parse_args()
    if not args.krok.is_finite() or args.krok <= 0:
        parser.error("--krok musí být kladná částka")
    data = read_scenarios(args.soubor)
    variants = data["varianty"]
    if args.varianta is not None:
        if not 1 <= args.varianta <= len(variants):
            parser.error("--varianta označuje neexistující variantu")
        variants = [variants[args.varianta-1]]
    year = data.get("rok", 2026)
    print(json.dumps({"rok": year, "varianty": [compare_variant(year, v, args) for v in variants]}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, IndexError, TypeError, ArithmeticError) as error:
        sys.exit(f"Citlivost nelze spočítat: {error}")

