"""Format snimku, otisky vstupu a verze programu. Pri cteni nepotrebujeme model ani puvodni podklady."""

from copy import deepcopy
import hashlib
import json

from build_model import file_digest
import doctor
from model_cli import MODEL, MODEL_BIN, ROOT, money_json, require_model
from private_files import read_private, write_private
from scenario_reader import Source
from scenario_values import finite_number, unique_object

SCHEMA = "cz-tax.snapshot/1"
LINKED_SCHEMA = "cz-tax.snapshot/linked/1"
LINKED_YEARS_SCHEMA = "cz-tax.snapshot/linked-years/1"
LEDGER_SCHEMAS = {"dph": "cz-tax.snapshot/vat/1", "nemovitosti": "cz-tax.snapshot/property/1"}
VIEWS_SCHEMA = "cz-tax.snapshot/views/1"
SCHEMAS = (SCHEMA, LINKED_SCHEMA, LINKED_YEARS_SCHEMA, *LEDGER_SCHEMAS.values(), VIEWS_SCHEMA)


def canonical(value):
    """Poradi klicu objektu nema vliv na otisk. Poradi seznamu je soucasti vstupu."""
    if isinstance(value, dict):
        return {k: canonical(value[k]) for k in sorted(value)}
    if isinstance(value, list):
        return [canonical(v) for v in value]
    return value


def canonical_json(value):
    return money_json(canonical(value))


def digest(value):
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def version(*, recheck=False):
    """Revize muze chybet. Otisk spusteneho souboru vedeme oddelene od zdroju."""
    binary = file_digest(MODEL_BIN) if recheck else require_model()
    files = {p.relative_to(ROOT).as_posix(): file_digest(p) for p in doctor.model_paths()}
    revision, dirty = doctor.repository(files)
    return {"verzeAlenky": doctor.project_version(), "revize": revision, "pracovniZmeny": dirty,
            "lean": (MODEL / "lean-toolchain").read_text(encoding="utf-8").strip(),
            "program": binary, "kod": digest(files), "manifest": file_digest(ROOT / "sources/manifest.json")}


def parse(raw):
    """Snimek i primy vstup v JSON. Do hlaseni obsah souboru nekopirujeme."""
    try:
        return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object, parse_float=finite_number,
                          parse_constant=finite_number)
    except json.JSONDecodeError as error:
        raise ValueError(f"Neplatný JSON na řádku {error.lineno} ve sloupci {error.colno}.") from None
    except UnicodeDecodeError:
        raise ValueError("Soubor JSON uložte v kódování UTF-8.") from None


def law_digests(documents):
    """Do snimku patri jen zneni predpisu pouzita v dokladech."""
    sources = {q["zneni"] for doc in documents
               for quotes in doc["pravidla"].values() for q in quotes}
    laws = {}
    for source in sorted(sources):
        act, day = source.split("_")
        laws[source] = file_digest(ROOT / "sources/esbirka" / act / (day + ".jsonl"))
    return laws


def seal(schema, model, files, data, laws, result, *, subjects=None, notes=None):
    """Po spocitani otisku nesmi dalsi uprava podkladu zmenit obsah snimku."""
    payload = {"schema": schema, "model": model, "podklady": files, "vstup": data,
               "otiskVstupu": digest(data), "predpisy": laws, "vysledek": result}
    if subjects is not None:
        payload["subjekty"] = list(subjects)
    if notes and any(notes):
        payload["udaje"] = notes
    return dict(deepcopy(payload), otisk=digest(payload))


def save(path, snapshot):
    write_private(path, money_json(snapshot) + "\n")


def load(path):
    """Vadu prisoudime snimku, ve kterem je, i pri porovnani dvou souboru."""
    raw = read_private(path)
    try:
        return load_bytes(raw)
    except ValueError as error:
        raise Source(path.name).error(str(error)) from None


def load_bytes(raw):
    data = parse(raw)
    if not isinstance(data, dict) or data.get("schema") not in SCHEMAS:
        raise ValueError("Nepodporovaný formát snímku.")
    checksum = data.pop("otisk", None)
    if checksum != digest(data) or digest(data.get("vstup")) != data.get("otiskVstupu"):
        raise ValueError("Otisk snímku nesouhlasí. Použijte původní soubor.")
    return data
