"""Dvojice zapisu nezavisle na katalogu nazvu a na obou cteckach."""

from contextlib import contextmanager
from unittest.mock import patch

from scenario_csv import cell
from scenario_names import field_path, field_value
from scenario_values import items, literal


@contextmanager
def preferred_inputs(test):
    """Kontrolujeme skutecne tokeny prekladace. Hodnoty po prevodu uz puvodni zapis nerozlisi."""
    def path(name, subjects=None, *, czech=False):
        if czech:
            return field_path(name, subjects, czech=True)
        key = field_path(name, subjects)
        test.assertEqual(name, field_path(key, subjects, czech=True))
        return key

    def value(key, raw, subjects=None, *, czech=False):
        if czech:
            return field_value(key, raw, subjects, czech=True)
        internal = field_value(key, raw, subjects)
        test.assertEqual(raw, field_value(key, internal, subjects, czech=True), key)
        return internal

    def token(raw, site, key):
        test.assertNotIn(raw, ("true", "false"), (site, key))
        result = literal(raw, site, key)
        # Seznam muze byt platny i jako JSON. Do objektu ani do textu v uvozovkach nezasahujeme.
        if isinstance(result, list) and any(isinstance(v, bool) for v in result):
            for item, position in items(raw[1:-1], site, key):
                test.assertNotIn(item, ("true", "false"), (position, key))
        return result

    def column(name, raw, site, key):
        data, source = cell(name, raw, site, key)
        if isinstance(data, bool):
            test.assertIn(raw.removeprefix("~").strip(), ("ano", "ne"), (site, key))
        return data, source

    with patch("scenarios.field_path", path), patch("scenarios.field_value", value), \
            patch("scenario_csv.field_value", value), patch("scenario_csv.cell", column), \
            patch("scenario_values.literal", token):
        yield


DIVIDEND = dict(druh="dividenda", den="2026-04-15", statZdroje="A", mena="EUR", castka=2000,
                srazka=300, kurz=25, jednotek=1, sazbaSmlouvy=15, prostyZapocet=True)
STATEMENT = dict(metodaKurzu="jednotny", zaklad="obecny", udalosti={"call": DIVIDEND})
APRIL = dict(nazev="Duben", zamestnani=600000, broker=STATEMENT)
OLD = {"rok": 2026, "varianty": [APRIL, {"nazev": "Bez výpisu", "zaklad": "Duben", "broker": None}]}
CZECH = {"rok": 2026, "varianty": [
    dict(nazev="Duben", zamestnani=600000, investicniVypis=STATEMENT),
    {"nazev": "Bez výpisu", "zaklad": "Duben", "investicniVypis": None}]}

MARKDOWN = """verze 1
rok 2026
varianta Duben
  zamestnani = 600 000 Kč
  broker:
    metodaKurzu = jednotny
    zaklad = obecny
    udalosti.call:
      druh = dividenda
      den = 15. 4. 2026
      statZdroje = A
      mena = EUR
      castka = 2 000
      srazka = 300
      kurz = 25
      jednotek = 1
      sazbaSmlouvy = 15 %
      prostyZapocet = ano
varianta "Bez výpisu" z Duben
  odeber broker"""

SURVEY = MARKDOWN.split('varianta "Bez')[0].replace('varianta Duben', 'osoba broker "Katka"') + """varianta Duben
prozkoumej Test z Duben
  subjekt = broker
  cil = nejnizsiDan
  broker.broker.zaklad = [obecny, samostatny]
  seskupitPodle = [broker.investicniVypis.zaklad]"""

FUTURES = """id;kontrakt;nastroj;role;plneni;obchod;narok;den;vyporadani;mnozstvi;smer;mena;kurz;jednotek;castka;definitivni;pravidla;bezPoplatku
start;future;future;dlouha;otevreni;2026-07-07;2026-07-07;2026-07-07;2026-07-07;1;zadny;CZK;1;1;0;ano;Doklad B1;ano
den;future;future;dlouha;denni;2026-07-07;2026-07-07;2026-07-07;2026-07-07;1;prijem;CZK;1;1;60000;ano;Doklad B2;ano
konec;future;future;dlouha;konecne;2026-07-08;2026-07-08;2026-07-08;2026-07-08;1;vydaj;CZK;1;1;100000;ano;Doklad B3;ano
"""
CSV_INPUT = '''rok 2026
varianta Kontrola
  zamestnani = 589000
  broker.metodaKurzu = jednotny
  broker.uplnyPocatek = ano
  broker.dalsiZbytkove.prijmy = 0
  broker.dalsiZbytkove.vydaje = 0
  broker.kontrakty = csv broker.csv
  volbaVykladu.kontrakty = "derivatives.contracts.mechanism"'''

VALUES = {
    "broker.kontrakty.*.nastroj": {"call": "kupniOpce", "put": "prodejniOpce", "future": "futures"},
    "volbaVykladu.seskupeni": {
        "derivatives.grouping.joint": "spolecne",
        "derivatives.grouping.separate": "oddelene",
    },
    "volbaVykladu.kontrakty": {
        "derivatives.contracts.mechanism": "podlePlneni",
        "derivatives.contracts.portfolio": "spolecnyDruh",
        "derivatives.contracts.expiry": "podlePlneniSPropadlouPremii",
        "derivatives.contracts.premium-year": "odkupKRokuPremie",
        "derivatives.contracts.closure": "vRoceUzavreni",
        "derivatives.contracts.price": "premieUAkcii",
        "derivatives.contracts.all-costs": "spolecneSPropadlouPremii",
    },
}


def spellings():
    """Vstupy pro samotne rozbaleni. Nemuseji obsahovat vsechny udaje pro vypocet."""
    yield CZECH["varianty"], OLD["varianty"]
    for path, pairs in VALUES.items():
        for old, new in pairs.items():
            if path.startswith("broker."):
                def payment(instrument):
                    return {"call": {"nastroj": instrument, "kontrakt": "broker", "pravidla": "put"}}
                yield ([dict(nazev="call", investicniVypis=dict(kontrakty=payment(new)))],
                       [dict(nazev="call", broker=dict(kontrakty=payment(old)))])
            else:
                key = path.split(".")[-1]
                yield ([dict(nazev=new, volbaVykladu={key: new})], [dict(nazev=new, volbaVykladu={key: old})])
    for person in ("broker", "investicniVypis", "volbaVykladu"):
        yield ([dict(nazev="A", udaje={person: dict(investicniVypis=STATEMENT, tokZVypisu="podleVypisu")})],
               [dict(nazev="A", udaje={person: dict(broker=STATEMENT, tokBrokera="podleVypisu")})])


def linked_april():
    """ID osoby, nazvy skupin i ID udalosti se mohou shodovat se slovnikem."""
    path = "broker.investicniVypis.zaklad"
    return dict(rok=2026, druh="propojeny", subjekty={"broker": dict(druh="osoba", nazev="Katka")},
                varianty=[dict(nazev="Duben", udaje={"broker": dict(zamestnani=600000, investicniVypis=STATEMENT)})],
                pruzkumy=[dict(nazev="Test", zaklad="Duben", subjekt="broker", cil="nejnizsiDan",
                               volby=[dict(pole=path, hodnoty=["obecny", "samostatny"])], seskupitPodle=[path])],
                pruzkum="Test")


def collisions():
    for value in (None, {}, STATEMENT):
        for old, new in (("broker", "investicniVypis"), ("tokBrokera", "tokZVypisu")):
            for a, b in ((old, new), (new, old)):
                both = {a: value, b: value}
                if old == "broker":
                    yield {"varianty": [APRIL, dict(nazev="B", zaklad="Duben", **both)]}, new
                data = linked_april()
                data["varianty"].append(dict(nazev="B", zaklad="Duben", udaje={"broker": both}))
                yield data, "udaje.broker." + new


def ambiguous_inputs():
    """Druhy nazev se vyskytl u jine osoby nebo v sourozenecke vetvi, nikdy u daneho predka."""
    yield {"rok": 2026, "varianty": [
        APRIL, dict(nazev="B", zaklad="Duben", investicniVypis={}),
        dict(nazev="C", zaklad="Duben", zamestnani=400000),
        dict(nazev="D", zaklad="C", investicniVypis=None)]}, "investicniVypis", "broker"
    data = linked_april()
    data["subjekty"]["eva"] = dict(druh="osoba", nazev="Eva")
    data["varianty"][0]["udaje"]["eva"] = dict(broker=STATEMENT, tokBrokera="podleVypisu")
    data["varianty"][0]["udaje"]["broker"]["tokZVypisu"] = "podleVypisu"
    data["varianty"] += [
        dict(nazev="B", zaklad="Duben", udaje={"eva": dict(tokZVypisu="podleVypisu")}),
        dict(nazev="C", zaklad="Duben", udaje={"eva": dict(investicniVypis={})}),
        dict(nazev="D", zaklad="C", udaje={"eva": dict(tokZVypisu=None)})]
    yield data, "udaje.eva.tokZVypisu", "tokBrokera"
