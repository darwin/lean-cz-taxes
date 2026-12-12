"""Spolecna napoveda prikazu pro uzivatelske scenare."""

import argparse
from decimal import Decimal, InvalidOperation
import sys


def decimal_amount(text):
    """Chybu cisla vrati argparse i s nazvem prislusne volby."""
    try:
        value = Decimal(text)
    except InvalidOperation:
        value = None
    if value is None or not value.is_finite():
        raise argparse.ArgumentTypeError("zadejte částku jako číslo, například 100 nebo 0.01")
    return value


class HelpFormatter(argparse.HelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, "Použití: " if prefix is None else prefix)

    def start_section(self, heading):
        labels = {"positional arguments": "Argumenty", "optional arguments": "Volby", "options": "Volby"}
        super().start_section(labels.get(heading, heading))


class CliParser(argparse.ArgumentParser):
    def __init__(self, **options):
        super().__init__(formatter_class=HelpFormatter, add_help=False, **options)
        self.add_argument("-h", "--help", action="help", help="zobrazit nápovědu a skončit")

    def add_cash_option(self):
        self.add_argument("--tok", choices=("auto", "prijato", "zaplaceno", "beze-zmeny"), default="auto",
                          help="jak změna pole ovlivní peněžní tok, výchozí auto použije druh pole")

    def add_scan_range(self):
        self.add_argument("--od", type=int, default=0, help="dolní mez v celých Kč, výchozí 0")
        self.add_argument("--do", type=int, required=True, help="horní mez v celých Kč včetně")
        self.add_argument("--krok", type=int, default=1000,
                          help="krok v Kč, výchozí 1 000. Pro úplný průchod zadejte 1.")

    def error(self, message):
        # argparse dodava chyby syntaxe sam. Zachovame nazvy voleb a zadane hodnoty.
        for prefix, label in (("the following arguments are required: ", "Chybí povinné argumenty"),
                              ("unrecognized arguments: ", "Neznámé argumenty")):
            if message.startswith(prefix):
                message = f"{label}: {message[len(prefix):]}"
        if message.startswith("argument "):
            name, _, reason = message.partition(": ")
            if reason.startswith("invalid choice: "):
                value = reason.removeprefix("invalid choice: ").partition(" (")[0]
                message = f"Neplatná volba {value} pro {name}. Možnosti zobrazíte pomocí --help."
            elif reason == "expected one argument":
                message = f"{name} vyžaduje hodnotu"
            elif reason == "expected 2 arguments":
                message = f"{name} vyžaduje dvě hodnoty"
            elif reason.startswith("invalid int value: "):
                message = f"{name} vyžaduje celé číslo"
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: chyba: {message}\n")
