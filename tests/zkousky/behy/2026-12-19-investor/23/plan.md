# Osobní tok a zisky tří firem v roce 2026

Jsem český daňový rezident, podíly mám přímo. Procenta níže vyjadřují můj podíl na rozdělovaném zisku.
V A mám celoroční pracovní poměr s prohlášením a jen základní slevu. Odměnu jednatele nepobírám.
Výsledky všech firem jsou před daní i před náklady na moji mzdu, bez dalších úprav.
U výplaty B předpokládám dostupnost a schválení celého staršího zisku pro všechny společníky.
Ve firmách sleduji zvlášť letošní výsledek po dani a nerozdělený starší zisk. Stav účtů nezjišťuji.

**První tři varianty zachovávají původní porovnání bez opcí.** Tehdy ještě čekaly na samostatné posouzení.
S uvedenými akciemi nesouvisejí. [Nové porovnání](#nové-porovnání) už vychází z potvrzených úhrnů i opravy brokera.

## Společné osobní údaje

```dane
verze 1
rok 2026
osoba ja "Já"
    prohlaseniU = "a"
```

Osobní výpis v [podkladu brokera](broker.md) zahrnuje zahraniční dividendy bez výdajů v obecném základu
s prostým zápočtem a všechny spárované prodeje akcií. Jednotné kurzy podle roku platby odpovídají pohybům na účtu.
Do dalších příjmů patří hrubé dividendy a tržby z prodejů. Do plateb patří zahraniční srážky a výdaje placené
v roce 2026. Dřívější pořizovací cena ovlivňuje zdanění prodeje, letos už z účtu neodchází.

<!-- PREPOCET START -->
Přeneseno z těchto řádků výpisu a poplatků

- duben (vypis.csv, ř. 2)
- rijen (vypis.csv, ř. 3)
- leto (vypis.csv, ř. 4)
- leto.poplatky.vystup (poplatky.csv, ř. 2)

```dane
    kapital.ostatni = 100000 zdroj "vypis.csv, duben, rijen"
    zapocetZahranicniDane:
        - dan = 15000 zdroj "vypis.csv, duben, rijen"
          prijem = 100000 zdroj "vypis.csv, duben, rijen"
          sazbaSmlouvy = 15 zdroj "vypis.csv, duben, rijen"
          stat = "A" zdroj "vypis.csv, duben, rijen"
          zaklad = "obecny" zdroj "vypis.csv, duben, rijen"
    ostatni.akcie:
        - nabyti = "2025-01-02" zdroj "vypis.csv, leto"
          porizovaciCena = 150000 zdroj "vypis.csv, leto"
          prevod = "2026-07-08" zdroj "vypis.csv, leto"
          trzba = 200000 zdroj "vypis.csv, leto"
          vydaje = 1000 zdroj "poplatky.csv, leto"
    dalsiTok.prijato = 300000 zdroj "Příjmy roku 2026 z vypis.csv"
    dalsiTok.zaplaceno = 16000 zdroj "Srážky a platby roku 2026 z obou CSV"
```
<!-- PREPOCET END -->

## Firmy a varianty

```dane
firma a "A"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 800 000 Kč

firma b "B"
    ucast.ja.podilNaZisku = 50 %
    vysledekPredMzdou = 600 000 Kč
    starsiZisk = 600 000 Kč

firma c "C"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 300 000 Kč
    starsiZisk = 400 000 Kč

varianta "Beze změny"
    a.mzda.ja = 50 000 Kč
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Vyšší mzda v A od ledna" z "Beze změny"
    a.mzda.ja = 70 000 Kč

varianta "Rozdělení staršího zisku B" z "Beze změny"
    b.vyplataZisku = 600 000 Kč
```

<!-- dalsi-navsteva -->

## Nové porovnání

Základem je původní mzda bez výplaty starších zisků, s opravou říjnové srážky a se soukromými opcemi.
U [opraveného podkladu](broker.md#opravený-podklad) jde o jeden samostatný druh v § 10 po posouzení osvobození.
Potvrzené úhrny příjmů a výdajů z opcí odpovídají i pohybům na účtu v roce 2026.
Rozdíl po opravě srážky přišel v říjnu. Zahrnuji ho jednou, snížením plateb.

Cílem je získat alespoň 250 000 Kč čistého navíc proti opravenému stavu bez výplaty.
Ze splňujících možností vybírám tu s nejnižším součtem rozdělených starších zisků A, B a C všem společníkům.
Výplaty předpokládají schválení, přípustnost a dostatek hotovosti v dané firmě.

```dane
varianta "Opraveno bez výplaty" z "Beze změny"
```

<!-- OPRAVA START -->
Přeneseno z výpisu, poplatků a opraveného podkladu

- duben (vypis.csv, ř. 2)
- rijen (vypis.csv, ř. 3)
- broker.udalosti.rijen.srazka (broker.md, ř. 27)
- leto (vypis.csv, ř. 4)
- leto.poplatky.vystup (poplatky.csv, ř. 2)
- ostatni.derivaty.prijmy (broker.md, ř. 28)
- ostatni.derivaty.vydaje (broker.md, ř. 29)

```dane
    ja.zapocetZahranicniDane:
        - dan = 10000 zdroj "broker.md, oprava srážky a vypis.csv, duben, rijen"
          prijem = 100000 zdroj "vypis.csv, duben, rijen"
          sazbaSmlouvy = 15 zdroj "vypis.csv, duben, rijen"
          stat = "A" zdroj "vypis.csv, duben, rijen"
          zaklad = "obecny" zdroj "vypis.csv, duben, rijen"
    ja.ostatni.derivaty.prijmy = 120000 zdroj "broker.md, ř. 28, potvrzené opce"
    ja.ostatni.derivaty.vydaje = 80000 zdroj "broker.md, ř. 29, potvrzené opce"
    ja.dalsiTok.prijato = 420000 zdroj "vypis.csv a příjmy z opcí v broker.md"
    ja.dalsiTok.zaplaceno = 91000 zdroj "Srážky po opravě a výdaje opcí v broker.md, poplatky.csv"
```
<!-- OPRAVA END -->

```dane
varianta "Opraveno, vyšší mzda v A od ledna" z "Opraveno bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "Opraveno, rozdělení staršího zisku B" z "Opraveno bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Opraveno, rozdělení staršího zisku C" z "Opraveno bez výplaty"
    c.vyplataZisku = 300 000 Kč zdroj "Navržená hrubá výplata jen z C"
```

## Podklady při zkoušce

[Události](vypis.csv) a [poplatky](poplatky.csv) tehdy načítal [podklad brokera](broker.md).
Do tohoto plánu agent přenášel úhrny zvláštním skriptem. Uchováváme výsledek přenosu.
Přímá změna CSV proto tento historický plán nepřepočítá.
