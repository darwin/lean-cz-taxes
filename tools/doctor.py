"""Kontrola mistni instalace bez stahovani, sestaveni nebo cteni uzivatelskych scenaru."""

import os
import platform
import re
import subprocess
import sys

from build_model import file_digest, source_paths, sources, toolchain_status
from model_cli import MODEL, MODEL_BIN, ROOT, build_receipt, money_json, verified_binary, verified_model, with_quotes
from private_files import OutsideError


def project_version():
    """Vynechame nulu pro Lake, oznaceni vyvoje zustane i v archivu bez Gitu."""
    try:
        config = (MODEL / "lakefile.toml").read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return "?"
    number = re.search(r'^version[ \t]*=[ \t]*"([1-9][0-9]{3}\.[1-9][0-9]*)\.0(-dev)?"[ \t]*(?:#.*)?$', config, re.M)
    return number[1] + (number[2] or "") if number else "?"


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


def version_info(digest=None, inputs=None):
    """Identifikace je dostupna i bez Gitu a pred prvnim sestavenim."""
    revision, dirty = repository([p.relative_to(ROOT).as_posix() for p in model_paths()])
    number = project_version()
    try:
        binary = digest or file_digest(MODEL_BIN)
    except OSError:
        binary = None
    try:
        model = inputs or sources()
    except OSError:
        model = None
    return {"schema": "cz-tax.version/1", "verzeAlenky": None if number == "?" else number,
            "vyvojova": None if number == "?" else number.endswith("-dev"),
            "revize": revision, "pracovniZmeny": dirty, "zdroje": model, "program": binary}


def version_text(info, term=None):
    def fingerprint(label, value):
        if value:
            label += " SHA-256"
        short = value[:12] if value else "nedostupné"
        return term.pair(label, short, style="") if term else f"{label} {short}"

    revision = info["revize"]
    source = f"revize {revision[:12]}" if revision else "bez revize Git"
    if info["pracovniZmeny"]:
        source += " + místní změny"
    number = info["verzeAlenky"] or "?"
    details = (fingerprint("zdroje modelu", info["zdroje"]), fingerprint(MODEL_BIN.name, info["program"]))
    if not term:
        return " · ".join((f"alenka {number}", source, *details))
    state = {True: "vývojová verze", False: "stabilní vydání", None: "verze nezjištěna"}[info["vyvojova"]]
    title = term.pair(f"Alenka {number}", state, value_style="ok" if info["vyvojova"] is False else "warn")
    return "\n".join((title, term.line(source), *details))


def inspect():
    verified_binary.cache_clear()
    checks = []
    digest = inputs = None

    def check(name, ok, text, **details):
        checks.append({"nazev": name, "ok": ok, "zprava": text, **details})

    check("Python", sys.version_info >= (3, 9), platform.python_version() + " (minimum 3.9)")
    try:
        state, message = toolchain_status()
    except (OSError, ValueError):
        state, message = "neuplnyProjekt", "Nelze přečíst model/lean-toolchain. Obnovte zdroje projektu."
    executable = MODEL_BIN.is_file() and os.access(MODEL_BIN, os.X_OK)
    # K vypoctu s overenym programem neni zapotrebi nainstalovany prekladac.
    check("Lean a Lake", state in ("pripraveno", "keStazeni", "neovereno") or
          (executable and state != "neuplnyProjekt"), message, stav=state)
    if not executable:
        check("alenka-model", False, "Chybí spustitelný model. V kořeni projektu spusťte ./alenka sestav.")
    else:
        try:
            digest, inputs = verified_model()
            check("Sestavení", True, "Program odpovídá zdrojům i platformě.")
            # Jednoduchy priklad overi i kompatibilitu programu s Pythonem a prilozena zneni.
            data, quotes = with_quotes({"rok": 2026, "varianty": [{}]})
            proof = build_receipt(data, quotes)
            check("alenka-model a citace", bool(proof["pravidla"]), "Zkušební výpočet a sestavení dokladu pro rok 2026.")
        except OutsideError as exc:
            check("Sestavení", False, str(exc))
        except (ValueError, KeyError, TypeError, OSError) as exc:
            check("alenka-model a citace", False, f"{exc} Zkontrolujte zdroje a spusťte ./alenka sestav.")
    info = version_info(digest, inputs)
    return {"ok": all(c["ok"] for c in checks), "verze": version_text(info), "identifikace": info, "kontroly": checks}


def run(as_json, term):
    result = inspect()
    if as_json:
        print(money_json(result))
    else:
        print(version_text(result["identifikace"], term))
        for check in result["kontroly"]:
            if not check["ok"]:
                mark, style = "✗ ", "error"
            elif check.get("stav", "pripraveno") != "pripraveno":
                mark, style = "! ", "warn"
            else:
                mark, style = "✓ ", "ok"
            label = mark + check["nazev"]
            print(term.pair(label, check["zprava"], style) if term else label + "  " + check["zprava"])
    return 0 if result["ok"] else 1
