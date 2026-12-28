"""Prikazy nad zdrojovymi dokumenty. Zadny prikaz nemeni vstupni soubory."""

from dataclasses import dataclass
from decimal import Decimal
import sys

import completion
import doctor
import epo
import review
import scenario_catalog
import scenario_init
import scenario_ledgers
import scenario_output
import scenario_views as views
import years
from cli_help import ChoiceError
from cli_names import COMMANDS, OPTIONS
from cli_parser import command_parser, comparing_views, parse_options
from model_cli import build_receipt, money_json, require_model, run_model, verified_binary, with_quotes
from private_files import OutsideError, saved_message, write_private
from progress import Progress
from scenario_reader import ScenarioError, Source, diagnostic_fields, model_path_error
from terminal import safe, terminal


def incomplete_error(control, document, file):
    """U Markdownu ukazeme oddil varianty, u hotoveho JSON zname jen soubor a pole."""
    issues = []
    for n in control["upozorneni"]:
        if n["druh"] != "predpoklad":
            section = control["polozky"][n["index"]]["oddil"]
            site = document.sections[section].site if document else Source(file.name)
            issues.append({**site.position(), **n, "zprava": f"{n['rok']} / {n['nazev']}: {n['zprava']}"})
    return ScenarioError(*issues)


@dataclass(frozen=True)
class Calculation:
    """Vysledek s kontrolou rozsahu. Rocni doklad pouzije podklady ze stejneho vypoctu."""
    result: dict
    control: dict
    notes: list = None
    quotes: dict = None

    def receipt(self):
        return build_receipt(self.result, self.quotes, self.notes)


def needs_receipt(args):
    """Pro samostatny i propojeny plan vyzadame citace a vety jen pro vystupy s dokladem."""
    if args.command == "run":
        return not args.souhrn and (args.json or args.vety)
    return args.command == "report"


def calculate(document, ledger, purpose, notify, *, detailed):
    data = document.data
    if ledger:
        result = scenario_ledgers.module(ledger).checked(data, purpose, document.notes(), document.skipped)
        return Calculation(result, result["kontrola"])
    if document.series:
        inputs = years.read_years(data, document.notes())
        result = years.evaluate(inputs, purpose, document, notify)
        return Calculation(result, result["kontrola"])

    notify("Počítám varianty")
    if detailed:
        result, quotes = with_quotes(data)
    else:
        result = run_model(data, parse_float=Decimal)
        quotes = None
    control = review.annual(result, document.purpose(purpose))
    notes = document.notes()
    review.annotate(control, notes, document.skipped)
    return Calculation(result, control, notes, quotes)


def ledger_output(args, data, term):
    """Vlastni prikazy evidenci vraceji radky primo, bez kontroly ucelu."""
    module = scenario_ledgers.module(args.command)
    result = module.calculate(data, args.formy) if args.command == "dph" else module.calculate(data)
    return money_json({k: result[k] for k in ("rok", "varianty")}) if args.json else module.text(result, term)


def check_scope(args, document, ledger):
    if getattr(args, "subjekt", []) or getattr(args, "ucel", "") in review.LINKED_PURPOSES:
        raise document.site.error("Výběr subjektu a tento účel vyžadují propojený plán.")
    if document.series and args.command in ("run", "diff", "report", "dph", "nemovitosti", "prehled"):
        raise document.site.error("Pro tuto řadu let použijte příkaz roky.", command="years")
    if not document.series and args.command == "years":
        command = ledger or "run"
        raise document.site.error(f"Pro tento roční scénář použijte příkaz {COMMANDS[command][0]}.", command=command)


def execute(args, document, term, notify):
    """Po prekladu vybereme prikaz podle druhu dokumentu. Otazky lze vypsat i s neuplnym vstupem."""
    if args.command == "pending":
        return scenario_output.pending(document, args.json, term, args.predani)
    require_model()
    ledger = scenario_ledgers.standalone(document.data)
    if ledger and args.command not in (ledger, "check", "show", "compile", "years"):
        raise document.site.error(f"Pro výpočet samostatné evidence použijte příkaz {ledger}.", command=ledger)
    if args.command == "report" and args.share:
        from shared_report import generate
        notify("Připravuji výběr ke sdílení")
        return generate(document, args)
    if args.command == "kontrakty":
        from contracts import inspect
        return inspect(document, args)
    if args.command == "dukaz":
        import certificate
        return certificate.execute(args, document, notify)
    if comparing_views(args):
        from interpretations import execute as compare_views
        notify("Porovnávám výklady")
        try:
            return compare_views(args, document)
        except ValueError as error:
            if model_path_error(error):
                raise document.model_error(error) from None
            raise
    if args.command == "prehled" and not document.series:
        import health_report
        try:
            return health_report.execute(args, document, term)
        except ValueError as error:
            raise document.model_error(error) from None
    detailed = needs_receipt(args)
    if document.linked:
        if args.command == "nemovitosti":
            raise document.site.error("Propojený plán nemovitosti nepočítá, evidence patří do vlastního scénáře.")
        from linked import execute as execute_linked
        return execute_linked(args, document, notify, term, detailed=detailed)

    check_scope(args, document, ledger)
    try:
        if args.command in scenario_ledgers.TABLES:
            return ledger_output(args, document.data, term)
        calculation = calculate(document, ledger, args.ucel, notify, detailed=detailed)
    except ValueError as error:
        raise document.model_error(error) from None

    if args.strict:
        review.require(calculation.control)
    return scenario_output.render(args, document, calculation, term, notify)


def next_command(args, document, command=None):
    """V napovede zachovame vyber, ucel i bezpecne uvozovky pro cestu."""
    from shlex import join
    if not command:
        command = document.calculation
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
            parts.append(OPTIONS[key][0])
            if item is not True:
                if str(item).startswith("-"):
                    parts[-1] += "=" + str(item)
                else:
                    parts.append(str(item))
    if str(args.file).startswith("-"):
        parts.append("--")
    return join([*parts, str(args.file)])


def main():
    verified_binary.cache_clear()
    parser, commands = command_parser()
    args = parse_options(parser, commands)
    if args.version:
        info = doctor.version_info()
        print(money_json(info) if args.root_json else doctor.version_text(info, parser.output(sys.stdout)))
        return
    if args.command is None:
        parser.print_start()
        return
    if args.command == "build":
        try:
            from build_model import build
            sys.exit(build())
        except KeyboardInterrupt:
            sys.exit(130)
        except (OSError, ValueError) as error:
            commands["build"].error(f"Nelze spustit Lake nebo ověřit sestavení. {error}")
    if args.command == "katalog":
        try:
            print(scenario_catalog.output(args))
        except (ValueError, OSError) as error:
            commands["katalog"].usage_error(error)
        return
    if args.command == "completion":
        print(completion.script(args.shell, parser, commands))
        return
    machine = (getattr(args, "json", False) or args.command == "compile" or
               (args.command == "epo" and getattr(args, "html", False)) or
               (args.command == "snapshot" and not args.out))
    plain = machine or getattr(args, "plain", False)
    no_color = getattr(args, "no_color", False)
    term = terminal(sys.stdout, plain=plain, no_color=no_color)
    errors = terminal(sys.stderr, plain=plain, no_color=no_color)
    if args.command == "init":
        sys.exit(scenario_init.run(args, term, errors))
    if args.command == "doctor":
        sys.exit(doctor.run(args.json, term))
    doc = None
    status = 0
    try:
        with Progress(None if getattr(args, "no_progress", False) else errors) as notify:
            if args.command == "epo":
                output, status = epo.execute(args, term, notify)
            elif args.command == "compare":
                from snapshots import execute_compare
                output = execute_compare(args, term, notify)
            elif args.command == "snapshot":
                from snapshots import execute_snapshot, read_input
                data, files, doc = read_input(args.file, args.root, args.varianta, args.ready, args.pruzkum, args.vyklady)
                output = execute_snapshot(args, data, files, doc, term, notify)
            else:
                from scenarios import compile_document
                doc = compile_document(args.file, args.root, names=getattr(args, "varianta", []),
                                       ready=getattr(args, "ready", False), pending=args.command == "pending",
                                       parents=args.command == "diff",
                                       survey=getattr(args, "pruzkum", None),
                                       views=comparing_views(args))
                output = execute(args, doc, term, notify)
        if args.command == "report" and args.out:
            write_private(args.out, output + "\n")
            output = safe(f"Zpráva uložena do {args.out}.")
        if getattr(args, "out", None) and not getattr(args, "json", False):
            output = saved_message(output, args.out, term)
        if args.command == "check" and not args.json:
            output += "\n" + (term.line(review.CHECK_SCOPE, "dim") if term else review.CHECK_SCOPE)
        if term and args.command == "check":
            output += "\n" + term.pair("Výpočet", next_command(args, doc), "dim", "accent")
        if term and args.command == "pending":
            output += "\n\n" + term.line("Úplnost pro vybranou otázku ověří příkaz over s volbou --ucel.", "dim")
        print(output)
        if status:
            sys.exit(status)
    except KeyboardInterrupt:
        sys.exit(130)
    except BrokenPipeError:
        raise
    except (ValueError, OSError, ArithmeticError, RecursionError, RuntimeError) as error:
        control = error.control if isinstance(error, review.Incomplete) else None
        if control is not None:
            error = incomplete_error(control, doc, args.file)
        elif isinstance(error, OutsideError):
            error = ScenarioError({"druh": error.kind, "zprava": str(error)})
        elif not isinstance(error, ScenarioError):
            site = doc.site if doc else Source(args.file.name)
            error = site.error(error if isinstance(error, ChoiceError) else str(error).removeprefix("chyba: "))
        target = error.command if error.command != args.command else None
        if getattr(args, "json", False):
            failure = {"ok": False, "chyby": list(error.issues)}
            if target:
                failure["dalsiPrikaz"] = COMMANDS[target][0]
            if control is not None:
                failure["kontrola"] = diagnostic_fields(control)
            print(money_json(failure), file=sys.stderr)
        else:
            print(views.diagnostic(errors, error, control) if errors else error, file=sys.stderr)
            if errors and target:
                print(errors.line(next_command(args, doc, target), "accent"), file=sys.stderr)
        sys.exit(1)
