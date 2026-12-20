# Mzda, výplaty starších zisků a dvě skupiny opcí

Syntetický plán českého rezidenta na rok 2026. Držím podíly přímo. V A mám celý rok běžné zaměstnání
s podepsaným prohlášením a základní slevou na poplatníka. Výsledky firem uvádím před mzdou a daní.
Hledám nejnižší hrubou výplatu staršího zisku všem společníkům při zvýšení mého toku aspoň o 250 000 Kč.

[Výpis](vypis.csv) zahrnuje dividendy zahraničního fondu a všechny prodeje akcií. [Poplatky](poplatky.csv)
patří k prodeji. Potvrzuji uvedené kurzy, smluvní sazbu, jednoduchý zápočet a shodu dat a korunových pohybů
s výpisem po opravě říjnové srážky na 100 EUR. Rozdíl 200 EUR mi skutečně přišel v říjnu.

Soukromé opce jsou mimo výpis a nesouvisejí se zaměstnáním. Za obě nepřekrývající se skupiny znám zdanitelné
příjmy po posouzení osvobození a přiřazené výdaje. Otevřené je jejich seskupení. Skutečné pohyby uvádím zvlášť.

```dane
verze 1
rok 2026

osoba ja "Já"
    prohlaseniU = a
    broker.metodaKurzu = jednotny
    broker.zaklad = obecny
    broker.vsechnyProdeje = ano
    broker.udalosti = csv vypis.csv
    broker.poplatky = csv poplatky.csv
    tokBrokera = podleVypisu
    pouzij "opce.md"

firma a "Firma A"
    mzda.ja = 50 000 Kč
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 800 000 Kč

firma b "Firma B"
    ucast.ja.podilNaZisku = 50 %
    vysledekPredMzdou = 600 000 Kč
    starsiZisk = 600 000 Kč

firma c "Firma C"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 300 000 Kč
    starsiZisk = 400 000 Kč

varianta "Původní výpis"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Bez výplaty" z "Původní výpis"
    ja.broker.udalosti.rijen.srazka = 100 zdroj "Říjnová oprava v EUR"

varianta "Mzda A" z "Bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "Výplata B" z "Bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Výplata C" z "Bez výplaty"
    c.vyplataZisku = 300 000 Kč

prozkoumej "Výplata" z "Bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati = ["Mzda A", "Výplata B", "Výplata C"]
    firmy = [a, b, c]
```
