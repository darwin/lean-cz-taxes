"""Kontrola mistni instalace bez stahovani, sestaveni nebo cteni uzivatelskych scenaru."""

import argparse
import os
import platform
import re
import shutil
import sys

from model_cli import MODEL, MODEL_BIN, ROOT, build_receipt, money_json, with_quotes


def version(digest=None):
    from snapshots import file_digest, model_paths, repository
    config = (MODEL / "lakefile.toml").read_text(encoding="utf-8")
    number = re.search(r'^version\s*=\s*"([^"]+)"', config, re.M)
    revision, dirty = repository([p.relative_to(ROOT).as_posix() for p in model_paths()])
    source = revision[:12] if revision else "bez revize Git"
    if dirty:
        source += " + místní změny"
    try:
        binary = "SHA-256 " + (digest or file_digest(MODEL_BIN))[:12]
    except OSError:
        binary = "nedostupné"
    return f"cz-tax {number[1] if number else '?'} · zdroje {source} · {MODEL_BIN.name} {binary}"


class Version(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        print(version())
        parser.exit()


def inspect():
    from build_model import file_digest, status
    checks = []
    digest = None

    def check(name, ok, text):
        checks.append({"nazev": name, "ok": ok, "zprava": text})

    check("Python", sys.version_info >= (3, 9), platform.python_version() + " (minimum 3.9)")
    toolchain = (MODEL / "lean-toolchain").read_text(encoding="utf-8").strip()
    missing = [name for name in ("lean", "lake") if not shutil.which(name)]
    executable = MODEL_BIN.is_file() and os.access(MODEL_BIN, os.X_OK)
    if not missing:
        check("Lean a Lake", True, f"v PATH, projekt vyžaduje {toolchain}")
    elif not executable:
        check("Lean a Lake", False, "Chybí " + ", ".join(missing) + ". Viz doc/rychly-start.md.")
    if not executable:
        check("berne-model", False, "Chybí spustitelný model. V kořeni projektu spusťte ./cz-tax build.")
    else:
        try:
            digest = file_digest(MODEL_BIN)
            current, message = status(digest)
            check("Sestavení", current, message if current else message + " Spusťte ./cz-tax build.")
            if missing:
                check("Hotový model", current, "Pro nové sestavení chybí " + ", ".join(missing) + ". Viz doc/rychly-start.md.")
            if current:
                # Jednoduchy priklad overi i kompatibilitu programu s Pythonem a prilozena zneni.
                data, quotes = with_quotes({"rok": 2026, "varianty": [{}]})
                proof = build_receipt(data, quotes)
                check("berne-model a citace", bool(proof["pravidla"]), "Zkušební výpočet a sestavení dokladu pro rok 2026.")
        except (ValueError, KeyError, TypeError, OSError) as exc:
            check("berne-model a citace", False, f"{exc} Zkontrolujte zdroje a spusťte ./cz-tax build.")
    return {"ok": all(c["ok"] for c in checks), "verze": version(digest), "kontroly": checks}


def run(as_json, term):
    result = inspect()
    if as_json:
        print(money_json(result))
    else:
        print(term.line(result["verze"], "bold") if term else result["verze"])
        for check in result["kontroly"]:
            label = ("✓ " if check["ok"] else "✗ ") + check["nazev"]
            style = "ok" if check["ok"] else "error"
            print(term.pair(label, check["zprava"], style) if term else label + "  " + check["zprava"])
    return 0 if result["ok"] else 1
