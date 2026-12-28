"""Chyby pri zpracovani souboru a doporuceny dalsi prikaz pro terminal a JSON."""

from shlex import join
import sys

import review
import scenario_ledgers
from cli_help import ChoiceError
from cli_names import COMMANDS, OPTIONS
from model_cli import money_json
from private_files import OutsideError
from scenario_reader import ScenarioError, Source, diagnostic_fields, pointer, position
from scenario_views import notices


def next_command(args, command):
    """V napovede zachovame vyber, ucel i bezpecne uvozovky pro cestu."""
    parts = [sys.argv[0], COMMANDS[command][0]]
    for key in ("root", "varianta", "subjekt", "pruzkum", "ready", "ucel", "strict"):
        if command == "pending" and key != "root":
            continue
        if command == "years" and key in ("pruzkum", "ready", "varianta"):
            continue
        if command in scenario_ledgers.TABLES and key in ("pruzkum", "ucel", "strict"):
            continue
        value = getattr(args, key, None)
        if not value or (key == "ucel" and value == "auto"):
            continue
        for item in value if isinstance(value, list) else [value]:
            flag = OPTIONS[key][0]
            if item is True:
                parts.append(flag)
            elif str(item).startswith("-"):
                parts.append(f"{flag}={item}")
            else:
                parts.extend([flag, str(item)])
    if str(args.file).startswith("-"):
        parts.append("--")
    return join([*parts, str(args.file)])


def guidance(args, document, term):
    """Doplnek uspesneho vypisu. Ve strojovem vystupu ma dalsi prikaz samostatne pole."""
    if args.command == "check" and not args.json:
        scope = term.line(review.CHECK_SCOPE, "dim") if term else review.CHECK_SCOPE
        if term:
            scope += "\n" + term.pair("Výpočet", next_command(args, document.calculation), "dim", "accent")
        return "\n" + scope
    if term and args.command == "pending":
        return "\n\n" + term.line("Úplnost pro vybranou otázku ověří příkaz over s volbou --ucel.", "dim")
    return ""


def incomplete_error(control, document, file):
    """U Markdownu ukazeme oddil varianty, u hotoveho JSON zname jen soubor a pole."""
    issues = []
    for n in control["upozorneni"]:
        if n["druh"] != "predpoklad":
            section = control["polozky"][n["index"]]["oddil"]
            site = document.sections[section].site if document else Source(file.name)
            issues.append({**site.position(), **n, "zprava": f"{n['rok']} / {n['nazev']}: {n['zprava']}"})
    return ScenarioError(*issues)


def scenario_error(error, document, file):
    """Chybe vstupu priradime misto. Chyba sestaveni nebo cilove cesty do scenare nepatri."""
    if isinstance(error, ScenarioError):
        return error
    if isinstance(error, OutsideError):
        return ScenarioError({"druh": error.kind, "zprava": str(error)})
    site = document.site if document else Source(file.name)
    return site.error(error if isinstance(error, ChoiceError) else str(error).removeprefix("chyba: "))


def incomplete_message(term, error, control):
    blocks = []
    # Pri prisne kontrole zachovame vsechna mista, ale spolecny duvod vysvetlime jednou.
    grouped = {}
    blocking = (n for n in control["upozorneni"] if n["druh"] != "predpoklad")
    for issue, note in zip(error.issues, blocking):
        owner = f"{note['rok']} / {note['nazev']}"
        field = review.notice_field(control, note["pole"])
        grouped.setdefault((note["zprava"], field), []).append(f"{owner} · {position(issue)}")
    for (message, field), places in grouped.items():
        lines = [term.pair("Chyba", message, "error"), term.pair("Pole", field, "dim")]
        lines.extend(term.pair("Místo", place, "dim", "accent") for place in places)
        blocks.append("\n".join(lines))
    assumptions = [n for n in control["upozorneni"] if n["druh"] == "predpoklad"]
    blocks.append(notices(term, dict(control, upozorneni=assumptions)))
    return "\n\n".join(filter(None, blocks))


def issue_message(term, error):
    blocks = []
    for i, issue in enumerate(error.issues):
        field = issue.get("pole")
        missing = issue.get("stav") == "chybi" and error.owners
        message = f"Chybí hodnota {issue.get('zadano', field)}" if missing else issue["zprava"]
        lines = [term.pair("Chyba", message, "error")]
        mark = pointer(issue)
        if mark and len(mark[0]) <= term.columns:
            lines.extend([term.line(mark[0], "bold"), term.line(mark[1], "error")])
        elif field and not missing:
            lines.append(term.pair("Pole", field, "dim"))
        if error.owners:
            lines.append(term.pair("Oddíl", ", ".join(error.owners[i]), "dim"))
        if "soubor" in issue:
            lines.append(term.pair("Místo", position(issue), "dim", "accent"))
        blocks.append("\n".join(lines))
    if error.owners and any(issue.get("stav") == "chybi" for issue in error.issues):
        blocks.append(term.line("Doplňte hodnotu místo otazníku."))
    if error.ready:
        blocks.append(term.line("Pro zpracování hotových variant použijte --pripravene.", "accent"))
    return "\n\n".join(blocks)


def failure(args, document, error, term):
    """Ze stejne chyby vznikne JSON pro agenta nebo vysvetleni vcetne mista a pripadneho prikazu."""
    control = error.control if isinstance(error, review.Incomplete) else None
    if control is not None:
        issue = incomplete_error(control, document, args.file)
    else:
        issue = scenario_error(error, document, args.file)
    target = issue.command if issue.command != args.command else None
    if getattr(args, "json", False):
        data = {"ok": False, "chyby": list(issue.issues)}
        if target:
            data["dalsiPrikaz"] = COMMANDS[target][0]
        if control is not None:
            data["kontrola"] = diagnostic_fields(control)
        return money_json(data)
    if not term:
        return str(issue)
    text = incomplete_message(term, issue, control) if control else issue_message(term, issue)
    if target:
        text += "\n" + term.line(next_command(args, target), "accent")
    return text
