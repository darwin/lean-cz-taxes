"""Spusteni modelu pro vnejsi pripady a cteni hodnot podle selektoru zaznamu."""

from collections import defaultdict
from fractions import Fraction
import json
import re
import subprocess
from typing import Callable, NamedTuple

from case_records import CaseError, form_number, require
from case_rules import input_rules, linked_rules, output_rules, transfer_rules
from model_cli import MODEL_BIN, cell_value, money_json


class CaseResult(NamedTuple):
    """Cteni radku muze do mnoziny deklaraci doplnit pravidlo daneho radku."""

    lookup: Callable
    declared: set
    changes: list


def run(command, *args, data=None):
    process = subprocess.run([MODEL_BIN, command, *args], input=None if data is None else money_json(data),
                             text=True, encoding="utf-8", capture_output=True)
    if process.returncode:
        raise CaseError(f"prikaz {command}: {process.stderr.strip()}")
    return process.stdout


def cell(value):
    """Hodnota z dokladu: cele cislo, presny zlomek, text nebo None za pomlcku."""
    if isinstance(value, dict):
        return Fraction(value["citatel"], value["jmenovatel"])
    return value


def path_value(data, selector):
    """Hodnota na teckove ceste s indexy seznamu, napr. zdravotniZalohy[0].den."""
    for key, index in re.findall(r"([^.\[\]]+)|\[(\d+)\]", selector):
        data = data[int(index)] if index else data[key]
    return data


def text_values(output):
    """Radky textoveho vystupu ve tvaru nazev: hodnota."""
    values = {}
    for line in output.splitlines():
        label, separator, value = line.partition(": ")
        if separator:
            value = value.removesuffix(" Kč")
            values[label] = int(value.replace(" ", "")) if re.fullmatch(r"-?\d[\d ]*", value) else value
    return values


def row_lookup(rows):
    """Selektor rocniho vypoctu: nazev radku tabulky, nebo soucet a rozdil radku."""
    rows = {label: cell(value) for label, value in rows.items()}

    def lookup(selector):
        if isinstance(selector, dict):
            return sum(rows[label] for label in selector.get("plus", [])) - sum(rows[label] for label in selector.get("minus", []))
        return rows[selector]
    return lookup


def read_output(command, output):
    """Textovou tabulku vraci pausalni zaloha a vypocet samotneho obratu pro DPH."""
    if command == "pausalni-zaloha" or (command == "dph" and not output.lstrip().startswith("{")):
        return output
    return json.loads(output, parse_float=form_number)


def linked_transfers(data):
    index = {}
    for item in data["prevody"]:
        key = (item["platce"], item["id"], item["prijemce"])
        require(key not in index, "Opakovany prevod v propojenem vypoctu.")
        index[key] = item
    return index


def output_lookup(command, data, declared=None):
    """Selektor nad vysledkem prikazu: cesta v JSON, nebo nazev radku textu."""
    if isinstance(data, str):
        return text_values(data).__getitem__
    if command == "propojene":
        require(len(data["varianty"]) == 1, "Vnejsi pripad vyzaduje jedinou variantu.")
        data = data["varianty"][0]
        transfers = linked_transfers(data)

    def lookup(selector):
        if command == "propojene":
            if selector.startswith("prevod."):
                _, payer, payment, recipient, path = selector.split(".", 4)
                row = transfers[payer, payment, recipient]
                if declared is not None:
                    declared.update(transfer_rules(row, path))
                return path_value(row, path)
            if declared is not None:
                declared.update(linked_rules(selector))
        # Lhuta i sazba nesou vlastni deklaraci, proto se ctou az u porovnane polozky.
        parent = path_value(data, selector.rpartition(".")[0]) if "." in selector else data
        if declared is not None and isinstance(parent, dict):
            declared.update(parent[key] for key in ("deklarace", "deklaraceSazby") if key in parent)
        return path_value(data, selector)
    return lookup


def proposal_lookup(command, output):
    """Zmeneny model vraci misto rocniho dokladu tabulku s textovymi bunkami."""
    if command == "dpfo":
        return row_lookup({label: cell_value(text) for label, text in output[0].items()})
    return output_lookup(command, read_output(command, output))


def case_input(command, case):
    """Vstup jednoho pripadu pro bezny i zmeneny model. Pausalni zaloha prijima argumenty misto JSON."""
    if command == "dpfo":
        return annual_input(case)
    data = case["vstup"]
    if command != "pausalni-zaloha":
        return data
    require(set(data) <= {"rok", "pasmo", "eetOff"} and {"rok", "pasmo"} <= set(data),
            "Vstup pausalni zalohy ma rok, pasmo a volitelne eetOff.")
    return [str(data["rok"]), str(data["pasmo"])] + (["--eet-off", str(data["eetOff"])] if "eetOff" in data else [])


def annual_input(case):
    data = {"rok": case["obdobiModelu"], "korekce": case.get("korekce", "formulare"), "varianty": [case["varianta"]]}
    if "odhad" in case:
        data["odhad"] = case["odhad"]
    return data


def annual_results(cases):
    """Spolecne spusti varianty se stejnym rokem, odhadem a korekcemi. Zachova poradi pripadu."""
    results = [None] * len(cases)
    batches = defaultdict(list)
    for i, case in enumerate(cases):
        batches[(case["obdobiModelu"], money_json(case.get("odhad")), case.get("korekce", "formulare"))].append(i)
    for indexes in batches.values():
        data = dict(annual_input(cases[indexes[0]]), varianty=[cases[i]["varianta"] for i in indexes])
        variants = json.loads(run("--json", "-", data=data))["varianty"]
        if len(variants) != len(indexes):
            raise CaseError("Varianta pripadu se rozpadla na vice sloupcu, napr. spolupraci. Zapis kazdou osobu zvlast.")
        for i, variant in zip(indexes, variants):
            results[i] = CaseResult(row_lookup(variant["radky"]), set(variant["deklarace"]), variant["korekce"])
    return results


def command_result(command, case):
    """Ostatni prikazy pocitaji vzdy jeden pripad."""
    data = case["vstup"]
    if command == "propojene":
        require(data["rok"] == case["obdobiModelu"], "Nesouhlasi rok propojeneho vstupu.")
    declared = input_rules(command, data)
    payload = case_input(command, case)
    output = run(command, *payload) if command == "pausalni-zaloha" else run(command, "-", data=payload)
    result = read_output(command, output)
    declared.update(output_rules(command, data, output, result))
    return CaseResult(output_lookup(command, result, declared), declared, [])


def evaluate(command, cases):
    """Spocita pripady jednoho zaznamu v poradi, ve kterem je zdroj uvadi."""
    if command == "dpfo":
        return annual_results(cases)
    return [command_result(command, case) for case in cases]
