#!/usr/bin/env python3
"""Overi, ze ustanoveni, ktera model necituje, nekdo posoudil.

Hleda paragrafy, ktere necituje zadna deklarace, a od roku 2026 i nova nebo zmenena mista citovanych paragrafu.
Posouzeni s duvodem eviduje `validation/ustanoveni.json`. Neposouzene ustanoveni i zanikly zaznam je chyba.
"""

from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
import json
import re
from typing import NamedTuple

from check_references import HEADING, act_name, applicable_citations, load_laws, place_name
from law_references import location, references
from model_cli import ROOT, law_quotes

REGISTER = ROOT / "validation" / "ustanoveni.json"
BOUNDARIES = ROOT / "doc" / "hranice-modelu.md"
SINCE = "2026-01-01"
STATES = {"mimo": "mimo model", "vstup": "posuzuje uživatel", "omezeni": "v hranicích modelu", "postup": "bez vlivu na částku"}
# Oznaceni na zacatku a interpunkce se spojkou na konci. Text, ktery se jinak nelisi, neni novy.
FRAME = re.compile(r"^(?:\(\w+\)|\w+[.)]) |[.,;]*(?: (?:a|nebo|anebo))?$")


class Section(NamedTuple):
    """Necitovany paragraf a zacatek jeho posledniho zneni."""
    predpis: str
    paragraf: str
    text: str


class Change(NamedTuple):
    """Misto citovaneho paragrafu, ktere se v danem zneni objevilo nebo zmenilo."""
    predpis: str
    od: str
    misto: str
    text: str


@cache
def paragraph(path):
    return location(path)[0] if path.startswith("norma") else None


def is_heading(path, nodes):
    """Oznaceni paragrafu nebo jeho nadpis, po kterem v temze paragrafu nasleduje vlastni text."""
    parent, _, last = path.rpartition("/")
    if HEADING.fullmatch(nodes[path]):
        return True
    if not last.startswith("frag_") or not parent.rpartition("/")[2].startswith("par_"):
        return False
    rest = [p for p in nodes if p.startswith(parent + "/")]
    return path == rest[0] and any("/" not in p[len(parent) + 1:] and p[len(parent) + 1:].startswith(("odst_", "frag_"))
                                   for p in rest[1:])


def uncited_sections(laws, citations, selected):
    """Paragrafy vsech zneni krome vybranych predpisu, ktere necituje zadna deklarace."""
    cited = {(c.act, paragraph(c.path)) for c in citations}
    found = []
    for act, law in laws.items():
        if act_name(act) in selected:
            continue
        latest = defaultdict(list)
        for nodes in law.nodes:
            current = defaultdict(list)
            for path, text in nodes.items():
                if number := paragraph(path):
                    current[number].append(text)
            latest.update(current)
        found += [Section(act_name(act), f"§ {number}", " ".join(t for t in texts if not HEADING.fullmatch(t))[:200])
                  for number, texts in latest.items() if (act, number) not in cited]
    return found


def new_provisions(laws, citations, since=SINCE):
    """Nova a zmenena mista citovanych paragrafu bez citace. Presunuty text se za zmenu nepocita."""
    cited = defaultdict(set)
    for c in citations:
        for index in c.versions:
            cited[c.act, index].add(c.path)
    found = defaultdict(list)
    for act, law in laws.items():
        known = {paragraph(c.path) for c in citations if c.act == act} - {None}
        for index in range(1, len(law.versions)):
            if law.versions[index] < since:
                continue
            before, after = law.nodes[index - 1], law.nodes[index]
            earlier = defaultdict(set)
            for path, text in before.items():
                earlier[paragraph(path)].add(FRAME.sub("", text))
            for path, text in after.items():
                number = paragraph(path)
                if (number in known and path not in cited[act, index] and FRAME.sub("", text) not in earlier[number]
                        and not is_heading(path, after)):
                    found[act_name(act), law.versions[index], place_name(path)].append(text)
    return [Change(*key, " ".join(texts)) for key, texts in found.items()]


def fingerprint(texts):
    """Otisk posouzeneho textu. Kdyz se tehoz dne ucinnosti zmeni, je potreba nove posouzeni."""
    return sha256("\n".join(texts).encode()).hexdigest()[:8]


def mentioned(document, laws):
    """Paragrafy zminene v kazdem oddilu dokumentace vcetne vnitrku rozsahu, s predpisem nebo bez nej."""
    order = {act: list(dict.fromkeys(paragraph(p) for nodes in reversed(law.nodes) for p in nodes if paragraph(p)))
             for act, law in laws.items()}
    result = {}
    for part in re.split(r"(?m)^#+ ", document)[1:]:
        heading, _, text = part.partition("\n")
        found = result[heading] = set()
        for r in references(" ".join(text.split()), (None,) * 4):
            for target in r.targets:
                first, last = target.first[0], (target.last or target.first)[0]
                if first is None:
                    continue
                for act, numbers in order.items():
                    if r.act in (None, act) and first in numbers and last in numbers:
                        found.update((act_name(act), f"§ {n}") for n in numbers[numbers.index(first):numbers.index(last) + 1])
    return result


def boundary_errors(entry, numbers, boundaries):
    """Oddil hranic modelu, na ktery se zaznam odvolava, musi existovat a zminit kazdy jeho paragraf."""
    heading = entry["hranice"]
    if heading not in boundaries:
        return [f"Oddil „{heading}“ v hranicich modelu neni"]
    return [f"Oddil „{heading}“ v hranicich modelu nezminuje {n} zakona c. {entry['predpis']}"
            for n in dict.fromkeys(numbers) if (entry["predpis"], n) not in boundaries[heading]]


def compare_sections(entries, sections, boundaries):
    actual = {(s.predpis, s.paragraf): s for s in sections}
    errors, seen = [], set()
    for entry in entries:
        state = entry.get("stav")
        if state not in STATES or not entry.get("duvod", "").strip() or (state == "omezeni") != ("hranice" in entry):
            errors.append(f"Neplatny zaznam evidence: {json.dumps(entry, ensure_ascii=False)[:200]}")
            continue
        for number in entry["ustanoveni"]:
            key = entry["predpis"], number
            if key in seen:
                errors.append(f"Ustanoveni je v evidenci dvakrat: {number} zakona c. {key[0]}")
            elif key not in actual:
                errors.append(f"Uz neplati, z evidence odstrante: {number} zakona c. {key[0]} model cituje, nebo v podkladech neni")
            seen.add(key)
        if "hranice" in entry:
            errors += boundary_errors(entry, entry["ustanoveni"], boundaries)
    return errors + [f"Neposouzene ustanoveni {s.paragraf} zakona c. {s.predpis}: {s.text}"
                     for key, s in actual.items() if key not in seen]


def compare_changes(entries, changes, boundaries):
    actual = {change[:3]: change.text for change in changes}
    errors, seen = [], set()
    for entry in entries:
        keys = [(entry["predpis"], entry["od"], place) for place in entry["misto"]]
        name = f"{', '.join(entry['misto'])} zakona c. {entry['predpis']} od {entry['od']}"
        if not entry.get("duvod", "").strip():
            errors.append(f"Zmena bez duvodu: {name}")
        errors += [f"Zmena je v evidenci dvakrat: {k[2]} zakona c. {k[0]} od {k[1]}" for k in keys if k in seen]
        seen.update(keys)
        if missing := [k[2] for k in keys if k not in actual]:
            errors.append(f"Uz neplati, z evidence odstrante: {', '.join(missing)} zakona c. {entry['predpis']} od {entry['od']}")
        elif entry.get("otisk") != (current := fingerprint(actual[k] for k in keys)):
            errors.append(f"Posouzeny text se zmenil. Posudte ho znovu a zapiste otisk {current}: {name}")
        if "hranice" in entry:
            errors += boundary_errors(entry, (" ".join(place.split()[:2]) for place in entry["misto"]), boundaries)
    return errors + [f"Neposouzena zmena {place} zakona c. {act} od {since}, otisk {fingerprint([text])}: {text[:300]}"
                     for (act, since, place), text in actual.items() if (act, since, place) not in seen]


def selected_acts(entries, laws):
    names = [act for entry in entries for act in entry["predpis"]]
    known = {act_name(act) for act in laws}
    return set(names), ([f"Predpis je mezi vybranymi dvakrat: {n}" for n, count in Counter(names).items() if count > 1]
                        + [f"Vybrany predpis v podkladech neni: {n}" for n in names if n not in known]
                        + [f"Vyber bez duvodu: {', '.join(e['predpis'])}" for e in entries if not e.get("duvod", "").strip()])


def main():
    years, laws = load_laws()
    citations = applicable_citations(laws, years, law_quotes()["quotes"])
    register = json.loads(REGISTER.read_text(encoding="utf-8"))
    selected, errors = selected_acts(register["vybrane"], laws)
    changes = new_provisions(laws, citations)
    boundaries = mentioned(BOUNDARIES.read_text(encoding="utf-8"), laws)
    errors += compare_sections(register["paragrafy"], uncited_sections(laws, citations, selected), boundaries)
    errors += compare_changes(register["zmeny"], changes, boundaries)
    if errors:
        raise SystemExit("\n".join(errors))
    counts = Counter()
    for entry in register["paragrafy"]:
        counts[entry["stav"]] += len(entry["ustanoveni"])
    print(f"Posouzeno {counts.total()} necitovanych paragrafu {len(laws) - len(selected)} predpisu: "
          + ", ".join(f"{counts[state]} {name}" for state, name in STATES.items()) + ".")
    print(f"Posouzeno {len(changes)} necitovanych zmen citovanych paragrafu od {SINCE}.")
    print(f"Z dalsich {len(selected)} predpisu model pouziva jen vybrana ustanoveni.")


if __name__ == "__main__":
    main()
