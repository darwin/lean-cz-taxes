"""Otisk vstupu Lake a prenos sestaveneho alenka-model mezi kompatibilnimi stroji."""

import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

from model_cli import MODEL, MODEL_BIN, MODEL_LIBS, ROOT, run_lake

STAMP = MODEL_BIN.parent.parent / f"{MODEL_BIN.name}.build.json"


def elan_selection(lake):
    """Jen kdyz Lake spousti elan. Samotne lake --version by mohlo stahnout Lean."""
    elan = shutil.which("elan")
    try:
        if not elan or not os.path.samefile(lake, elan):
            return None
        # Stejny pracovni adresar jako pri sestaveni. Cesty z vystupu elanu nezverejnujeme.
        data = subprocess.check_output([os.path.abspath(elan), "dump-state", "--no-net"], cwd=MODEL,
                                       stderr=subprocess.DEVNULL, timeout=5)
        tools = json.loads(data)["toolchains"]
        active = tools["resolved_active"]["live"]["Ok"]
        installed = {item["resolved_name"] for item in tools["installed"]}
        if not isinstance(active, str):
            return None
        return active, active in installed
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        # Starsi elan nemusi umet vypsat stav bez pripojeni.
        return None


def toolchain_status():
    required = (MODEL / "lean-toolchain").read_text(encoding="utf-8").strip()
    if not required:
        raise ValueError("Chybí verze Leanu v model/lean-toolchain.")
    lake = shutil.which("lake")
    missing = [name for name, tool in (("lean", shutil.which("lean")), ("lake", lake)) if not tool]
    if missing:
        return "chybi", (f"V PATH chybí {', '.join(missing)}. Pro {required} zkontrolujte instalaci elanu "
                         "a cestu k nástrojům podle doc/rychly-start.md.")
    selection = elan_selection(lake)
    if not selection:
        return "neovereno", ("Lean a Lake jsou v PATH. Elan nepotvrdil verzi. "
                             f"V model/ porovnejte lake --version s {required}.")
    active, installed = selection
    if active != required:
        return "jinaVerze", (f"V model/ vybírá elan jinou verzi než {required}. "
                             "Zkontrolujte ELAN_TOOLCHAIN a elan override list.")
    if not installed:
        return "keStazeni", f"Elan stáhne {required} při prvním ./alenka sestav. Je potřeba připojení k síti."
    return "pripraveno", f"Elan pro model/ vybral nainstalovanou verzi {required}."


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


def build(*targets):
    state, message = toolchain_status()
    if state == "jinaVerze":
        raise ValueError(message)
    inputs = sources() if (MODEL / "lake-manifest.json").exists() else None
    try:
        status = run_lake("build", *targets).returncode
    except FileNotFoundError:
        if state != "chybi":
            raise
        raise ValueError(message) from None
    if status:
        print(f"Sestavení se nezdařilo (Lake, kód {status}). Zkontrolujte první chybu výše "
              "a spusťte ./alenka diagnostika.", file=sys.stderr)
        return status
    current = sources()
    if inputs and inputs != current:
        raise ValueError("Vstupy se během sestavení změnily. Zopakujte ./alenka sestav.")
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


def build_program():
    """Samostatna porovnani potrebuji jen spustitelny program s platnym zaznamem."""
    if code := build(MODEL_BIN.name):
        raise SystemExit(code)


def status(binary):
    return check_record(record(sources(), binary))


def check_record(current):
    try:
        saved = json.loads(STAMP.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, "Chybí čitelný záznam o sestavení."
    if not isinstance(saved, dict) or saved.get("schema") != "cz-tax.build/1":
        return False, "Neznámá verze záznamu o sestavení."
    if saved == current:
        return True, "Program odpovídá zdrojům i platformě."
    if any(saved.get(key) != current[key] for key in ("system", "architektura")):
        return False, "Sestavení je pro jiný operační systém nebo architekturu."
    if saved.get("zdroje") != current["zdroje"]:
        return False, "Od sestavení se změnily zdroje modelu nebo katalog polí."
    if saved.get("program") != current["program"]:
        return False, "Otisk programu se liší od záznamu o sestavení."
    return False, "Neplatný záznam o sestavení."


def package(target):
    import gzip
    import tarfile

    digest = file_digest(MODEL_BIN)
    ok, message = status(digest)
    if not ok:
        raise ValueError(message + " Spusťte ./alenka sestav.")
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
                       epilog="Postup najdete v doc/vyvoj.md.")
    parser.add_argument("target", type=Path, metavar="CESTA.tar.gz")
    try:
        package(parser.parse_args().target)
    except (OSError, ValueError) as error:
        sys.exit(f"Balíček se nepodařilo vytvořit. {error}")
