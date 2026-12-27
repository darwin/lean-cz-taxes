"""Dukaz rocnich variant. Zdroj pripravi model, rovnosti overi jadro Leanu v samostatnem behu."""

import json
from pathlib import Path
import re
import subprocess
import tempfile

from model_cli import model_output, money_json, run_lake
from presentation import money
from private_files import OutsideError, write_private
from terminal import safe

# Zakladni axiomy standardni knihovny. Jiny axiom by znamenal, ze castku nepotvrdilo jadro.
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
SCOPE = "Důkaz začíná u vstupu zapsaného v Leanu. Neříká, že vstup odpovídá skutečnosti ani že model čte zákon správně."
# Jadru staci par sekund. Limit zastavi beh, ktery by se zasekl.
LIMIT = 300


def refuted(source, output):
    """Vety, u kterych Lean ohlasil chybu nebo nevypsal jen povolene axiomy."""
    names = {number: match[1] for number, line in enumerate(source.splitlines(), 1)
             if (match := re.match(r"theorem (\w+) :", line))}
    confirmed = set()
    for name, axioms in re.findall(r"^'(\w+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)$", output, re.M):
        if {axiom.strip() for axiom in axioms.split(",") if axiom.strip()} <= AXIOMS:
            confirmed.add(name)
    failed = [name for name in names.values() if name not in confirmed]
    # Chyba mimo vety, napr. ve vypisu vstupu, znehodnoti cely soubor.
    return failed or (["soubor"] if re.search(r"^\S.*:\d+:\d+: error", output, re.M) else [])


def verify(source):
    """Vrati nepotvrzene vety a vystup Leanu. Zdroj s castkami zustane jen v docasnem adresari."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "Dukaz.lean"
        write_private(path, source)
        try:
            result = run_lake("env", "lean", path, capture_output=True, text=True, encoding="utf-8", timeout=LIMIT)
        except FileNotFoundError:
            raise OutsideError("Důkaz ověřuje Lean, ale příkaz lake chybí v PATH. Viz doc/rychly-start.md.", "sestaveni") from None
        except subprocess.TimeoutExpired:
            raise OutsideError(f"Jádro Leanu důkaz nedokončilo do {LIMIT} s.", "sestaveni") from None
    output = result.stdout + result.stderr
    if "unknown module prefix" in output or "object file" in output:
        raise OutsideError("Chybí sestavené knihovny modelu. V kořeni repozitáře spusťte ./alenka sestav.", "sestaveni")
    failed = refuted(source, output)
    return failed or (["soubor"] if result.returncode else []), output


def prove(data):
    certificate = json.loads(model_output(data, "dukaz"))
    source = certificate.pop("zdroj")
    failed, _ = verify(source)
    if failed:
        titles = [f"{v['nazev']}, {r['vysledek']}" for v in certificate["varianty"] for r in v["potvrzeno"] if r["veta"] in failed]
        # Vystup Leanu muze citovat cast vstupu vcetne soukromych castek.
        detail = ", ".join(titles) or "Ověření souboru s důkazem selhalo."
        raise OutsideError(f"Jádro Leanu výsledek nepotvrdilo. {detail}", "dukaz")
    return certificate, source


def text(certificate, path=None):
    count = sum(len(v["potvrzeno"]) for v in certificate["varianty"])
    lines = [f"Jádro Leanu potvrdilo výsledky za rok {certificate['rok']}. Počet ověřených výsledků {count}."]
    if certificate["odhad"]:
        lines.append("Rok zatím nemá vyhlášené parametry, výpočet stojí na předpokladu.")
    for number, variant in enumerate(certificate["varianty"], 1):
        lines += ["", f"{number}. {variant['nazev']}"]
        for result in variant["potvrzeno"]:
            amount = "podmínky § 7a nesplněny, daň se počítá běžně" if result["castka"] is None else money(result["castka"])
            lines.append(f"  {result['vysledek']}  {amount}")
        if variant["korekce"]:
            lines.append("  s korekcemi podle formulářů: " + ", ".join(variant["korekce"]))
        if variant["mimoDukaz"]:
            lines.append("  bez důkazu: " + ", ".join(variant["mimoDukaz"]))
    lines += ["", SCOPE]
    if path:
        lines.append(f"Důkaz uložen do {safe(path)}. V adresáři model/ ho ověří lake env lean s celou cestou k souboru.")
    return "\n".join(lines)


def execute(args, document, notify):
    if document.linked or document.series:
        raise document.site.error("Důkaz umí jen roční varianty jednoho poplatníka. Vyberte rok a osobu do vlastního scénáře.")
    notify("Ověřuji výsledky v jádře Leanu")
    try:
        certificate, source = prove(document.data)
    except ValueError as error:
        raise document.model_error(error) from None
    if args.out:
        write_private(args.out, source)
    if args.json:
        return money_json({"ok": True, **certificate, "rozsah": SCOPE, **({"soubor": str(args.out)} if args.out else {})})
    return text(certificate, args.out)
