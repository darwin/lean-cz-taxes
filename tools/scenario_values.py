"""Hodnoty v blocich scenare. Zkratky se rozbali bez vyhodnocovani vyrazu."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
import json
import re


QUOTED = r'"(?:[^"\\]|\\.)*"'
KEY = r"[A-Za-z][A-Za-z0-9_]*"
# Vyber radku zdedeneho seznamu, treba [platce = 1, mesic = 7..12].
SELECTION = rf'\[(?:{QUOTED}|[^"\[\]])*\]'
STEP = rf"{KEY}(?:{SELECTION})?"
FIELD = rf"{STEP}(?:\.{STEP})*"
PATH = rf'(?:{QUOTED}|[^\s"=#;{{}}\[\]]+)'
WORD = r"[\w][\w.-]*"
LABEL = rf"(?:{QUOTED}|{WORD}(?:[ \t]+{WORD})*)"
# Samostatne z mezi jmeny je odkaz na zaklad. Uvnitr jmena ho chranime uvozovkami.
TITLE_WORD = rf"(?!z(?:\s|$)){WORD}"
TITLE = rf"(?:{QUOTED}|{TITLE_WORD}(?:[ \t]+{TITLE_WORD})*)"
AMOUNT = re.compile(r"(-?(?:[0-9]{1,3}(?:[ \u00a0\u202f][0-9]{3})+|[0-9]{1,3}(?:_[0-9]{3})+|[0-9]+)"
                    r"(?:[.,][0-9]+)?)(?:\s*Kč)?")
# Presne tri cislice za teckou nebo carkou mohou byt tisice. Hadat nesmime, slo by o tisicinasobek.
THOUSANDS = re.compile(r"-?[1-9][0-9]{0,2}[.,][0-9]{3}(?:\s*Kč)?")
# Cislo dokladu neni castka, uvodni nuly k nemu patri.
TEXT_FIELDS = {"cisloDokladu"}
PERCENT_FIELDS = {"podilNaZisku", "podilNaKapitalu", "sazbaSmlouvy", "sazba", "spravnaSazba", "podilProcent",
                  "pomer", "skutecnyPomer", "koeficientUplatneni", "zalohovyKoeficient", "zahranicniSazba"}
FLAGS = {"ano": True, "ne": False, "true": True, "false": False}
# Znacky, kterymi prekladac predava zmenu zdedene hodnoty a zdedeneho seznamu do Leanu.
CHANGES = {"+=": "$pricti", "-=": "$odecti"}
ITEMS = {"+:": "$pridej", "-:": "$odeber"}
SHARE = re.compile(r"([0-9]+(?:[.,][0-9]+)?)\s*%")
DURATION = re.compile(r"([0-9]+)\s*(?:(den|dny|dn[ií]|dn[uů])|(m[eě]s[ií]c(?:e|[uů])?)|(rok(?:y|[uů])?|let))")
CZECH_DATE = re.compile(r"([0-9]{1,2})\.[ \t]*([0-9]{1,2})\.[ \t]*([0-9]{4})")
ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
MAX_EXPANDED = 10_000


def calendar_date(text, site, key):
    try:
        if local := CZECH_DATE.fullmatch(text):
            day, month, year = map(int, local.groups())
            return date(year, month, day).isoformat()
        if ISO_DATE.fullmatch(text):
            return date.fromisoformat(text).isoformat()
    except ValueError:
        pass
    raise site.error("Očekávám platné datum ve tvaru D.M.RRRR nebo RRRR-MM-DD.", key)


def amount_text(match):
    return "".join(match[1].split()).replace("_", "").replace(",", ".")


def check_thousands(text, site, key):
    """Kurz ma bezne vic desetinnych mist, u castek je zapis nejednoznacny."""
    if THOUSANDS.fullmatch(text) and key.rpartition(".")[2] != "kurz":
        raise site.error("Tečka i čárka oddělují desetinná místa. Tisíce oddělte mezerou, "
                         "u desetinného čísla s třemi místy doplňte nulu.", key)


def in_crowns(text):
    """Jednotku si pamatujeme u mista zapisu. Do vstupu modelu jde jen cislo."""
    return text.endswith("Kč") and bool(AMOUNT.fullmatch(text))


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


def offset(site, token, index):
    line = token.count("\n", 0, index)
    column = index - token.rfind("\n", 0, index) if line else site.column + index
    return replace(site, line=site.line + line, column=column)


def json_value(token, site, field):
    try:
        value = json.loads(token, parse_float=finite_number, parse_constant=finite_number,
                           object_pairs_hook=unique_object)
    except json.JSONDecodeError as error:
        if token.startswith("[") and token.endswith("]"):
            return sequence(token[1:-1], replace(site, column=site.column + 1), field)
        at = offset(site, token, error.pos)
        raise at.error("Očekávám hodnotu, text v uvozovkách nebo ? pro chybějící údaj.", field) from None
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


def text_value(token, site, field=None):
    """Jmena a cesty zustanou textem i pri shode s cislem nebo ano/ne."""
    return json_value(token, site, field) if token.startswith('"') else token


# Oddelovace a slova metadat maji vyznam jen mimo retezce a vnorene hodnoty.
TOKENS = re.compile(QUOTED + r'|[{}\[\]",;]|\s+|(?<!\S)(?:zdroj|potvrzeno)(?=\s|$)')


def outer_tokens(text, site, key):
    stack = []
    for token in TOKENS.finditer(text):
        symbol = token[0]
        if symbol in ("[", "{"):
            stack.append("]" if symbol == "[" else "}")
        elif symbol in ("]", "}"):
            if not stack or stack.pop() != symbol:
                raise offset(site, text, token.start()).error("Nesouhlasí závorky.", key)
        elif symbol == '"':
            raise offset(site, text, token.start()).error("Neukončený text v uvozovkách.", key)
        elif not stack and not symbol.startswith('"'):
            yield token
    if stack:
        raise site.error("Chybí koncová závorka.", key)


def annotated(token, site, key):
    """Oddelime zdroj a potvrzeni pred ctenim hodnoty, i u seznamu bez zavorek."""
    marks = [m for m in outer_tokens(token, site, key) if m[0] in ("zdroj", "potvrzeno")]
    if [m[0] for m in marks] not in ([], ["zdroj"], ["potvrzeno"], ["zdroj", "potvrzeno"]):
        raise site.error("Za hodnotou použijte jednou zdroj a potom potvrzeno. Text s těmito slovy dejte do uvozovek.", key)
    origin = confirmed = ""
    for mark in reversed(marks):
        detail = token[mark.end():].strip()
        token = token[:mark.start()].rstrip()
        if mark[0] == "potvrzeno":
            confirmed = calendar_date(detail, site, key)
        else:
            if not re.fullmatch(LABEL, detail):
                raise site.error("Za zdroj napište jméno nebo popis v uvozovkách.", key)
            origin = text_value(detail, site, key)
            if not origin.strip() or len(origin.splitlines()) != 1 or origin != origin.strip():
                raise site.error("Zdroj musí být neprázdný jednořádkový text bez krajních mezer.", key)
    status = "chybi" if token == "?" else "odhad" if token.startswith("~") else "znamy"
    if confirmed and status != "znamy":
        raise site.error("Datum potvrzení patří jen ke známé hodnotě. Odstraňte ~ nebo nahraďte ? hodnotou.", key)
    return token, replace(site, status=status, origin=origin, confirmed=confirmed)


def literal(token, site, key):
    if key.rpartition(".")[2] in TEXT_FIELDS:
        return text_value(token, site, key)
    if token in FLAGS:
        return FLAGS[token]
    if re.fullmatch(r"[0-9]+\.\s*[0-9]+\.\s*[0-9]+|[0-9]+-[0-9]+-[0-9]+", token):
        return calendar_date(token, site, key)
    if amount := AMOUNT.fullmatch(token):
        check_thousands(token, site, key)
        return json_value(amount_text(amount), site, key)
    if percent := re.fullmatch(r"([0-9]+)\s*%", token):
        if key.rpartition(".")[2] not in PERCENT_FIELDS:
            raise site.error("Znak % patří k sazbě nebo procentnímu podílu.", key)
        return json_value(percent[1].lstrip("0") or "0", site, key)
    if token.startswith("+"):
        raise site.error("Kladné číslo pište bez znaménka. Zvýšení zděděné hodnoty zapište pomocí +=.", key)
    if token not in ("null", "NaN", "Infinity") and token[:1].isalpha() and re.fullmatch(LABEL, token):
        return token
    return json_value(token, site, key)


class Change(dict):
    """Zmena zdedene hodnoty. Az do vypoctu v Leanu stoji v zaplate misto vysledne hodnoty."""

    @property
    def fixed(self):
        """Posun o pevnou castku nebo pocet dnu. Jen takove Lean ruznym variantam secte, viz fixedStep v CzTax.Changes."""
        step, = self.values()
        return not isinstance(step, (dict, list)) or "dnu" in step


def change(operator, token, site, key):
    """O kolik se hodnota zmeni. Podil i doba se vztahuji k hodnote v zakladu, kterou zna az Lean."""
    if token.startswith("["):
        return Change({ITEMS[operator[0] + ":"]: literal(token, site, key)})
    if amount := AMOUNT.fullmatch(token):
        check_thousands(token, site, key)
        if token.startswith("-"):
            raise site.error("Směr změny určuje += nebo -=, za ním pište číslo bez znaménka.", key)
        step = json_value(amount_text(amount), site, key)
    elif share := SHARE.fullmatch(token):
        check_thousands(share[1], site, key)
        step = {"procent": json_value(share[1].replace(",", "."), site, key)}
    elif duration := DURATION.fullmatch(token):
        number, days, _, years = duration.groups()
        step = {"dnu": int(number)} if days else {"mesicu": int(number) * (12 if years else 1)}
    else:
        raise site.error(f"Za {operator} pište částku, podíl nebo dobu, například 200 000 Kč, 5 % nebo 2 mesice.", key)
    return Change({CHANGES[operator]: step})


def items(text, site, key):
    """Strednik dovoli desetinnou carku a mezery uvnitr polozek. Delime jen na vnejsi urovni."""
    tokens = list(outer_tokens(text, site, key))
    separators = [m for m in tokens if m[0] == ";"] or [m for m in tokens if m[0] == ","]
    delimiter = separators[0][0] if separators else " "
    if not separators:
        separators = [m for m in tokens if m[0].isspace() and m.start() and m.end() < len(text)]
    previous = ""
    start = 0
    for boundary in [*separators, None]:
        end, following = boundary.span() if boundary else (len(text), len(text))
        part = text[start:end]
        item = part.strip()
        at = offset(site, part, len(part) - len(part.lstrip()))
        site = offset(site, text[start:following], following - start)
        start = following
        if not item:
            raise at.error("Prázdná položka seznamu. Doplňte hodnotu nebo odeberte oddělovač.", key)
        if delimiter == " ":
            thousands = re.fullmatch(r"(?:[0-9]+x)?-?[0-9]{1,3}", previous)
            if item == "Kč" or (thousands and re.fullmatch(r"[0-9]{3}(?:\.[0-9]+)?(?:Kč)?", item)):
                raise at.error("Nejasné mezery v částce. Použijte 1_000 pro tisíc nebo čárku mezi položkami.", key)
        if (delimiter == "," and re.fullmatch(r"(?:[0-9]+x)?-?[1-9][0-9]{0,2}", previous)
                and re.fullmatch(r"[0-9]{3}(?:\s*Kč)?\s*", part)):
            raise at.error("Nejasná čárka v částce. Tisíce oddělte mezerou, mezi položky napište za čárku mezeru.", key)
        if delimiter == "," and re.search(r"\s", item) and item[0].isalpha() and re.fullmatch(LABEL, item):
            raise at.error("Text s mezerami uzavřete do uvozovek nebo oddělte položky středníkem.", key)
        previous = item
        yield item, at


def sequence(text, site, key):
    if not text.strip():
        return []
    result = []
    expanded = False
    for item, at in items(text, site, key):
        if months := re.fullmatch(r"([0-9]+)\.\.([0-9]+)", item):
            if len(months[1]) > 2 or len(months[2]) > 2 or not 1 <= int(months[1]) <= int(months[2]) <= 12:
                raise at.error("Rozsah měsíců musí jít vzestupně od 1 do 12, například 7..12.", key)
            result.extend(range(int(months[1]), int(months[2]) + 1))
            expanded = True
        elif repeat := re.fullmatch(r"([0-9]+)x(\S.*)", item):
            if len(repeat[1]) > 5 or not 1 <= int(repeat[1]) <= MAX_EXPANDED or repeat[2][0] in "[{":
                raise at.error("Opakujte jednoduchou hodnotu 1 až 10 000krát, například 6x60000.", key)
            at = replace(at, column=at.column + repeat.start(2))
            result.extend([literal(repeat[2], at, key)] * int(repeat[1]))
            expanded = True
        else:
            result.append(literal(item, at, key))
        if expanded and len(result) > MAX_EXPANDED:
            raise at.error("Po rozbalení zkratek smí seznam obsahovat nejvýše 10 000 položek.", key)
    return result


def selection(text, site, key):
    """Podminky vyberu radku. Carka oddeluje podminky i dalsi hodnoty te predchozi."""
    result = []
    inner, start = text[1:-1], 0
    commas = [m for m in outer_tokens(inner, replace(site, column=site.column + 1), key) if m[0] == ","]
    for comma in [*commas, None] if inner.strip() else []:
        end = comma.start() if comma else len(inner)
        entry = re.fullmatch(rf"\s*(?:({KEY})\s*=)?\s*(.*?)\s*", inner[start:end], re.S)
        name, token = entry.groups()
        at = offset(site, text, 1 + start + entry.start(2))
        start = end + 1
        if not token or not (name or result) or token[0] in "?~{=":
            raise at.error("Ve výběru řádků uveďte pole a známou hodnotu, například [mesic = 7..12].", key)
        if "=" in re.sub(QUOTED, "", token):
            raise at.error("Podmínky výběru oddělte čárkou, například [platce = 1, mesic = 7..12].", key)
        if name:
            if any(known["pole"] == name for known in result):
                raise at.error(f"Pole {name} uveďte ve výběru jednou. Další hodnoty oddělte čárkou.", key)
            result.append({"pole": name, "hodnoty": []})
        values = result[-1]["hodnoty"]
        for value in [calendar_date(token, at, key)] if CZECH_DATE.fullmatch(token) else sequence(token, at, key):
            if value in values:
                raise at.error("Stejná hodnota je ve výběru dvakrát.", key)
            values.append(value)
    return result


def route(text, site):
    """Cesta k poli a kroky uvnitr zdedeneho seznamu, tedy vyber radku a pole v nich."""
    path = re.match(rf"{KEY}(?:\.{KEY})*", text)[0]
    steps = []
    for step in re.finditer(rf"\.({KEY})|{SELECTION}", text[len(path):]):
        if step[1]:
            steps.append(step[1])
        else:
            chosen = selection(step[0], offset(site, text, len(path) + step.start()), text)
            steps.append({"kde": chosen, "zapis": " ".join(step[0].split())})
    return path, steps


def written(steps):
    return "".join("." + step if isinstance(step, str) else step["zapis"] for step in steps)


def assigned_value(match, site, key, choices=False, selected=False):
    """Udaje za hodnotou patri k mistu zapisu. Do vstupu modelu jde jen hodnota. V pruzkumu je zmen seznam.
    U vybranych radku si zneni zapisu pamatujeme i bez znamenka, muze menit jen cast hodnoty."""
    at = replace(site, column=site.column + match.start(3))
    token, annotated_site = annotated(match[3], at, key)
    site = replace(annotated_site, column=site.column)
    operator = match[2]
    sign, listed = operator[:-1], operator.endswith(":")
    if sign or selected:
        text = " ".join(token.split())
        site = site.changed((sign or "= ") + (f"[{text}]" if listed else text))
    if site.status == "chybi":
        return Change({(ITEMS if listed else CHANGES)[operator]: token}) if sign else token, site
    value = token[1:].lstrip() if site.status == "odhad" else token
    at = replace(at, column=at.column + len(token) - len(value))
    if not value:
        raise at.error("Doplňte hodnotu nebo ? pro chybějící údaj.", key)
    if listed:
        values = sequence(value, at, key)
        return Change({ITEMS[operator]: values}) if sign else values, site
    if sign and choices:
        if not re.fullmatch(r"\[.*\S.*\]", value, re.S):
            raise at.error(f"V průzkumu uveďte seznam změn, například {operator} [0, 10 000].", key)
        steps = list(items(value[1:-1], replace(at, column=at.column + 1), key))
        if place := next((place for item, place in steps if item.startswith("[")), None):
            raise place.error("Možnosti seznamu uveďte v průzkumu celé pomocí =.", key)
        return [change(operator, item, place, key) for item, place in steps], site
    if sign:
        return change(operator, value, at, key), replace(site, crowns=in_crowns(value))
    return literal(value, at, key), replace(site, crowns=in_crowns(value))
