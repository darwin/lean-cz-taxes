"""Definice prikazu alenka a kontrola kombinaci voleb pred otevrenim souboru."""

from pathlib import Path
import sys

import completion
import epo
import review
import scenario_catalog
import scenario_init
from cli_help import ScenarioParser
from cli_names import COMMANDS, add_cli_command, add_option


def scenario_input(parser, *, explain_root=False):
    parser.add_argument("file", type=Path, metavar="SCÉNÁŘ.md", help="cesta k hlavnímu dokumentu")
    label = "kořen pro vložené podklady"
    if explain_root:
        label += ", výchozí je adresář scénáře"
    add_option(parser, "root", type=Path, metavar="ADRESÁŘ", help=label)


def json_option(parser, description="strojový výstup a chyby"):
    parser.add_argument("--json", action="store_true", help=description)


def selection(parser, allow_ready=True, linked=False, parents=False):
    group = parser.add_mutually_exclusive_group()
    add_option(group, "varianta", metavar="NÁZEV", action="append", default=[],
               help="jen pojmenovaná roční varianta, lze opakovat" + (". Přidá i její přímý základ" if parents else ""))
    if allow_ready:
        description = "přeskočit roční varianty s otazníkem"
        if linked:
            description += " a mimo porovnání výkladů také varianty s nepotvrzenými celými Kč pro zápočet"
        add_option(group, "ready", action="store_true", help=description)
    if linked:
        add_option(group, "pruzkum", metavar="NÁZEV", help="všechny kombinace jednoho průzkumu")
        subject_option(parser)


def subject_option(parser):
    add_option(parser, "subjekt", action="append", default=[], metavar="ID",
               help="zobrazení a kontrola účelu pro zvolené ID, lze opakovat")


def view_options(parser, standalone=False):
    if not standalone:
        add_option(parser, "vyklady", action="store_true", help="porovnat výklady derivátů nebo zápočtu")
    add_option(parser, "obe_korekce", action="store_true",
               help="porovnat výklady s korekcemi podle formulářů i bez nich")


def add_ledgers(commands):
    vat = add_cli_command(commands, "dph", help="Vyčíslit DPH z dokladů a porovnat inkaso",
                          epilog="Příklad: ./alenka dph examples/scenare/dph.md --formy")
    scenario_input(vat)
    add_option(vat, "formy", action="store_true", help="porovnat OSVČ a s.r.o. ze stejné evidence")
    json_option(vat)
    add_option(vat, "subjekt", action="append", default=[], metavar="ID", help="plátce v propojeném plánu")
    selection(vat)
    homes = add_cli_command(commands, "nemovitosti", help="Spočítat daň z nemovitých věcí a řádky přiznání",
                            epilog="Příklad: ./alenka nemovitosti examples/scenare/nemovitosti.md")
    scenario_input(homes)
    json_option(homes)
    selection(homes)
    health = add_cli_command(commands, "prehled", help="Vypsat řádky přehledu pro zdravotní pojišťovnu",
                             description="Řádky přehledu OSVČ pro zdravotní pojišťovnu z roční varianty. Nic neodesílá.",
                             epilog="Příklad: ./alenka prehled examples/scenare/osvc.md")
    scenario_input(health)
    add_option(health, "subjekt", action="append", default=[], metavar="ID", help="jen osoba v propojeném plánu, lze opakovat")
    json_option(health)
    selection(health)


def add_scenarios(commands):
    for name, description in [
            ("pending", "Vypsat otazníky, odhady a u ročních variant také otevřené volby výkladu"),
            ("check", "Ověřit zápis a vstupy v modelu"),
            ("compile", "Vypsat ověřený JSON se zachováním základů a změn"),
            ("show", "Ukázat verzi scénáře, rozbalené vstupy a jejich původ"),
            ("diff", "Porovnat odvozené varianty s jejich základy"),
            ("run", "Spočítat roční varianty"),
            ("vyklady", "Porovnat výklady derivátů nebo zahraničního zápočtu ze stejných podkladů"),
            ("report", "Sestavit zprávu o ročních variantách"),
            ("years", "Spočítat řadu navazujících let")]:
        sample = {"years": "roky", "vyklady": "vyklady"}.get(name, "osvc")
        options = " --ucel dan --obe-korekce" if name == "vyklady" else ""
        sub = add_cli_command(commands, name, help=description, description=description,
                              epilog=f"Příklad: ./alenka {COMMANDS[name][0]} examples/scenare/{sample}.md{options}")
        scenario_input(sub, explain_root=True)
        if name in ("run", "diff", "years", "vyklady"):
            sub.add_argument("--detail", action="store_true", help="v terminálu doplnit podrobný rozpis")
        if name == "run":
            add_option(sub, "souhrn", action="store_true", help="s --json vrátit částky a kontrolu bez úplného dokladu")
        if name == "compile":
            add_option(sub, "czech_names", action="store_true",
                       help="vypsat české názvy polí a voleb, bez této volby zachovat JSON pro dosavadní skripty")
        if name == "pending":
            add_option(sub, "predani", action="store_true", help="přidat poslední výslovně potvrzená pole každého oddílu")
        if name in ("run", "vyklady"):
            add_option(sub, "vety", action="store_true", help="přidat věty k pravidlům do textového výstupu")
        if name != "years":
            selection(sub, name != "pending", linked=name != "pending", parents=name == "diff")
        else:
            subject_option(sub)
        if name != "pending":
            review.add_options(sub, linked=name != "vyklady")
        if name in ("vyklady", "report", "diff"):
            view_options(sub, name == "vyklady")
        if name == "report":
            sub.add_argument("--html", action="store_true", help="HTML místo Markdownu")
            add_option(sub, "share", action="store_true",
                       help="jen výsledek pro jednu nebo dvě volby --varianta, v propojeném plánu pro jeden --subjekt. "
                            "Obsahuje částky a názvy vybraných variant.")
            add_option(sub, "out", type=Path, metavar="SOUBOR", help="nová soukromá zpráva bez přepsání")
        else:
            json_option(sub, "strojový výstup a chyby v JSON")


def add_checks(commands):
    inspect = add_cli_command(commands, "kontrakty", help="Ověřit průběh opcí a futures a hotovost na účtech",
                              description="Kontrola kontraktů a zůstatků podle účtu a měny. "
                                          "Přítomnost zůstatků vyžádáte přes investicniVypis.overitHotovost = ano.")
    scenario_input(inspect)
    selection(inspect, allow_ready=False)
    subject_option(inspect)
    add_option(inspect, "strict", action="store_true",
               help="odmítnout vynechané kontrakty, nesoulad se zadanými zůstatky i neposouzené pohyby")
    json_option(inspect, "pohyby podle ID včetně původu polí")
    proof = add_cli_command(commands, "dukaz", help="Ověřit výsledky ročních variant jádrem Leanu",
                            description="Ke každé roční variantě sestaví větu o jejím výsledku a nechá ji ověřit jádrem Leanu.",
                            epilog="Příklad: ./alenka dukaz examples/scenare/osvc.md")
    scenario_input(proof)
    add_option(proof, "out", type=Path, metavar="SOUBOR.lean", help="uložit ověřený důkaz do nového soukromého souboru")
    json_option(proof)
    selection(proof)


def add_snapshots(commands):
    group = commands.add_parser("snimek", help="Vytvořit nebo porovnat snímky (snapshot, compare)",
                                epilog="Anglicky použijte přímo alenka snapshot nebo alenka compare.")
    actions = group.add_subparsers(title="Snímky výpočtu", metavar="PŘÍKAZ", required=True)
    snapshot = actions.add_parser("vytvor", help="Uložit soukromý snímek vstupu, dokladů a verze modelu",
                                  epilog="Příklad: ./alenka snimek vytvor examples/scenare/osvc.md --vystup ~/plan.json")
    snapshot.add_argument("file", type=Path, metavar="SCÉNÁŘ", help="Markdown nebo vstupní JSON, roční i víceletý")
    add_option(snapshot, "root", type=Path, metavar="ADRESÁŘ", help="kořen pro vložené podklady")
    add_option(snapshot, "out", type=Path, metavar="SNÍMEK.json", help="nový soukromý soubor, jinak standardní výstup")
    json_option(snapshot, "strojové potvrzení a chyby")
    selection(snapshot, linked=True)
    view_options(snapshot)
    review.add_options(snapshot, linked=True)
    compare = actions.add_parser("porovnej", help="Přepočítat uložené zadání nebo porovnat dva snímky",
                                 epilog="Příklad: ./alenka snimek porovnej ~/plan.json")
    compare.add_argument("file", type=Path, metavar="SNÍMEK.json", help="výchozí snímek")
    compare.add_argument("other", type=Path, nargs="?", metavar="NOVÝ.json", help="další snímek místo přepočtu")
    compare.add_argument("--detail", action="store_true", help="v terminálu vypsat i jednotlivé změny")
    add_option(compare, "souhrn", action="store_true", help="s --json vrátit obě kontroly, změny částek a počty změn")
    json_option(compare)
    # Puvodni jednoslovne prikazy sdileji i napovedu a volby se stejnou vetvi snimku.
    for alias, child in (("snapshot", snapshot), ("compare", compare)):
        child.set_defaults(command=alias)
        commands.choices[alias] = child


def command_parser():
    parser = ScenarioParser(
        prog="alenka",
        description="Ze scénáře v Markdownu spočítáte české daně a pojistné. Vstupní soubory zůstanou beze změny.",
        epilog="Začněte příkazem ./alenka porovnej examples/scenare/osvc.md. Návod najdete v doc/rychly-start.md.")
    parser.add_argument("--version", action="store_true", help="verze, revize zdrojů a otisk sestaveného modelu")
    parser.add_argument("--json", dest="root_json", action="store_true",
                        help="strojový výstup pro --version a příkazy podporující --json")
    commands = parser.add_subparsers(dest="command", title="Příkazy", metavar="PŘÍKAZ")
    add_ledgers(commands)
    scenario_init.add_command(commands)
    scenario_catalog.add_command(commands)
    epo.add_command(commands)
    add_scenarios(commands)
    add_checks(commands)
    add_snapshots(commands)
    add_cli_command(commands, "build", help="Sestavit model a ověřit věty v Leanu")
    diagnostics = add_cli_command(commands, "doctor", help="Ověřit místní instalaci a zkušební výpočet")
    json_option(diagnostics, "kontroly v JSON")
    shell = add_cli_command(commands, "completion", help="Vypsat skript pro doplňování příkazů v shellu")
    shell.add_argument("shell", choices=completion.SHELLS, help="shell, ve kterém příkaz používáte")
    return parser, commands.choices


def comparing_views(args):
    """Vyklady maji vlastni prikaz i volbu v porovnani, zprave a snimku."""
    return args.command == "vyklady" or getattr(args, "vyklady", False)


def parse_options(parser, commands):
    """Volba --json v uvodu plati i pro kontroly voleb vybraneho prikazu."""
    args = parser.parse_args()
    if args.version:
        if args.command is not None:
            parser.error("Volbu --version použijte samostatně nebo s --json.")
        return args
    if args.command is None:
        if args.root_json:
            parser.error("Pro --json zadejte příkaz nebo --version.")
        return args

    command = commands[args.command]
    if args.command == "epo" and args.operation == "recalculate" and not args.file and sys.stdin.isatty():
        command.error("Zadejte soubor přiznání nebo ho předejte na standardním vstupu.")
    if args.root_json:
        if not hasattr(args, "json"):
            command.error("Tento příkaz nepodporuje --json.")
        if getattr(args, "html", False):
            command.error("Nelze zadat zároveň --html a --json.")
        args.json = True
    if getattr(args, "souhrn", False) and (not args.json or args.detail or getattr(args, "vety", False)):
        excluded = "--detail a --vety" if args.command == "run" else "--detail"
        command.error(f"Pro --souhrn použijte --json bez {excluded}.")
    if getattr(args, "obe_korekce", False) and not comparing_views(args):
        command.error("Pro --obe-korekce zadejte také --vyklady.")
    if getattr(args, "share", False):
        if not 1 <= len(args.varianta) <= 2 or len(set(args.varianta)) != len(args.varianta):
            command.error("Pro --ke-sdileni vyberte jednu nebo dvě různé varianty pomocí --varianta.")
        if args.vyklady:
            command.error("Pro --ke-sdileni uložte výklad ve scénáři a vynechte --vyklady.")
    return args
