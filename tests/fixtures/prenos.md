# Roční úhrny bez importu výpisu

Pro srovnání s [výpisem brokera](../e2e/zadani/0023/vypis.csv) a [poplatky](../e2e/zadani/0023/poplatky.csv) zadáváme příjmy,
výdaje a zaplacenou srážku jednotlivě. Částky vycházejí z původního ručního přenosu v revizi
`94544cc`. Platby z opcí jsou zahrnuté v celkových pohybech.

```alenka
verze 1
rok 2026
osoba ja "Já"
    prohlaseniU = "a"
    kapital.ostatni = 100000
    zapocetZahranicniDane:
        - dan = 15000
          prijem = 100000
          sazbaSmlouvy = 15
          stat = "A"
          zaklad = "obecny"
    ostatni.akcie:
        - nabyti = "2025-01-02"
          porizovaciCena = 150000
          prevod = "2026-07-08"
          trzba = 200000
          vydaje = 1000
    dalsiTok.prijato = 300000
    dalsiTok.zaplaceno = 16000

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

varianta "Opraveno bez výplaty" z "Beze změny"
    ja.zapocetZahranicniDane:
        - dan = 10000
          prijem = 100000
          sazbaSmlouvy = 15
          stat = "A"
          zaklad = "obecny"
    ja.ostatni.derivaty.prijmy = 120000
    ja.ostatni.derivaty.vydaje = 80000
    ja.dalsiTok.prijato = 420000
    ja.dalsiTok.zaplaceno = 91000

varianta "Opraveno, vyšší mzda v A od ledna" z "Opraveno bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "Opraveno, rozdělení staršího zisku B" z "Opraveno bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Opraveno, rozdělení staršího zisku C" z "Opraveno bez výplaty"
    c.vyplataZisku = 300 000 Kč
```
