"""Otisk vstupu Lake a prenos sestaveneho berne-model mezi kompatibilnimi stroji."""

import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import tempfile

from model_cli import MODEL, MODEL_BIN, MODEL_LIBS, ROOT, run_lake

STAMP = MODEL_BIN.parent.parent / f"{MODEL_BIN.name}.build.json"


def file_digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def source_paths():
    """Jen soubory vkladane do sestaveni. Soubory rozhrani navic sleduje snimek."""
    paths = [MODEL / "lakefile.toml", MODEL / "lake-manifest.json", MODEL / "lean-toolchain",
             ROOT / "doc/gramatika/katalog-v1.json"]
    paths.extend(MODEL.glob("*.lean"))
    for folder in MODEL_LIBS:
        paths.extend((MODEL / folder).rglob("*.lean"))
    return paths


def sources():
    files = {path.relative_to(ROOT).as_posix(): file_digest(path) for path in source_paths()}
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def record(inputs, binary):
    return {"schema": "cz-tax.build/1", "system": sys.platform, "architektura": platform.machine(),
            "zdroje": inputs, "program": binary}


def build():
    inputs = sources() if (MODEL / "lake-manifest.json").exists() else None
    status = run_lake("build").returncode
    if status:
        return status
    current = sources()
    if inputs and inputs != current:
        raise ValueError("Vstupy se během sestavení změnily. Zopakujte ./cz-tax build.")
    data = record(current, file_digest(MODEL_BIN))
    # Nezverejnime rozpracovany soubor soubezne bezicimu doctor.
    tmp = tempfile.NamedTemporaryFile(dir=STAMP.parent, delete=False, mode="w", encoding="utf-8")
    path = Path(tmp.name)
    try:
        with tmp:
            json.dump(data, tmp, sort_keys=True)
            tmp.write("\n")
        path.replace(STAMP)
    finally:
        path.unlink(missing_ok=True)
    return 0


def status(binary):
    try:
        saved = json.loads(STAMP.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, "Chybí čitelný záznam o sestavení."
    current = record(sources(), binary)
    if saved == current:
        return True, "Program odpovídá zdrojům i platformě."
    if isinstance(saved, dict):
        if saved.get("zdroje") != current["zdroje"]:
            return False, "Od sestavení se změnily zdroje modelu nebo katalog polí."
        if saved.get("program") != binary:
            return False, "Otisk programu se liší od záznamu o sestavení."
    return False, "Ověřte operační systém, architekturu a verzi záznamu."


def package(target):
    import gzip
    import tarfile

    digest = file_digest(MODEL_BIN)
    ok, message = status(digest)
    if not ok:
        raise ValueError(message + " Spusťte ./cz-tax build.")
    # Do archivu nepatri cesty, uzivatelske jmeno, cas sestaveni ani ostatni soubory v .lake.
    with target.open("xb") as stream:
        try:
            with gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0, compresslevel=6) as gz:
                with tarfile.open(fileobj=gz, mode="w|") as archive:
                    for path, mode in ((MODEL_BIN, 0o755), (STAMP, 0o644)):
                        info = tarfile.TarInfo(path.relative_to(ROOT).as_posix())
                        info.mode = mode
                        with path.open("rb") as src:
                            info.size = os.fstat(src.fileno()).st_size
                            archive.addfile(info, src)
            if file_digest(MODEL_BIN) != digest or not status(digest)[0]:
                raise ValueError("Sestavení se během přípravy balíčku změnilo.")
            stream.flush()
        except (OSError, ValueError, KeyboardInterrupt):
            target.unlink(missing_ok=True)
            raise
    print(f"{target}  {sys.platform} {platform.machine()}  SHA-256 {file_digest(target)}")


if __name__ == "__main__":
    from cli_help import CliParser
    parser = CliParser(description="Uložit sestavený program a záznam pro přenos mezi stejnými platformami.",
                       epilog="Postup najdete v doc/rychly-start.md.")
    parser.add_argument("target", type=Path, metavar="CESTA.tar.gz")
    try:
        package(parser.parse_args().target)
    except (OSError, ValueError) as error:
        sys.exit(f"Balíček se nepodařilo vytvořit. {error}")
