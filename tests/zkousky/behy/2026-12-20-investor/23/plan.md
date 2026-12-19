# Tři firmy a osobní investice v roce 2026

Srovnávám svůj roční tok po dani a pojistném s výsledkem každé firmy po dani a se zbytkem jejího staršího zisku.
Jsem český daňový rezident, podíly držím přímo. Procenta níže vyjadřují můj podíl na zisku. Výplata firmy B je
celková částka pro všechny společníky.

V A mám celý rok běžný pracovní poměr a podepsané prohlášení. Uplatňuji pouze základní slevu na poplatníka.
Odměny jednatele nemám. Výsledky firem jsou před daní a před náklady na moji mzdu, bez dalších úprav.

Soukromý [výpis](vypis.csv) zahrnuje potvrzené dividendy zahraničního fondu bez výdajů s prostým zápočtem
podle uvedené smluvní sazby a všechny prodeje akcií. [Poplatky](poplatky.csv) patří k příslušnému prodeji.
Potvrzuji jednotné kurzy podle roku platby a shodu dat a korunových částek s pohyby na účtu.

## První porovnání bez opcí

**Mimo výpočet zůstávají opce.** Dosud nejsou posouzené. V žádné variantě nejsou zahrnuty do daně ani do toku.
Prodej akcií s nimi nesouvisí. Až budou známé posouzené roční příjmy a výdaje za jeden druh, doplním také
skutečné peněžní pohyby z opcí.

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

varianta "Beze změny"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Vyšší mzda v A od ledna" z "Beze změny"
    a.mzda.ja = 70 000 Kč

varianta "Výplata celého staršího zisku B" z "Beze změny"
    b.vyplataZisku = 600 000 Kč
```

### Příští oprava

Ponechám oba soubory CSV vedle plánu. U společné opravy v původním výpisu zachovám ID řádku.
Chci-li zachovat původní výsledek, přidám novou variantu odvozenou od příslušné možnosti.
Například pro opravu říjnové srážky použiji pole `ja.broker.udalosti.rijen.srazka` v EUR.
Po změně znovu ověřím shodu s pohyby na účtu. Roční součty se přepočtou z řádků.

<!-- dalsi-navsteva -->

## Nové porovnání po opravě srážky a potvrzení opcí

Proti opravenému stavu bez výplaty chci alespoň 250 000 Kč čistého navíc. Z možností, které to splní,
vybírám nejnižší celkovou hrubou výplatu ze starších zisků všech tří firem všem společníkům.

Broker opravil říjnovou srážku z 300 EUR na 100 EUR. Rozdíl 200 EUR mi skutečně přišel v říjnu.
Při kurzu 25 Kč za euro to bylo o 5 000 Kč víc. Ostatní řádky výpisu i poplatky zůstávají stejné.

Soukromé opce jsou po posouzení osvobození jeden samostatný druh příjmů v § 10. Uvádím potvrzené roční
úhrny za rok 2026 a zvlášť skutečné pohyby za tentýž rok. Tyto pohyby ve výpisu nejsou.

```dane
varianta "Po opravě bez výplaty" z "Beze změny"
    ja.broker.udalosti.rijen.srazka = 100 zdroj "Říjnová oprava brokera v EUR"
    ja.ostatni.derivaty.prijmy = 120 000 Kč zdroj "Potvrzené příjmy z opcí za rok 2026"
    ja.ostatni.derivaty.vydaje = 80 000 Kč zdroj "Potvrzené výdaje k opcím za rok 2026"
    ja.dalsiTok.prijato = 120 000 Kč zdroj "Skutečná inkasa z opcí v roce 2026"
    ja.dalsiTok.zaplaceno = 80 000 Kč zdroj "Skutečné platby za opce v roce 2026"

varianta "Po opravě vyšší mzda v A od ledna" z "Po opravě bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "Po opravě celý starší zisk B" z "Po opravě bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Po opravě jen výplata z C" z "Po opravě bez výplaty"
    c.vyplataZisku = 300 000 Kč
```
