"""Cteni bloku scenare, vlozenych podkladu a hodnot bez provadeni uzivatelskeho kodu."""

from dataclasses import dataclass, field, replace
import hashlib
from itertools import chain
from pathlib import Path
import re

from cli_help import ChoiceError, closest
from scenario_values import FIELD, PATH, QUOTED, route, text_value


def model_path_error(error):
    return re.match(r"(?:chyba: )?(?:rok \d+: )?(?:\$\.(?:varianty|pruzkumy)|roky)\[", str(error))


def plain_path(path):
    """Cesta z chyby modelu bez obalu, ve kterem model dostava roky a varianty."""
    return re.sub(r"^(?:\$\.(?:varianty\[\d+\]\.?)?|roky\[\d+\]\.)", "", path)


def pointer(issue):
    """Ukazeme jen cestu k poli, bez cisel a poznamek z radku se soukromymi udaji."""
    if issue["druh"] not in ("model", "zapis"):
        return None
    field = issue.get("zadano") or plain_path(issue.get("pole", ""))
    if not field or len(field) > 160 or not re.fullmatch(r"[a-zA-Z0-9_.\[\]]+", field):
        return None
    start = field.rfind(".") + 1
    return field, " " * start + "^" * (len(field) - start)


def position(issue):
    return f"{issue['soubor']}:{issue['radek']}:{issue['sloupec']}"


def statement_error(site, line, message, commands):
    word = line.split()[0]
    if hint := closest(word, commands, cutoff=0.75):
        return site.error(ChoiceError("Neznámý příkaz.", hint), word)
    return site.error(message)


def diagnostic_fields(entry):
    """Otazky a podklady nesou i puvod a drivejsi castky. V chybe staci ukazat misto."""
    if isinstance(entry, list):
        return [diagnostic_fields(v) for v in entry]
    if isinstance(entry, dict):
        return {k: diagnostic_fields(v) for k, v in entry.items() if k not in ("zdroj", "potvrzeno", "zmena")}
    return entry


class ScenarioError(ValueError):
    def __init__(self, *issues, owners=(), ready=False, command=None):
        self.command = command
        self.issues = tuple(map(diagnostic_fields, issues))
        self.owners = owners
        self.ready = ready
        # Chyba cilove cesty nebo sestaveni nema misto ve scenari.
        super().__init__("\n".join(
            (position(e) + ": " if "soubor" in e else "")
            + (e["pole"] + ": " if e.get("pole") else "") + e["zprava"]
            + ("\n" + "\n".join(mark) if (mark := pointer(e)) else "") for e in issues))


# Od nejjistejsiho. Spolecny stav nekolika mist urci to nejmene jiste.
STATUSES = ("", "znamy", "odhad", "chybi")


@dataclass(frozen=True)
class Shift:
    """Zapis zmeny. Stav a potvrzeni patri samotne zmene, u jejiho mista stoji spolecne se zakladem.
    `where` je vyber mesicu nebo polozek, pokud zapis menil jen cast hodnoty."""
    text: str
    status: str
    confirmed: str
    base: "Source" = None
    before: object = None
    exact: object = None
    where: str = ""

    def note(self, describe):
        note = {"zapis": self.text, "pred": self.before}
        if self.where:
            note["vyber"] = self.where
        if self.exact is not None:
            note["presne"] = self.exact
        if self.confirmed:
            note["potvrzeno"] = self.confirmed
        return dict(note, puvod=describe(self.base))


@dataclass(frozen=True)
class Source:
    file: str
    line: int = 1
    column: int = 1
    status: str = ""
    origin: str = ""
    confirmed: str = ""
    children: tuple = ()
    spelling: str = ""
    aliases: tuple = ()
    crowns: bool = False
    # Ve snimku uz misto zapisu neni. Pole jednoho odhadu v nem drzi pohromade jejich spolecna cesta.
    shared: str = ""
    # Hodnota pred zmenou muze byt seznam. Mista proto porovnavame bez ni.
    shift: Shift = field(default=None, compare=False)

    def changed(self, text):
        return replace(self, shift=Shift(text, self.status, self.confirmed))

    def onto(self, base):
        """Zmenena hodnota je jista a potvrzena, jen kdyz to plati o zmene i o jejim zakladu."""
        return replace(self, status=max(self.shift.status, base.status, key=STATUSES.index),
                       confirmed=min(self.shift.confirmed, base.confirmed), crowns=self.crowns or base.crowns,
                       shift=replace(self.shift, base=base))

    def agreed(self, other):
        """Stejnou hodnotu uvedly dve varianty. Jista je, jen kdyz ji zadna z nich neodhaduje."""
        return max(self, other, key=lambda site: max(STATUSES.index(part.status) for part in (site, *dict(site.children).values())))

    def unresolved(self):
        """Otaznik nebo odhad muze byt az v zakladu, ze ktereho zmena vychazi."""
        inherited = self.shift and self.shift.base and self.shift.status != self.status
        return self.shift.base.unresolved() if inherited else self

    def entry(self):
        return self.shared or (self.file, self.line, self.column)

    def annotation(self):
        result = {}
        if self.status:
            result["stav"] = self.status
        if self.origin:
            result["zdroj"] = self.origin
        if self.confirmed:
            result["potvrzeno"] = self.confirmed
        if self.shift and self.shift.base:
            result["zmena"] = self.shift.note(Source.annotation)
        return result

    def position(self):
        result = {"soubor": self.file, "radek": self.line, "sloupec": self.column, **self.annotation()}
        if "zmena" in result:
            result["zmena"] = self.shift.note(Source.position)
        return result

    def issue(self, message, field=None, kind="zapis"):
        where = diagnostic_fields(self.position())
        if isinstance(message, ChoiceError):
            if message.candidate:
                where["navrh"] = message.candidate
            message = str(message)
        if kind in ("zapis", "model") and self.spelling:
            where["zadano"] = self.spelling
            message += f" (cesta {self.spelling})"
        return dict(where, druh=kind, zprava=message, **({"pole": field} if field else {}))

    def error(self, message, field=None, *, command=None):
        return ScenarioError(self.issue(message, field), command=command)


ASSIGN = re.compile(rf"({FIELD})\s*([+-]?[=:])\s*(.*)", re.S)
GROUP = re.compile(rf"({FIELD})\s*([+-]?):")
REMOVE = re.compile(rf"odeber\s+({FIELD})")
SEVERAL = re.compile(rf"(odeber\s+)?({FIELD}(?:\s*,\s*{FIELD})+)(?(1)$|(?=\s*[+-]?[=:]))")
ITEM = re.compile(r"-[ \t]+(.+)", re.S)
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
INDENTED = re.compile(r"\s+(`{3,}|~{3,})\s*(\S+).*")
SCENARIO_TAG = "alenka"
# Znacky podle drivejsich nazvu. Soubory uzivatelu s nimi zustavaji platne.
LEGACY_TAGS = ("berne", "dane")
TAGS = (SCENARIO_TAG, *LEGACY_TAGS)


def known_tag(word):
    """Preklep ve znacce by jinak cely blok bez upozorneni vynechal."""
    return re.sub(r"[^a-z]", "", word.casefold()) in TAGS


def blocks(text, name):
    """Cizi blok preskocime cely, vcetne ukazek scenare uvnitr delsi ohradky."""
    fence = None
    opened = None
    found = False
    for number, line in enumerate(text.splitlines(), 1):
        marker = FENCE.fullmatch(line)
        if fence is None:
            if marker:
                fence, info = marker.groups()
                body = []
                words = info.split(maxsplit=1)
                if words and words[0] in TAGS:
                    tag = words[0]
                    opened = Source(name, number)
                    if len(words) > 1:
                        raise opened.error(f"Za značkou {tag} už nic neuvádějte.")
                    found = True
                elif words and known_tag(words[0]):
                    raise Source(name, number).error(f"Blok scénáře označte přesně {SCENARIO_TAG}, malými písmeny.")
            elif (hidden := INDENTED.fullmatch(line)) and known_tag(hidden[2]):
                raise Source(name, number).error(f"Blok {SCENARIO_TAG} odsaďte nejvýše třemi mezerami.")
            continue
        if marker and marker[1].startswith(fence) and not marker[2].strip():
            if opened:
                yield opened, body
            opened = fence = None
        elif opened:
            body.append((Source(name, number), line))
    if opened:
        raise opened.error(f"Blok {tag} nemá koncovou ohrádku.")
    if not found:
        raise Source(name).error(f"Chybí blok {SCENARIO_TAG}.")


def statements(body):
    """Komentare a zavorky rozpoznavame jen mimo retezce."""
    lines = []
    level = 0
    for site, line in body:
        for token in re.finditer(QUOTED + r"|[#{}\[\]]", line):
            if token[0] == "#":
                line = line[:token.start()]
                break
            if token[0] in ("[", "{"):
                level += 1
            if token[0] in ("]", "}"):
                level -= 1
        if not lines:
            if not line.strip():
                continue
            start = replace(site, column=len(line) - len(line.lstrip()) + 1)
            line = line.lstrip()
        lines.append(line.rstrip())
        if level <= 0:
            yield start, "\n".join(lines)
            lines = []
            level = 0
    if lines:
        raise start.error("Neukončený seznam nebo objekt v bloku scénáře.")


@dataclass(frozen=True)
class Command:
    site: Source
    line: str
    prefix: str = ""
    rows: tuple = ()


def object_rows(lines, index, parent):
    """Pomlcka zacina novy objekt, dalsi pole zarovname s prvnim za pomlckou."""
    indent = lines[index][0].column
    rows = []
    while index < len(lines) and lines[index][0].column > parent.column:
        site, line = lines[index]
        item = ITEM.fullmatch(line)
        if not item or site.column != indent:
            raise site.error("Další objekt začněte stejně odsazenou pomlčkou a prvním polem.")
        first = replace(site, column=site.column + item.start(1))
        row = [(first, item[1])]
        index += 1
        while index < len(lines) and lines[index][0].column > indent:
            row.append(lines[index])
            index += 1
        rows.append(tuple(grouped(row, first.column)))
    return tuple(rows), index


def separate(site, line):
    """Vyctena pole jsou zkratka za samostatne prikazy. Ostatni jmena nahradime mezerami, hodnota zustane ve svem sloupci."""
    several = SEVERAL.match(line)
    if not several:
        yield site, line
        return
    start, end = several.span(2)
    for name in re.finditer(FIELD, several[2]):
        blank = " " * name.start(), " " * (end - start - name.end())
        own = line[:start] + blank[0] + name[0] + blank[1] + line[end:]
        yield replace(site, column=site.column + len(own) - len(own.lstrip())), own.strip()


def checked(site, line):
    """Chybu ve vyberu radku ohlasime na jejim miste, jeste nez cestu spojime s hlavickou skupiny."""
    if "[" in line and (target := REMOVE.fullmatch(line) or ASSIGN.fullmatch(line)):
        route(target[1], replace(site, column=site.column + target.start(1)))
    return line


def grouped(lines, row_indent=None):
    """Odsazeni ma vyznam jen pod hlavickou skupiny v tomtez bloku scenare."""
    stack = []
    index = 0
    while index < len(lines):
        site, line = lines[index]
        index += 1
        while stack and site.column <= stack[-1][0].column:
            header, prefix, indent = stack.pop()
            if indent is None:
                raise header.error("Pod skupinu odsaďte alespoň jedno pole.", prefix[:-1])
        prefix = ""
        if stack:
            header, prefix, indent = stack[-1]
            if indent is None:
                stack[-1] = header, prefix, site.column
            elif site.column != indent:
                raise site.error(f"Pole stejné skupiny zarovnejte na sloupec {indent}.", prefix[:-1])
        elif row_indent and site.column != row_indent:
            raise site.error(f"Další pole objektu zarovnejte na sloupec {row_indent}.")
        group = GROUP.fullmatch(line)
        if group:
            checked(site, line)
            if index < len(lines) and lines[index][0].column > site.column and ITEM.fullmatch(lines[index][1]):
                rows, index = object_rows(lines, index, site)
                yield Command(site, line, prefix, rows)
            elif group[2]:
                raise site.error(f"Za {group[2]}: uveďte položky, nebo pod něj odsaďte řádky s pomlčkou.", prefix + group[1])
            else:
                stack.append((site, prefix + group[1] + ".", None))
        elif line.startswith("-"):
            raise site.error("Pomlčka s polem patří pod název seznamu zakončený dvojtečkou.")
        elif line.endswith(":") and SEVERAL.match(line):
            raise site.error("Skupinu nebo seznam řádků otevřete vždy pro jedno pole.")
        else:
            for place, command in separate(site, line):
                yield Command(place, checked(place, command), prefix)
    if stack and stack[-1][2] is None:
        raise stack[-1][0].error("Pod skupinu odsaďte alespoň jedno pole.", stack[-1][1][:-1])


def reference(root, site, target, command):
    """Cestu vyhodnotime vuci souboru prikazu a zkontrolujeme skutecny cil odkazu."""
    if not target or Path(target).is_absolute() or ":" in target or "\x00" in target:
        raise site.error(f"{command} vyžaduje relativní cestu k místnímu souboru.")
    try:
        child = ((root / site.file).parent / target).resolve()
    except (OSError, RuntimeError):
        raise site.error("Cestu k podkladu nelze rozbalit.") from None
    suffixes = {"prevezmi": (".md", ".json"), "csv": (".csv",), "pouzij": (".md",)}[command]
    if not child.is_relative_to(root) or child.suffix.lower() not in suffixes:
        raise site.error(f"Podklad musí být soubor {' nebo '.join(suffixes)} uvnitř kořene scénářů.")
    return child


def read_local(path, root, requested, fingerprints):
    """Otisk pocitame z tech samych bajtu, ktere se zpracuji."""
    name = path.relative_to(root).as_posix()
    try:
        if not path.is_file():
            raise requested.error(f"Podklad {name} není dostupný soubor.")
        raw = path.read_bytes()
    except OSError:
        raise requested.error(f"Nelze přečíst {name}.") from None
    if fingerprints is not None:
        digest = hashlib.sha256(raw).hexdigest()
        if fingerprints.setdefault(name, digest) != digest:
            raise requested.error(f"Podklad {name} se během překladu změnil.")
    return raw


# Chybejici hlavicka ma vzdy vyznam verze 1, i po pridani dalsich verzi.
SUPPORTED_VERSIONS = (1,)
VERSION = re.compile(r"verze\s+([1-9][0-9]*)")


def versioned_commands(text, name, expected, requested):
    """Verze patri jednomu souboru. Overime ji pred rozbalenim prvniho pouzij."""
    commands = (item for _, body in blocks(text, name) for item in grouped(list(statements(body))))
    first = next(commands, None)
    if first is None:
        raise Source(name).error("Bloky scénáře neobsahují žádné zadání.")
    site, line = first.site, first.line
    header = VERSION.fullmatch(line)
    if header and first.prefix:
        raise site.error("Verze patří na začátek souboru před všechny skupiny.")
    if header:
        number = header[1]
    else:
        if re.match(r"verze\b", line):
            raise site.error("Použijte verze a kladné celé číslo bez úvodních nul, například verze 1.")
        number = "1"

    versions = tuple(map(str, SUPPORTED_VERSIONS))
    if expected is not None and number != str(expected):
        origin = "" if header else " (bez uvedené verze)"
        message = (f"Soubor {name} používá verzi {number}{origin}. Odkaz v {requested.file}:{requested.line} "
                   f"vyžaduje verzi {expected}. Sjednoťte verze propojených souborů migrací.")
        raise ScenarioError(site.issue(message, kind="verze"))
    if number not in versions:
        supported = ", ".join(f"verzi {v}" for v in versions)
        message = (f"Nepodporovaná verze scénáře {number}. Toto vydání podporuje {supported}. "
                   "Použijte kompatibilní vydání nástroje.")
        raise ScenarioError(site.issue(message, kind="verze"))
    if header:
        first = next(commands, None)
        if first is None:
            raise site.error("Za verzí chybí zadání scénáře.")
    return int(number), chain([first], commands)


def read_files(entry, root=None, fingerprints=None, *, imported_from=None):
    """Povolime jen mistni podklady v adresari scenare, i po rozbaleni symbolickych odkazu."""
    path = Path(entry).resolve()
    root = Path(root).resolve() if root else path.parent
    if not path.is_relative_to(root):
        raise Source(path.name).error("Vstup je mimo zvolený kořen scénářů.")

    def visit(path, stack, requested, expected, scope=""):
        name = path.relative_to(root).as_posix()
        if path in stack:
            chain = " → ".join(p.relative_to(root).as_posix() for p in (*stack, path))
            raise requested.error(f"Cyklus v podkladech: {chain}")
        if len(stack) >= 32:
            raise requested.error("Příliš hluboké vnoření podkladů.")
        try:
            text = read_local(path, root, requested, fingerprints).decode("utf-8-sig")
        except UnicodeError:
            raise requested.error(f"Nelze přečíst {name} jako UTF-8. "
                                  "Uložte soubor v textovém editoru znovu s kódováním UTF-8.") from None
        version, commands = versioned_commands(text, name, expected, requested)
        return version, expand((*stack, path), commands, version, scope)

    def expand(stack, commands, version, scope):
        for command in commands:
            site, line = command.site, command.line
            prefix = scope + command.prefix
            if re.match(r"verze\b", line):
                raise site.error("Verze smí být uvedena jen jednou jako první příkaz souboru.")
            include = re.fullmatch(rf"pouzij\s+({PATH})", line)
            if not include:
                if re.match(r"pouzij\s", line):
                    raise site.error('Za pouzij uveďte cestu. Cestu s mezerami uzavřete do uvozovek.')
                if prefix and not (ASSIGN.fullmatch(line) or REMOVE.fullmatch(line)):
                    raise site.error("Do skupiny patří pole, podskupina, pouzij nebo odeber.", prefix[:-1])
                yield replace(command, prefix=prefix), len(stack) > 1
                continue
            child = reference(root, site, text_value(include[1], site), "pouzij")
            _, nested = visit(child, stack, site, version, prefix)
            # Hranice volani udrzuji rozsah hlavicek i pri opakovanem vlozeni tehoz souboru.
            boundary = Command(site, "")
            yield boundary, True
            yield from nested
            yield boundary, False

    version, requested = imported_from or (None, Source(path.name))
    return visit(path, (), requested, version)
