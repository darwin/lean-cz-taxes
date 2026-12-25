"""Hlaseni o odmitnutem vstupu ve zdrojich Leanu a porovnani s tim, co priklady skutecne vyvolaly."""

from concurrent.futures import ThreadPoolExecutor
import re

from . import ROOT


def literal(text, start):
    """Pevne casti retezce od uvozovek na pozici `start` a pozice za nim. Vlozene vyrazy {…} vynecha."""
    parts, depth, i = [""], 0, start + 1
    while depth or text[i] != '"':
        if text[i] == '"':
            _, i = literal(text, i)
            continue
        if text[i] == "}":
            depth -= 1
            if not depth:
                parts.append("")
        elif text[i] == "{":
            depth += 1
        elif not depth:
            if text[i] == "\\":
                i += 1
            parts[-1] += text[i]
        i += 1
    return tuple(parts), i + 1


def statements(code):
    """Prikazy `throw`, `mapError` a `forbid` az po posledni odsazeny radek, tedy s obema vetvemi podminky."""
    indent = lambda i: len(code[i:]) - len(code[i:].lstrip(" "))
    for match in re.finditer(r"\b(?:throw|mapError|forbid)\b", code):
        i, depth = match.end(), 0
        outer = indent(code.rfind("\n", 0, i) + 1)
        while depth >= 0 and (depth or code[i] != "\n" or indent(i + 1) > outer):
            if code[i] == '"':
                _, i = literal(code, i)
                continue
            depth += {"(": 1, ")": -1}.get(code[i], 0)
            i += 1
        yield code[match.end():i]


def texts(code):
    """Retezce v kodu bez nazvu poli v seznamech a bez samotne interpunkce."""
    i, listed, found = 0, 0, set()
    while i < len(code):
        if code[i] == '"':
            parts, i = literal(code, i)
            if not listed and not code.startswith(" ::", i) and any(len(part.strip()) > 1 for part in parts):
                found.add(parts)
            continue
        listed += {"[": 1, "]": -1}.get(code[i], 0)
        i += 1
    return found


def messages(module):
    """Hlaseni modulu vcetne tech, ktera sklada pomocna funkce z tehoz souboru."""
    code = (ROOT / "model" / module).read_text(encoding="utf-8")
    helpers = dict(re.findall(r"^(?:private )?def (?:\w+\.)*(\w+)\b(.*?)(?=\n\n|\Z)", code, re.M | re.S))
    found = set()
    for statement in statements(code):
        found |= texts(statement)
        for name in helpers.keys() & set(re.findall(r"\w+", statement)):
            found |= {parts for parts in texts(helpers[name]) if any(" " in part.strip() for part in parts)}
    return found


def check(test, module, cases, call, unreachable=()):
    """Kazdy vstup skonci chybou se svym duvodem a kazde hlaseni modulu vyvola aspon jeden z nich."""
    jobs = [(message, value) for message, values in cases.items() for value in values]
    with ThreadPoolExecutor() as pool:
        errors = list(pool.map(lambda job: call(job[1]), jobs))
    for (message, value), error in zip(jobs, errors):
        with test.subTest(message, value=value):
            test.assertIn(message, error)
    seen = "\n".join(errors)
    # Tecku na konci duvodu vynecha hlaseni, ktere duvod cituje uvnitr vety.
    pattern = lambda parts: ".*".join(map(re.escape, parts)).removesuffix(r"\.")
    silent = {"…".join(parts) for parts in messages(module) if not re.search(pattern(parts), seen)}
    test.assertEqual(silent, set(unreachable))
