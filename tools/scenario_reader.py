"""Cteni bloku dane, vlozenych podkladu a hodnot bez provadeni uzivatelskeho kodu."""

from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from difflib import get_close_matches
import hashlib
from itertools import chain
import json
from pathlib import Path
import re


def pointer(issue):
    """Ukazeme jen cestu k poli, bez cisel a poznamek z radku se soukromymi udaji."""
    if issue["druh"] not in ("model", "zapis"):
        return None
    field = re.sub(r"^(?:\$\.(?:varianty\[\d+\]\.)?|roky\[\d+\]\.)", "", issue.get("pole", ""))
    if not field or len(field) > 160 or not re.fullmatch(r"[a-zA-Z0-9_.\[\]]+", field):
        return None
    start = field.rfind(".") + 1
    return field, " " * start + "^" * (len(field) - start)


def statement_error(site, line, message, commands):
    word = line.split()[0]
    matches = get_close_matches(word, commands, n=1, cutoff=0.75)
    if matches and matches[0] != word:
        return site.error(f"Neznámý příkaz. Možná jste mysleli `{matches[0]}`.", word)
    return site.error(message)


class ScenarioError(ValueError):
    def __init__(self, *issues, owners=(), ready=False):
        self.issues = issues
        self.owners = owners
        self.ready = ready
        super().__init__("\n".join(
            f"{e['soubor']}:{e['radek']}:{e['sloupec']}: "
            + (e["pole"] + ": " if e.get("pole") else "") + e["zprava"]
            + ("\n" + "\n".join(mark) if (mark := pointer(e)) else "") for e in issues))


@dataclass(frozen=True)
class Source:
    file: str
    line: int = 1
    column: int = 1
    status: str = ""
    origin: str = ""
    confirmed: str = ""

    def annotation(self):
        result = {}
        if self.status:
            result["stav"] = self.status
        if self.origin:
            result["zdroj"] = self.origin
        if self.confirmed:
            result["potvrzeno"] = self.confirmed
        return result

    def position(self):
        return {"soubor": self.file, "radek": self.line, "sloupec": self.column, **self.annotation()}

    def issue(self, message, field=None, kind="zapis"):
        where = self.position()
        if kind in ("zapis", "model"):
            where.pop("zdroj", None)
            where.pop("potvrzeno", None)
        return dict(where, druh=kind, zprava=message, **({"pole": field} if field else {}))

    def error(self, message, field=None):
        return ScenarioError(self.issue(message, field))


QUOTED = r'"(?:[^"\\]|\\.)*"'
KEY = r"[A-Za-z][A-Za-z0-9_]*"
FIELD = rf"{KEY}(?:\.{KEY})*"
ASSIGN = re.compile(rf"({FIELD})\s*=\s*(.*)", re.S)
GROUP = re.compile(rf"({FIELD}):")
REMOVE = re.compile(rf"odeber\s+({FIELD})")
AMOUNT = re.compile(r"((?:[0-9]{1,3}(?:[ \u00a0\u202f][0-9]{3})+|[0-9]+)(?:[.,][0-9]+)?)(?:\s+Kč)?")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")


def blocks(text, name):
    """Cizi blok preskocime cely, vcetne ukazek dane uvnitr delsi ohradky."""
    fence = None
    opened = None
    found = False
    for number, line in enumerate(text.splitlines(), 1):
        marker = FENCE.fullmatch(line)
        if fence is None:
            if marker:
                fence, info = marker.groups()
                body = []
                if info.strip() == "dane":
                    opened = Source(name, number)
                    found = True
                elif info.split()[:1] == ["dane"]:
                    raise Source(name, number).error("Za značkou dane už nic neuvádějte.")
            continue
        if marker and marker[1].startswith(fence) and not marker[2].strip():
            if opened:
                yield opened, body
            opened = fence = None
        elif opened:
            body.append((Source(name, number), line))
    if opened:
        raise opened.error("Blok dane nemá koncovou ohrádku.")
    if not found:
        raise Source(name).error("Chybí blok dane.")


def statements(body):
    """Komentare a zavorky rozpoznavame jen mimo retezce. Hodnotu pak cte parser JSON."""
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
        raise start.error("Neukončený seznam nebo objekt v bloku dane.")


def grouped(body):
    """Odsazeni ma vyznam jen pod hlavickou skupiny v tomtez bloku dane."""
    stack = []
    for site, line in statements(body):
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
        group = GROUP.fullmatch(line)
        if group:
            stack.append((site, prefix + group[1] + ".", None))
        else:
            yield site, line, prefix
    if stack and stack[-1][2] is None:
        raise stack[-1][0].error("Pod skupinu odsaďte alespoň jedno pole.", stack[-1][1][:-1])


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Opakovaný klíč {key}.")
        result[key] = value
    return result


def finite_number(token):
    number = Decimal(token)
    if not number.is_finite() or abs(number.as_tuple().exponent) > 1000:
        raise ValueError("Částka musí být konečné číslo v běžném zápisu.")
    return number


def literal(token, site, field=None):
    """Mimo objekty a seznamy prijimame take cesky zapis castky."""
    match = AMOUNT.fullmatch(token)
    if match:
        token = "".join(match[1].split()).replace(",", ".")
    try:
        value = json.loads(token, parse_float=finite_number, parse_constant=finite_number,
                           object_pairs_hook=unique_object)
    except json.JSONDecodeError as error:
        at = replace(site, line=site.line + error.lineno - 1,
                     column=error.colno + (site.column - 1 if error.lineno == 1 else 0))
        raise at.error("Očekávám částku, hodnotu JSON nebo ? pro chybějící údaj.", field) from None
    except (ValueError, ArithmeticError, RecursionError) as error:
        raise site.error(str(error), field) from None

    def validate(v):
        if v is None:
            raise site.error("Pro odstranění pole použijte odeber, pro chybějící údaj ?.", field)
        if isinstance(v, str) and re.search(r"[\ud800-\udfff]", v):
            raise site.error("Neplatný znak v řetězci.", field)
        if isinstance(v, dict):
            for key, child in v.items():
                if not re.fullmatch(KEY, key):
                    raise site.error("Klíč objektu musí být jméno pole.", field)
                validate(child)
        if isinstance(v, list):
            for child in v:
                validate(child)

    validate(value)
    return value


def assigned_value(match, site, key):
    """Udaje za hodnotou patri k mistu zapisu. Do vstupu modelu jde jen hodnota."""
    token = match[2]
    confirmed = re.search(r"\s+potvrzeno\s+([0-9-]+)$", token)
    if confirmed:
        token = token[:confirmed.start()]
        try:
            if date.fromisoformat(confirmed[1]).isoformat() != confirmed[1]:
                raise ValueError
        except ValueError:
            raise site.error("Za potvrzeno patří platné datum ve tvaru RRRR-MM-DD.", key) from None
    source = re.search(rf"\s+zdroj\s+({QUOTED})$", token)
    origin = ""
    if source:
        token = token[:source.start()]
        origin = literal(source[1], site, key)
        if not origin.strip() or len(origin.splitlines()) != 1 or origin != origin.strip():
            raise site.error("Zdroj musí být neprázdný jednořádkový text bez krajních mezer.", key)
    status = "chybi" if token == "?" else "odhad" if token.startswith("~") else "znamy"
    if confirmed and status != "znamy":
        raise site.error("Datum potvrzení patří jen ke známé hodnotě. Odstraňte ~ nebo doplňte ?.", key)
    site = replace(site, status=status, origin=origin, confirmed=confirmed[1] if confirmed else "")
    if status == "chybi":
        return "?", site
    value = token[1:].lstrip() if status == "odhad" else token
    percent = re.fullmatch(r"([0-9]+)\s*%", value)
    if percent and key.split(".")[-1] in ("podilNaZisku", "podilNaKapitalu", "sazbaSmlouvy", "sazba", "spravnaSazba"):
        return int(percent[1]), site
    at = replace(site, column=site.column + match.start(2) + len(token) - len(value))
    return literal(value, at, key), site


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
    commands = (item for _, body in blocks(text, name) for item in grouped(body))
    first = next(commands, None)
    if first is None:
        raise Source(name).error("Bloky dane neobsahují žádné zadání.")
    site, line, prefix = first
    header = VERSION.fullmatch(line)
    if header and prefix:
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
        message = (f"Nepodporovaná verze scénáře {number}. Toto vydání cz-tax podporuje {supported}. "
                   "Použijte kompatibilní vydání cz-tax.")
        raise ScenarioError(site.issue(message, kind="verze"))
    if header:
        first = next(commands, None)
        if first is None:
            raise site.error("Za verzí chybí zadání v bloku dane.")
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
            raise requested.error(f"Nelze přečíst {name} jako UTF-8.") from None
        version, commands = versioned_commands(text, name, expected, requested)
        return version, expand((*stack, path), commands, version, scope)

    def expand(stack, commands, version, scope):
        for site, line, local in commands:
            prefix = scope + local
            if re.match(r"verze\b", line):
                raise site.error("Verze smí být uvedena jen jednou jako první příkaz souboru.")
            include = re.fullmatch(rf"pouzij\s+({QUOTED})", line)
            if not include:
                if prefix and not (ASSIGN.fullmatch(line) or REMOVE.fullmatch(line)):
                    raise site.error("Do skupiny patří pole, podskupina, pouzij nebo odeber.", prefix[:-1])
                yield site, line, len(stack) > 1, prefix
                continue
            child = reference(root, site, literal(include[1], site), "pouzij")
            _, nested = visit(child, stack, site, version, prefix)
            # Hranice volani udrzuji rozsah hlavicek i pri opakovanem vlozeni tehoz souboru.
            yield site, None, True, ""
            yield from nested
            yield site, None, False, ""

    version, requested = imported_from or (None, Source(path.name))
    return visit(path, (), requested, version)
