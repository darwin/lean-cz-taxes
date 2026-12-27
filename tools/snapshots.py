"""Soukrome snimky vypoctu a jejich porovnani bez cteni cest prevzatych ze snimku."""

from copy import deepcopy
from decimal import Decimal
import hashlib
import json
import subprocess

from build_model import file_digest, source_paths
from model_cli import MODEL_BIN, MODEL, ROOT, build_receipt, money_json, require_model, run_model, with_quotes
from private_files import read_private, write_private
from progress import silent, track
import review
import scenario_ledgers
from scenario_names import input_names
from scenario_reader import Source, model_path_error
from scenario_values import finite_number, unique_object
from scenarios import compile_document
import years

SCHEMA = "cz-tax.snapshot/1"
LINKED_SCHEMA = "cz-tax.snapshot/linked/1"
LINKED_YEARS_SCHEMA = "cz-tax.snapshot/linked-years/1"
LEDGER_SCHEMAS = {"dph": "cz-tax.snapshot/vat/1", "nemovitosti": "cz-tax.snapshot/property/1"}
VIEWS_SCHEMA = "cz-tax.snapshot/views/1"


def canonical(value):
    """Poradi klicu objektu nema vliv na otisk. Poradi seznamu je soucasti vstupu."""
    if isinstance(value, dict):
        return {k: canonical(value[k]) for k in sorted(value)}
    if isinstance(value, list):
        return [canonical(v) for v in value]
    return value


def digest(value):
    return hashlib.sha256(money_json(canonical(value)).encode("utf-8")).hexdigest()


def model_paths():
    paths = [ROOT / "alenka", *source_paths()]
    paths.extend(path for path in (ROOT / "tools").iterdir()
                 if path.suffix in {".py", ".css", ".js", ".html", ".svg"} and path.is_file())
    return paths


def repository(files):
    # Rozbaleny archiv muze lezet uvnitr jineho repozitare. Jeho revize Alence nepatri.
    if not (ROOT / ".git").exists():
        return None, None

    def git(*args):
        return subprocess.check_output(["git", "-C", ROOT, *args], stderr=subprocess.DEVNULL,
                                       text=True, timeout=10).strip()
    try:
        revision = git("rev-parse", "HEAD")
        dirty = bool(git("status", "--porcelain", "--", *files, "sources/manifest.json"))
    except (OSError, subprocess.SubprocessError):
        revision, dirty = None, None
    return revision, dirty


def version(*, recheck=False):
    """Revize muze chybet. Otisk spusteneho souboru vedeme oddelene od zdroju."""
    from doctor import project_version
    binary = file_digest(MODEL_BIN) if recheck else require_model()
    files = {p.relative_to(ROOT).as_posix(): file_digest(p) for p in model_paths()}
    revision, dirty = repository(files)
    return {"verzeAlenky": project_version(), "revize": revision, "pracovniZmeny": dirty,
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


def read_input(path, root=None, names=(), ready=False, survey=None, views=False):
    if path.suffix.lower() == ".json":
        if names or ready or survey is not None:
            raise ValueError("Výběr variant pro snímek vyžaduje scénář v Markdownu.")
        raw = read_private(path)
        return input_names(parse(raw)), {path.name: hashlib.sha256(raw).hexdigest()}, None
    files = {}
    document = compile_document(path, root, files, names=names, ready=ready, survey=survey, views=views)
    return document.data, files, document


def calculate(data, purpose, strict, notes, notify):
    """Zachyti take ucinnou podobu vstupu po vsech prenosech."""
    computed = []
    quotes = None

    def capture(query):
        # Vsechny roky snimku pouzivaji stejny sestaveny model a soubor citaci.
        nonlocal quotes
        if quotes is None:
            result, quotes = with_quotes(query)
        else:
            result = run_model(query, parse_float=Decimal)
        computed.append(result)
        return result

    if isinstance(data, dict) and "roky" in data:
        entries = years.read_years(data, notes)
        if notes:
            notes = [entry["zdroje"] for entry in entries]
        records = years.compute(entries, notify, capture)
        control = review.series(records, purpose)
        result = years.summary(records)
    else:
        notify("Počítám varianty")
        expanded = capture(data)
        control = review.annual(expanded, purpose)
        result = {"vstup": expanded["vstup"]}
    review.annotate(control, notes)
    if strict:
        review.require(control)
    receipts = [build_receipt(row, quotes, notes[i:i+1] if notes and "roky" in data else notes)
                for i, row in enumerate(track(computed, "Připravuji doklady", notify))]
    return dict(result, kontrola=control, doklady=receipts)


def create(data, files, purpose="auto", strict=False, notes=None, notify=silent, subjects=(),
           *, views=False, both=False, skipped=(), replay=False):
    if both and not views:
        raise ValueError("Pro --obe-korekce zadejte také --vyklady.")
    ledger = scenario_ledgers.standalone(data)
    if views and ledger:
        label = scenario_ledgers.LABELS[ledger]
        raise ValueError(f"{label[0].upper() + label[1:]} nemá výklady k porovnání. Vynechte --vyklady.")
    # Stary snimek porovnavame podle overeneho vstupu vcetne drive ignorovanych null.
    original = data
    data = input_names(data, replay=replay)
    stored = original if replay else data
    notify("Ověřuji verzi modelu")
    model = version()
    linked = isinstance(data, dict) and data.get("druh") == "propojeny"
    if views:
        from interpretations import calculate as compare_views
        notify("Porovnávám výklady")
        result = compare_views(data, both, purpose, strict, notes, skipped, subjects)
    elif linked:
        if "roky" in data:
            from linked_years import calculate as calculate_linked
        else:
            from linked import calculate as calculate_linked
        result = calculate_linked(data, purpose, subjects, strict, notes, detailed=True)
    else:
        if subjects or purpose in review.LINKED_PURPOSES:
            raise ValueError("Tento výběr vyžaduje propojený plán.")
        if ledger:
            result = scenario_ledgers.module(ledger).checked(data, purpose, notes)
        else:
            result = calculate(data, purpose, strict, notes, notify)
    notify("Ověřuji otisky")
    sources = {q["zneni"] for doc in documents(result)
               for quotes in doc["pravidla"].values() for q in quotes}
    laws = {}
    for source in sorted(sources):
        act, day = source.split("_")
        laws[source] = file_digest(ROOT / "sources/esbirka" / act / (day + ".jsonl"))
    if model != version(recheck=True):
        raise ValueError("Model se během výpočtu změnil. Zopakujte výpočet nad jednou verzí.")
    rows(result)  # Jmena vystupnich osob musi byt jednoznacna uz pri ulozeni.
    payload = {"schema": SCHEMA, "model": model, "podklady": files, "vstup": stored,
               "otiskVstupu": digest(stored), "predpisy": laws, "vysledek": result}
    if views:
        payload["schema"] = VIEWS_SCHEMA
        if linked:
            payload["subjekty"] = list(subjects)
    elif linked:
        payload.update(schema=LINKED_YEARS_SCHEMA if "roky" in data else LINKED_SCHEMA, subjekty=list(subjects))
    elif ledger:
        payload["schema"] = LEDGER_SCHEMAS[ledger]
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
    schemas = (SCHEMA, LINKED_SCHEMA, LINKED_YEARS_SCHEMA, *LEDGER_SCHEMAS.values(), VIEWS_SCHEMA)
    if not isinstance(data, dict) or data.get("schema") not in schemas:
        raise ValueError("Nepodporovaný formát snímku.")
    checksum = data.pop("otisk", None)
    if checksum != digest(data) or digest(data.get("vstup")) != data.get("otiskVstupu"):
        raise ValueError("Otisk snímku nesouhlasí. Použijte původní soubor.")
    return data


def changes(a, b):
    """Dvojice hodnot se stabilnim klicem. Vynechane pole neni nula ani null."""
    result = []
    for key in sorted(set(a) | set(b)):
        if key in a and key in b and money_json(canonical(a[key])) == money_json(canonical(b[key])):
            continue
        record = {"pole": key}
        if key in a:
            record["pred"] = a[key]
        if key in b:
            record["po"] = b[key]
        result.append(record)
    return result


def fields(obj, prefix=""):
    """Vnorenou zmenu ukazeme az na uroven polozky seznamu."""
    if isinstance(obj, dict) and obj:
        for key, value in obj.items():
            yield from fields(value, f"{prefix}.{key}" if prefix else key)
    elif isinstance(obj, list) and obj:
        for i, value in enumerate(obj):
            yield from fields(value, f"{prefix}[{i}]")
    else:
        yield prefix, obj


def documents(result):
    if result.get("druh") in LEDGER_SCHEMAS:
        return []
    if result.get("druh") == "propojeneRoky":
        return [r["vysledek"] for r in result["roky"]]
    return [result] if result.get("druh") == "propojeny" else result["doklady"]


def vat_rows(ledger, prefix=""):
    """Rozdil v Kc uvadime jen u castky. V podrobnostech dokladu jsou i sazby, data a priznaky."""
    amounts, details = {}, {}
    totals = {"vystup", "odpocet", "vlastniDan", "nadmernyOdpocet", "predOpravouChyb",
              "zmenaDodatecnym", "odvedeno", "vraceno"}
    for path, value in fields(ledger):
        monetary = (path.startswith("penize.") or path in ("registrace.obrat", "konecRoku.obrat")
                    or (path.startswith("priznani[") and path.partition(".")[2] in totals))
        target = amounts if monetary else details
        target[prefix + path] = value
    return {"castky": amounts, "radky": details}


def property_rows(tax):
    amounts, details = {}, {}
    for path, value in fields(tax):
        monetary = path.rpartition(".")[2] in ("celkem", "pozemky", "stavby", "dan")
        (amounts if monetary else details)[path] = value
    return {"castky": amounts, "radky": details}


def rows(result):
    indexed = {}
    if result.get("druh") == "vyklady":
        for batch in result["doklady"]:
            if batch.get("druh") == "propojeny":
                for (year, path), record in rows(batch).items():
                    name, _, subject = path.rpartition(" / ")
                    if subject != "osoby." + result["subjekt"]:
                        key = (year, name, subject, batch["otazka"], batch["id"], batch["korekce"])
                        indexed[key] = record
        for branch in result["vetve"]:
            key = tuple(branch[k] for k in ("rok", "varianta", "subjekt", "otazka", "id", "korekce"))
            if key in indexed:
                raise ValueError("Snímek obsahuje více výsledků téže větve.")
            if "doklad" in branch:
                doc = result["doklady"][branch["doklad"]]
                row = doc["varianty"][branch["sloupec"]]
                if doc.get("druh") == "propojeny":
                    from interpretations import personal
                    person = row["osoby"][branch["subjekt"]]
                    row = personal(doc, branch["sloupec"], branch["subjekt"])
                    extra = {k: v for k, v in person.items() if k not in ("doklad", "puvodVykladu")}
                    row = dict(row, castky={**row["castky"], **dict(fields(extra, "osoba"))})
            else:
                row = {}
            indexed[key] = dict(row, vetev={k: branch[k] for k in ("revize", "stav", "duvod") if k in branch})
        return indexed
    if result.get("druh") == "dph":
        return {(result["rok"], row["nazev"]): vat_rows(row) for row in result["varianty"]}
    if result.get("druh") == "nemovitosti":
        return {(result["rok"], row["nazev"]): property_rows(row) for row in result["varianty"]}
    if result.get("druh") == "propojeneRoky":
        for doc in documents(result):
            indexed.update(rows(doc))
        return indexed
    if result.get("druh") == "propojeny":
        from linked import GROUPS
        for variant in result["varianty"]:
            name = variant["nazev"]
            if "volby" in variant:
                name = result["pruzkum"] + " " + money_json(canonical(variant["volby"]))
            for group in GROUPS.values():
                for key, row in variant.get(group, {}).items():
                    i = row.get("doklad")
                    record = result["doklady"][i] if i is not None else {}
                    if "puvodVykladu" in row:
                        record = dict(record, pouziteVyklady=[dict(v, puvod=row["puvodVykladu"])
                                                              for v in record["pouziteVyklady"]])
                    values = {k: v for k, v in row.items() if k not in ("doklad", "puvodVykladu")}
                    if isinstance(values.get("dph"), dict):
                        vat = vat_rows(values.pop("dph"), "dph.")
                        record = dict(record, radky={**record.get("radky", {}), **vat["radky"]},
                                      castky={**dict(fields(values)), **vat["castky"]})
                    else:
                        record = dict(record, castky=dict(fields(values)))
                    indexed[result["rok"], f"{name} / {group}.{key}"] = record
            for t in variant.get("prevody", []):
                indexed[result["rok"], f"{name} / {t['platce']}.{t['id']}.{t['prijemce']}"] = {"platby": t}
        return indexed
    for doc in result["doklady"]:
        for variant in doc["varianty"]:
            key = (doc["rok"], variant["nazev"])
            if key in indexed:
                raise ValueError("Porovnání vyžaduje jednoznačné názvy osob a variant v každém roce.")
            indexed[key] = variant
    return indexed


def values(variant, section):
    part = variant.get(section, {})
    if section == "pouziteVyklady":
        return dict(fields({v["otazka"]: v for v in part})) if part else {}
    if section in ("deklarace", "vyklady"):
        return {name: True for name in part}
    if section == "korekce":
        return {str(i): change for i, change in enumerate(part)}
    return part


def amendments(a, b):
    """Oddelime zmenu vypoctu, citace a vykladu. Posun radku komentare nemeni jeho vyznam."""
    before, after = rows(a), rows(b)
    result = []
    for key in sorted(set(before) | set(after)):
        item = {"rok": key[0], "nazev": key[1]}
        if key not in before or key not in after:
            item["stav"] = "pridano" if key in after else "odebrano"
        for section in ("castky", "platby", "radky", "korekce", "deklarace", "vyklady", "pouziteVyklady", "vetev"):
            changed = changes(values(before.get(key, {}), section), values(after.get(key, {}), section))
            if changed:
                item[section] = changed
        if len(item) > 2:
            if len(key) > 2:
                item.update(subjekt=key[2], otazka=key[3], id=key[4], rezim=key[5])
            result.append(item)
    return result


def references(result, section):
    return {f"{doc['rok']} / {name}": detail if section == "pravidla" else detail["text"]
            for doc in documents(result)
            for name, detail in doc[section].items()}


def proof_references(result):
    """Rozlisime i dve vetve, z nichz jen jedna skutecne provedla korekci. Stare snimky vety nemaji."""
    branches = {b["doklad"]: f" / {b['id']} / {b['korekce']}" for b in result.get("vetve", []) if "doklad" in b}
    return {f"{doc['rok']}{branches.get(i, '')} / {name}": detail
            for i, doc in enumerate(documents(result)) for name, detail in doc.get("vety", {}).items()}


def summary_fields(result):
    """Rozlisime zmenu prehledu let od zmeny jednotlivych dokladu."""
    data = {f"soucet.{key}": value for key, value in result.get("soucet", {}).items()}
    if result.get("neuplneKontrakty"):
        data["neuplneKontrakty"] = result["neuplneKontrakty"]
    for outcome in (result.get("celkem") or []) if result.get("druh") == "vyklady" else []:
        data[f"celkem.{outcome['id']}.{outcome['korekce']}"] = outcome
    for branch in result.get("vetve", []):
        if "historie" in branch:
            data[f"prenosy.{branch['rok']}.{branch['id']}.{branch['korekce']}"] = [
                branch["historie"], branch["prenosy"]]
    for mode in result.get("zavery", []):
        data["zaver." + mode["korekce"]] = mode
    for doc in documents(result):
        if "rozhodnuti" in doc:
            data[f"rozhodnuti.{doc.get('id', '')}.{doc['korekce']}"] = doc["rozhodnuti"]
        if "skupiny" in doc and "id" in doc:
            data[f"skupiny.{doc['id']}.{doc['korekce']}"] = doc["skupiny"]
    for year in result.get("roky", []):
        for key in ("lhutaPriznani", "odhad", "poznamky", "ztraty"):
            if key in year:
                data[f"{year['rok']}.{key}"] = year[key]
    return data


def annotations(snapshot):
    return {f"[{i}].{key}": note for i, group in enumerate(snapshot.get("udaje", []))
            for key, note in group.items()}


def scope(control):
    """Castky ukazuji vysledky. Rozsah odpovedi meni jen ucel, uplnost a upozorneni."""
    return dict(control, polozky=[{k: v for k, v in item.items() if k != "hodnota"} for item in control["polozky"]])


def compare(old, new=None, notify=silent, *, summary=False):
    replay = new is None
    if replay:
        # Ze snimku nikdy nespoustime prikaz ani necitame soubory podkladu.
        saved = old["vysledek"]
        try:
            new = create(old["vstup"], {}, saved["kontrola"]["ucel"],
                         notes=old.get("udaje"), notify=notify, subjects=old.get("subjekty", []),
                         views=old["schema"] == VIEWS_SCHEMA, both=saved.get("obeKorekce", False),
                         skipped=saved["kontrola"].get("vynechane", []), replay=True)
        except ValueError as error:
            if "neznámý výklad" in str(error):
                raise ValueError(f"Přepočet nedostupný. Původní doklad zůstává ve snímku. {error}") from None
            raise
    if old["schema"] != new["schema"]:
        raise ValueError("Srovnávejte dva snímky stejného druhu plánu.")
    notify("Porovnávám snímky")
    a, b = old["vysledek"], new["vysledek"]
    diff = {"prepocet": replay, "shodaVstupu": old["otiskVstupu"] == new["otiskVstupu"],
            "shodaVysledku": digest(a) == digest(b),
            "model": changes(old["model"], new["model"]),
            "podklady": None if replay else changes(old["podklady"], new["podklady"]),
            "vstupy": changes(dict(fields(old["vstup"])), dict(fields(new["vstup"]))),
            "udaje": changes(annotations(old), annotations(new)),
            "predpisy": changes(old["predpisy"], new["predpisy"]),
            "pravidla": changes(references(a, "pravidla"), references(b, "pravidla")),
            "vety": changes(proof_references(a), proof_references(b)),
            "vyklady": changes(references(a, "vyklady"), references(b, "vyklady")),
            "vysledky": amendments(a, b),
            "prehled": changes(summary_fields(a), summary_fields(b)),
            "prenosy": changes({str(y["rok"]): y["prenosy"] for y in a.get("roky", [])},
                               {str(y["rok"]): y["prenosy"] for y in b.get("roky", [])}),
            "kontrola": changes(scope(a["kontrola"]), scope(b["kontrola"]))}
    if replay and old["schema"] == VIEWS_SCHEMA:
        unavailable = {v["id"] for v in a["vetve"]} - {v["id"] for v in b["vetve"]}
        if unavailable:
            diff["nedostupne"] = sorted(unavailable)
    if old["schema"] in (LINKED_SCHEMA, LINKED_YEARS_SCHEMA):
        def labels(result):
            return {(str(doc["rok"]) + "." if "roky" in result else "") + k: v["nazev"]
                    for doc in documents(result) for k, v in doc["subjekty"].items()}
        diff["popisky"] = changes(labels(a), labels(b))
        diff["vazby"] = [c for c in diff["vstupy"] if any(key in c["pole"].split(".") for key in
                         ("ucast", "mzda", "clenove", "rodice", "obmysleni", "uplatnuje", "prijemce", "prohlaseniU"))]
    # I nova pole nebo pouhy posun radku vykladu musi jit ve vysledku najit.
    reported = ("pravidla", "vety", "vyklady", "vysledky", "prehled", "prenosy", "kontrola")
    if not diff["shodaVysledku"] and not any(diff[k] for k in reported):
        diff["podrobnosti"] = changes(dict(fields(a)), dict(fields(b)))
    return comparison_summary(old, new, diff) if summary else diff


def comparison_summary(old, new, diff):
    """Zmenu dokladu oddelime od zmeny castek. U obou stran zachovame ucel a omezeni srovnani."""
    def side(snapshot):
        return {"verzeAlenky": snapshot["model"].get("verzeAlenky"), "kontrola": snapshot["vysledek"]["kontrola"]}

    counts = {key: len(items) for key, items in diff.items() if isinstance(items, list) and items}
    keys = ("rok", "nazev", "subjekt", "otazka", "id", "rezim", "stav", "castky", "platby")
    amounts = [{key: row[key] for key in keys if key in row} for row in diff["vysledky"]
               if "castky" in row or "platby" in row or "stav" in row]
    return {"schema": "cz-tax.snapshot-summary/1", "prepocet": diff["prepocet"],
            "shodaVstupu": diff["shodaVstupu"], "shodaVysledku": diff["shodaVysledku"],
            "pred": side(old), "po": side(new), "poctyZmen": counts, "castkyAPlatby": amounts,
            "nedostupne": diff.get("nedostupne", [])}


def introduction(diff):
    lines = ["Přepočet uloženého vstupu" if diff["prepocet"] else "Porovnání dvou snímků"]
    lines.append("Přeložený vstup se shoduje." if diff["shodaVstupu"] else "Přeložený vstup se změnil.")
    lines.append("Výsledek včetně dokladů se shoduje." if diff["shodaVysledku"]
                 else "Výsledek nebo doklad se změnil.")
    if diff.get("nedostupne"):
        lines.append("Přepočet nedostupný pro " + ", ".join(diff["nedostupne"]) + ". Doklad zůstává ve snímku.")
    elif diff["shodaVstupu"] and not diff["shodaVysledku"]:
        if any("castky" in v or "platby" in v for v in diff["vysledky"]):
            lines.append("Při stejném zadání se změnily částky nebo platby. Porovnejte níže uvedené řádky a pravidla.")
        else:
            lines.append("Částky i platby zůstaly stejné. Rozdíl je v podrobnostech výsledku nebo dokladu.")
    if diff["model"] and not diff["shodaVstupu"]:
        lines.append("Změnil se i model. Pro oddělení jeho vlivu přepočítejte původní snímek příkazem snimek porovnej bez druhého souboru.")
    if diff["podklady"] and diff["shodaVstupu"]:
        lines.append("Změnily se podklady, ale přeložené údaje zůstaly stejné.")

    return lines


def result_label(row):
    name = f"{row['rok']} / {row['nazev']}"
    return f"{name} / {row['id']} / {row['rezim']}" if "rezim" in row else name


def details(diff):
    lines = []

    def show(item):
        def side(key):
            return money_json(item[key]) if key in item else "—"
        return f"{item['pole']}  {side('pred')} → {side('po')}"

    for entry in diff["model"]:
        lines.append("Model / " + show(entry))
    for entry in diff["vstupy"]:
        kind = "Vazba" if entry in diff.get("vazby", []) else "Vstup"
        lines.append(kind + " / " + show(entry))
    for entry in diff["udaje"]:
        lines.append("Původ a jistota / " + show(entry))
    for entry in diff["prehled"]:
        title = "Rozhodnutí" if entry["pole"].startswith(("zaver.", "rozhodnuti.", "skupiny.")) else "Přehled let"
        lines.append(title + " / " + show(entry))
    for entry in diff.get("podrobnosti", []):
        lines.append("Podrobnosti / " + show(entry))
    for section, label in (("podklady", "Podklady"), ("predpisy", "Znění předpisů"), ("pravidla", "Citace"),
                           ("vety", "Věty"), ("vyklady", "Výklady"), ("prenosy", "Přenosy mezi roky"),
                           ("kontrola", "Rozsah odpovědi")):
        if diff[section]:
            lines.append(label + "  " + ", ".join(item["pole"] for item in diff[section]))
    for v in diff["vysledky"]:
        status = {"pridano": " (přidáno)", "odebrano": " (odebráno)"}.get(v.get("stav"), "")
        lines.append(result_label(v) + status)
        for section, title in (("castky", "Částky v Kč"), ("platby", "Platby"), ("radky", "Řádky"),
                               ("korekce", "Korekce"), ("deklarace", "Deklarace"), ("vyklady", "Výklady"),
                               ("pouziteVyklady", "Použité výklady"), ("vetev", "Větev")):
            for entry in v.get(section, []):
                change = ""
                if section == "castky" and all(type(entry.get(k)) is int for k in ("pred", "po")):
                    change = f" ({entry['po'] - entry['pred']:+d} Kč)"
                lines.append(f"  {title} / {show(entry)}{change}")
    return lines


def explanation(diff):
    return "\n".join(introduction(diff) + details(diff))


def execute_snapshot(args, data, files, document, term, notify):
    # V propojenem planu patri cil pruzkumu jedinemu subjektu, vyber tu proto nechame na vypoctu.
    purpose = document.purpose(args.ucel) if document and (args.vyklady or not document.linked) else args.ucel
    try:
        result = create(data, files, purpose, args.strict, document.notes() if document else None, notify, args.subjekt,
                        views=args.vyklady, both=args.obe_korekce, skipped=document.skipped if document else ())
    except ValueError as error:
        if document and model_path_error(error):
            raise document.model_error(error) from None
        raise
    if args.out is None:
        return money_json(result)
    notify("Ukládám snímek")
    save(args.out, result)
    if term:
        from scenario_views import notices
        summary = result["vysledek"]["kontrola"]
        if document and document.skipped:
            summary = dict(summary, vynechane=document.skipped)
        return "\n\n".join(filter(None, (term.pair("✓ Uloženo", args.out, "ok"), notices(term, summary))))
    return money_json({"ok": True, "otisk": result["otisk"]}) if args.json else f"Snímek uložen do {args.out}."


def execute_compare(args, term, notify):
    notify("Ověřuji snímky")
    try:
        diff = compare(load(args.file), load(args.other) if args.other else None, notify, summary=args.souhrn)
    except (KeyError, AttributeError, IndexError, TypeError):
        raise ValueError("Snímek nemá požadovanou strukturu.") from None
    if term:
        from scenario_views import comparison
        return comparison(term, diff, introduction(diff), details(diff) if args.detail else None)
    return money_json(diff) if args.json else explanation(diff)
