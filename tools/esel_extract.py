#!/usr/bin/env python3
"""Spoji uzly zneni (003) s obsahem fragmentu (004) podle fragment-id."""

import argparse
import gzip
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from source_batch import output_directory


class JsonStream:
    """Cte obalku exportu po znacich a jednotlive JSON hodnoty standardnim dekoderem."""

    def __init__(self, stream):
        self.stream = stream
        self.buffer = ""
        self.pos = 0
        self.decoder = json.JSONDecoder()

    def fill(self):
        chunk = self.stream.read(65536)
        self.buffer = self.buffer[self.pos:] + chunk
        self.pos = 0
        return bool(chunk)

    def peek(self):
        while True:
            while self.pos < len(self.buffer):
                c = self.buffer[self.pos]
                if c not in " \n\t\r":
                    return c
                self.pos += 1
            if not self.fill():
                return ""

    def take(self, expected):
        if self.peek() != expected:
            raise ValueError(f"Ocekavan znak {expected!r}")
        self.pos += 1

    def value(self):
        self.peek()
        while True:
            try:
                value, end = self.decoder.raw_decode(self.buffer, self.pos)
            except json.JSONDecodeError:
                if self.fill():
                    continue
                raise
            if type(value) in (int, float):
                suffix = self.buffer[end:]
                # Dekoder muze prijmout 1 pred dosud neuplnym desetinnym mistem nebo exponentem.
                if suffix in ("", ".", "e", "E", "e+", "E+", "e-", "E-"):
                    consumed = end - self.pos
                    if self.fill():
                        continue
                    end = consumed
            self.pos = end
            return value


def items(path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        src = JsonStream(file)
        src.take("{")
        found = False
        while src.peek() != "}":
            key = src.value()
            if not isinstance(key, str):
                raise ValueError("Klic obalky musi byt retezec")
            src.take(":")
            if key == "položky":
                if found:
                    raise ValueError("Duplicitni seznam polozek")
                found = True
                src.take("[")
                if src.peek() != "]":
                    while True:
                        item = src.value()
                        if not isinstance(item, dict):
                            raise ValueError("Polozka musi byt objekt")
                        yield item
                        if src.peek() == "]":
                            break
                        src.take(",")
                src.take("]")
            else:
                src.value()
            if src.peek() == "}":
                break
            src.take(",")
            if src.peek() == "}":
                raise ValueError("Nadbytecna carka v obalce")
        src.take("}")
        if not found or src.peek():
            raise ValueError("Chybi seznam polozek nebo za exportem nasleduji dalsi data")


def plain(text):
    """Text fragmentu bez znacek a mezer, pro porovnani dvou kopii tehoz zneni."""
    return "".join(re.sub(r"<[^>]+>", "", text or "").split())


def extract(bulk, target, acts, requested, expected_counts=None, history=None):
    # Export muze totez zneni vest ve dvou dokumentech. Uzly proto drzime po dokumentech a kopie porovname.
    copies = defaultdict(list)
    needed = set()
    nodes = Counter()
    seen = set()
    for it in items(bulk / "003PravniAktZneniFragment.json.gz"):
        iri = it["iri"]
        parts = iri.split("/", 7)
        if len(parts) < 7 or parts[:2] != ["esel-esb:eli", "cz"]:
            continue
        act = "/".join(parts[2:5])
        if act not in acts:
            continue
        version = parts[5]
        document = it.get("znění-dokument-id")
        nodes[act, version, document] += 1
        historical = history and act == history["act"] and history["from"] <= version <= history["through"]
        if requested and (act, version) not in requested and not historical:
            continue
        fid = it["právní-akt-fragment"]["fragment-id"]
        if not isinstance(fid, int) or not it.get("znění-fragment-eli") or (iri, document) in seen:
            raise ValueError(f"Neuplny nebo duplicitni uzel {iri}")
        seen.add((iri, document))
        needed.add(fid)
        copies[(act, version, document)].append({
            "act": act,
            "version": version,
            "eli": it.get("znění-fragment-eli"),
            "parent": (it.get("znění-fragment-předek") or {}).get("iri"),
            "hier": it.get("znění-fragment-hierarchie"),
            "hierHex": it.get("znění-fragment-hierarchie-hex"),
            "citation": it.get("znění-fragment-citace-text"),
            "label": it.get("znění-fragment-označení-uzlu-text"),
            "effective": it.get("znění-fragment-odlišná-účinnost"),
            "fragmentId": fid,
            "refs": [
                {
                    "target": [t.get("iri") for t in (r.get("znění-fragment-cíl") or [])] if isinstance(r, dict) else r,
                }
                for r in (it.get("právní-akt-odkaz") or [])
            ],
        })

    # Ze dvou kopii plati ta s nizsim cislem dokumentu. Pocet uzlu zneni je pocet uzlu teto kopie.
    documents = defaultdict(list)
    for act, version, document in nodes:
        documents[act, version].append(document)
    chosen = {key: min(group, key=lambda d: (d is None, d)) for key, group in documents.items()}
    counts = Counter({key: nodes[(*key, document)] for key, document in chosen.items()})
    rows = {key: copies[(*key, document)] for key, document in chosen.items() if (*key, document) in copies}

    missing = requested - rows.keys()
    absent = acts - {act for act, _ in rows}
    if missing or absent:
        raise ValueError(f"Chybejici akty nebo zneni: {sorted(absent)} {sorted(missing)}")

    changed = [f"{act} {version} ma {counts[act, version]} misto {n}" for (act, version), n in (expected_counts or {}).items()
               if counts[act, version] != n]
    if changed:
        raise ValueError(f"Pocty fragmentu neodpovidaji manifestu: {', '.join(changed)}")

    texts = {}
    for it in items(bulk / "004PravniAktFragment.json.gz"):
        fid = it["fragment-id"]
        if fid in needed:
            if fid in texts or not it["cis-esb-typ-fragmentu-položka"]:
                raise ValueError(f"Neplatny nebo duplicitni fragment {fid}")
            texts[fid] = (it["fragment-text"], it["cis-esb-typ-fragmentu-položka"],
                          it.get("cvs-definice-termínu") or [])
    unresolved = needed - texts.keys()
    if unresolved:
        raise ValueError(f"Chybi {len(unresolved)} fragmentu, napr. {min(unresolved)}")

    def fragment(row):
        return (plain(texts[row["fragmentId"]][0]), *texts[row["fragmentId"]][1:])

    def content(group):
        return {row["eli"]: fragment(row) for row in group}

    def sequence(group):
        """Texty v poradi hierarchie. Kopie smi tentyz fragment vest pod jinym oznacenim uzlu."""
        return [fragment(row) for row in sorted(group, key=lambda r: r["hierHex"] or "")]
    for (act, version), group in rows.items():
        for document in documents[act, version]:
            copy = copies[(act, version, document)]
            if content(copy) != content(group) and sequence(copy) != sequence(group):
                raise ValueError(f"Kopie zneni {act} {version} se lisi textem")

    with output_directory(target) as stage:
        for (act, version), group in rows.items():
            name = act.replace("/", "-") + "_" + version + ".jsonl"
            with (stage / name).open("w", encoding="utf-8") as f:
                for row in sorted(group, key=lambda r: r["hierHex"] or ""):
                    row["text"], row["type"], row["terms"] = texts[row["fragmentId"]]
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
        versions = [{"act": a, "version": v, "fragments": c} for (a, v), c in sorted(counts.items())]
        (stage / "versions.json").write_text(json.dumps(versions, indent=1), encoding="utf-8")
    print(f"Overeno {len(rows)} zneni, {sum(len(group) for group in rows.values())} uzlu a {len(texts)} fragmentu.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bulk", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="adresar vyhrazeny extrakci")
    parser.add_argument("--act", action="append", required=True)
    parser.add_argument("--versions", default="", help="data pozadovana pro kazdy vybrany akt")
    args = parser.parse_args()
    acts = set(args.act)
    requested = {(act, v) for act in acts for v in args.versions.split(",") if v}
    extract(args.bulk, args.out, acts, requested)


if __name__ == "__main__":
    main()
