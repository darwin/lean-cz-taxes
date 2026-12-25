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


def messages(module):
    """Texty za `throw` a `mapError` do konce radku, v zavorce do jejiho konce vcetne obou vetvi podminky."""
    text = (ROOT / "model" / module).read_text(encoding="utf-8")
    found = set()
    for match in re.finditer(r"\b(?:throw|mapError)\b", text):
        i, depth = match.end(), 0
        while depth >= 0 and (depth or text[i] != "\n"):
            if text[i] == '"':
                parts, i = literal(text, i)
                if any(len(part.strip()) > 1 for part in parts):
                    found.add(parts)
                continue
            depth += {"(": 1, ")": -1}.get(text[i], 0)
            i += 1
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
