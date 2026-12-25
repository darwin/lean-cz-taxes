#!/usr/bin/env python3
"""Slepe druhe cteni pravidla jinym modelem, nez ktery ho napsal.

Druhy ctenar dostane jen text ustanoveni z prilozenych zneni a popsane pripady, ne nas vypocet ani jeho vysledky.
Jeho odpovedi zustanou v zaznamu a kontrola je porovna s vysledky pravidla v Leanu. Kazdy rozdil potrebuje duvod.
Samotna kontrola druhy model nespousti, k tomu slouzi volba --cti.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from model_cli import ROOT, run_lake

RECORDS = ROOT / "validation/druhe-cteni"
MODEL, EFFORT = "gemini-4-neon", "high"
FIELDS = ["pravidlo", "zneni", "otazka", "odpovedi", "pripady"]
READING = {"cteni", "opomenuto"}
CERTAINTY = ("jiste", "sporne")

INSTRUCTIONS = """Jsi zkušený daňový právník. Níže je text vybraných ustanovení českých předpisů a pod ním případy.
Rozhodni každý případ jen podle tohoto textu. Nespouštěj příkazy, nečti soubory a nehledej na internetu.

- U každého případu uveď odpověď přesně v požadovaném tvaru, ustanovení, které rozhodlo, a stručný důvod.
- Dej pozor na hranice: „přesáhne“, „nejméně“, „nejpozději“, začátek a konec období.
- Připouští-li text víc čtení, uveď to nejpravděpodobnější, jistotu „sporne“ a v důvodu druhé čtení.
- Do „opomenuto“ napiš nejvýš pět podmínek nebo výjimek z textu, na které se případy neptají, ale které mohou
  v běžné situaci výsledek změnit. Každou s ustanovením.
"""

SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["pripady", "opomenuto"],
    "properties": {
        "pripady": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["cislo", "odpoved", "jistota", "duvod"],
            "properties": {"cislo": {"type": "integer"}, "odpoved": {"type": "string"},
                           "jistota": {"type": "string", "enum": list(CERTAINTY)}, "duvod": {"type": "string"}}}},
        "opomenuto": {"type": "array", "items": {"type": "string"}}}}

PRELUDE = """import CzTax.Proofs
open Std.Time CzLaw CzLaw.DanovyRad.Deadlines
def ano (b : Bool) : String := if b then "ano" else "ne"
def den (d : PlainDate) : String :=
  let two (n : Nat) := if n < 10 then s!"0{n}" else toString n
  s!"{d.year.toInt}-{two d.month.val.toNat}-{two d.day.val.toNat}"
"""


def law_text(source, provisions):
    """Doslovny text ustanoveni a vseho pod nimi. Ustanoveni je konec cesty, napriklad par_38a/odst_1."""
    act, version = source.split("/")
    path = ROOT / "sources/esbirka" / act / f"{version}.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line]
    result = []
    for provision in provisions:
        found = [r for r in rows if f"/{provision}/" in r["path"] + "/"]
        if not found:
            raise ValueError(f"{source}: ustanovení {provision} ve znění není")
        result += [f"[{r['path'][r['path'].index(provision.split('/')[0]):]}] {r['text']}" for r in found]
    return "\n".join(result)


def assignment(record):
    """Zadani pro druheho ctenare. Pravidlo ani vyrazy v Leanu v nem nejsou."""
    number, year = lambda act: act.split("-")[2], lambda act: act.split("-")[1]
    parts = [INSTRUCTIONS]
    for entry in record["zneni"]:
        act, version = entry["soubor"].split("/")
        parts.append(f"## Zákon č. {number(act)}/{year(act)} Sb., znění účinné od {version}\n\n"
                     + law_text(entry["soubor"], entry["ustanoveni"]))
    cases = "\n".join(f"{i}. {case['zadani']}" for i, case in enumerate(record["pripady"], 1))
    parts.append(f"## Otázka\n\n{record['otazka']}\n\nTvar odpovědi: {record['odpovedi']}\n\n{cases}")
    return "\n\n".join(parts) + "\n"


def fingerprint(record):
    return hashlib.sha256(assignment(record).encode()).hexdigest()


def ask_openai(prompt, model, effort, folder):
    """Codex bez nastaveni uzivatele, site a prava zapisu. Vrati odpoved a pouzite nastroje."""
    schema, answer, work = folder / "schema.json", folder / "odpoved.json", folder / "slozka"
    result = subprocess.run(
        ["codex", "exec", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check",
         "--sandbox", "read-only", "--web-search", "disabled", "--no-subagents", "--model", model, "--effort", effort,
         "--json", "--output-schema", schema, "-o", answer, "-C", work, "-"],
        input=prompt, capture_output=True, text=True, encoding="utf-8", cwd=work)
    if result.returncode or not answer.exists():
        raise ValueError("Druhý čtenář neodpověděl. " + (result.stderr or result.stdout)[-1500:])
    items = {event["item"]["type"] for event in json_lines(result.stdout) if "item" in event}
    return json.loads(answer.read_text(encoding="utf-8")), items - {"agent_message", "reasoning"}


# Bez vestavenych pokynu a nastroju. Nastroj finish jen odevzda odpoved podle schematu.
READER = """---
name: ctenar
description: Rozhoduje případy jen podle textu zadání.
tools: ["finish"]
excludeDefaultComponents: true
commandExecutionPolicy: "off"
---

# System Prompt

Rozhoduj jen podle textu zadání.
"""


def ask_google(prompt, model, effort, folder):
    """Antigravity CLI s agentem, ktery umi jen odpovedet. Vrati odpoved a pouzite nastroje."""
    work = folder / "slozka"
    (work / ".agents/agents").mkdir(parents=True)
    (work / ".agents/agents/ctenar.md").write_text(READER, encoding="utf-8")
    result = subprocess.run(
        ["agy", "--agent", "ctenar", "--sandbox", "--disable-slash-commands", "--model", model, "--effort", effort,
         "--output-format", "stream-json", "--json-schema", folder / "schema.json", "--print-timeout", "10m", "-p", prompt],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", cwd=work)
    events = json_lines(result.stdout)
    answer = next((e["result"].get("structured_output") for e in events if e["event"] == "result"), None)
    if result.returncode or not answer:
        raise ValueError("Druhý čtenář neodpověděl. " + (result.stderr or result.stdout)[-1500:])
    steps = [e["step_update"] for e in events if e["event"] == "step_update"]
    return answer, {s.get("tool_name", s["step_type"]) for s in steps} - {"user_input", "agent_response", "finish"}


def json_lines(text):
    return [json.loads(line) for line in text.splitlines() if line.startswith("{")]


def reader(model):
    """Dodavatel podle jmena modelu. Antigravity nabizi i Claude, ten ale pravidla pise."""
    if model.startswith("gemini-"):
        return ask_google
    if model.startswith("gpt-"):
        return ask_openai
    raise ValueError(f"Model {model} druhým čtenářem být nemůže. Použijte gemini-… nebo gpt-….")


def ask(prompt, model, effort):
    """Spusti druhy model v docasne slozce. Odpoved, pri ktere pouzil nastroj, neplati."""
    run = reader(model)
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / "slozka").mkdir()
        (folder / "schema.json").write_text(json.dumps(SCHEMA), encoding="utf-8")
        answer, used = run(prompt, model, effort, folder)
    if used:
        raise ValueError(f"Druhý čtenář použil nástroje ({', '.join(sorted(used))}), odpověď proto neplatí")
    return answer


def read_again(path, model, effort):
    """Ulozi novou odpoved. Posouzeni rozdilu a opomenutych podminek patri k ni, proto stare zmizi."""
    record = read_record(path)
    answer = ask(assignment(record), model, effort)
    if [a["cislo"] for a in answer["pripady"]] != list(range(1, len(record["pripady"]) + 1)):
        raise ValueError(f"{path.name}: odpovědi nesedí na počet případů")
    record["cteni"] = {"model": model, "effort": effort, "datum": date.today().isoformat(), "otisk": fingerprint(record)}
    for case, given in zip(record["pripady"], answer["pripady"]):
        case.pop("rozdil", None)
        case.update({key: given[key].strip() for key in ("odpoved", "jistota", "duvod")})
    record["opomenuto"] = [{"podminka": text.strip(), "posouzeni": ""} for text in answer["opomenuto"]]
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path.name


def read_record(path):
    record = json.loads(path.read_text(encoding="utf-8"))
    if set(record) - READING != set(FIELDS) or not record["pripady"]:
        raise ValueError(f"{path.name}: záznam potřebuje pole {', '.join(FIELDS)}")
    return record


def model_answers(records):
    """Vysledky pravidel pro vsechny pripady v jednom behu Leanu."""
    lines = [f"#eval IO.println ({case['lean']})" for record in records for case in record["pripady"]]
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "DruheCteni.lean"
        source.write_text(PRELUDE + "\n".join(lines) + "\n", encoding="utf-8")
        result = run_lake("env", "lean", source, capture_output=True, text=True, encoding="utf-8")
    values = result.stdout.splitlines()
    if result.returncode or len(values) != len(lines):
        raise ValueError("Lean případy nespočítal. " + (result.stdout + result.stderr)[:3000])
    answers = iter(values)
    return [[next(answers) for _ in record["pripady"]] for record in records]


def record_errors(record, answers):
    """Chyby jednoho zaznamu proti vysledkum modelu."""
    if not READING <= set(record):
        return ["druhé čtení chybí, doplňte ho volbou --cti"]
    errors = [] if record["cteni"]["otisk"] == fingerprint(record) else ["zadání nebo znění zákona se změnilo, čtení zopakujte"]
    for i, (case, computed) in enumerate(zip(record["pripady"], answers), 1):
        differs = case["odpoved"] != computed
        if differs and not case.get("rozdil", "").strip():
            errors.append(f"případ {i}: model {computed}, druhé čtení {case['odpoved']}, chybí vysvětlení v poli rozdil")
        elif not differs and "rozdil" in case:
            errors.append(f"případ {i}: rozdíl už neplatí")
    errors += [f"opomenuto {i}: chybí posouzení" for i, item in enumerate(record["opomenuto"], 1) if not item["posouzeni"].strip()]
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("zaznamy", nargs="*", type=Path, help="soubory ve validation/druhe-cteni, jinak všechny")
    parser.add_argument("--cti", action="store_true", help="nechá vybrané záznamy přečíst druhým modelem")
    parser.add_argument("--zadani", action="store_true", help="vypíše zadání pro druhého čtenáře a nic nespustí")
    parser.add_argument("--model", default=MODEL, help=f"gemini-… přes Antigravity CLI, nebo gpt-… přes Codex CLI, jinak {MODEL}")
    parser.add_argument("--effort", default=EFFORT, help=f"důkladnost druhého modelu, jinak {EFFORT}")
    parser.add_argument("--soubezne", type=int, default=4, help="počet souběžných čtení")
    args = parser.parse_args()
    paths = args.zaznamy or sorted(RECORDS.glob("*.json"))
    if args.cti and not args.zaznamy:
        parser.error("k --cti uveďte konkrétní záznamy")
    if args.zadani:
        print("\n\n".join(assignment(read_record(path)) for path in paths))
        return 0
    if args.cti:
        with ThreadPoolExecutor(max_workers=max(1, args.soubezne)) as pool:
            for name in pool.map(lambda path: read_again(path, args.model, args.effort), paths):
                print(f"{name}: přečteno")
    records = [read_record(path) for path in paths]
    failed = False
    for path, record, answers in zip(paths, records, model_answers(records)):
        errors = record_errors(record, answers)
        failed |= bool(errors)
        for error in errors:
            print(f"{path.name}: {error}")
    cases = [case for record in records for case in record["pripady"]]
    print(f"Pravidel {len(records)}, případů {len(cases)}, vysvětlených rozdílů {sum('rozdil' in c for c in cases)}.")
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
