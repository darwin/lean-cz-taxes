#!/usr/bin/env python3
"""Porovnani mzdy a podilu na zisku u spolecnika nekolika ceskych s.r.o."""

from functools import lru_cache
from itertools import product
import json
from math import prod
from pathlib import Path

from cli_help import CliParser
from model_cli import ROOT, cell_value, run_model, single_person_batch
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


def annual_input(salaries, foreign, name):
    jobs = []
    for payer, pair in enumerate(salaries, 1):
        for month in range(1, 13):
            wage = pair[(month - 1) // 6]
            if wage:
                jobs.append(dict(platce=payer, vztah=1, mesic=month, druh="pomer",
                                 sjednano=wage, castka=wage, prohlaseni=payer == 1, slevy=payer == 1))
    row = dict(nazev=name, prace=dict(osoba=1, vztahy=jobs))
    if foreign:
        row["samostatnyZaklad"] = {"zahranicniDividendy": foreign["prijem"]}
        row["zapocetZahranicniDane"] = [dict(foreign, zaklad="samostatny")]
    return row


def compare(data):
    validate(data)
    year, firms = data["rok"], data["firmy"]
    foreign = data.get("zahranicniDividenda")
    foreign_options = [None, foreign] if foreign else [None]
    # Podily na drivejsim zisku jsou zadanim. Kazda firma vyplaci nejvyse jednou.
    def share(firm, total):
        return total * firm["podilNaZisku"] // 100

    amounts = sorted({share(f, total) for f in firms for total in f["vyplaty"]})
    taxes = run_model([dict(rok=year, vyplacenyPodil=n) for n in amounts], "sro")
    if len(taxes) != len(amounts):
        raise ValueError("Chybí výsledek pro výplatu podílu.")
    withheld = dict(zip(amounts, (r["srazka"] for r in taxes)))

    @lru_cache(maxsize=None)
    def corporate(profit):
        return run_model({"druh": "sro", "rezident": True, "od": f"{year}-01-01",
                          "do": f"{year}-12-31", "vysledek": profit}, "dppo")

    # Vyplata stareho zisku nemeni letosni mzdy, zaklad firmy ani rocni DPFO.
    def choices(key):
        return product(*(range(len(f[key])) for f in firms))

    cases = list(product(choices("mzdyPoPololeti"), range(len(foreign_options))))
    inputs = [annual_input([f["mzdyPoPololeti"][m] for f, m in zip(firms, wages)],
                           foreign_options[abroad], f"Varianta {i + 1}")
              for i, (wages, abroad) in enumerate(cases)]
    results = single_person_batch({"rok": year, "varianty": inputs})["varianty"]
    rows = []
    for (wages, abroad), result in zip(cases, results):
        person, payroll = result["castky"], result["prace"]
        payments = payroll["vyplaty"]
        costs = [sum(p["naklad"] for p in payments if p["platce"] == i + 1) for i in range(len(firms))]
        gross = sum(p["penezni"] for p in payments)
        source = foreign_options[abroad]
        foreign_net = source["prijem"] - source["dan"] if source else 0
        credit = cell_value(result["radky"]["zapocet § 38f: samostatny zaklad"]) if source else 0
        for payouts in choices("vyplaty"):
            companies = []
            for firm, cost, option in zip(firms, costs, payouts):
                tax = corporate(firm["vysledekPredMzdou"] - cost)
                total = firm["vyplaty"][option]
                mine = share(firm, total)
                companies.append(dict(naklad=cost, dan=tax["dan"], poDani=tax["poDani"],
                                      nerozdeleno=firm["starsiZisk"] - total, hrubyPodil=mine,
                                      srazka=withheld[mine], ostatnimHrube=total - mine))
            net = sum(c["hrubyPodil"] - c["srazka"] for c in companies)
            rows.append(dict(mzdy=list(wages), vyplaty=list(payouts), zahranici=bool(source),
                             firmy=companies, hrubaMzda=gross, danOsoby=person["danPoBonusu"],
                             socialni=person["socialniZamestnance"], zdravotni=person["zdravotniZamestnance"],
                             danMimoPriznani=person["danMzdyMimoPriznani"] or 0, preplatek=payroll["preplatek"],
                             zahraniciPoSrazce=foreign_net, zapocet=credit, cistePodily=net,
                             cistyPrijem=gross + foreign_net + net - person["odvody"]))
    return {"zadani": data, "varianty": rows}


def page(result):
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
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
