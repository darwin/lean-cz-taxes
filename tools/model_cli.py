"""Cesty, sestaveni a volani modelu v Leanu."""

from decimal import Decimal
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import subprocess

from private_files import OutsideError

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "model"
MODEL_LIBS = ("CzLaw", "CzFixes", "CzViews", "CzForms", "CzTax")
MODEL_BIN = MODEL / ".lake/build/bin/alenka-model"
EMPLOYMENT_INPUTS = ("zamestnani", "mzdyPoMesicich", "dpp", "prace")


def run_lake(*args, **options):
    """Elan vybira verzi Leanu podle pracovniho adresare jeste pred spustenim Lake."""
    return subprocess.run(["lake", *args], cwd=MODEL, **options)


def law_quotes():
    """Export citaci a hodnot z aktualniho sestaveni projektu Lake."""
    return json.loads(run_lake("-q", "exe", "lawQuotes", stdout=subprocess.PIPE, check=True).stdout)


def run_proposal(policy, scenarios, *, keep_failed=False):
    """Prepocet navrhu zakona i testovacich zmen konstant pres stejny vstup Leanu."""
    env = dict(os.environ, CZLAW_PROPOSAL=str(policy.resolve()), CZLAW_SCENARIOS=str(scenarios.resolve()))
    if keep_failed:
        env["CZLAW_KEEP_FAILED"] = "1"
    return json.loads(run_changed_model("Proposal.lean", env))


def build_changed_model():
    """Spolecnou knihovnu nastroju nad zmenenym modelem bezne sestaveni vynechava. Soubezna sestaveni Lake nezarucuje,
    dalsi nastroj proto pocka na zamek."""
    from fcntl import LOCK_EX, flock
    with open(MODEL / ".lake/nastroje.lock", "w") as lock:
        flock(lock, LOCK_EX)
        run_lake("-q", "build", "RuleChanges", check=True)


def run_changed_model(script, env):
    """Spusti nastroj nad docasne zmenenym modelem."""
    result = run_lake("env", "lean", ROOT / "tools" / script, env=env, capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        reason = "\n".join(line for line in (result.stderr + result.stdout).splitlines() if not line.startswith("{"))
        raise ValueError(f"Lean výpočet se změněným pravidlem nedokončil. {reason[:2000]}".strip())
    return result.stdout


def cell_value(value):
    if value == "-":
        return None
    if re.fullmatch(r"-?\d[\d ]*", value):
        return int(value.replace(" ", ""))
    if re.fullmatch(r"-?\d[\d ]*[,/]\d[\d ]*", value):
        from fractions import Fraction
        n = Fraction(value.replace(" ", "").replace(",", "."))
        return {"citatel": n.numerator, "jmenovatel": n.denominator}
    return value


def money_json(value):
    """Zapise i desetinne castky jako JSON cisla bez mezikroku pres binarni float."""
    if isinstance(value, str):
        return json.encoder.encode_basestring(value)
    if type(value) is int:
        return str(value)
    if value is None:
        return "null"
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("Částka musí být konečná")
        return str(value)
    if isinstance(value, dict):
        return "{" + ",".join(money_json(k) + ":" + money_json(v) for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ",".join(money_json(item) for item in value) + "]"
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


@lru_cache(maxsize=1)
def verified_binary(path, identity):
    """Otisky pocitame jednou pro prikaz. Vymena programu behem davky zneplatni klic."""
    from build_model import check_record, file_digest, record, sources
    digest = file_digest(path)
    inputs = sources()
    current, message = check_record(record(inputs, digest))
    if not current:
        raise OutsideError(message + " Spusťte ./alenka sestav.", "sestaveni")
    return digest, inputs


def verified_model():
    """Otisky programu a vstupu sestaveni ze stejne kontroly, kterou vyzaduje vypocet."""
    if not MODEL_BIN.is_file() or not os.access(MODEL_BIN, os.X_OK):
        raise OutsideError("Chybí spustitelný model. V kořeni repozitáře spusťte ./alenka sestav.", "sestaveni")
    try:
        info = MODEL_BIN.stat()
        return verified_binary(MODEL_BIN, (info.st_dev, info.st_ino, info.st_ctime_ns, info.st_size))
    except OutsideError:
        raise
    except OSError:
        raise OutsideError("Nelze načíst program nebo zdroje modelu. Zkontrolujte instalaci a spusťte ./alenka sestav.",
                           "sestaveni") from None


def require_model():
    return verified_model()[0]


def model_output(data, command=None):
    """Tabulka i strojove vystupy prijimaji vstup na stdin bez pomocneho souboru."""
    require_model()
    args = [MODEL_BIN, command, "-"] if command else [MODEL_BIN, "-"]
    proc = subprocess.run(args, input=money_json(data),
                          text=True, encoding="utf-8", capture_output=True)
    if proc.returncode:
        from scenario_names import diagnostic
        raise ValueError(diagnostic(data, proc.stderr.strip()))
    return proc.stdout


def table_lines(output):
    """Radky tabulky za zahlavim, ktere konci prvnim prazdnym radkem."""
    lines = output.splitlines()
    return lines[lines.index("") + 1:]


def amount(cell):
    """Castka z bunky tabulky jako presne desetinne cislo."""
    return Decimal(cell.replace(" ", "").replace(",", "."))


def variant_table(variants, year, *, mode="zadne"):
    """Nacte tabulku alenka-model pro porovnani s nezavislymi vypocty ve stejnem poradi variant."""
    output = model_output({"rok": year, "korekce": mode, "varianty": variants})
    rows = {}
    for line in table_lines(output):
        label, *cells = (cell.strip() for cell in line.split(" | "))
        if label in rows or len(cells) != len(variants):
            raise ValueError(f"Neplatný řádek alenka-model {label!r}")
        rows[label] = cells
    if rows["Varianta"] != [f"{i}. {v['nazev']}" for i, v in enumerate(variants, 1)]:
        raise ValueError("Nesouhlasí názvy nebo pořadí variant alenka-model")
    return rows


def run_model(data, command="--data", parse_float=None):
    return json.loads(model_output(data, command), parse_float=parse_float)


def with_quotes(data):
    """Jeden rocni vypocet pro kontrolu rozsahu i pro doklad s citacemi a vetami."""
    bundle = run_model(data, "--bundle", parse_float=Decimal)
    return dict(bundle["data"], vstup=bundle["vstup"]), {k: bundle[k] for k in ("quotes", "vety")}


def broker_sources(variants, inputs, notes):
    """Doklad spoji stabilni ID Leanu s misty v puvodnich souborech. Bez znamych mist nic nepridava."""
    if not notes or not any("broker" in v for v in variants):
        return
    by_name = {v.get("nazev"): {k: site for k, site in sources.items() if k.startswith("broker.")}
               for v, sources in zip(inputs["varianty"], notes) if "broker" in v}
    for v in variants:
        if "broker" in v and (origin := by_name.get(v["nazev"])):
            v["broker"] = dict(v["broker"], puvod=origin)


def view_fields(views, prefix=""):
    if any(v["otazka"] == "foreignCredit.rounding" for v in views):
        fields = ("zapocetZahranicniDane", "broker.udalosti", "broker.metodaKurzu", "broker.zaklad", "broker.potvrzeni")
    else:
        fields = ("ostatni.skupinyDerivatu", "volbaVykladu", "broker.kontrakty", "broker.dalsiZbytkove",
                  "broker.konecnePozice")
    return tuple(prefix + field for field in fields)


def view_sources(views, locations, prefix=""):
    fields = view_fields(views, prefix)
    return {k: v for k, v in locations.items() if k.startswith(fields)}


def build_receipt(computed, evidence, notes=None):
    # Doklad upravuje radky a vynecha interni skupiny. Puvodni data zustanou pro hledani hranic.
    from receipt import receipt
    data = {k: v for k, v in computed.items() if k != "vstup"}
    data["varianty"] = [dict(record) for record in computed["varianty"]]
    broker_sources(data["varianty"], computed.get("vstup"), notes)
    if notes and any(v.get("pouziteVyklady") for v in data["varianty"]):
        rows = iter(data["varianty"])
        for source, locations in zip(computed["vstup"]["varianty"], notes):
            row = next(rows)
            if "spoluprace" in source:
                next(rows)
            if row.get("pouziteVyklady"):
                origin = view_sources(row["pouziteVyklady"], locations)
                row["pouziteVyklady"] = [dict(v, puvod=origin) for v in row["pouziteVyklady"]]
    return receipt(data, evidence)


def single_person_batch(data, calculate=run_model):
    """Pro nastroje, ktere jedne vstupni variante prirazuji prave jednu osobu."""
    if any(isinstance(v, dict) and "spoluprace" in v for v in data["varianty"]):
        raise ValueError("tento nástroj nepodporuje spolupráci, vyžaduje jednoho poplatníka na variantu")
    result = calculate(data)
    if len(result["varianty"]) != len(data["varianty"]):
        raise ValueError("počet výsledků neodpovídá počtu vstupních variant")
    return result


def annual_options(data):
    """Rocni volby i pro samostatne plany, jejichz odhad muze znamenat ocekavane trzby."""
    return {"rok": data.get("rok", 2026), "korekce": data.get("korekce", "formulare")}


def read_with_document(path):
    """U Markdownu zachovame i puvod a stav zadanych poli pro zpravu a radu let."""
    if path.suffix.lower() == ".md":
        from scenarios import compile_document
        document = compile_document(path)
        return document.data, document
    from scenario_names import input_names
    return input_names(json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal)), None


def read_input(path):
    return read_with_document(path)[0]


def annual_only(data):
    """Samostatne nastroje pocitaji jednu osobu za rok. Misto neznamych klicu poradime spravny prikaz."""
    if not isinstance(data, dict):
        return
    if "roky" in data:
        raise ValueError("pro řadu let použijte ./alenka roky")
    if data.get("druh") == "propojeny":
        raise ValueError("propojený plán spočítá ./alenka spocitej, tento nástroj vyžaduje jednu osobu na variantu")
    for key, label in (("dph", "evidenci DPH"), ("nemovitosti", "evidenci nemovitostí")):
        if isinstance(data.get("varianty"), list) and any(isinstance(v, dict) and key in v for v in data["varianty"]):
            raise ValueError(f"{label} spočítá ./alenka {key}")


def expand_scenarios(data, computed=None):
    """Volby pro kazdy dalsi vypocet a varianty rozbalene ze zakladu pro zmeny jednotlivych poli."""
    annual_only(data)
    if isinstance(data, dict) and "odhad" in data:
        raise ValueError("tento nástroj nepodporuje odhad parametrů roku, použijte roční nebo víceletý výpočet")
    expanded = (computed or run_model(data, parse_float=Decimal))["vstup"]
    return annual_options(expanded), expanded["varianty"]


def read_scenarios(path):
    return expand_scenarios(read_input(path))


def exact_value(n):
    return f"{n['citatel']}/{n['jmenovatel']}" if isinstance(n, dict) else str(n)


def form_notes(variant, exact=exact_value):
    """Presne hodnoty z dokladu pro lidsky citelne zpravy."""
    for c in variant["korekce"]:
        source = f" ({c['stat']})" if "stat" in c else ""
        status = "" if c["overeno"] else " Pro toto období neověřeno."
        yield (f"{c['radek']}{source} ({c['id']}) {exact(c['presne'])} → {exact(c['podleFormulare'])}. "
               f"{c['duvod']}{status}")
    yield from variant["omezeniKorekci"]


def differences(before, after):
    return {k: (None if before[k] is None and after[k] is None else (after[k] or 0) - (before[k] or 0))
            for k in before}
