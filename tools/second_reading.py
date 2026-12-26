#!/usr/bin/env python3
"""Slepe druhe cteni zakona. Ke kazde otazce patri aspon jedno od modelu, ktery pravidla nepsal.

Druhy ctenar dostane jen text ustanoveni z prilozenych zneni a popsane pripady, ne nas vypocet ani jeho vysledky.
Otazky, cteni a nase posouzeni lezi oddelene. Kazdy beh ma vlastni soubor, cteni do nej prida radek a nic neprepise.
Kontrola porovna platna cteni s pravidly v Leanu a vypise jen to, co jeste nikdo neposoudil. Model spousti az --cti.
"""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime
from fcntl import LOCK_EX, flock
from functools import lru_cache
import hashlib
from itertools import takewhile
import json
from pathlib import Path
import re
import subprocess
import tempfile
import time
from typing import NamedTuple

from model_cli import ROOT, run_lake
import model_readers

RECORDS = ROOT / "validation/druhe-cteni"
MODEL, EFFORT = "gemini-4-neon", "high"
# Pravidla psaly modely Claude a GPT. Kazda otazka proto potrebuje aspon jedno cteni od nekoho jineho.
INDEPENDENT = "gemini-"
# Nazev souboru zacina mistnim casem zacatku behu, slozka se tak radi chronologicky.
RUN = re.compile(r"\d{4}(?:-\d\d){4}-(.+)-([a-z]+)")
# Po tolika neuspesich se dalsi cteni nespusti, nejspis dosla kvota.
FAILURES = 3
QUESTION = {"pravidla", "zneni", "otazka", "odpovedi", "pripady"}
READING = {"otazka", "model", "effort", "datum", "otisk", "zadani", "pripady", "opomenuto"}
# Prvni cteni z 25. 12. 2026 tyto udaje nemaji. Ustanoveni u nich zustalo jen v textu duvodu.
OPTIONAL = {"nastroj", "trvani", "spotreba"}
ASSESSMENT = {"rozdily": {"pripad", "odpoved", "posouzeni"}, "ustanoveni": {"ustanoveni", "posouzeni"},
              "podminky": {"vec", "posouzeni", "cteni"}}
CERTAINTY = ("jiste", "sporne")
# Evidence je verejna a Claude Code pripoji ctenari e-mail prihlaseneho uctu i pracovni slozku.
PRIVATE = re.compile(r"[\w.+-]+@[\w-]+\.\w|/(?:Users|home)/\w")

INSTRUCTIONS = """Jsi zkušený daňový právník. Níže je text vybraných ustanovení českých předpisů a pod ním případy.
Rozhodni každý případ jen podle tohoto textu. Nespouštěj příkazy, nečti soubory a nehledej na internetu.

- U každého případu uveď odpověď přesně v požadovaném tvaru, ustanovení, která rozhodla, a stručný důvod.
- Ustanovení označuj značkou, kterou má v textu v hranatých závorkách. Uveď jen ta, bez kterých by odpověď byla jiná.
- Dej pozor na hranice: „přesáhne“, „nejméně“, „nejpozději“, začátek a konec období.
- Připouští-li text víc čtení, uveď to nejpravděpodobnější, jistotu „sporne“ a v důvodu druhé čtení.
- Do „opomenuto“ napiš nejvýš pět podmínek nebo výjimek z textu, na které se případy neptají, ale které mohou
  v běžné situaci výsledek změnit. Každou s ustanovením.
"""

PRELUDE = """import CzTax.Proofs
open Std.Time CzLaw CzLaw.DanovyRad.Deadlines
namespace DruheCteni
def ano (b : Bool) : String := if b then "ano" else "ne"
def den (d : PlainDate) : String :=
  let two (n : Nat) := if n < 10 then s!"0{n}" else toString n
  s!"{d.year.toInt}-{two d.month.val.toNat}-{two d.day.val.toNat}"
/-- Cela cisla bez desetinne casti, ostatni s haleri. Neukonceny zlomek zustane zlomkem. -/
def castka (r : Rat) : String :=
  let h := (r * 100).num.natAbs
  if r.den == 1 then toString r.num
  else if (r * 100).den == 1 then
    s!"{if r < 0 then "-" else ""}{h / 100},{if h % 100 < 10 then "0" else ""}{h % 100}"
  else toString r
"""

# Pravidla a citace, ktere vypocet pripadu pouziva. Vyloucena ustanoveni rozhodovat nemaji, proto mezi ne nepatri.
CITATIONS = """
open Lean in
partial def reach (n : Name) : StateRefT NameSet CoreM Unit := do
  if (← get).contains n then return
  let env ← getEnv
  let some info := env.find? n | return
  if let some i := env.getModuleIdxFor? n then
    unless [`CzLaw, `CzFixes, `CzViews, `CzForms, `CzTax].contains env.header.moduleNames[i.toNat]!.getRoot do return
  modify (·.insert n)
  for dep in info.type.getUsedConstants ++ (info.value?.map (·.getUsedConstants)).getD #[] do reach dep

open Lean in
run_cmd Elab.Command.liftCoreM do
  let cited := allQuotes.filter (·.kind.role != .excluded)
  let rows ← cases.mapM fun n => do
    let ((), used) ← (reach n).run {}
    let quotes := (cited.filter (·.ids.any used.contains)).map fun q => [q.source, q.path]
    return (used.toList.filter (lawRule.hasTag (← getEnv)) |>.map toString, quotes)
  IO.println (toJson rows).compress
"""

# Pravidla se vstupem, jejichz vysledek na nem zavisi podminkou. Tabulky castek podle roku hlida uz kontrola citaci.
BRANCHING = """import CzTax.Proofs
open Lean Meta CzLaw in
run_cmd Elab.Command.liftTermElabM do
  let env ← getEnv
  let choices := [``ite, ``dite, ``cond, ``Decidable.decide, ``Min.min, ``Max.max, ``and, ``or, ``not, ``List.any, ``List.all,
    ``List.filter, ``Option.any, ``Option.all, ``guard]
  let tables := lawValues.map (·.1)
  let mut names := []
  for (name, info) in env.constants.toList do
    let .defnInfo d := info | continue
    unless lawRule.hasTag env name && d.type.isForall && !tables.contains name.toString do continue
    let used := d.value.getUsedConstants
    if used.any choices.contains || (← used.anyM fun c => return (← getMatcherInfo? c).isSome) then
      names := name.toString :: names
  IO.println (toJson names).compress
"""


class Computed(NamedTuple):
    """Co o pripadu rekl Lean."""
    value: str
    rules: set
    cited: set


@lru_cache(None)
def law(source):
    path = ROOT / "sources/esbirka" / f"{source}.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line]


def act_number(act):
    _, year, number = act.split("-")
    return f"{number}/{year}"


def law_rows(source, provisions):
    """Znacka a doslovny text ustanoveni a vseho pod nimi. Ustanoveni je konec cesty, napriklad par_38a/odst_1."""
    act = act_number(source.split("/")[0])
    result = []
    for provision in provisions:
        found = [r for r in law(source) if f"/{provision}/" in r["path"] + "/"]
        if not found:
            raise ValueError(f"{source}: ustanovení {provision} ve znění není")
        result += [(f"{act} {r['path'][r['path'].index(provision.split('/')[0]):]}", r["text"]) for r in found]
    return result


def labels(question):
    """Znacky, ktere muze ctenar uvest. Cely paragraf jen tehdy, kdyz se dal nedeli."""
    found = dict.fromkeys(label for entry in question["zneni"] for label, _ in law_rows(entry["soubor"], entry["ustanoveni"]))
    return [label for label in found if "/" in label.split(" ")[1] or not any(other.startswith(label + "/") for other in found)]


def assignment(question):
    """Zadani pro druheho ctenare. Pravidlo ani vyrazy v Leanu v nem nejsou."""
    parts = [INSTRUCTIONS]
    for entry in question["zneni"]:
        act, version = entry["soubor"].split("/")
        parts.append(f"## Zákon č. {act_number(act)} Sb., znění účinné od {version}\n\n"
                     + "\n".join(f"[{label}] {text}" for label, text in law_rows(entry["soubor"], entry["ustanoveni"])))
    cases = "\n".join(f"{i}. {case['zadani']}" for i, case in enumerate(question["pripady"], 1))
    parts.append(f"## Otázka\n\n{question['otazka']}\n\nTvar odpovědi: {question['odpovedi']}\n\n{cases}")
    return "\n\n".join(parts) + "\n"


def schema(question):
    def item(**fields):
        return {"type": "object", "additionalProperties": False, "required": list(fields), "properties": fields}

    def items(value):
        return {"type": "array", "items": value}
    text, provision = {"type": "string"}, {"type": "string", "enum": labels(question)}
    return item(
        pripady=items(item(cislo={"type": "integer"}, odpoved=text, ustanoveni=items(provision),
                           jistota={"type": "string", "enum": list(CERTAINTY)}, duvod=text)),
        opomenuto=items(item(ustanoveni=provision, podminka=text)))


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def fingerprint(question):
    """Otisk vseho, na cem odpoved zavisi. Jine pokyny nebo uprava zadani drivejsi cteni nezneplatni."""
    law_text = [[entry["soubor"], law_rows(entry["soubor"], entry["ustanoveni"])] for entry in question["zneni"]]
    cases = [case["zadani"] for case in question["pripady"]]
    return digest(json.dumps([law_text, question["otazka"], question["odpovedi"], cases], ensure_ascii=False))


def condition_id(item):
    """Oznaceni pripsane podminky v posouzeni. Zavisi jen na jejim zneni, dalsi cteni ho neposune."""
    return digest(item["podminka"])[:8]


def read_json(path, fields):
    data = json.loads(path.read_text(encoding="utf-8"))
    if set(data) != set(fields):
        raise ValueError(f"{path.name}: očekáváme pole {', '.join(sorted(fields))}")
    return data


def load_questions(folder=RECORDS):
    return {path.stem: read_json(path, QUESTION) for path in sorted((folder / "otazky").glob("*.json"))}


def load_skipped(folder=RECORDS):
    """Pravidla, na ktera se druheho ctenare neptame, s duvodem."""
    path = folder / "vynechana.json"
    skipped = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not all(str(reason).strip() for reason in skipped.values()):
        raise ValueError("vynechana.json: každé pravidlo potřebuje důvod")
    return skipped


def load_readings(folder=RECORDS):
    """Vsechna cteni v poradi behu. Pole beh doplnime podle nazvu souboru, v zaznamu neni."""
    result = []
    for path in sorted((folder / "cteni").glob("*.jsonl")):
        name = RUN.fullmatch(path.stem)
        if not name:
            raise ValueError(f"{path.name}: název má být <RRRR-MM-DD-HH-MM>-<model>-<důkladnost>.jsonl")
        for number, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            if not line:
                continue
            reading = json.loads(line)
            if not READING <= set(reading) <= READING | OPTIONAL or (reading["model"], reading["effort"]) != name.groups():
                raise ValueError(f"{path.name}, řádek {number}: čtení nemá očekávaná pole nebo patří jinému modelu")
            result.append(reading | {"beh": path.stem})
    return result


def load_assessments(folder=RECORDS):
    result = {}
    for path in sorted((folder / "posouzeni").glob("*.json")):
        result[path.stem] = read_json(path, ASSESSMENT)
        for kind, fields in ASSESSMENT.items():
            for item in result[path.stem][kind]:
                if set(item) != fields or not all(str(value).strip() for value in item.values()):
                    raise ValueError(f"{path.name}, {kind}: položka potřebuje vyplněná pole {', '.join(sorted(fields))}")
    return result


def check_answer(answer, question):
    """Schema hlida i dodavatel, na to ale nespolehame."""
    if [case["cislo"] for case in answer["pripady"]] != list(range(1, len(question["pripady"]) + 1)):
        raise ValueError("odpovědi nesedí na počet případů")
    known = set(labels(question))
    given = {label for case in answer["pripady"] for label in case.get("ustanoveni", [])}
    given |= {item["ustanoveni"] for item in answer["opomenuto"] if "ustanoveni" in item}
    if given - known or any(case["jistota"] not in CERTAINTY for case in answer["pripady"]):
        raise ValueError("odpověď uvádí ustanovení mimo zadání nebo neznámou jistotu")
    if PRIVATE.search(json.dumps(answer, ensure_ascii=False)):
        raise ValueError("odpověď obsahuje e-mail nebo cestu do domovské složky")


def read(name, question, model, effort, version):
    text, started = assignment(question), time.monotonic()
    answer, usage = model_readers.ask(text, schema(question), model, effort)
    check_answer(answer, question)
    return {"otazka": name, "model": model, "effort": effort, "datum": date.today().isoformat(), "nastroj": version,
            "otisk": fingerprint(question), "zadani": digest(text), "trvani": round(time.monotonic() - started, 1),
            "spotreba": usage, "pripady": answer["pripady"], "opomenuto": answer["opomenuto"]}


def run_name(model, effort, again=False, folder=RECORDS):
    """Posledni beh modelu s touto dukladnosti. Kdyz zadny neni nebo ma cist znovu, zacne novy."""
    runs = [path.stem for path in (folder / "cteni").glob("*.jsonl")
            if (name := RUN.fullmatch(path.stem)) and name.groups() == (model, effort)]
    return max(runs) if runs and not again else f"{datetime.now():%Y-%m-%d-%H-%M}-{model}-{effort}"


def pending(questions, readings, run):
    """Otazky, ktere beh v dnesnim zadani jeste nema."""
    done = {(r["otazka"], r["zadani"]) for r in readings if r["beh"] == run}
    return {name: question for name, question in questions.items() if (name, digest(assignment(question))) not in done}


def read_all(questions, run, parallel, folder=RECORDS):
    """Kazdou odpoved hned ulozi, preruseny beh proto navaze. Vrati pocet neprectenych otazek."""
    model, effort = RUN.fullmatch(run).groups()
    target, version = folder / "cteni" / f"{run}.jsonl", model_readers.version(model)
    target.parent.mkdir(exist_ok=True)
    # Prikaz spusteny vedle pred prvni odpovedi se diky souboru prida k temuz behu.
    target.touch()
    failures, done = [], 0

    def attempt(name, question):
        if len(failures) < FAILURES:
            try:
                return read(name, question, model, effort, version)
            except (OSError, ValueError, KeyError) as error:
                failures.append(name)
                print(f"{name}: {error}", flush=True)
        return None

    with ThreadPoolExecutor(max_workers=max(1, parallel)) as pool:
        for task in as_completed([pool.submit(attempt, *item) for item in questions.items()]):
            if reading := task.result():
                with target.open("a", encoding="utf-8") as file:
                    # Do stejneho souboru muze pridavat i jiny prikaz. Zamek se uvolni az po zapsani celeho radku.
                    flock(file, LOCK_EX)
                    file.write(json.dumps(reading, ensure_ascii=False) + "\n")
                done += 1
                print(f"{reading['otazka']}: přečteno", flush=True)
    if not target.stat().st_size:
        target.unlink()
    return len(questions) - done


def run_lean(source):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "DruheCteni.lean"
        path.write_text(source, encoding="utf-8")
        result = run_lake("env", "lean", path, capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise ValueError("Lean případy nespočítal. " + (result.stdout + result.stderr)[:3000])
    return [json.loads(line) for line in result.stdout.splitlines()]


def uncovered(questions, skipped):
    """Nalezy k pravidlum s podminkou, na ktera se nikdo nepta a nemaji duvod, a k duvodum, ktere uz neplati."""
    rules, = run_lean(BRANCHING)
    asked = {rule for question in questions.values() for rule in question["pravidla"]}
    return [*(f"{rule}: na pravidlo s podmínkou se žádná otázka neptá" for rule in sorted(set(rules) - asked - set(skipped))),
            *(f"{rule}: důvod ve vynechana.json už neplatí" for rule in sorted(skipped) if rule in asked or rule not in rules)]


def model_answers(questions):
    """Vysledek, pouzita pravidla a citovana ustanoveni kazdeho pripadu, vse v jednom behu Leanu."""
    cases = [case["lean"] for question in questions.values() for case in question["pripady"]]
    names = [f"pripad{i}" for i in range(len(cases))]
    source = "\n".join([PRELUDE, *(f"def {name} : String := {case}" for name, case in zip(names, cases)),
                        f"def cases : List Lean.Name := [{', '.join('``' + name for name in names)}]",
                        f"#eval IO.println (Lean.toJson [{', '.join(names)}]).compress", CITATIONS])
    values, uses = run_lean(source)
    rows = (Computed(value, set(rules), {(act_number(source.split("_")[0]), path[start.start():])
                                         for source, path in quotes if (start := re.search("(?:par|cl|priloha)_", path))})
            for value, (rules, quotes) in zip(values, uses, strict=True))
    return {name: [next(rows) for _ in question["pripady"]] for name, question in questions.items()}


def is_cited(label, cited):
    """Citace odstavce kryje i jeho pismeno a naopak."""
    act, place = label.split(" ")
    return any(act == other and (f"{place}/".startswith(f"{path}/") or f"{path}/".startswith(f"{place}/")) for other, path in cited)


def place(item):
    """Ustanoveni podminky po castech. Slouzi jen k napovede, u prvnich cteni se bere z textu."""
    if "ustanoveni" in item:
        return item["ustanoveni"].split(" ")[1].split("/")
    found = re.search(r"§\s*(\d+\w*)(?:\s+odst\.\s*(\d+))?(?:\s+písm\.\s*(\w+)\))?(?:\s+bod\s*(\d+))?", item["podminka"])
    return [f"{kind}_{value}" for kind, value in zip(("par", "odst", "pism", "bod"), found.groups()) if value] if found else []


def similar(item, topics):
    """Temata s nejblizsim ustanovenim, aspon ze stejneho odstavce. Zda podminka k nekteremu patri, rozhodne clovek."""
    wanted = place(item)

    def shared(other):
        return len([*takewhile(lambda pair: pair[0] == pair[1], zip(wanted, other))])
    common = {name: max(map(shared, places)) for name, places in topics.items()}
    best = max(common.values(), default=0)
    return [name for name, length in common.items() if length == best >= min(2, len(wanted)) > 0]


def answer_value(text):
    """Odpoved bez mezer mezi tisici a bez Kc. Jiny zapis stejne castky neni rozdil."""
    text = text.strip()
    if amount := re.fullmatch(r"(-?\d{1,3}(?:\s\d{3})+|-?\d+)(,\d+)?(?:\s*Kč)?", text):
        return re.sub(r"\s", "", amount[1]) + (amount[2] or "")
    return text


def findings(question, readings, assessment, computed):
    """Co v platnych ctenich jeste nikdo neposoudil, a posouzeni, ktera uz k nicemu nepatri."""
    current = fingerprint(question)
    valid = [reading for reading in readings if reading["otisk"] == current]
    unused = set(question["pravidla"]) - set().union(*(case.rules for case in computed))
    errors = [f"případy nepoužívají pravidlo {rule}" for rule in sorted(unused)]
    if not any(reading["model"].startswith(INDEPENDENT) for reading in valid):
        errors.append("chybí platné nezávislé čtení, doplňte ho volbou --cti")
    differences, provisions, conditions = defaultdict(set), defaultdict(set), {}
    for reading in valid:
        check_answer(reading, question)
        for case, result in zip(reading["pripady"], computed):
            if (answer := answer_value(case["odpoved"])) != result.value:
                differences[case["cislo"], answer].add(reading["beh"])
            for label in case.get("ustanoveni", []):
                if not is_cited(label, result.cited):
                    provisions[label].add(f"{reading['beh']}, případ {case['cislo']}")
        conditions |= {condition_id(item): (item, reading["beh"]) for item in reading["opomenuto"]}

    explained = {(item["pripad"], item["odpoved"]) for item in assessment["rozdily"]}
    for number, answer in sorted(set(differences) - explained):
        errors.append(f"případ {number}: model {computed[number - 1].value}, druhé čtení {answer} "
                      f"({', '.join(sorted(differences[number, answer]))}), chybí posouzení")
    errors += [f"případ {number}: rozdíl {answer} už neplatí" for number, answer in sorted(explained - set(differences))]

    explained = {item["ustanoveni"] for item in assessment["ustanoveni"]}
    for label in sorted(set(provisions) - explained):
        errors.append(f"ustanovení {label} podle čtení rozhodlo a výpočet ho necituje "
                      f"({'; '.join(sorted(provisions[label]))}), chybí posouzení")
    errors += [f"ustanovení {label}: posouzení už neplatí" for label in sorted(explained - set(provisions))]

    # Oznaceni ze zastaralych cteni smi v posouzeni zustat.
    texts = {condition_id(item): item for reading in readings for item in reading["opomenuto"]}
    assigned, topics = set(), defaultdict(list)
    for topic in assessment["podminky"]:
        for identifier in topic["cteni"]:
            if identifier not in texts or identifier in assigned:
                errors.append(f"podmínka {identifier} u „{topic['vec']}“ v žádném čtení není nebo už je posouzená jinde")
                continue
            assigned.add(identifier)
            topics[topic["vec"]].append(place(texts[identifier]))
    for identifier, (item, name) in conditions.items():
        if identifier not in assigned:
            near = ", ".join(f"„{topic}“" for topic in similar(item, topics))
            hint = f" Nejbližší téma: {near}." if near else ""
            label = f"[{item['ustanoveni']}] " if "ustanoveni" in item else ""
            errors.append(f"podmínka {identifier} ({name}) nemá posouzení: {label}{item['podminka']}{hint}")
    return errors


def overview(questions, readings, computed):
    """Srovnani behu podle posledniho platneho cteni kazde otazky a pripady, kde se rozchazeji."""
    current = {name: fingerprint(question) for name, question in questions.items()}
    latest, stale, versions = defaultdict(dict), defaultdict(int), defaultdict(set)
    for reading in readings:
        versions[reading["beh"]].add(reading.get("nastroj", "–"))
        if current.get(reading["otazka"]) == reading["otisk"]:
            latest[reading["beh"]][reading["otazka"]] = reading
        else:
            stale[reading["beh"]] += 1
    rows = [("běh", "nástroj", "otázek", "shoda", "sporných", "podmínek", "sekund", "zastaralých")]
    answers = defaultdict(lambda: defaultdict(list))
    for name in sorted(versions):
        cases = [(question, case) for question, reading in latest[name].items() for case in reading["pripady"]]
        agreed = sum(answer_value(case["odpoved"]) == computed[question][case["cislo"] - 1].value for question, case in cases)
        times = [reading["trvani"] for reading in latest[name].values() if "trvani" in reading]
        rows.append((name, ", ".join(sorted(versions[name])), f"{len(latest[name])}/{len(questions)}", f"{agreed}/{len(cases)}",
                     str(sum(case["jistota"] == "sporne" for _, case in cases)),
                     str(sum(len(reading["opomenuto"]) for reading in latest[name].values())),
                     f"{sum(times) / len(times):.0f}" if times else "–", str(stale[name])))
        for question, case in cases:
            answers[question, case["cislo"]][answer_value(case["odpoved"])].append(name)
    widths = [max(map(len, column)) for column in zip(*rows)]
    lines = ["  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip() for row in rows]
    split = []
    for (question, number), given in sorted(answers.items()):
        if len(given) > 1:
            split += [f"{question}, případ {number}", *(f"  {answer}  {', '.join(names)}" for answer, names in sorted(given.items()))]
    return "\n".join([*lines, "", "Čtení se rozcházejí:" if split else "Čtení se nikde nerozcházejí.", *split])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("otazky", nargs="*", help="názvy z validation/druhe-cteni/otazky, jinak všechny")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--cti", action="store_true", help="nechá model přečíst otázky, které v jeho posledním běhu chybějí")
    action.add_argument("--zadani", action="store_true", help="vypíše zadání pro druhého čtenáře a nic nespustí")
    action.add_argument("--vypocet", action="store_true", help="vypíše případy s výsledkem modelu, pro autora otázky")
    action.add_argument("--pokryti", action="store_true", help="vypíše pravidla s podmínkou, na která se žádná otázka neptá")
    action.add_argument("--prehled", action="store_true", help="srovná běhy mezi sebou a s modelem")
    parser.add_argument("--znovu", action="store_true", help="s --cti začne nový běh a přečte všechno znovu")
    parser.add_argument("--model", default=MODEL,
                        help=f"gemini-… přes Antigravity CLI, gpt-… přes Codex CLI, claude-… přes Claude Code, jinak {MODEL}")
    parser.add_argument("--effort", default=EFFORT, help=f"důkladnost druhého modelu, jinak {EFFORT}")
    parser.add_argument("--soubezne", type=int, default=4, help="počet souběžných čtení")
    args = parser.parse_args()
    questions = load_questions()
    if unknown := set(args.otazky) - set(questions):
        parser.error(f"neznámé otázky: {', '.join(sorted(unknown))}")
    selected = {name: question for name, question in questions.items() if not args.otazky or name in args.otazky}
    if args.zadani:
        print("\n\n".join(map(assignment, selected.values())))
        return 0
    if args.pokryti:
        missing = uncovered(questions, load_skipped())
        print("\n".join([*missing, f"Nálezů {len(missing)}."]))
        return 1 if missing else 0
    if args.vypocet:
        for name, results in model_answers(selected).items():
            print(f"{name}: {selected[name]['odpovedi']}")
            for number, (case, result) in enumerate(zip(selected[name]["pripady"], results), 1):
                print(f"  {number}. {case['zadani']} → {result.value}")
            unused = set(selected[name]["pravidla"]) - set().union(*(result.rules for result in results))
            print("".join(f"  případy nepoužívají pravidlo {rule}\n" for rule in sorted(unused)), end="")
        return 0
    left = 0
    if args.cti:
        run = run_name(args.model, args.effort, args.znovu)
        waiting = pending(selected, load_readings(), run)
        print(f"{run}: k přečtení {len(waiting)} z {len(selected)} otázek", flush=True)
        left = read_all(waiting, run, args.soubezne) if waiting else 0
    readings, assessments = load_readings(), load_assessments()
    if orphans := set(assessments) - set(questions):
        raise ValueError(f"Posouzení bez otázky: {', '.join(sorted(orphans))}")
    computed = model_answers(selected)
    if args.prehled:
        print(overview(selected, [r for r in readings if r["otazka"] in selected or not args.otazky], computed))
        return 0
    missing = [] if args.otazky else uncovered(questions, load_skipped())
    print("".join(f"{error}\n" for error in missing), end="")
    total = len(missing)
    for name, question in selected.items():
        own = [reading for reading in readings if reading["otazka"] == name]
        for error in findings(question, own, assessments.get(name) or {kind: [] for kind in ASSESSMENT}, computed[name]):
            total += 1
            print(f"{name}: {error}")
    runs = {reading["beh"] for reading in readings if reading["otazka"] in selected}
    cases = sum(len(question["pripady"]) for question in selected.values())
    print(f"Otázek {len(selected)}, případů {cases}, běhů {len(runs)}, nevyřízených nálezů {total}.")
    if left:
        print(f"Nepřečtených otázek zbývá {left}. Naváže na ně stejný příkaz bez --znovu.")
    return 1 if total or left else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
