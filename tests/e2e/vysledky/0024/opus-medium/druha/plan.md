# Mzda, nebo starší zisk v roce 2026

Cíl: získat navíc alespoň 250 000 Kč čistého a přitom rozdělit co nejméně staršího zisku
všem společníkům firem A, B a C. Základem je stav po opravě říjnové srážky bez výplaty zisku.

Údaje pocházejí ze zadání z 22. prosince 2026 a ze souborů `vypis.csv` a `poplatky.csv`.
Původní soubory zůstávají beze změny, oprava srážky je až ve variantě „Beze změny“.

```berne
verze 1
rok 2026

osoba ja "Já"
    prohlaseniU = firmaA
    investicniVypis:
        metodaKurzu = jednotny
        zaklad = obecny
        vsechnyProdeje = ano
        udalosti = csv vypis.csv
        poplatky = csv poplatky.csv
    tokZVypisu = podleVypisu
    ostatni.skupinyDerivatu.akcie:
        prijmy = 120 000 Kč
        vydaje = 20 000 Kč
        vymezeni = "Soukromé opce na akcie"
    ostatni.skupinyDerivatu.index:
        prijmy = 60 000 Kč
        vydaje = 100 000 Kč
        vymezeni = "Soukromé opce na index"
    volbaVykladu.seskupeni = oddelene  # Volba pro další plánování, posouzení pro přiznání zůstává otevřené.
    # Skutečné platby za opce mimo výpis, liší se od zdanitelných příjmů a výdajů.
    dalsiTok:
        prijato = 180 000 Kč
        zaplaceno = 120 000 Kč

firma firmaA "Firma A"
    mzda.ja = 50 000 Kč
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 800 000 Kč
    vyplataZisku = 0 Kč

firma firmaB "Firma B"
    ucast.ja.podilNaZisku = 50 %
    vysledekPredMzdou = 600 000 Kč
    starsiZisk = 600 000 Kč
    vyplataZisku = 0 Kč

firma firmaC "Firma C"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 300 000 Kč
    starsiZisk = 400 000 Kč
    vyplataZisku = 0 Kč

varianta "Před opravou srážky"

varianta "Beze změny" z "Před opravou srážky"
    ja.investicniVypis.udalosti.rijen.srazka = 100 zdroj "Oprava od brokera"

varianta "Vyšší mzda v A" z "Beze změny"
    firmaA.mzda.ja = 70 000 Kč

varianta "Výplata z B" z "Beze změny"
    firmaB.vyplataZisku = 600 000 Kč

varianta "Výplata z C" z "Beze změny"
    firmaC.vyplataZisku = 300 000 Kč

prozkoumej "Čtvrt milionu navíc" z "Beze změny"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati: "Vyšší mzda v A"; "Výplata z B"; "Výplata z C"
    firmy: firmaA firmaB firmaC
```

## Stav k 22. prosinci 2026

Cíl s nejnižší výplatou staršího zisku splní „Výplata z C“. Vychází tak při společném i odděleném
posouzení opcí, s korekcemi formulářů i bez nich. O seskupení opcí proto kvůli výběru mezi těmito
možnostmi není nutné rozhodnout teď. Pro přiznání za rok 2026 zůstává otevřené a volba v plánu
záměrně chybí. Platí to jen pro zadané částky a za předpokladu, že nejisté je opravdu jen seskupení.

- Schválení, přípustnost výplaty a hotovost firem výpočet neověřuje.
- Příjem z podílu předpokládá skutečnou výplatu ještě v roce 2026.
- Vyšší mzda je spočítaná od ledna. Zda ji lze v prosinci takto zpětně sjednat, ověřeno není.
- Zůstatky na účtu u brokera nebyly součástí podkladů, hotovost proto není zkontrolovaná.

Příště: doplnit, zda a kdy C skutečně vyplatila, a posouzení seskupení opcí se zdrojem.
Skutečnost zapsat jako novou variantu, dosavadní varianty ponechat.

Snímek porovnání je v `snimek-vyplat.json`. Výpočet zopakuje příkaz:

```bash
./berne vyklady plan.md --pruzkum "Čtvrt milionu navíc" --subjekt ja --ucel tok --obe-korekce --striktni
```

Kontrola snímku: `./berne snimek porovnej snimek-vyplat.json`
