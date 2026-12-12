"""Volani sestaveneho modelu pro lokalni porovnani scenaru."""

from decimal import Decimal
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DPFO = ROOT / ".lake/build/bin/dpfo"


def money_json(value):
    """Zapise i desetinne castky jako JSON cisla bez mezikroku pres binarni float."""
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("Částka musí být konečná")
        return str(value)
    if isinstance(value, dict):
        return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + money_json(v) for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ",".join(money_json(item) for item in value) + "]"
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def run_model(data, command="--data", parse_float=None):
    proc = subprocess.run([DPFO, command, "-"], input=money_json(data),
                          text=True, encoding="utf-8", capture_output=True)
    if proc.returncode:
        raise ValueError(proc.stderr.strip())
    return json.loads(proc.stdout, parse_float=parse_float)


def single_person_batch(data):
    """Pro nastroje, ktere jedne vstupni variante prirazuji prave jednu osobu."""
    if any(isinstance(v, dict) and "spoluprace" in v for v in data["varianty"]):
        raise ValueError("tento nástroj nepodporuje spolupráci, vyžaduje jednoho poplatníka na variantu")
    result = run_model(data)
    if len(result["varianty"]) != len(data["varianty"]):
        raise ValueError("počet výsledků neodpovídá počtu vstupních variant")
    return result


def annual_options(data):
    """Rocni volby i pro samostatne plany, jejichz odhad muze znamenat ocekavane trzby."""
    return {"rok": data.get("rok", 2026), "korekce": data.get("korekce", "formulare")}


def read_scenarios(path):
    """Volby pro kazdy dalsi vypocet a varianty rozbalene ze zakladu pro zmeny jednotlivych poli."""
    data = json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal)
    if isinstance(data, dict) and "odhad" in data:
        raise ValueError("tento nástroj nepodporuje odhad parametrů roku, použijte roční nebo víceletý výpočet")
    expanded = run_model(data, parse_float=Decimal)["vstup"]
    return annual_options(expanded), expanded["varianty"]


def form_notes(variant):
    """Presne hodnoty z dokladu pro lidsky citelne zpravy."""
    def exact(n):
        return f"{n['citatel']}/{n['jmenovatel']}" if isinstance(n, dict) else str(n)

    for c in variant["korekce"]:
        source = f" ({c['stat']})" if "stat" in c else ""
        status = "" if c["overeno"] else " Pro toto období neověřeno."
        yield (f"{c['radek']}{source} ({c['id']}) {exact(c['presne'])} → {exact(c['podleFormulare'])}. "
               f"{c['duvod']}{status}")
    yield from variant["omezeniKorekci"]


def differences(before, after):
    return {k: (None if before[k] is None and after[k] is None else (after[k] or 0) - (before[k] or 0))
            for k in before}
