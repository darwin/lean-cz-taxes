"""Prikazy nad zdrojovymi dokumenty. Zadny prikaz nemeni vstupni soubory."""

from dataclasses import dataclass, replace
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
import years
from cli_diagnostics import failure, guidance
from cli_names import COMMANDS
from cli_parser import command_parser, comparing_views, parse_options
from model_cli import build_receipt, money_json, require_model, run_model, verified_binary, with_quotes
from private_files import saved_message, write_private
from progress import Progress
from scenario_reader import model_path_error
from terminal import safe, terminal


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
    control = review.compared(result, document.purpose(purpose))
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
        if document.series:
            from linked_years import execute as execute_linked_years
            return execute_linked_years(args, document, notify, term)
        from linked import execute as execute_linked
        return execute_linked(args, document, notify, term, detailed=detailed)

    check_scope(args, document, ledger)
    try:
        if args.command in scenario_ledgers.TABLES:
            return ledger_output(args, document.data, term)
        calculation = calculate(document, ledger, args.ucel, notify, detailed=detailed)
    except ValueError as error:
        raise document.model_error(error) from None

    if args.command == "diff":
        sections = review.annual_sections(calculation.result, calculation.control)
        calculation = replace(calculation, control=review.pairwise(calculation.control, sections))
    if args.strict:
        review.require(calculation.control)
    return scenario_output.render(args, document, calculation, term, notify)


def read_scenario(args):
    from scenarios import compile_document
    return compile_document(args.file, args.root, names=getattr(args, "varianta", []),
                            ready=getattr(args, "ready", False), pending=args.command == "pending",
                            parents=args.command == "diff", survey=getattr(args, "pruzkum", None),
                            views=comparing_views(args))


def print_result(args, document, output, term):
    if isinstance(output, bytes):
        # Kodovani v hlavicce XML plati i pri jinem kodovani terminalu.
        sys.stdout.buffer.write(output)
        return
    if args.command == "report" and args.out:
        write_private(args.out, output + "\n")
        output = safe(f"Zpráva uložena do {args.out}.")
    if getattr(args, "out", None) and not getattr(args, "json", False):
        output = saved_message(output, args.out, term)
    print(output + guidance(args, document, term))


def run_file(args, term, errors):
    """Po nacteni souboru uz chyby umime spojit s oddily dokumentu, vcetne chyby pri tvorbe snimku."""
    document = None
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
                data, files, document = read_input(args.file, args.root, args.varianta, args.ready, args.pruzkum, args.vyklady)
                output = execute_snapshot(args, data, files, document, term, notify)
            else:
                document = read_scenario(args)
                output = execute(args, document, term, notify)
        print_result(args, document, output, term)
        return status
    except KeyboardInterrupt:
        return 130
    except BrokenPipeError:
        # Uzavrenou rouru osetruje vstupni skript i pri zaverecnem vyprazdneni vystupu.
        raise
    except (ValueError, OSError, ArithmeticError, RecursionError, RuntimeError) as error:
        print(failure(args, document, error, errors), file=sys.stderr)
        return 1


def terminals(args):
    """Strojovy vystup vypne upravu pro terminal i u chybovych hlaseni."""
    machine = (getattr(args, "json", False) or args.command == "compile" or
               (args.command == "epo" and (args.operation == "anonymize" or getattr(args, "html", False))) or
               (args.command == "snapshot" and not args.out))
    plain = machine or getattr(args, "plain", False)
    no_color = getattr(args, "no_color", False)
    return terminal(sys.stdout, plain=plain, no_color=no_color), terminal(sys.stderr, plain=plain, no_color=no_color)


def dispatch(args, parser, commands):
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
            return build()
        except KeyboardInterrupt:
            return 130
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
    term, errors = terminals(args)
    if args.command == "init":
        return scenario_init.run(args, term, errors)
    if args.command == "doctor":
        return doctor.run(args.json, term)
    return run_file(args, term, errors) or None


def main():
    verified_binary.cache_clear()
    parser, commands = command_parser()
    args = parse_options(parser, commands)
    status = dispatch(args, parser, commands)
    if status is not None:
        sys.exit(status)
