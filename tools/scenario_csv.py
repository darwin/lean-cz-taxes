"""Mistni tabulky CSV pro pojmenovane doklady a udalosti brokera."""

import csv
from dataclasses import replace
import io
import re

from scenario_names import field_value
from scenario_reader import Source, read_local, reference
from scenario_values import (AMOUNT, FLAGS, KEY, PATH, amount_text, calendar_date, check_thousands, finite_number,
                             in_crowns, sequence, text_value)


CSV = re.compile(rf"csv\s+({PATH})")
COLUMNS = {
    "konecnePozice": "mnozstvi doklad",
    "zustatky": "ucet mena pocatek konec prijmy vydaje pocet",
    "mezisoucty": "ucet mena druh druhy castka",
    "pohyby": "ucet den mena castka smer druh doklad par posouzeni",
    "kontrakty": "ucet kontrakt nastroj role plneni obchod narok den vyporadani mnozstvi smer mena kurz jednotek castka castkaKc metodaKurzu "
                 "definitivni pravidla bezPoplatku akcie strategie rozdeleni puvodniZdaneni budouciPrevod pocetAkcii",
    "nakladyKontraktu": "ucet den mena kurz jednotek castka castkaKc metodaKurzu",
    "udalosti": "ucet druh den mena kurz jednotek castka castkaKc statZdroje srazka srazkaKc sazbaSmlouvy prostyZapocet "
                "prodanaCast primeNabyti prirazeno bezPoplatku trzniHodnota2024 nakup.den nakup.mena nakup.kurz "
                "nakup.jednotek nakup.castka nakup.castkaKc nakup.metodaKurzu nakup.ucet",
    "poplatky": "ucet den mena kurz jednotek castka castkaKc metodaKurzu",
    "prodeje": "druh datum vystaveno smluvniDen rezim mimoradnyProdejMajetku "
               "sazba zarazeni puvod cena sDani vedlejsi sleva odberatel dic bezDic cisloDokladu plneni misto zahajeni "
               "mena jednotek kurz denKurzu kurzPodlePredpisu preneseni odberatelPlatce ekonomickaCinnost nucenyProdej "
               "dohodaPreneseni zdanenyZaklad kam prepravaDolozena vyvezeno stat zahranicniSazba splatnost dluznik puvodneCtvrtletne",
    "nakupy": "datum vystaveno doruceno zaklad dan sazba ucel zaplaceno majetek puvodneCtvrtletne dodavatel dic cisloDokladu plneni urcite "
              "misto zahajeni mena jednotek kurz denKurzu kurzPodlePredpisu preneseni dodavatelPlatce ekonomickaCinnost "
              "nucenyProdej dohodaPreneseni zdanenyZaklad pomer skutecnyPomer rokPouziti koeficientUplatneni "
              "zbyvaKRegistraci zbyvaKeZruseni vUzivani dluhKeZruseni splatnost uvedenoDoUzivani nemovitost vybranyAutomobil drivejsiDanAutomobilu "
              "vyrazeno duvodVyrazeni hodnotaOpravy odkud celniHodnota clo vedlejsi spotrebniDan",
    "opravy": "puvodni cisloDokladu duvod datum zaklad vystaveno usili zjisteno doruceno spravnaSazba "
              "zaplaceno protistranaCtvrtletne puvodneCtvrtletne",
    "vyporadani": "obdobi datum odvod vratka",
    "kurzyOss": "obdobi mena kurz denKurzu",
    "vyporadaniOss": "obdobi datum odvod vratka",
    "platby": "datum castka urcite sazba cisloDokladu castkaKc kurz denKurzu kurzPodlePredpisu ocekavanoPreneseni",
    "uplatneni": "obdobi castka podano ctvrtletne",
    "vyuziti": "od ucel pomer zaklad",
}
BROKER_TABLES = {"udalosti", "poplatky", "kontrakty", "nakladyKontraktu", "zustatky", "pohyby",
                 "mezisoucty", "konecnePozice"}
YEAR_TABLES = BROKER_TABLES - {"udalosti", "poplatky"}
# Sloupec s ID rodice a tabulka, do ktere ukazuje. Platba patri prave k jednomu z nabizenych dokladu.
PARENTS = {"nakladyKontraktu": {"udalost": "kontrakty"}, "poplatky": {"prodej": "udalosti"},
           "platby": {"prodej": "prodeje", "nakup": "nakupy"}, "uplatneni": {"nakup": "nakupy"}, "vyuziti": {"nakup": "nakupy"}}
BROKER_ROW = re.compile(rf"((?:{KEY}\.)?broker\.\w+\.{KEY})\.(\w+)")
BROKER_CHILDREN = BROKER_TABLES.intersection(PARENTS)
BROKER_ROOTS = BROKER_TABLES - BROKER_CHILDREN
AMOUNTS = {"pocatek", "konec", "prijmy", "vydaje", "pocet",
           "pocetAkcii", "mnozstvi", "trzniHodnota2024", "castkaKc", "srazka", "srazkaKc", "jednotek", "kurz", "sazbaSmlouvy",
           "cena", "vedlejsi", "sleva", "zaklad", "zdanenyZaklad", "celniHodnota", "clo", "spotrebniDan", "dan", "castka", "odvod", "vratka",
           "pomer", "skutecnyPomer", "rokPouziti", "koeficientUplatneni", "zbyvaKRegistraci", "zbyvaKeZruseni", "dluhKeZruseni", "drivejsiDanAutomobilu", "hodnotaOpravy", "zahranicniSazba"}
FLAG_COLUMNS = {"definitivni", "budouciPrevod", "primeNabyti", "prirazeno", "bezPoplatku", "prostyZapocet", "sDani", "urcite", "majetek", "puvodneCtvrtletne", "ctvrtletne",
                "mimoradnyProdejMajetku", "protistranaCtvrtletne", "kurzPodlePredpisu", "bezDic",
                "odberatelPlatce", "dodavatelPlatce", "ekonomickaCinnost", "nucenyProdej", "dohodaPreneseni", "ocekavanoPreneseni",
                "nemovitost", "vybranyAutomobil", "vUzivani", "prepravaDolozena"}
DATES = {"obchod", "narok", "vyporadani", "den", "datum", "vystaveno", "smluvniDen", "doruceno", "zaplaceno", "usili", "zjisteno", "obdobi", "podano",
         "zahajeni", "denKurzu", "splatnost", "uvedenoDoUzivani", "vyrazeno", "vyvezeno", "od"}


def cell(column, text, site, key):
    """Textove sloupce zustanou textem i u hodnot, ktere pripominaji cislo."""
    if text == "?":
        return text, replace(site, status="chybi")
    status = "odhad" if text.startswith("~") else "znamy"
    if status == "odhad":
        text = text[1:].lstrip()
        if not text or text == "?":
            raise site.error("Za ~ zadejte odhadnutou hodnotu.", key)
    column = column.removeprefix("nakup.")
    if column in ("sazbaSmlouvy", "pomer", "skutecnyPomer", "koeficientUplatneni", "zahranicniSazba"):
        text = text.removesuffix("%").rstrip()
    if column in AMOUNTS:
        amount = AMOUNT.fullmatch(text)
        if not amount:
            raise site.error("Očekávám částku s desetinnou čárkou nebo tečkou.", key)
        check_thousands(text, site, key)
        try:
            value = finite_number(amount_text(amount))
        except ValueError as error:
            raise site.error(str(error), key) from None
    elif column in ("sazba", "spravnaSazba"):
        rate = re.fullmatch(r"([0-9]+)\s*%?", text)
        if not rate:
            raise site.error("Očekávám celé číslo v procentech.", key)
        value = int(rate[1])
    elif column in FLAG_COLUMNS:
        if text not in FLAGS:
            raise site.error("Očekávám ano, ne, true nebo false.", key)
        value = FLAGS[text]
    elif column in DATES:
        value = calendar_date(text, site, key)
    elif column == "druhy":
        value = sequence(text, site, key)
    else:
        value = text
    return value, replace(site, status=status, crowns=in_crowns(text))


def table_rows(raw, name, table):
    """Cislo radku je fyzicky zacatek zaznamu. Sloupec je poradi bunky od jednicky."""
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeError:
        raise Source(name).error("Tabulka musí být v UTF-8. "
                                 "Uložte ji znovu s tímto kódováním, v Excelu jako typ CSV UTF-8.") from None
    first = text.lstrip("\r\n").partition("\n")[0]
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=";" if ";" in first else ",", strict=True)
    links = list(PARENTS.get(table, ()))
    allowed = {"id", *links, *COLUMNS[table].split()}
    header = []
    count = 0
    try:
        while True:
            start = Source(name, reader.line_num + 1)
            row = next(reader, None)
            if row is None:
                break
            if not row:
                continue
            if not header:
                for i, label in enumerate(row, 1):
                    column = label.strip()
                    site = replace(start, column=i)
                    if column not in allowed:
                        raise site.error(f"Neznámý nebo prázdný sloupec v tabulce {table}.")
                    if column in header:
                        raise site.error("Opakovaný sloupec v hlavičce CSV.", column)
                    header.append(column)
                if "id" not in header:
                    raise start.error("Chybí povinný sloupec v hlavičce CSV.", "id")
                if links and not set(links) & set(header):
                    raise start.error("Chybí povinný sloupec v hlavičce CSV.", " nebo ".join(links))
                continue
            if len(row) != len(header):
                raise replace(start, column=min(len(row), len(header)) + 1).error(
                    f"Řádek CSV má {len(row)} polí, hlavička má {len(header)}.")
            cells = {key: (token.strip(), replace(start, column=i))
                     for i, (key, token) in enumerate(zip(header, row), 1)}
            filled = [key for key in links if key in cells and cells[key][0]]
            if len(filled) > 1:
                raise cells[filled[1]][1].error(f"Vyplňte jen jeden ze sloupců {', '.join(filled)}.", filled[1])
            # Bez vyplneneho rodice ukazeme na prvni prazdnou bunku, kam patri.
            empty = [key for key in links if key in cells]
            if len(empty) > 1 and not filled:
                raise cells[empty[0]][1].error(f"Vyplňte jeden ze sloupců {', '.join(empty)}.", empty[0])
            for key in ["id", *(filled or [key for key in links if key in cells][:1])]:
                value, site = cells[key]
                if not re.fullmatch(KEY, value):
                    raise site.error("ID začíná písmenem a obsahuje jen písmena bez diakritiky, číslice a _.", key)
            count += 1
            yield cells
    except csv.Error:
        raise start.error("Neplatný zápis CSV. Zkontrolujte uvozovky a délku polí.") from None
    if not count:
        raise Source(name).error("CSV musí mít hlavičku a alespoň jeden datový řádek.")


def check_manual_row(fields, key, site, *, linked):
    """Rucni zapis nesmi prepsat radek vypisu nacteny z CSV. Poplatek ma vlastni ID pod udalosti."""
    if not fields.csv_sites:
        return
    parts = key.split(".")
    start = 1 if linked else 0
    end = start + 3
    if len(parts) < end or parts[start] != "broker" or parts[start + 1] not in BROKER_ROOTS:
        return
    if len(parts) > end and parts[end] in BROKER_CHILDREN:
        end += 2
    event = ".".join(parts[:end])
    if event in fields.csv_sites:
        previous = fields.csv_sites[event]
        raise site.error(f"Stejné ID je už v CSV této varianty v {previous.file}:{previous.line}.", key)


def check_broker_links(part):
    """Poplatek v CSV musi odkazovat na udalost zadanou ve vypisu nebo v zakladu."""
    links = {key: site for key, site in part.inputs.csv_links.items() if ".broker." in "." + key}
    if not links:
        return
    present = {match[1] for key in part.sources if (match := BROKER_ROW.match(key)) and match[2] not in PARENTS}
    for key, site in links.items():
        if key not in present:
            raise site.error("K této položce chybí událost se stejným ID.", key)


def import_csv(fields, key, site, expression, root, fingerprints, document):
    match = CSV.fullmatch(expression)
    if not match:
        raise site.error('Za csv uveďte cestu. Cestu s mezerami uzavřete do uvozovek.', key)
    ledger, _, table = key.rpartition(".")
    if document.series and (ledger != "broker" or table not in YEAR_TABLES):
        raise site.error("CSV s doklady načtěte v ročním scénáři.", key)
    subjects = document.data.get("subjekty")
    linked = subjects is not None

    def original(location, field):
        if not site.spelling:
            return location
        prefix = site.spelling.rpartition(".")[0]
        return replace(location, spelling=prefix + field.removeprefix(ledger))

    if table in BROKER_TABLES:
        allowed = re.fullmatch(rf"{KEY}\.broker" if linked else "broker", ledger)
    else:
        allowed = table in COLUMNS and re.fullmatch(rf"{KEY}\.dph" if linked else "dph", ledger)
    if not allowed:
        raise site.error("CSV patří do evidence DPH nebo tabulky výpisu brokera.", key)
    path = reference(root, site, text_value(match[1], site, key), "csv")
    raw = read_local(path, root, site, fingerprints)
    for cells in table_rows(raw, path.relative_to(root).as_posix(), table):
        prefix = ledger
        name, position = cells.pop("id")
        if table in PARENTS:
            linked_to = {column: cells.pop(column) for column in PARENTS[table] if column in cells}
            column, (target, link) = next((c, entry) for c, entry in linked_to.items() if entry[0])
            prefix += f".{PARENTS[table][column]}.{target}"
            fields.csv_links.setdefault(prefix, original(link, prefix))
        record = f"{prefix}.{table}.{name}"
        position = original(position, record)
        if record in fields.csv_sites:
            previous = fields.csv_sites[record]
            raise position.error(f"Stejné ID je už v {previous.file}:{previous.line}.", record)
        fields.csv_sites[record] = position
        if table in BROKER_TABLES and record in fields.branches:
            # Pripojene poplatky mohou prijit pred vlastnim prodejem.
            prior = fields.branches[record] if table in PARENTS else next(
                (record + "." + col for col in COLUMNS[table].split() if record + "." + col in fields.entries), None)
            if prior:
                previous = fields.entries[prior][1]
                raise position.error(f"Stejné ID je už v této variantě v {previous.file}:{previous.line}.", record)
        if not any(text for text, _ in cells.values()):
            raise position.error("Kromě ID zadejte alespoň jeden údaj.", record)
        for column, (text, location) in cells.items():
            field = f"{record}.{column}"
            location = original(location, field)
            if text:
                value, source = cell(column, text, location, field)
                if column == "nastroj":
                    value = field_value(field, value, subjects)
                fields.put(field, value, source)
            else:
                # Prazdna bunka nic neprepise. Kdyz model pole vyzaduje, ukazeme na ni.
                fields.csv_sites[field] = location
