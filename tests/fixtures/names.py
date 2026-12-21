"""Dvojice zapisu nezavisle na katalogu nazvu a na obou cteckach."""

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
