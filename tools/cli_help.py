"""Spolecna napoveda prikazu pro uzivatelske scenare."""

import argparse
from decimal import Decimal, InvalidOperation
import json
import re
import sys

from cli_names import RENAMED_OPTIONS


def decimal_amount(text):
    """Chybu cisla vrati argparse i s nazvem prislusne volby."""
    try:
        value = Decimal(text)
    except InvalidOperation:
        value = None
    if value is None or not value.is_finite():
        raise argparse.ArgumentTypeError("zadejte částku jako číslo, například 100 nebo 0.01")
    return value


def closest(word, choices, cutoff=0.65, *, preferred=None):
    """Nabidneme jednu blizkou moznost. Zapis ani vyber nikdy neopravujeme sami."""
    from difflib import SequenceMatcher
    import unicodedata

    def fold(name):
        return "".join(c for c in unicodedata.normalize("NFD", name.casefold()) if not unicodedata.combining(c))

    if len(word) > 160:
        return None
    matcher = SequenceMatcher(None, "", fold(word))
    best, names = cutoff, set()
    for key in choices:
        if not isinstance(key, str) or not key or len(key) > 160 or not key.isprintable():
            continue
        matcher.set_seq1(fold(key))
        if matcher.real_quick_ratio() < best or matcher.quick_ratio() < best:
            continue
        score = matcher.ratio()
        if score > best:
            best, names = score, set()
        if score == best:
            names.add((preferred or {}).get(key, key))
    if len(names) == 1 and word not in names:
        return next(iter(names))
    return None


class ChoiceError(ValueError):
    """Navrh pro cloveka i agenta pochazi ze stejne nabidky, bez hodnot argumentu."""

    def __init__(self, message, candidate, fallback="", *, renamed=False):
        self.candidate = candidate
        hint = f" Použijte {candidate}." if renamed else f" Možná jste mysleli `{candidate}`."
        super().__init__(message + (hint if candidate else fallback))

    def fields(self):
        return {"zprava": str(self), **({"navrh": self.candidate} if self.candidate else {})}


COMMAND_GROUPS = {
    "Začínáme": ("zaloz", "katalog"),
    "Práce se scénářem": ("otazky", "ukaz", "preloz"),
    "Výpočty": ("spocitej", "porovnej", "roky", "dph", "nemovitosti", "prehled", "vyklady"),
    "Ověření": ("over", "dukaz", "kontrakty"),
    "Zprávy a exporty": ("zprava", "epo", "snimek"),
    "Instalace": ("sestav", "diagnostika", "doplnovani"),
}


class HelpFormatter(argparse.HelpFormatter):
    def add_arguments(self, actions):
        if len(actions) == 1 and isinstance(actions[0], argparse._SubParsersAction) and actions[0].dest == "command":
            items = {a.dest: a for a in actions[0]._get_subactions()}
            for title, names in COMMAND_GROUPS.items():
                self.start_section(title)
                super().add_arguments([items.pop(name) for name in names])
                self.end_section()
            return super().add_arguments(items.values())
        return super().add_arguments(actions)

    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, "Použití: " if prefix is None else prefix)

    def start_section(self, heading):
        labels = {"positional arguments": "Argumenty", "optional arguments": "Volby", "options": "Volby"}
        super().start_section(labels.get(heading, heading))


class CliParser(argparse.ArgumentParser):
    def __init__(self, **options):
        super().__init__(formatter_class=HelpFormatter, add_help=False, **options)
        self.add_argument("-h", "--help", action="help", help="zobrazit nápovědu a skončit")

    def _parse_optional(self, arg_string):
        # Hodnoty za -- sem argparse neposila. Radime jen tam, kde nova volba plati.
        replacement = RENAMED_OPTIONS.get(arg_string)
        if replacement and replacement in self._option_string_actions:
            self.usage_error(ChoiceError(f"Volba {arg_string} už neplatí.", replacement, renamed=True))
        return super()._parse_optional(arg_string)

    def add_cash_option(self):
        self.add_argument("--tok", choices=("auto", "prijato", "zaplaceno", "beze-zmeny"), default="auto",
                          help="jak změna pole ovlivní peněžní tok, výchozí auto použije druh pole")

    def add_scan_range(self):
        self.add_argument("--od", type=int, default=0, help="dolní mez v celých Kč, výchozí 0")
        self.add_argument("--do", type=int, required=True, help="horní mez v celých Kč včetně")
        self.add_argument("--krok", type=int, default=1000,
                          help="krok v Kč, výchozí 1 000. Pro úplný průchod zadejte 1.")

    def switch_hint(self, word):
        names = {"help": "--help", "napoveda": "--help", "nápověda": "--help",
                 "version": "--version", "verze": "--version"}
        flag = names.get(word.removeprefix("--").casefold())
        return flag if flag in self._option_string_actions else None

    def error(self, message):
        # argparse dodava chyby syntaxe sam. Zachovame nazvy voleb a zadane hodnoty.
        for prefix, label in (("the following arguments are required: ", "Chybí povinné argumenty"),
                              ("unrecognized arguments: ", "Neznámé argumenty")):
            if message.startswith(prefix):
                message = f"{label}: {message[len(prefix):]}"
        if message.startswith("ambiguous option: "):
            option, _, matches = message.removeprefix("ambiguous option: ").partition(" could match ")
            message = f"Nejednoznačná volba {option.partition('=')[0]!r}. Možné názvy jsou {matches}."
        if message.startswith("argument "):
            name, _, reason = message.partition(": ")
            if reason.startswith("invalid choice: "):
                value = reason.removeprefix("invalid choice: ").partition(" (")[0]
                option = name.removeprefix("argument ")
                keys = next((a.choices for a in self._actions if a.choices and
                             (a.metavar == option or any(flag in a.option_strings for flag in option.split("/")))), ())
                word = value.strip("'\"")
                if option == "PŘÍKAZ":
                    message = f"Neznámý příkaz {value}."
                    hint = self.switch_hint(word) or closest(word, keys)
                else:
                    message = f"Neplatná volba {value} pro {name}."
                    hint = closest(word, keys)
                message = ChoiceError(message, hint, " Možnosti zobrazíte pomocí --help.")
            elif reason.startswith("not allowed with argument "):
                other = reason.removeprefix("not allowed with argument ")
                message = f"Nelze zadat zároveň {name.removeprefix('argument ')} a {other}."
            elif reason == "expected one argument":
                message = f"{name} vyžaduje hodnotu"
            elif reason == "expected 2 arguments":
                message = f"{name} vyžaduje dvě hodnoty"
            elif reason.startswith("invalid int value: "):
                message = f"{name} vyžaduje celé číslo"
        self.usage_error(message)

    def usage_error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: chyba: {message}\n")


class ScenarioParser(CliParser):
    """Volby terminalu plati pred prikazem i za nim. Podprikaz nesmi prepsat volbu rodice."""

    def __init__(self, **options):
        super().__init__(**options)
        # Nezname argumenty vraci argparse az korenovemu parseru. Napovedu da posledni zvoleny prikaz.
        self.set_defaults(_parser=self)
        self.color = False  # Vlastni pravidla barev i v Pythonu s barevnym argparse.
        self.suggest_on_error = False  # Navrhy pro obe sady nazvu vypise CliParser cesky.
        group = self.add_argument_group("Terminál")
        for flag, text in [
                ("--plain", "původní text bez úprav pro terminál"),
                ("--no-progress", "nezobrazovat průběh na chybovém výstupu"),
                ("--no-color", "bez barev a zvýraznění, stejně jako neprázdné NO_COLOR")]:
            group.add_argument(flag, action="store_true", default=argparse.SUPPRESS, help=text)

    @staticmethod
    def option_args(args):
        return args[:args.index("--")] if "--" in args else args

    def parse_args(self, args=None, namespace=None):
        argv = sys.argv[1:] if args is None else list(args)
        parsed, extra = self.parse_known_args(argv, namespace)
        command = vars(parsed).pop("_parser")
        if extra:
            options = self.option_args(argv)
            for arg in extra:
                if arg.startswith("--") and arg in options:
                    flag = arg.partition("=")[0]
                    hint = command.switch_hint(flag) or closest(flag, command._option_string_actions, cutoff=0.8)
                    command.usage_error(ChoiceError(f"Neznámá volba {flag!r}.", hint))
            command.usage_error("Neznámé argumenty: " + " ".join(extra))
        return parsed

    def output(self, stream):
        # Napovedu a syntakticke chyby tiskne argparse jeste pred dokoncenim rozboru.
        from terminal import terminal
        args = self.option_args(sys.argv[1:])
        return terminal(stream, plain="--plain" in args or "--json" in args, no_color="--no-color" in args)

    def print_start(self):
        from terminal import Terminal
        term = self.output(sys.stdout) or Terminal(80, False)
        steps = [
            ("Sestavit model", "./alenka sestav"),
            ("Ověřit instalaci", "./alenka diagnostika"),
            ("Porovnat ukázkové varianty", "./alenka porovnej examples/scenare/osvc.md"),
            ("Vybrat šablonu a rok", "./alenka zaloz"),
            ("Zobrazit všechny příkazy", "./alenka --help"),
        ]

        def narrow():
            lines = [term.line("V kořeni projektu", "bold")]
            lines.extend(term.line(label) + "\n" + term.line(command, "accent") for label, command in steps)
            return "\n\n".join(lines)

        print(term.line("Alenka  ·  České daně a pojistné ze scénáře v Markdownu", "bold"))
        print()
        print(term.table(("Co chcete udělat", "Příkaz v kořeni projektu"), steps, focus=1, narrow=narrow))
        print()
        print(term.line("První vlastní výpočet najdete v doc/rychly-start.md.", "dim"))

    def print_help(self, file=None):
        file = file or sys.stdout
        term = self.output(file)
        if not term:
            return super().print_help(file)
        for line in self.format_help().splitlines():
            if line.endswith(":") or line.startswith("Použití:"):
                print(term.line(line, "bold"), file=file)
            elif "./alenka" in line:
                print(term.line(line, "ok"), file=file)
            else:
                print(re.sub(r"(?<!\w)--?[a-z][-a-z]*|^    [a-z]+\b",
                             lambda m: term.paint(m[0], "accent"), term.line(line)), file=file)

    def usage_error(self, message):
        if "--json" in self.option_args(sys.argv[1:]):
            fields = message.fields() if isinstance(message, ChoiceError) else {"zprava": str(message)}
            issue = {"druh": "prikaz", **fields}
            self.exit(2, json.dumps({"ok": False, "chyby": [issue]}, ensure_ascii=False) + "\n")
        term = self.output(sys.stderr)
        if not term:
            return super().usage_error(message)
        print(term.pair("Chyba", message, "error"), file=sys.stderr)
        self.exit(2, term.pair("Nápověda", f"./{self.prog} --help", "dim", "accent") + "\n")
