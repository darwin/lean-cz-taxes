#!/usr/bin/env python3
"""Porovnani mzdy a podilu na zisku u spolecnika nekolika ceskych s.r.o."""

from itertools import product
import json
from math import prod
from pathlib import Path

from cli_help import CliParser
from model_cli import ROOT, run_model
from private_files import write_private


def fields(obj, names, path):
    if not isinstance(obj, dict) or set(obj) != set(names.split()):
        raise ValueError(f"{path} musí mít právě pole {names}")


def number(n, path, low=0, high=10**12):
    if type(n) is not int or not low <= n <= high:
        raise ValueError(f"{path} musí být celé číslo od {low} do {high}")


def validate(data):
    foreign = "zahranicniDividenda"
    fields(data, "rok firmy zahranicniDividenda" if isinstance(data, dict) and foreign in data else "rok firmy", "$")
    number(data["rok"], "rok", 1, 9999)
    if foreign in data:
        source = data[foreign]
        fields(source, "stat prijem dan sazbaSmlouvy", foreign)
        if not isinstance(source["stat"], str) or not source["stat"].strip():
            raise ValueError("Chybí stát zdroje dividendy.")
        number(source["prijem"], "prijem", 1)
        number(source["dan"], "dan", 0, source["prijem"])
        number(source["sazbaSmlouvy"], "sazbaSmlouvy", 0, 100)

    firms = data["firmy"]
    if not isinstance(firms, list) or not firms:
        raise ValueError("Zadejte alespoň jednu firmu.")
    names = set()
    for i, firm in enumerate(firms):
        path = f"firmy[{i}]"
        fields(firm, "nazev podilNaZisku vysledekPredMzdou mzdyPoPololeti starsiZisk vyplaty", path)
        name = firm["nazev"]
        if not isinstance(name, str) or not name.strip() or name.strip() in names:
            raise ValueError(f"{path} vyžaduje jedinečný název.")
        names.add(name.strip())
        number(firm["podilNaZisku"], f"{path}.podilNaZisku", 1, 100)
        number(firm["vysledekPredMzdou"], f"{path}.vysledekPredMzdou", -10**12)
        number(firm["starsiZisk"], f"{path}.starsiZisk")
        for key in ("mzdyPoPololeti", "vyplaty"):
            if not isinstance(firm[key], list) or not firm[key]:
                raise ValueError(f"{path}.{key} musí být neprázdný seznam.")
        for pair in firm["mzdyPoPololeti"]:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError(f"{path}.mzdyPoPololeti vyžaduje dvojice měsíčních mezd.")
            for wage in pair:
                number(wage, f"{path}.mzdyPoPololeti", 1 if i == 0 else 0)
        for total in firm["vyplaty"]:
            number(total, f"{path}.vyplaty", 0, firm["starsiZisk"])
            if total * firm["podilNaZisku"] % 100:
                raise ValueError(f"{path} vyžaduje rozdělení zisku beze zbytku na celé Kč.")
    count = prod(len(f["mzdyPoPololeti"]) * len(f["vyplaty"]) for f in firms)
    if count * (2 if foreign in data else 1) > 1024:
        raise ValueError("Zmenšete výběr na nejvýše 1 024 kombinací.")


def linked_input(data, ids):
    """Prvni firma zustava podepsanym platcem puvodni ukazky. Poradi urcuji ID."""
    person = {"prohlaseniU": ids[0]}
    inputs = {"vlastnik": person}
    subjects = {"vlastnik": {"druh": "osoba", "nazev": "Společník"}}
    choices = []
    payouts = []

    def options(path, values):
        return {"pole": path, "hodnoty": [v for i, v in enumerate(values) if v not in values[:i]]}

    for key, firm in zip(ids, data["firmy"]):
        subjects[key] = {"druh": "firma", "nazev": firm["nazev"].strip()}
        inputs[key] = {"ucast": {"vlastnik": {"podilNaZisku": firm["podilNaZisku"]}},
                       "vysledekPredMzdou": firm["vysledekPredMzdou"], "starsiZisk": firm["starsiZisk"],
                       "mzda": {"vlastnik": firm["mzdyPoPololeti"][0]}, "vyplataZisku": firm["vyplaty"][0]}
        choices.append(options(key + ".mzda.vlastnik", firm["mzdyPoPololeti"]))
        payouts.append(options(key + ".vyplataZisku", firm["vyplaty"]))
    if "zahranicniDividenda" in data:
        person["zahranicniDividenda"] = dict(data["zahranicniDividenda"], zahrnout=False)
        choices.append(options("vlastnik.zahranicniDividenda.zahrnout", [False, True]))
    survey = dict(nazev="Výplaty", zaklad="Základ", volby=choices + payouts, subjekt="vlastnik", cil="nejvyssiCistyPrijem")
    return dict(rok=data["rok"], druh="propojeny", subjekty=subjects, varianty=[dict(nazev="Základ", udaje=inputs)],
                pruzkumy=[survey], pruzkum=survey["nazev"])


def compare(data):
    validate(data)
    firms = data["firmy"]
    ids = [f"firma{i:04}" for i in range(len(firms))]
    result = run_model(linked_input(data, ids), "propojene")
    output = {}
    for trial in result["varianty"]:
        if "chyba" in trial:
            raise ValueError(trial["chyba"])
        j = trial["osoby"]["vlastnik"]
        record = result["doklady"][j["doklad"]]
        companies = []
        for key in ids:
            f = trial["firmy"][key]
            paid = f["prijemci"]["vlastnik"]
            companies.append(dict(naklad=f["naklad"], dan=f["dan"], poDani=f["poDani"], nerozdeleno=f["nerozdeleno"],
                                  hrubyPodil=paid["hrube"], srazka=paid["srazka"], ostatnimHrube=f["ostatnimHrube"]))
        choice = trial["volby"]
        wages = tuple(tuple(choice[k + ".mzda.vlastnik"]) for k in ids)
        payouts = tuple(choice[k + ".vyplataZisku"] for k in ids)
        abroad = choice.get("vlastnik.zahranicniDividenda.zahrnout", False)
        output[wages, abroad, payouts] = dict(zahranici=abroad, firmy=companies, hrubaMzda=j["hrubaMzda"],
            danOsoby=j["danPoBonusu"], socialni=j["socialniZamestnance"], zdravotni=j["zdravotniZamestnance"],
            danMimoPriznani=record["castky"]["danMzdyMimoPriznani"] or 0, preplatek=record["prace"]["preplatek"],
            zahraniciPoSrazce=j["zahraniciPoSrazce"], zapocet=j["zapocet"], cistePodily=j["vyplaty"],
            cistyPrijem=j["tokPoOdvodech"])

    # Stare HTML odkazuje na indexy vcetne pripadnych duplicit.
    def indices(key):
        return product(*(range(len(f[key])) for f in firms))

    rows = []
    for wages in indices("mzdyPoPololeti"):
        salaries = tuple(tuple(f["mzdyPoPololeti"][i]) for f, i in zip(firms, wages))
        for abroad in ([False, True] if "zahranicniDividenda" in data else [False]):
            for payouts in indices("vyplaty"):
                totals = tuple(f["vyplaty"][i] for f, i in zip(firms, payouts))
                rows.append(dict(mzdy=list(wages), vyplaty=list(payouts), **output[salaries, abroad, totals]))
    return {"zadani": data, "varianty": rows}


def page(result):
    from report_html import themed
    template = themed(Path(__file__).with_suffix(".html").read_text(encoding="utf-8"))
    example = json.loads((ROOT / "examples/spolecnik.json").read_text(encoding="utf-8"))
    payload = dict(result, ukazka=result["zadani"] == example)
    return template.replace("__DATA__", json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"))


def main():
    parser = CliParser(description="Porovnat příjmy jednoho společníka z více českých s.r.o. za rok.",
                       epilog="Zadání a omezení najdete v doc/spolecnik.md.")
    parser.add_argument("soubor", type=Path, help="plán v JSON")
    parser.add_argument("--html", type=Path, metavar="CESTA", help="uložit porovnání do nového souboru místo výpisu JSON")
    args = parser.parse_args()
    try:
        result = compare(json.loads(args.soubor.read_text(encoding="utf-8-sig")))
        if args.html:
            write_private(args.html, page(result))
        else:
            print(json.dumps(result, ensure_ascii=False))
    except (ValueError, OSError) as error:
        parser.exit(1, f"chyba: {error}\n")


if __name__ == "__main__":
    main()
