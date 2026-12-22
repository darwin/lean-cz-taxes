#!/usr/bin/env python3
from decimal import Decimal
import json
from pathlib import Path

from cli_help import CliParser
from model_cli import money_json, run_model
from scenario_names import input_names


def provisions(citations):
    """Ustanoveni a doslovny text bez oznaceni zneni, ktere se lisi i u nezmeneneho uzlu."""
    return sorted({(c["ustanoveni"], c["zneni"].partition("_")[0], c["text"]) for c in citations})


def changed_rules(estimated, enacted, names):
    """Deklarace, jejichz citace se mezi obdobim pravidel a vyhlasenym rokem lisi.

    Vyhlasene parametry, ktere predpoklad nahradil, mezi ne nepatri: jejich hodnoty odhad prebira ze vstupu.
    """
    replaced = set(estimated["odhad"]["nahrazeneDeklarace"]) | {f"CzLaw.Zdp.Dpfo.p{enacted['rok']}"}
    result = []
    for name in sorted(names - replaced):
        before, after = provisions(estimated["pravidla"].get(name, [])), provisions(enacted["pravidla"].get(name, []))
        if before != after:
            label = lambda items, other: sorted({f"{p} ({act})" for p, act, text in items if (p, act, text) not in other})
            result.append({"deklarace": name, "podlePravidel": label(before, after), "vyhlaseno": label(after, before)})
    return result


def backtest(data):
    if not isinstance(data, dict) or not isinstance(data.get("odhad"), dict):
        raise ValueError("vstup musí obsahovat objekt odhad s rokem pravidel a mzdami")
    data = input_names(data)
    estimated = run_model(data, "--json")
    try:
        enacted = run_model({k: v for k, v in data.items() if k != "odhad"}, "--json")
    except ValueError as error:
        raise ValueError(f"zpětná zkouška vyžaduje rok s vyhlášenými parametry: {str(error).removeprefix('chyba: ')}") from None
    variants = []
    for before, after in zip(estimated["varianty"], enacted["varianty"]):
        rows = [{"radek": key, "odhad": before["radky"].get(key), "vyhlaseno": after["radky"].get(key)}
                for key in dict.fromkeys(list(before["radky"]) + list(after["radky"]))
                if before["radky"].get(key) != after["radky"].get(key)]
        rules = changed_rules(estimated, enacted, set(before["deklarace"]) | set(after["deklarace"]))
        # Rozdil, ktery nevysvetluje zadne zmenene ustanoveni ani nahrazeny parametr, je chyba odhadu.
        if rows and not rules:
            raise ValueError(f"varianta {before['nazev']}: výsledek se liší bez změněného ustanovení")
        variants.append({"nazev": before["nazev"], "rozdilneRadky": rows, "zmenenaUstanoveni": rules,
                         "odvody": {"odhad": before["castky"]["odvody"], "vyhlaseno": after["castky"]["odvody"]}})
    return {"rok": estimated["rok"], "odhad": estimated["odhad"], "varianty": variants}


def text(result):
    e = result["odhad"]
    lines = [f"Zpětná zkouška roku {result['rok']} podle pravidel období {e['pravidlaRoku']}",
             f"Předpoklad: průměrná mzda {e['prumernaMzda']} Kč, minimální mzda {e['minimalniMzda']} Kč, "
             f"rozhodný příjem dohody {e['rozhodnyPrijemDohody']} Kč"]
    for v in result["varianty"]:
        lines += ["", f"{v['nazev']}: odvody podle odhadu {v['odvody']['odhad']} Kč, vyhlášené {v['odvody']['vyhlaseno']} Kč"]
        if not v["rozdilneRadky"]:
            lines.append("- všechny řádky se shodují")
        lines += [f"- {r['radek']}: odhad {r['odhad']}, vyhlášeno {r['vyhlaseno']}" for r in v["rozdilneRadky"]]
        if v["rozdilneRadky"]:
            lines.append("  Ustanovení, která se mezi obdobími změnila:")
            for rule in v["zmenenaUstanoveni"]:
                sides = [f"{label} {', '.join(items)}" for label, items in
                         ((f"období {e['pravidlaRoku']}:", rule["podlePravidel"]), (f"rok {result['rok']}:", rule["vyhlaseno"])) if items]
                lines.append(f"  - {rule['deklarace'].removeprefix('CzLaw.')} · {' · '.join(sides)}")
    return "\n".join(lines)


def main():
    parser = CliParser(description="Zpětně porovnat odhad se zavedenými pravidly téhož roku.",
                       epilog="Podrobnosti najdete v doc/vstup/roky.md.")
    parser.add_argument("soubor", type=Path, metavar="SOUBOR", help="samostatné zadání v JSON")
    parser.add_argument("--json", action="store_true", help="výsledek v JSON")
    args = parser.parse_args()
    try:
        result = backtest(json.loads(args.soubor.read_text(encoding="utf-8-sig"), parse_float=Decimal))
    except (ValueError, OSError) as error:
        parser.exit(1, f"chyba: {str(error).removeprefix('chyba: ')}\n")
    print(money_json(result) if args.json else text(result))


if __name__ == "__main__":
    main()
