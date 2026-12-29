#!/usr/bin/env python3
from copy import deepcopy
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
import re
import sys

from cli_help import CliParser, decimal_amount
from model_cli import differences, money_json, read_scenarios, run_model
from scenario_names import field_path

RECEIPTS = {"zamestnani", "zivnost", "remeslo", "jine", "najemObchodni", "prijmy", "cpPrijmy",
            "kryptoPrijmy", "prilezitostne", "ostatni", "trzba", "hrubaMzda", "urokyPodnikatelskehoUctu",
            "zahranicniDividendy"}
BUSINESS = {"osvc.zivnost", "osvc.remeslo", "osvc.jine", "osvc.najemObchodni"}
EXPENSES = {"skutecneVydaje", "vydaje"}
INCOME_LIMITS = {
    "ostatni.cpPrijmy": ("cennePapiry", "cpUhrn"),
    "ostatni.kryptoPrijmy": ("krypto", "kryptoUhrn"),
    "ostatni.prilezitostne": ("prilezitostne", ""),
}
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


def given(value, path):
    """Pole musi byt zadane, chybejici udaj neni nula."""
    try:
        parent, key = field(value, path)
        parent[key]
    except (KeyError, IndexError, TypeError):
        raise ValueError(f"varianta nemá pole {field_path(path, czech=True)}, zadejte mu výchozí hodnotu") from None
    return parent, key


def number(value):
    if type(value) not in (int, float, Decimal):
        raise ValueError("Pole musí obsahovat částku")
    return Decimal(str(value))


def set_value(obj, path, value):
    parent, key = field(obj, path, create=True)
    parent[key] = value


def amounts(options, scenario):
    return run_model(dict(options, varianty=[scenario]))["varianty"]


def changes(a, b):
    if len(a) != len(b):
        raise ValueError("Změnil se počet poplatníků ve srovnání")
    return [dict(nazev=x["nazev"], rozdil=differences(x["castky"], y["castky"])) for x, y in zip(a, b)]


def set_amount(scenario, path, new):
    parent, key = field(scenario, path, create=True)
    if key in ("cpPrijmy", "kryptoPrijmy"):
        total = key[:-6] + "Uhrn"
        if total in parent:
            parent[total] = number(parent[total]) + new - number(parent.get(key, 0))
    parent[key] = new


def cash_change(path, key, change, cash):
    if path.startswith("tok.") or ".tok." in path:
        return 0
    if cash == "auto":
        if key in RECEIPTS or re.search(r"\.odmeny\[\d+\]$", path):
            return change
        if key in EXPENSES:
            return -change
        return 0
    return {"prijato": change, "zaplaceno": -change, "beze-zmeny": 0}[cash]


def compare_variant(options, scenario, args):
    base = amounts(options, scenario)
    first = base[0]
    limits = first["meze"]
    boundaries = {b["id"]: b for b in first["hranice"]}
    result = {"nazev": first["nazev"], "vychozi": first["castky"], "zmeny": [], "hranice": []}
    other = scenario.get("ostatni", {})
    paths = list(args.pole or [])
    if not paths and not args.presun and not args.podminka:
        paths.extend(p for p in INCOME_LIMITS if p.split(".")[1] in other)
        paths.extend(f"ostatni.akcie[{i}].prevod" for i in range(len(other.get("akcie", []))))
        paths.extend(f"ostatni.nemovitosti[{i}].prodej" for i in range(len(other.get("nemovitosti", []))))
        paths.extend(p for p in sorted(BUSINESS) if p.split(".")[1] in scenario.get("osvc", {}))
        if not paths and "zamestnani" in scenario:
            paths.append("zamestnani")
    for path in paths:
        parent, key = given(scenario, path)
        current = parent[key]
        step = args.krok
        candidates = []
        def recalculate(value, cash=args.tok):
            changed = deepcopy(scenario)
            if isinstance(current, str):
                set_value(changed, path, value)
                return amounts(options, changed)
            new = number(value)
            set_amount(changed, path, new)
            assessed = amounts(options, changed)
            owner = 1 if path.startswith("spoluprace.manzel.") else 0
            balances = assessed[owner]["castky"]
            if balances["tokPoOdvodech"] is not None:
                # Vstup ma celokorunovy tok. Prirustek hotovosti muze byt v halerich.
                balances["tokPoOdvodech"] += cash_change(path, key, new - number(current), cash)
            return assessed

        match = re.fullmatch(r"ostatni\.(akcie|nemovitosti)\[(\d+)\]\.(?:prevod|prodej)", path)
        if match:
            if match[1] == "akcie":
                start = date.fromisoformat(limits["vyrociAkcii"][int(match[2])])
                end = start + timedelta(days=1)
                rule = "ShareSale.longHeld"
                law = "§ 4 odst. 1 písm. x)" if options["rok"] <= 2023 else "§ 4 odst. 1 písm. u)"
            else:
                # Model vraci prvni osvobozeny den, posledni zdanitelny je den pred nim.
                end = date.fromisoformat(limits["osvobozeniNemovitosti"][int(match[2])])
                start = end - timedelta(days=1)
                rule, law = "PropertySale.exempt", "§ 4 odst. 1 písm. a) a b)"
            if start.year == end.year == options["rok"]:
                candidates.append((start.isoformat(), end.isoformat(), DPFO + rule, law))
        else:
            cur = number(current)
            for value in (cur-step, cur+step):
                if value >= 0:
                    after = recalculate(value)
                    result["zmeny"].append({"pole": path, "z": current, "na": str(value), "vysledky": changes(base, after)})
            if path in INCOME_LIMITS:
                name, total = INCOME_LIMITS[path]
                if limits[name] is None:
                    continue
                boundary = boundaries[name]
                cutoff = number(limits[name]) - (number(other.get(total, current)) - cur)
                if cutoff >= 0:
                    unit = Decimal("0.01") if path == "ostatni.cpPrijmy" and (cur % 1 or step % 1) else Decimal(1)
                    lo = (cutoff // unit) * unit
                    candidates.append((lo, lo + unit, boundary["deklarace"], boundary["ustanoveni"]))
            if path in BUSINESS and limits["vedlejsiUcast"] is not None and not ({"spoluprace", "pausalniRezim"} & scenario.keys()) and limits["hledatUcast"]:
                def participates(n):
                    return recalculate(n, "beze-zmeny")[0]["meze"]["vedlejsiUcast"]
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
            left, right = recalculate(lo), recalculate(hi)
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
        parent, key = given(scenario, path)
        if not isinstance(parent[key], bool):
            raise ValueError(f"{path} musí být pravdivostní hodnota")
        altered = deepcopy(scenario)
        set_value(altered, path, not parent[key])
        result["zmeny"].append({"podminka": path, "z": parent[key], "na": not parent[key],
                                 "vysledky": changes(base, amounts(options, altered))})
    for source, target in args.presun:
        if source == target:
            raise ValueError("Zdroj a cíl přesunu musí být různé")
        altered = deepcopy(scenario)
        parent, key = given(altered, source)
        total = number(parent[key])
        moved = total if args.castka_presunu is None else args.castka_presunu
        if not 0 < moved <= total:
            raise ValueError("Částka přesunu přesahuje dostupný příjem nebo není kladná")
        set_amount(altered, source, total - moved)
        parent, key = field(altered, target, create=True)
        existing = parent.get(key, 0) if isinstance(parent, dict) else parent[key]
        set_amount(altered, target, number(existing) + moved)
        result["zmeny"].append({"presun": [source, target], "castka": str(moved),
                                 "vysledky": changes(base, amounts(options, altered))})
    return result


def main():
    parser = CliParser(description="Porovnat změnu částky, zařazení příjmu nebo podmínky ročního výpočtu.",
                       epilog="Podrobnosti najdete v doc/nastroje.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="roční scénář v Markdownu nebo JSON")
    parser.add_argument("--varianta", type=int, help="pořadí vstupní varianty od 1")
    parser.add_argument("--pole", type=field_path, action="append", help="např. osvc.zivnost nebo ostatni.akcie[0].prevod")
    parser.add_argument("--krok", type=decimal_amount, default=Decimal(1),
                        help="změna v Kč, výchozí 1. Pro haléře zadejte 0.01.")
    parser.add_argument("--podminka", type=field_path, action="append", default=[], metavar="POLE",
                        help="obrátit zadanou podmínku, lze opakovat")
    parser.add_argument("--presun", type=field_path, nargs=2, action="append", default=[], metavar=("ODKUD", "KAM"),
                        help="přesunout příjem mezi dvěma poli, lze opakovat")
    parser.add_argument("--castka-presunu", type=decimal_amount, metavar="KČ",
                        help="přesunout jen tuto část příjmu, výchozí je celý příjem")
    parser.add_cash_option()
    args = parser.parse_args()
    if args.krok <= 0:
        parser.error("--krok musí být kladná částka")
    options, variants = read_scenarios(args.soubor)
    if args.varianta is not None:
        if not 1 <= args.varianta <= len(variants):
            parser.error("--varianta označuje neexistující variantu")
        variants = [variants[args.varianta-1]]
    print(money_json({"rok": options["rok"], "varianty": [compare_variant(options, v, args) for v in variants]}))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, IndexError, TypeError, ArithmeticError) as error:
        sys.exit(f"Citlivost nelze spočítat: {error}")
