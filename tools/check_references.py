#!/usr/bin/env python3
"""Overi odkazy mezi ustanovenimi ve vsech znenich, ktera model pouziva.

Hleda ctyri veci: odkaz, jehoz cil v tomtez zneni chybi, odkaz citovaneho pravidla na ustanoveni, ktere model
necituje, citaci, jejiz text se po precislovani presunul jinam, a citovane misto s jinym obsahem.
Vysvetlene nalezy eviduje `validation/odkazy.json`. Novy, zmeneny i zanikly nalez je chyba.
"""

from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
import json
import re
import subprocess
from typing import NamedTuple, Optional

from check_quotes import normalized, provision
from law_references import LEVELS, location, references
from model_cli import ROOT, law_quotes, run_lake
from source_batch import act_versions, manifest

REGISTER = ROOT / "validation" / "odkazy.json"
SECTIONS = {"bezCile": "Odkaz bez cile", "necitovane": "Pravidlo odkazuje na necitovane ustanoveni",
            "presunute": "Citovany text se presunul", "zmenene": "Citovane misto ma jiny obsah"}
KEYS = ("predpis", "misto", "cil", "deklarace", "od", "do")
# Podil spolecnych slov, od ktereho jde o tentyz text a pod kterym uz misto upravuje neco jineho.
MOVED, CHANGED = 0.75, 0.5
REPEAL = re.compile(r"Zrušuj[eí] se:")
HEADING = re.compile(r"§ (\w+)")
LETTER = re.compile(r"([a-z]{1,2})\) ")


class Law(NamedTuple):
    """Zneni jednoho predpisu podle data. V kazdem text podle cesty ustanoveni a tato cesta podle cesty v e-Sbirce."""
    versions: list
    nodes: list
    paths: list


class Link(NamedTuple):
    """Jeden cil odkazu a poradi zneni, ve kterych text s odkazem plati."""
    act: str
    place: str
    versions: tuple
    target_act: str
    target: tuple


class Finding(NamedTuple):
    section: str
    predpis: str
    misto: str
    cil: Optional[str]
    deklarace: Optional[str]
    od: Optional[str]
    do: Optional[str]


def provision_paths(rows):
    """Cesty ustanoveni. Uzel, ktery export vede bez oznaceni, zaradi podle textu.

    Tak je ulozene pismeno i) v § 72g zakona c. 187/2006 Sb. nebo cely § 38ldaa zakona c. 586/1992 Sb.
    """
    paths, adrift = {}, {}
    for path, text in rows:
        parent, _, last = path.rpartition("/")
        heading, letter = HEADING.fullmatch(text), LETTER.match(text)
        if last.startswith("frag_") and heading and "/par_" not in path:
            adrift[parent] = f"norma/par_{heading[1]}"
            paths[path] = adrift[parent]
        elif last.startswith("frag_") and letter and "/par_" in path:
            paths[path] = f"{provision(parent)}/pism_{letter[1]}"
        elif last.startswith(("par_", "cast_", "hlava_", "dil_", "oddil_")):
            adrift.pop(parent, None)
            paths[path] = provision(path)
        else:
            loose = next((p for p in adrift if path.startswith(p + "/") and "/par_" not in path), None)
            paths[path] = adrift[loose] + path[len(loose):] if loose else provision(path)
    if len(set(paths.values())) < len(paths):
        raise ValueError("Dva uzly maji stejnou cestu ustanoveni")
    return paths


def load_law(act, versions, directory=ROOT / "sources" / "esbirka"):
    law = Law(list(versions), [], [])
    for version in versions:
        with (directory / act / f"{version}.jsonl").open(encoding="utf-8") as file:
            rows = [(row["path"], _shared(row["text"])) for row in map(json.loads, file)]
        paths = provision_paths(rows)
        law.paths.append(paths)
        law.nodes.append({paths[path]: text for path, text in rows})
    return law


def load_laws():
    """Roky s ucinnymi znenimi a vsechny predpisy z manifestu, ktere k nim patri."""
    years = act_versions(manifest())
    return years, {act: load_law(act, sorted(set().union(*by_year.values()))) for act, by_year in years.items()}


@lru_cache(None)
def _shared(text):
    return normalized(text)


def label(address):
    names = ("§ {}", "odst. {}", "písm. {})", "bod {}")
    return " ".join(name.format(value) for name, value in zip(names, address) if value)


def place_name(path):
    outside = re.search(r"(priloha|cl)_(\d+)", path)
    return (label(location(path)) if "/par_" in path else
            f"{'příloha č.' if outside[1] == 'priloha' else 'čl.'} {outside[2]}" if outside else "mimo paragraf")


def act_name(act):
    _, year, number = act.split("-")
    return f"{number}/{year} Sb."


def ancestors(address):
    return [address[:i] + (None,) * (len(LEVELS) - i) for i in range(1, len(LEVELS) + 1)]


def runs(indexes):
    """Souvisle useky serazenych poradi zneni."""
    result = []
    for index in sorted(indexes):
        if result and result[-1][1] == index - 1:
            result[-1][1] = index
        else:
            result.append([index, index])
    return result


def overlapping(law, versions, other):
    """Zneni jineho predpisu ucinna nekdy v dobe, kdy plati dana zneni."""
    found = set()
    for index in versions:
        first = bisect_right(other.versions, law.versions[index]) - 1
        end = law.versions[index + 1] if index + 1 < len(law.versions) else "9999"
        found.update(i for i in range(max(first, 0), len(other.versions)) if other.versions[i] < end)
    return found


def read_references(laws):
    """Odkazy z textu norem a priloh. Vrati cile k overeni, pocty podle druhu a necitelne tvary."""
    links, counts, unread = [], Counter(), []
    for act, law in laws.items():
        occurrences = defaultdict(list)
        for index, nodes in enumerate(law.nodes):
            for path, text in nodes.items():
                if path.startswith(("norma", "prilohy")) and not HEADING.fullmatch(text):
                    occurrences[path, text].append(index)
        repealing = {location(path)[0] for path, text in occurrences if REPEAL.fullmatch(text)}
        for (path, text), versions in occurrences.items():
            here = location(path)
            for r in references(text, here):
                # Bod nebo odstavec bez paragrafu patri v priloze k jejimu vlastnimu cleneni.
                if here[0] is None and (not r.targets or r.targets[0].first[0] is None):
                    counts["annex"] += 1
                elif r.kind == "unread":
                    unread.append(f"{act_name(act)} {place_name(path)}: {text[max(0, r.start - 60):r.end + 40]}")
                elif here[0] in repealing and here[-1]:
                    counts["repeal"] += 1
                elif r.kind == "same" or r.kind == "act" and r.act in laws:
                    counts["checked"] += 1
                    links += [Link(act, place_name(path), tuple(versions), r.act or act, address)
                              for target in r.targets for address in target if address]
                else:
                    counts["foreign" if r.kind == "act" else r.kind] += 1
    return links, counts, unread


def orphan_findings(laws, links):
    """Existenci cilu v osnove kazdeho zneni rozhodne Lean."""
    acts = {act: {"outline": [], "references": []} for act in laws}
    for act, law in laws.items():
        outline = defaultdict(set)
        for index, nodes in enumerate(law.nodes):
            for path in nodes:
                if path.startswith("norma"):
                    for address in ancestors(location(path)):
                        outline[address].add(index)
        acts[act]["outline"] = [[label(a), *run] for a, versions in outline.items() if a[0] for run in runs(versions)]
    required = {}
    for link in links:
        versions = (link.versions if link.act == link.target_act
                    else overlapping(laws[link.act], link.versions, laws[link.target_act]))
        required[link] = set(versions)
        acts[link.target_act]["references"] += [[label(link.target), *run] for run in runs(versions)]
    for act in acts.values():
        act["references"] = sorted(map(list, set(map(tuple, act["references"]))))
    result = run_lake("-q", "exe", "lawReferences", input=json.dumps(acts), text=True, encoding="utf-8",
                      stdout=subprocess.PIPE, check=True)
    missing = {(act, target, index) for act, found in json.loads(result.stdout).items() for target, index in found}
    found = defaultdict(set)
    for link, versions in required.items():
        found[link[:2] + link[3:5]].update(
            index for index in versions if (link.target_act, label(link.target), index) in missing)
    return [finding for (act, place, target_act, target), versions in found.items()
            for finding in spans("bezCile", laws[target_act], act, place, target_act, target, versions)]


def spans(section, dated, act, place, target_act, target, versions):
    """Usek od prvniho nebo do posledniho sledovaneho zneni hranici neuvadi."""
    suffix = "" if act == target_act else " zákona č. " + act_name(target_act)
    for first, last in runs(versions):
        yield Finding(section, act_name(act), place, label(target) + suffix, None,
                      dated.versions[first] if first else None,
                      dated.versions[last] if last + 1 < len(dated.versions) else None)


class Citation(NamedTuple):
    quote: dict
    act: str
    path: str
    versions: frozenset


def applicable_citations(laws, years, quotes):
    """Ke kazde citaci zneni, ve kterych plati jeji rok, ucinnost i text."""
    result = []
    for quote in quotes:
        act, _, date = quote["source"].partition("_")
        if act not in laws:
            continue
        law = laws[act]
        path = law.paths[law.versions.index(date)][quote["path"]]
        text = law.nodes[law.versions.index(date)][path]
        active = {v for year, versions in years[act].items() if quote["year"] in (None, year) for v in versions}
        result.append(Citation(quote, act, path, frozenset(
            i for i, v in enumerate(law.versions) if v in active and (not quote["since"] or quote["since"] <= v)
            and (not quote["until"] or v <= quote["until"]) and law.nodes[i].get(path) == text)))
    return result


def expand(target, siblings):
    """Existujici cile odkazu. Rozsah vcetne vlozenych ustanoveni v poradi, v jakem stoji v predpisu."""
    last = target.last or target.first
    level = max(i for i, value in enumerate(last) if value)
    known = siblings.get((level, last[:level]), [])
    if target.first not in known or last not in known:
        return [address for address in (target.first, last) if address in known]
    return known[known.index(target.first):known.index(last) + 1]


def uncited_findings(laws, citations):
    """Odkazy v citovanem useku pravidla, jejichz cil v tomtez zneni zadna citace nema."""
    cited = defaultdict(set)
    for c in citations:
        for index in c.versions:
            cited[c.act, index].update(ancestors(location(c.path)))

    @lru_cache(None)
    def siblings(act, index):
        groups = defaultdict(dict)
        for path in laws[act].nodes[index]:
            if path.startswith("norma/par_"):
                for level, address in enumerate(ancestors(location(path))):
                    if address[level]:
                        groups[level, address[:level]].setdefault(address)
        return {key: list(group) for key, group in groups.items()}

    found = defaultdict(set)
    for c in citations:
        if c.quote["kind"] != "rule" or not c.versions:
            continue
        law = laws[c.act]
        text = law.nodes[min(c.versions)][c.path]
        start = text.index(normalized(c.quote["text"]))
        end = start + len(normalized(c.quote["text"]))
        for r in references(text, location(c.path)):
            act = c.act if r.kind == "same" else r.act
            if (r.kind not in ("same", "act") or act not in laws or r.targets[0].first[0] is None
                    or r.end <= start or end <= r.start):
                continue
            for index in c.versions:
                for i in {index} if act == c.act else overlapping(law, {index}, laws[act]):
                    for address in (a for target in r.targets for a in expand(target, siblings(act, i))):
                        if address not in cited[act, i]:
                            found[c.act, place_name(c.path), act, address].add(index)
    return [finding for (act, place, target_act, target), versions in found.items()
            for finding in spans("necitovane", laws[act], act, place, target_act, target, versions)]


@lru_cache(None)
def words(text):
    """Slova bez oznaceni odstavce na zacatku a bez kratkych spojek a predlozek."""
    return frozenset(w for w in re.findall(r"\w+", re.sub(r"^\(?\w+[.)] ", "", text).lower()) if len(w) > 2)


def similarity(a, b):
    a, b = words(a), words(b)
    return len(a & b) / max(1, len(a | b))


def renumbering_findings(laws, citations):
    """Porovna citovane misto se sousednim znenim v obou smerech casu.

    Kdyz se text presunul a tataz deklarace jeho nove misto necituje, mohla citace zustat u stareho cisla.
    Kdyz se nepresunul, ale na stejnem miste stoji neco jineho, jde o zmenu, kterou musi nekdo posoudit.
    """
    cited, rules = defaultdict(set), defaultdict(set)
    for c in citations:
        for name in c.quote["ids"]:
            for index in c.versions:
                cited[name, c.act, index].add(c.path)
                if c.quote["kind"] == "rule":
                    rules[c.act, c.path, index].add(name)
    moved, changed = defaultdict(set), set()
    for (act, path, index), names in rules.items():
        law = laws[act]
        text = law.nodes[index][path]
        if len(words(text)) < 4:
            continue
        for other in (index - 1, index + 1):
            if not 0 <= other < len(law.versions) or law.nodes[other].get(path) == text:
                continue
            nodes = law.nodes[other]
            kept = similarity(text, nodes[path]) if path in nodes else 0
            best, place = max((similarity(text, t), p) for p, t in nodes.items() if p.startswith("norma"))
            period = law.versions[index], law.versions[other]
            if best == 1 and kept < 1 or best >= MOVED > kept:
                if location(place) != location(path):
                    lost = {n for n in names if place not in cited.get((n, act, other), ())}
                    moved[act, location(path), location(place), period].update(lost)
            elif path in nodes and kept < CHANGED and index < other and names & rules.get((act, path, other), set()):
                changed.add((act, location(path), period))
    return ([Finding("presunute", act_name(act), label(a), label(b), name, *period)
             for (act, a, b, period), names in moved.items() for name in names]
            + [Finding("zmenene", act_name(act), label(a), None, None, *period) for act, a, period in changed])


def registered(data):
    """Rozlozi evidenci na jednotlive nalezy s duvodem."""
    found, errors = {}, []
    if set(data) != set(SECTIONS):
        errors.append(f"Evidence ma mit oddily {', '.join(SECTIONS)}")
    for section, entries in data.items():
        for entry in entries:
            lists = {k: v if isinstance(v, list) else [v] for k, v in entry.items() if k != "duvod"}
            multiple = [k for k, v in lists.items() if len(v) != 1]
            if set(lists) - set(KEYS) or len(multiple) > 1 or not entry.get("duvod", "").strip():
                errors.append(f"Neplatny zaznam evidence: {json.dumps(entry, ensure_ascii=False)}")
                continue
            single = {k: v[0] for k, v in lists.items() if k not in multiple}
            for value in lists[multiple[0]] if multiple else [None]:
                values = {**dict.fromkeys(KEYS), **single, **({multiple[0]: value} if multiple else {})}
                finding = Finding(section, **values)
                if finding in found:
                    errors.append(f"Nalez je v evidenci dvakrat: {describe(finding)}")
                found[finding] = entry["duvod"]
    return found, errors


def describe(finding):
    values = {k: v for k, v in finding._asdict().items() if v and k != "section"}
    return f"{SECTIONS.get(finding.section, finding.section)}: {json.dumps(values, ensure_ascii=False)}"


def compare(findings, known):
    actual = set(findings)
    return ([f"Bez duvodu v evidenci. {describe(f)}" for f in sorted(actual - set(known), key=str)]
            + [f"Uz neplati, z evidence odstrante. {describe(f)}" for f in sorted(set(known) - actual, key=str)])


def collect(laws, years, quotes):
    links, counts, unread = read_references(laws)
    citations = applicable_citations(laws, years, quotes)
    findings = (orphan_findings(laws, links) + uncited_findings(laws, citations)
                + renumbering_findings(laws, citations))
    return findings, counts, unread


def main():
    years, laws = load_laws()
    findings, counts, unread = collect(laws, years, law_quotes()["quotes"])
    known, errors = registered(json.loads(REGISTER.read_text(encoding="utf-8")))
    errors += [f"Necitelny odkaz. {text}" for text in unread] + compare(findings, known)
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Overeno {counts['checked']} odkazu mezi ustanovenimi {len(laws)} predpisu.")
    print(f"Bez overeni cile: {counts['foreign'] + counts['other']} do predpisu mimo podklady, "
          f"{counts['article']} na clanky a prilohy, {counts['annex']} uvnitr priloh, {counts['repeal']} ve zrusovacich "
          f"ustanovenich, {counts['dated']} na jine zneni, {counts['prose']} bez cisla.")
    totals = Counter(f.section for f in set(findings))
    print(f"Vysvetlene nalezy: {totals['bezCile']} odkazu bez cile, {totals['necitovane']} na necitovana ustanoveni, "
          f"{totals['presunute']} presunutych textu, {totals['zmenene']} zmenenych mist.")


if __name__ == "__main__":
    main()
