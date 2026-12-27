"""Kontrola mistni instalace bez stahovani, sestaveni nebo cteni uzivatelskych scenaru."""

import argparse
import os
import platform
import re
import sys

from build_model import sources, toolchain_status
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


def version(digest=None, inputs=None):
    from snapshots import file_digest, model_paths, repository
    revision, dirty = repository([p.relative_to(ROOT).as_posix() for p in model_paths()])
    source = f"revize {revision[:12]}" if revision else "bez revize Git"
    if dirty:
        source += " + místní změny"
    try:
        binary = "SHA-256 " + (digest or file_digest(MODEL_BIN))[:12]
    except OSError:
        binary = "nedostupné"
    try:
        model = "SHA-256 " + (inputs or sources())[:12]
    except OSError:
        model = "nedostupné"
    return f"alenka {project_version()} · {source} · zdroje modelu {model} · {MODEL_BIN.name} {binary}"


class Version(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        print(version())
        parser.exit()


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
    return {"ok": all(c["ok"] for c in checks), "verze": version(digest, inputs), "kontroly": checks}


def run(as_json, term):
    result = inspect()
    if as_json:
        print(money_json(result))
    else:
        print(term.line(result["verze"], "bold") if term else result["verze"])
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
