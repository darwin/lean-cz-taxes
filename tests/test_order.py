"""Poradi polozek ve vstupu nesmi menit castky, pokud samo nic neznamena.

Ve vsech vnejsich pripadech a prikladech postupne obrati kazdy seznam a vystup porovna bez ohledu na poradi radku.
"""

from concurrent.futures import ThreadPoolExecutor
import json
import os
import re
import subprocess
import unittest

from fixtures import ROOT
from fixtures.markdown import scenario_documents

from model_cli import MODEL_BIN, money_json, run_model
from mutate_constants import case_requests
import scenario_ledgers
from scenarios import compile_document

# Mista, kde poradi neco znamena. Kazde musi aspon jeden vstup skutecne ovlivnit, jinak sem nepatri.
ORDERED = {
    "varianty": "Varianta smí navázat jen na dřívější variantu.",
    "varianty[].udaje.*.mzda.*": "Dvanáct mezd podle měsíců.",
    "nakupy[].vyuziti": "Změny využití se zapisují podle dne, jiné pořadí model odmítne.",
    "nakupy[].nedobytnost": "Opravy na sebe navazují, jiné pořadí model odmítne.",
    "prodeje[].nedobytnost": "Opravy na sebe navazují, jiné pořadí model odmítne.",
    "ztraty": "Pořadí odečtu starších ztrát volí firma.",
    "zpet": "Pořadí zpětného uplatnění ztráty volí firma.",
    "opravy": "Opravy se zapisují podle dne, jiné pořadí model odmítne.",
    "varianty[].ostatni.nemovitosti": "Řádky tabulky číslují prodeje podle pořadí, daň se nemění.",
    "prodeje": "U prodejů do EU z téhož dne rozhoduje pořadí, který z nich překročil limit 10 000 EUR.",
}
# Klice, ktere si voli uzivatel: subjekty planu a zamestnanci firmy.
NAMED = re.compile(r"\b(udaje|mzda|prohlaseniU|clenstvi|deti)\.[^.\[]+")


def lists(value, path=()):
    """Cesty k seznamum, ktere se obracenim zmeni."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield from lists(item, (*path, key))
    elif isinstance(value, list):
        if value != value[::-1]:
            yield path
        for i, item in enumerate(value):
            yield from lists(item, (*path, i))


def reversed_at(value, path):
    if not path:
        return value[::-1]
    items = value.items() if isinstance(value, dict) else enumerate(value)
    changed = [(k, reversed_at(v, path[1:]) if k == path[0] else v) for k, v in items]
    return dict(changed) if isinstance(value, dict) else [v for _, v in changed]


def place(path):
    text = "".join("[]" if isinstance(k, int) else "." + k for k in path).lstrip(".")
    return NAMED.sub(r"\1.*", text)


def unordered(value):
    if isinstance(value, dict):
        return {k: unordered(v) for k, v in value.items()}
    if isinstance(value, list):
        return sorted(map(unordered, value), key=lambda v: json.dumps(v, sort_keys=True))
    return value


def output(command, data):
    process = subprocess.run([MODEL_BIN, command, "-"], input=money_json(data), text=True, encoding="utf-8", capture_output=True)
    if process.returncode:
        return process.stderr.strip()
    # Samotny obrat pro DPH ma jen textovy vystup.
    return unordered(json.loads(process.stdout) if process.stdout.startswith(("{", "[")) else process.stdout.splitlines())


def company_losses():
    """Firma s dvema starsimi ztratami a firma, ktera novou ztratu uplatni ve dvou predchozich letech."""
    def term(year):
        return {"od": f"{year}-01-01", "do": f"{year}-12-31"}
    older = [{**term(2026 - n), "poradi": n, "stanovena": 5000, "pozadovano": 5000} for n in (3, 1)]
    earlier = [{**term(2026 - n), "poradi": n, "zaklad": 20000000, "pozadovano": 20000000} for n in (2, 1)]
    company = {"druh": "sro", "rezident": True, **term(2026)}
    yield {**company, "vysledek": 6000, "ztraty": older}
    yield {**company, "vysledek": -32000000, "stanovenaZtrata": 32000000, "zpet": earlier}


def requests():
    """Vstupy prikazu alenka-model z vnejsich pripadu, prikladu a testovacich scenaru."""
    for request in case_requests()[0]:
        if request["prikaz"] != "pausalni-zaloha":
            yield "--data" if request["prikaz"] == "dpfo" else request["prikaz"], request["vstup"]
    yield "dph", json.loads((ROOT / "examples/dph.json").read_text(encoding="utf-8"))
    yield "dppo", json.loads((ROOT / "examples/dppo.json").read_text(encoding="utf-8"))
    yield from (("dppo", data) for data in company_losses())
    for root, path in scenario_documents():
        try:
            data = compile_document(path, root).data
        except ValueError:
            continue  # sablony s neznamymi udaji a podklady bez roku
        if "varianty" not in data:
            continue
        if data.get("druh") == "propojeny":
            yield "propojene", data
        elif ledger := scenario_ledgers.standalone(data):
            for variant in run_model({"varianty": data["varianty"]}, "rozbal"):
                yield ledger, {"rok": data["rok"], **variant[ledger]}
        else:
            yield "--data", data


class OrderTests(unittest.TestCase):
    def test_reversed_lists(self):
        inputs = {(command, money_json(data)): (command, data) for command, data in requests()}

        def differences(item):
            command, data = item
            paths = list(lists(data))
            expected = output(command, data) if paths else None
            if isinstance(expected, str):  # scenar s otevrenym vykladem pocita jiny prikaz
                self.assertIn("použijte příkaz vyklady", expected)
                return []
            return [(place(p), command, output(command, reversed_at(data, p)) == expected, data) for p in paths]

        with ThreadPoolExecutor(max_workers=os.cpu_count()) as pool:
            rows = [row for part in pool.map(differences, inputs.values()) for row in part]
        changed = {}
        for where, command, same, data in rows:
            if not same:
                changed.setdefault(where, (command, money_json(data)[:600]))
        self.assertGreater(len({row[0] for row in rows}), 50)
        self.assertEqual({k: v for k, v in changed.items() if k not in ORDERED}, {})
        self.assertEqual(set(ORDERED) - set(changed), set())


if __name__ == "__main__":
    unittest.main()
