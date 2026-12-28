"""Cteni a kontrola zaznamu vnejsich pripadu podle doc/overeni.md."""

from datetime import date
from decimal import Decimal
import json
import re

from model_cli import ROOT

VALIDATION = ROOT / "validation"

# Druh zdroje a adresar, ve kterem jeho zaznamy lezi.
KINDS = {"formular": ("formulář", "formulare"), "uredni-priklad": ("úřední příklad", "priklady"),
         "zkouska": ("zkouška", "priklady"), "vyuka": ("výuka", "priklady"),
         "nezavisly-model": ("nezávislý model", "priklady"), "rozsudek": ("soudní rozhodnutí", "rozsudky")}
# Cim je vysledek v rozhodnuti podlozeny. Prevzata nesporna castka rika min nez castka, kterou soud sam dovodil.
SUPPORT = {"dovodil": "sám dovodil", "potvrdil": "potvrdil proti námitce", "nesporne": "převzal bez sporu"}
RULING_KEYS = {"cj", "den", "bod", "opora", "dalsiPostup"}
COMMANDS = ("dpfo", "propojene", "sro", "dph", "nemovitosti", "terminy", "prehled", "pausalni-zaloha")
RECORD_KEYS = {"zdroj", "prikaz", "radky", "priklady", "mimoModel"}
SOURCE_KEYS = {"druh", "nazev", "url", "struktura", "popisStruktury"}
CASE_KEYS = {"nazev", "popis", "url", "obdobi", "overeno", "obdobiModelu", "srovnatelnost", "varianta", "odhad",
             "vstup", "zadano", "hodnoty", "odchylky", "korekce", "duvodKorekci", "overujeKorekce", "rozhodnuti"}


class CaseError(Exception):
    """Zaznam neodpovida formatu nebo se model lisi od zdroje bez zapsaneho duvodu."""


def form_number(token):
    """Cele castky lze predat zpet do JSON pro CLI. Zlomky v porovnavanych radcich zustavaji presne."""
    number = Decimal(token)
    return int(number) if number == number.to_integral_value() else number


def require(condition, message):
    if not condition:
        raise CaseError(message)


def read_record(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_float=form_number)


def record_paths():
    return sorted(path for directory in {d for _, d in KINDS.values()} for path in (VALIDATION / directory).glob("*.json"))


def check_record(record, directory=None):
    """Zdroj, prikaz a radky zaznamu. Vrati prikaz a selektory porovnavanych radku."""
    require(set(record) <= RECORD_KEYS and {"zdroj", "radky", "priklady"} <= set(record), "Neznama nebo chybejici pole zaznamu.")
    source = record["zdroj"]
    require(set(source) <= SOURCE_KEYS, "Nezname pole zdroje.")
    require(source.get("druh") in KINDS, "Zdroj nema znamy druh.")
    form = source["druh"] == "formular"
    for key in ("nazev", "url") + (("struktura",) if form else ()):
        require(isinstance(source.get(key), str) and source[key].strip(), f"Zdroj nema pole {key}.")
    require(form or "struktura" not in source, "Strukturu uvadi jen formular.")
    require(directory in (None, KINDS[source["druh"]][1]), "Zaznam lezi v adresari jineho druhu zdroje.")
    command = record.get("prikaz", "dpfo")
    require(command in COMMANDS, f"Neznamy prikaz {command}.")
    require(isinstance(record["priklady"], list) and record["priklady"], "Zaznam neobsahuje zadny overeny pripad.")
    for item in record.get("mimoModel", []):
        require(set(item) == {"nazev", "duvod"} and all(str(v).strip() for v in item.values()),
                "Cast mimo model potrebuje nazev a duvod.")
    selectors = {}
    for row, spec in record["radky"].items():
        require(set(spec) <= {"nazev", "model"} and spec.get("nazev", "").strip(), f"Radek {row} nema nazev.")
        if "model" in spec:
            selector = spec["model"]
            if isinstance(selector, dict):
                require(command == "dpfo" and set(selector) <= {"plus", "minus"} and (selector.get("plus") or selector.get("minus")),
                        f"Radek {row}: slozeny selektor ma seznam plus, minus nebo oba.")
            else:
                require(isinstance(selector, str) and selector.strip(), f"Radek {row}: prazdny selektor.")
            selectors[row] = selector
    return command, selectors


def check_ruling(kind, case):
    """Rozhodnuti soudu ma u kazdeho pripadu znacku, den, odstavec a oporu vysledku. Jine zdroje ho neuvadeji."""
    require(("rozhodnuti" in case) == (kind == "rozsudek"), "Udaje o rozhodnuti patri prave k soudnimu rozhodnuti.")
    if kind != "rozsudek":
        return
    ruling = case["rozhodnuti"]
    require(isinstance(ruling, dict) and set(ruling) == RULING_KEYS and all(isinstance(v, str) and v.strip() for v in ruling.values()),
            "Rozhodnuti potrebuje cj, den, bod, oporu a dalsi postup.")
    require(re.fullmatch(r"\d+ [A-Z][A-Za-z]* \d+/\d{4}-\d+", ruling["cj"]), "Cislo jednaci ma tvar 1 Afs 37/2023-30.")
    require(ruling["opora"] in SUPPORT, "Opora vysledku je dovodil, potvrdil nebo nesporne.")
    require(isinstance(case.get("url"), str) and case["url"].strip(), "Rozhodnuti potrebuje vlastni adresu.")
    try:
        date.fromisoformat(ruling["den"])
    except ValueError:
        raise CaseError("Den rozhodnuti musi byt datum ve tvaru RRRR-MM-DD.") from None


def check_input(command, case):
    require(command == "dpfo" or not {"varianta", "odhad"} & set(case), "Variantu a odhad prijima jen rocni vypocet.")
    require(command == "dpfo" or not {"korekce", "duvodKorekci", "overujeKorekce"} & set(case),
            "Korekce prijima jen rocni vypocet.")
    mode = case.get("korekce", "formulare")
    require(mode in ("formulare", "zadne"), "Neznamy rezim korekci.")
    if mode == "zadne":
        why = case.get("duvodKorekci")
        require(isinstance(why, str) and why.strip(), "Vypnuti korekci potrebuje duvod.")
    else:
        require("duvodKorekci" not in case, "Duvod se uvadi jen pri vypnuti korekci.")
    require(command != "dpfo" or "vstup" not in case, "Rocni vypocet cte variantu, ne vstup.")


def check_period(case):
    require(case["popis"].strip(), "Chybi popis pripadu.")
    try:
        date.fromisoformat(case["overeno"])
    except (TypeError, ValueError):
        raise CaseError("Den overeni musi byt datum ve tvaru RRRR-MM-DD.") from None
    different_years = case["obdobi"] != case["obdobiModelu"]
    require(("srovnatelnost" in case) == different_years, "Srovnatelnost se uvadi prave pri ruznych obdobich.")
    require(not different_years or case["srovnatelnost"].strip(), "Chybi duvod srovnatelnosti ruznych obdobi.")


def check_rows(record, selectors, case):
    form = record["zdroj"]["druh"] == "formular"
    require(not form or "zadano" in case, "Formular potrebuje seznam zadanych radku.")
    values, given, deviations = case["hodnoty"], case.get("zadano", {}), case.get("odchylky", {})
    model = deviations.get("model", {})
    if "odchylky" in case:
        require(set(deviations) == {"duvod", "model"} and deviations["duvod"].strip() and model,
                "Odchylka potrebuje duvod a hodnoty modelu.")
    compared = set(values) & set(selectors)
    require(compared - set(given), "Chybi porovnatelny radek, ktery zdroj dopocital.")
    require(set(values) <= set(record["radky"]), "Hodnota odkazuje na neznamy radek.")
    require(given.items() <= values.items(), "Zadane radky nejsou mezi odectenymi hodnotami.")
    require(set(model) <= compared, "Odchylka se tyka radku, ktery se neporovnava.")
    if "overujeKorekce" in case:
        targets = case["overujeKorekce"]
        require(form and case["obdobi"] == case["obdobiModelu"] and "odhad" not in case
                and case.get("korekce", "formulare") == "formulare",
                "Korekce doklada jen formular z obdobi modelu bez odhadu.")
        require(isinstance(targets, dict) and targets and
                all(isinstance(row, str) and row in compared - given.keys() - model.keys() for row in targets.values()),
                "Doklad korekce potrebuje porovnany radek dopocitany formularem bez odchylky.")
    for row in compared:
        require(row not in model or model[row] != values[row], f"Radek {row}: zapsana odchylka se nelisi od zdroje.")
    return compared


def check_case(record, command, selectors, case):
    """Udaje o overeni a vnitrni soulad jednoho pripadu. Vrati cisla porovnavanych radku."""
    required = {"nazev", "popis", "obdobi", "overeno", "obdobiModelu", "hodnoty", "varianta" if command == "dpfo" else "vstup"}
    require(required <= set(case) <= CASE_KEYS, "Neznama nebo chybejici pole pripadu.")
    check_ruling(record["zdroj"]["druh"], case)
    check_input(command, case)
    check_period(case)
    return check_rows(record, selectors, case)
