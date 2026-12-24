"""Cte v textu predpisu odkazy na paragrafy, odstavce, pismena a body.

Zkratka (`odst. 4`) navazuje na predchozi clen odkazu, cele slovo (`odstavce 4`) se vztahuje k mistu,
kde text stoji. Seznam a rozsah maji vic cilu. Oznaceni predpisu za odkazem plati pro celou skupinu.
"""

import re
from typing import NamedTuple, Optional

LEVELS = ("par", "odst", "pism", "bod")
PAR, ODST, PISM, BOD = range(4)

# Na zacatku vety stoji velke pismeno.
UNIT = re.compile(
    r"(?<!\w)(?:(?P<par>§§? ?|(?=\d+[a-z]* odst\. \d))|(?P<odst>odst\. ?|[Oo]dstav(?:ec|ce|ci|cem|ců|cích|cům)\b ?)"
    r"|(?P<pism>písm\. ?|[Pp]ísmen(?:o|a|e|i|u|em|ech|ům|y)?\b ?)|(?P<bod>[Bb]od(?:u|ě|em|y|ů|ech|ům)?\b ?)"
    r"|(?P<article>(?:čl\.|článk\w+) ?(?=[\dIVXL])|příloh\w+ (?:č\. )?(?=[\dIVXL])))")
LABELS = (r"\d+[a-z]{0,4}(?!\w)", r"\d+[a-z]?(?!\w)", r"[a-z]{1,2}(?=\))", r"\d+(?!\w)")
LABELS = tuple(re.compile(label) for label in LABELS)
ARTICLE = re.compile(r"[\dIVXL]+[a-z]?(?!\w)")
# Cislo za spojkou nepatri k odkazu, pokud jde o mnozstvi, datum nebo cast vetsiho cisla.
QUANTITY = re.compile(r"\.\d|,\d| ?(?:%|Kč|\d|násob|procent|kalendářn|měsíc|dn[ůíye]|let\b|let[ay]\b|rok|hodin|tis|mil)|\. (?:"
                      r"led|úno|břez|dub|květ|červ|srp|září|říj|list|pros)")
JOIN = re.compile(r"(?:, (?:popřípadě|případně|nebo|anebo|a)|,| až| anebo| nebo| popřípadě| případně| ani| i| a) ")
ORDINAL = r"(?:prvn|druh|třet|čtvrt|pát|šest|sedm|osm|devát|desát|posledn)\w*"
# Blizsi urceni mista uvnitr ustanoveni existenci cile nemeni.
DETAIL = re.compile(rf",? (?:(?:v )?část\w* )?vět\w+ (?:{ORDINAL}(?:(?:,| a| nebo| až) (?:vět\w+ )?{ORDINAL})*|(?:před|za) středníkem)"
                    rf"(?: (?:části věty )?(?:před|za) středníkem)?|,? (?:v )?(?:úvodní|závěrečn\w+) část\w* ustanovení")
FOOTNOTE = re.compile(r"\d+[a-z]*\)")
PROSE = re.compile(r"(?:\b(?:t[oeě]\w*|předchoz\w+|uveden\w+|každ\w+|jednotliv\w+|příslušn\w+|témže|procentní\w*|hodnot\w+|více|některé\w*|značk\w+|zařízení|nejnižš\w+) "
                   r"|\bv )$")

SAME = re.compile(r" (?:tohoto zákona|tohoto předpisu)\b")
EARLIER = re.compile(r" dosavadního zákona\b")
# Odkaz do vyslovne urceneho zneni nemusi mit cil v tom, ktere prave ctu.
DATED = re.compile(r",? ve znění (?:účinném|platném)\b")
NUMBERED = re.compile(r",? (?:\w+ )?(?:zákona|zákonného opatření|nařízení|vyhlášky|dekretu)(?: [^.,;()§]{0,60}?)? č\. (\d+)/(\d{4}) Sb\.")
# Jiny predpis bez cisla. Nazev ze `TITLES` urci predpis, ktery mame v podkladech.
OTHER = re.compile(r" (?:(?:uvedeného|zvláštního|jiného|zvláštních|jiných|\w+(?:ho|ých)) )?(?:(?:právní\w+ )?předpis\w*|zákon\w*|řádu|"
                   r"nařízení (?=\(|Evropsk|Komise|Rady|o |vlády)|směrnice|vyhlášky|[Ss]mlouvy o)\b")
TITLES = tuple((re.compile(pattern), act) for pattern, act in (
    (r"zákona (?:o daních z příjmů|upravujícího daně z příjmů)", "sb-1992-586"),
    (r"zákona (?:o dani|upravujícího daň) z nemovitých věcí", "sb-1992-338"),
    (r"zákona (?:o|upravujícího) pojistné\w* na sociální zabezpečení", "sb-1992-589"),
    (r"zákona (?:o|upravujícího) pojistné\w* na (?:veřejné|všeobecné) zdravotní pojištění", "sb-1992-592"),
    (r"zákona (?:o|upravujícího) důchodové\w* pojištění", "sb-1995-155"),
    (r"zákona (?:o veřejném zdravotním|upravujícího veřejné zdravotní) pojištění", "sb-1997-48"),
    (r"zákona (?:o dani|upravujícího daň) z přidané hodnoty", "sb-2004-235"),
    (r"zákona (?:o nemocenském|upravujícího nemocenské) pojištění", "sb-2006-187"),
    (r"daňového řádu", "sb-2009-280"),
    (r"občanského zákoníku", "sb-2012-89")))


class Target(NamedTuple):
    """Adresa `(par, odst, pism, bod)` a u rozsahu i jeho posledni clen."""
    first: tuple
    last: Optional[tuple] = None


class Reference(NamedTuple):
    start: int
    end: int
    kind: str       # same, act, other, dated, article, prose, unread
    act: Optional[str]
    targets: tuple


def location(path):
    """Adresa uzlu podle ELI cesty. Hlavy, dily a oddily ji nemeni."""
    found = dict(re.findall(r"(?:^|/)(par|odst|pism|bod)_([^/:]+)", path))
    return tuple(found.get(level) for level in LEVELS)


def _targets(text, position, here):
    """Precte skupinu odkazu od zacatku prvniho clenu. Vrati cile a konec, bez citelneho cisla None."""
    targets, address, level, article = [], (None,) * 4, None, False
    joined = until = False
    end = position
    while True:
        unit = UNIT.match(text, position)
        if unit and unit["article"]:
            label = ARTICLE.match(text, unit.end())
            if targets and not article or not label:
                break
            article, address, level = True, ("čl.", None, None, None), PAR
            if joined or not targets:
                targets.append(Target(address))
            position = end = label.end()
        elif unit:
            new = LEVELS.index(unit.lastgroup)
            label = LABELS[new].match(text, unit.end())
            deeper = bool(targets) and not joined
            if not label or deeper and new <= level:
                break
            word = new in (ODST, PISM) and "." not in unit[0]
            base = here if not targets or word and joined and not article else address
            address = (*(() if new == PAR else base[:new]), label[0], *(None,) * (3 - new))
            level = new
            if deeper:
                previous = targets.pop()
                targets.append(Target(previous.first, address) if previous.last else Target(address))
            elif until:
                targets.append(Target(targets.pop().first, address))
            else:
                targets.append(Target(address))
            position = end = label.end() + (new == PISM)
        elif joined:
            label = LABELS[level].match(text, position)
            if level == BOD and not label:
                label = LABELS[PISM].match(text, position)
                level = PISM if label else level
            elif level == ODST:
                paragraph = LABELS[PAR].match(text, position)
                if paragraph and text.startswith(" odst.", paragraph.end()):
                    label, level = paragraph, PAR
            if not label or QUANTITY.match(text, label.end()):
                break
            address = (*address[:level], label[0], *(None,) * (3 - level))
            targets.append(Target(targets.pop().first, address) if until else Target(address))
            position = end = label.end() + (level == PISM)
        else:
            break
        joined = until = False
        if text[position:position + 1] == " " and UNIT.match(text, position + 1):
            position += 1
            continue
        detail = DETAIL.match(text, position)
        if detail:
            position = detail.end()
            if text[position:position + 1] == " " and UNIT.match(text, position + 1):
                position += 1
                continue
        join = JOIN.match(text, position)
        if not join:
            break
        position, joined, until = join.end(), True, join[0] == " až "
    return (tuple(targets), end, article) if targets else None


def _act(text, position):
    """Predpis podle slov hned za odkazem: druh odkazu a pripadne cislo predpisu."""
    detail = DETAIL.match(text, position)
    position = detail.end() if detail else position
    note = FOOTNOTE.match(text, position)
    position = note.end() if note else position
    if EARLIER.match(text, position):
        return "dated", None
    same = SAME.match(text, position)
    numbered = NUMBERED.match(text, position)
    if DATED.match(text, (same or numbered).end() if same or numbered else position):
        return "dated", None
    if same:
        return "same", None
    if numbered:
        return "act", f"sb-{numbered[2]}-{numbered[1]}"
    for title, act in TITLES:
        if title.match(text, position + 1):
            return "act", act
    if OTHER.match(text, position):
        return "other", None
    return "same", None


def references(text, here):
    """Vsechny odkazy v textu s jednotlivymi mezerami. Necitelny tvar ma druh `unread`."""
    position = 0
    while True:
        unit = UNIT.search(text, position)
        if not unit:
            return
        found = _targets(text, unit.start(), here)
        if not found:
            prose = unit.lastgroup != "par" and PROSE.search(text[:unit.start()])
            yield Reference(unit.start(), unit.end(), "prose" if prose else "unread", None, ())
            position = max(unit.end(), position + 1)
            continue
        targets, position, article = found
        kind, act = ("article", None) if article else _act(text, position)
        yield Reference(unit.start(), position, kind, act, targets)
