#!/usr/bin/env python3
"""Obnovi presne vydani exportu, vytvori z nej pozadovana zneni a hlida jejich otisky.

fetch   stahne a overi exporty vydani z manifestu
build   z overenych exportu vytvori prilozene texty
record  zapise SHA-256 prilozenych textu do manifestu
verify  overi prilozene texty proti otiskum v manifestu
"""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from esel_extract import extract, items
from law_text import BONUS_INDEX, convert, write_history
from source_batch import MANIFEST, manifest, output_directory, period_versions, version_key, write_manifest


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(4 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def matches(path, entry):
    return path.is_file() and path.stat().st_size == entry["bytes"] and sha256(path) == entry["sha256"]


def file_digests(directory):
    """SHA-256 kazdeho souboru pod adresarem, klicem je relativni cesta."""
    return {path.relative_to(directory).as_posix(): sha256(path)
            for path in sorted(directory.rglob("*")) if path.is_file()}


def integrity_errors(directory, expected):
    """Chybejici, zmenene a nezapsane soubory proti otiskum z manifestu."""
    actual = file_digests(directory)
    errors = [f"{name}: soubor chybi" for name in expected.keys() - actual.keys()]
    errors += [f"{name}: soubor neni v manifestu" for name in actual.keys() - expected.keys()]
    errors += [f"{name}: obsah neodpovida manifestu"
               for name in actual.keys() & expected.keys() if actual[name] != expected[name]]
    return sorted(errors)


def attachment_errors(versions, files):
    """Seznam zneni urcuje soubory podle skutecne ucinnosti, i kdyz ELI datum neobsahuje."""
    required = {BONUS_INDEX}
    for entry in versions:
        act, _ = version_key(entry)
        stem = act.replace("/", "-") + "/" + entry["effective"]
        if stem + ".jsonl" in required:
            return [f"{stem}: dve zneni se stejnou cestou"]
        required.update((stem + ".jsonl", stem + ".md"))
    return ([f"{p}: chybi otisk zneni v manifestu" for p in sorted(required - files.keys())]
            + [f"{p}: otisk bez zneni v manifestu" for p in sorted(files.keys() - required)])


def verify(target, batch):
    expected = batch.get("files")
    if not expected:
        raise SystemExit("Manifest neuvadi otisky prilozenych textu. Zapise je just sources.")
    errors = attachment_errors(batch["versions"], expected) + integrity_errors(target, expected)
    if errors:
        errors.append("Prilozene texty neodpovidaji manifestu. Obnovi je just sources.")
        raise SystemExit("\n".join(errors))
    print(f"Overeno {len(expected)} prilozenych souboru vydani {batch['release']}.")


def fetch(bulk, batch):
    bulk.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=bulk) as temp:
        for name, entry in batch["exports"].items():
            if matches(bulk / name, entry):
                continue
            path = Path(temp) / name
            with urlopen(entry["url"], timeout=120) as response, path.open("wb") as file:
                shutil.copyfileobj(response, file, 1 << 20)
            if not matches(path, entry):
                raise ValueError(f"{name}: server neposkytl vydani {batch['release']}, pouzijte archiv s danym SHA-256")
            subprocess.run(["gzip", "-t", path], check=True)
        for file in Path(temp).iterdir():
            file.replace(bulk / file.name)


def dated_versions(act, dates, effective):
    """Pocatky zneni z katalogu. Puvodni zneni bez data plati samostatne, jen kdyz predpis zadne datovane nema."""
    dated = set(dates) - {"0000-00-00"}
    if dated == set(dates):
        return dated
    if not effective:
        raise ValueError(f"{act}: metadata neuvadeji ucinnost puvodniho zneni")
    if not dated:
        return set(effective)
    if min(effective) < min(dated):
        raise ValueError(f"{act}: puvodni zneni plati od {min(effective)}, prvni datovane az od {min(dated)}")
    return dated


def build(bulk, raw, target, batch):
    for name, entry in batch["exports"].items():
        if not matches(bulk / name, entry):
            raise ValueError(f"{name}: chybi overeny export z {batch['release']}")
    versions = {version_key(v): v for v in batch["versions"]}
    acts = {act for act, _ in versions}
    effective = {}
    for row in items(bulk / "006PravniAktMetadata.json.gz"):
        act = row["metadata-eli"].removeprefix("/eli/cz/")
        if act in acts:
            effective.setdefault(act, set()).add(row["metadata-datum-účinnosti-od"])
    wrong = {act: v["effective"] for (act, date), v in versions.items()
             if date == "0000-00-00" and v["effective"] not in effective.get(act, ())}
    if wrong:
        raise ValueError(f"Metadata nepotvrdila ucinnost: {wrong}")
    counts = {key: v["fragments"] for key, v in versions.items()}
    extract(bulk, raw, acts, set(versions), counts, batch["bonusHistory"])
    catalogue = json.loads((raw / "versions.json").read_text(encoding="utf-8"))
    for period in batch["periods"].values():
        for act in period["acts"]:
            dates = dated_versions(act, {e["version"] for e in catalogue if e["act"] == act}, effective.get(act, ()))
            in_force = period_versions(dates, period)
            if not in_force:
                raise ValueError(f"{act}: v katalogu chybi zneni ucinne v obdobi")
            attached = {entry["effective"] for (law, _), entry in versions.items() if law == act}
            missing = sorted(set(in_force) - attached)
            if missing:
                raise ValueError(f"Manifest neuvadi zneni {act} ucinna v obdobi: {missing}")
    with output_directory(target) as stage:
        write_history(raw, stage, batch["bonusHistory"])
        for (act, date), entry in versions.items():
            name = act.replace("/", "-") + "_" + date
            if not convert(raw, stage, name, entry["effective"]):
                raise ValueError(f"Prazdne zneni {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["fetch", "build", "record", "verify"])
    parser.add_argument("--bulk", type=Path, help="adresar s exporty (fetch, build)")
    parser.add_argument("--raw", type=Path, default=Path(".tmp/esel/out"))
    parser.add_argument("--out", type=Path, default=MANIFEST.parent / "esbirka")
    args = parser.parse_args()
    batch = manifest()
    if args.command in ("fetch", "build") and args.bulk is None:
        parser.error(f"prikaz {args.command} vyzaduje --bulk")
    if args.command == "fetch":
        fetch(args.bulk, batch)
    elif args.command == "build":
        build(args.bulk, args.raw, args.out, batch)
    elif args.command == "record":
        files = file_digests(args.out)
        errors = attachment_errors(batch["versions"], files)
        if errors:
            raise SystemExit("\n".join(errors))
        write_manifest(dict(batch, files=files))
    else:
        verify(args.out, batch)


if __name__ == "__main__":
    main()
