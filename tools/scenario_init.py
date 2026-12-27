"""Zalozeni scenare ze sablony. Zadna uzivatelska data ani volani modelu."""

from pathlib import Path
import shlex
import sys

from cli_names import add_cli_command, add_option
from model_cli import ROOT, money_json
from presentation import year_list
from private_files import saved_message, write_private
from terminal import safe

TEMPLATES = {
    "osvc": "Hlavní živnost se dvěma způsoby výdajů",
    "zamestnani": "Zaměstnání a zaplacené zálohy",
    "vedlejsi": "Zaměstnání a vedlejší živnost",
    "domacnost": "Zaměstnání, děti a úroky z úvěru",
    "roky": "Podnikání ve dvou navazujících letech",
    "manzele": "Dva rodiče a volba, kdo uplatní dítě",
    "spolecnik": "Mzdy a podíly na zisku ve dvou firmách",
    "najem": "Nájem se dvěma způsoby výdajů",
    "investor": "Prodej cenných papírů při zaměstnání",
    "dph": "Tuzemská služba s DPH u plátce",
    "nemovitosti": "Daň z bytu a koeficienty obce",
}
LEDGER_ACTS = {"dph": "sb/2004/235", "nemovitosti": "sb/1992/338"}


def add_command(commands):
    sub = add_cli_command(commands, "init", help="Založit nový scénář podle situace a roku",
                          description="Bez argumentů vás provede výběrem šablony, roku a souboru. "
                                      "Pro náhled zadejte --sablona a --rok bez cílového souboru.",
                          epilog="Příklad: ./alenka zaloz --sablona osvc --rok 2026 --vystup ~/moje-dane/plan.md")
    add_option(sub, "list", action="store_true", help="vypsat šablony a možné počáteční roky")
    add_option(sub, "sablona", choices=TEMPLATES, metavar="NÁZEV",
               help="název z nabídky zaloz --seznam (" + ", ".join(TEMPLATES) + ")")
    add_option(sub, "rok", metavar="ROK", help="rok scénáře, u řady první rok")
    target = sub.add_mutually_exclusive_group()
    target.add_argument("file", type=Path, nargs="?", metavar="SCÉNÁŘ.md", help="nový soubor mimo repozitář")
    add_option(target, "out", type=Path, metavar="SCÉNÁŘ.md", help="jiný zápis cesty k novému souboru")
    sub.add_argument("--json", action="store_true", help="bez dotazů, výsledek a chyby v JSON")


def start_years(periods, name):
    act = LEDGER_ACTS.get(name)
    return sorted(year for year, period in periods.items() if (not act or act in period["acts"])
                  and (name != "roky" or year + 1 in periods))


def catalogue(periods, as_json, term):
    items = [{"sablona": name, "popis": label, "roky": start_years(periods, name)} for name, label in TEMPLATES.items()]
    if as_json:
        return money_json({"sablony": items})
    rows = [(i["sablona"], i["popis"], year_list(i["roky"], compact=bool(term))) for i in items]
    if term:
        return term.table(("Šablona", "Situace", "Počáteční roky"), rows, focus=0)
    return "\n".join("  ".join(row) for row in rows)


def render(name, year):
    """Upravime hlavicky roku, nadpis a otazku k rocni mzde. V proze mohou byt i jina data."""
    from scenario_reader import blocks, statements
    from scenarios import YEAR
    path = ROOT / "examples/sablony" / (name + ".md")
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    offset = None
    for _, body in blocks(text, path.name):
        for site, command in statements(body):
            if year == 2020 and command == "zamestnani = ?":
                indent = " " * (site.column - 1)
                lines[site.line - 1] += indent + "povinnePojistne = ?  # z potvrzení zaměstnavatele za rok 2020\n"
            header = YEAR.fullmatch(command)
            if not header:
                continue
            if offset is None:
                offset = year - int(header[1])
                lines[0] = lines[0].replace(header[1], str(year))
            new = f"rok {int(header[1]) + offset}"
            if header[2]:
                new += f" z {int(header[2]) + offset}"
            lines[site.line - 1] = lines[site.line - 1].replace(command, new, 1)
    return "".join(lines)


def ask(prompt, term):
    print(term.line(prompt, "bold") if term else prompt, end=" ", flush=True)
    return input().strip()


def choose(prompt, options, term):
    while True:
        answer = ask(prompt, term)
        if answer in options:
            return options[answer]
        print("Vyberte jednu z nabízených možností.")


def create(args, term):
    from source_batch import manifest
    periods = {int(year): period for year, period in manifest()["periods"].items()}
    target = args.file or args.out
    name = args.sablona
    year = args.rok
    if args.list:
        if target or name or year:
            raise ValueError("Pro samotný přehled použijte zaloz --seznam bez výběru a cesty.")
        return catalogue(periods, args.json, term)
    interactive = name is None or year is None
    if interactive and (args.json or not sys.stdin.isatty() or not sys.stdout.isatty()):
        raise ValueError("Zadejte --sablona a --rok. Možnosti ukáže alenka zaloz --seznam.")
    if not name:
        choices = {str(n): key for n, key in enumerate(TEMPLATES, 1)}
        for number, key in choices.items():
            label = f"{TEMPLATES[key]} ({key})"
            print(term.pair(number + ".", label, "accent") if term else f"{number}. {label}")
        name = choose("Která situace vám odpovídá?", {**choices, **{k: k for k in TEMPLATES}}, term)
    starts = start_years(periods, name)
    available = {str(y): y for y in starts}
    options = year_list(starts, compact=bool(term))
    if year is None:
        label = "První rok" if name == "roky" else "Rok"
        year = choose(f"{label} ({options})?", available, term)
    elif year not in available:
        raise ValueError(f"Pro šablonu {name} zvolte rok z nabídky {options}.")
    else:
        year = available[year]
    if interactive and not target:
        default = f"~/moje-dane/{year}/{name}.md"
        prompt = f"Kam uložit scénář mimo repozitář? [{default}]"
        target = Path(ask(prompt, term) or default)
    text = render(name, year)
    data = {"ok": True, "sablona": name, "rok": year}
    if target is None or target == Path("-"):
        return money_json(dict(data, markdown=text)) if args.json else text.rstrip("\n")
    target = target.expanduser()
    target.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    write_private(target, text)
    if args.json:
        return money_json(dict(data, soubor=str(target)))
    file = str(target)
    if file.startswith("-"):
        file = "./" + file
    tip = shlex.join([sys.argv[0], "otazky", file])
    if term:
        message = "\n".join([term.pair("✓ Vytvořeno", target, "ok"), term.line("Doplňte údaje označené otazníkem."),
                             term.line(tip, "accent")])
    else:
        message = f"Scénář uložen do {safe(target)}.\nDoplňte údaje označené otazníkem.\n{safe(tip)}"
    return saved_message(message, target, term)


def run(args, term, errors):
    try:
        print(create(args, term))
    except KeyboardInterrupt:
        return 130
    except EOFError:
        print("\nZaložení scénáře bylo přerušeno.", file=sys.stderr)
        return 1
    except BrokenPipeError:
        raise
    except (ValueError, OSError, RuntimeError) as error:
        if args.json:
            print(money_json({"ok": False, "chyby": [{"druh": "init", "zprava": str(error)}]}), file=sys.stderr)
        else:
            print(errors.pair("Chyba", error, "error") if errors else safe(error), file=sys.stderr)
        return 1
    return 0
