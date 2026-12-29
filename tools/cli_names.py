"""Verejne nazvy prikazu a voleb. Klice odpovidaji hodnotam uvnitr programu."""

# Prvni tvar pouziva napoveda, oba tvary sdileji tentyz parser.
COMMANDS = {
    "init": ("zaloz", "init"),
    "katalog": ("katalog", "catalog"),
    "pending": ("otazky", "pending"),
    "show": ("ukaz", "show"),
    "compile": ("preloz", "compile"),
    "run": ("spocitej", "run"),
    "diff": ("porovnej", "diff"),
    "years": ("roky", "years"),
    "dph": ("dph", "vat"),
    "nemovitosti": ("nemovitosti", "property"),
    "prehled": ("prehled", "health-report"),
    "vyklady": ("vyklady", "interpretations"),
    "check": ("over", "check"),
    "dukaz": ("dukaz", "proof"),
    "kontrakty": ("kontrakty", "contracts"),
    "report": ("zprava", "report"),
    "epo": ("epo",),
    "guide": ("navod", "guide"),
    "recalculate": ("prepocitej", "recalculate"),
    "anonymize": ("anonymizuj", "anonymize"),
    "export": ("export",),
    "build": ("sestav", "build"),
    "doctor": ("diagnostika", "doctor"),
    "completion": ("doplnovani", "completion"),
}

OPTIONS = {
    "list": ("--seznam", "--list"),
    "sablona": ("--sablona", "--template"),
    "rok": ("--rok", "--year"),
    "out": ("--vystup", "--out"),
    "share": ("--ke-sdileni", "--share"),
    "root": ("--koren", "--root"),
    "varianta": ("--varianta", "--variant"),
    "ready": ("--pripravene", "--ready"),
    "czech_names": ("--ceske-nazvy", "--czech-names"),
    "pruzkum": ("--pruzkum", "--survey"),
    "subjekt": ("--subjekt", "--subject"),
    "ucel": ("--ucel", "--purpose"),
    "strict": ("--striktni", "--strict"),
    "predani": ("--predani", "--handover"),
    "souhrn": ("--souhrn", "--summary"),
    "vety": ("--vety", "--theorems"),
    "vyklady": ("--vyklady", "--interpretations"),
    "obe_korekce": ("--obe-korekce", "--both-corrections"),
    "formy": ("--formy", "--forms"),
    "formular": ("--formular", "--form"),
    "base": ("--zaklad", "--base"),
    "fu": ("--fu", "--tax-office"),
    "friend": ("--ptam-se-pro-kamarada", "--asking-for-a-friend"),
}

RENAMED_OPTIONS = {"--prisne": OPTIONS["strict"][0]}


def add_cli_command(group, key, **kwargs):
    name, *aliases = COMMANDS[key]
    parser = group.add_parser(name, aliases=aliases, **kwargs)
    # argparse jinak uklada presne ten tvar, ktery prisel na prikazove radce.
    parser.set_defaults(**{group.dest: key})
    return parser


def add_option(parser, key, **kwargs):
    return parser.add_argument(*OPTIONS[key], dest=key, **kwargs)
