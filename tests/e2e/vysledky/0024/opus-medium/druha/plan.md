# Výplata z firem A, B a C v roce 2026

Cíl: mít v roce 2026 aspoň o 250 000 Kč čistého víc než ve variantě „Bez výplaty“ a přitom rozdělit
co nejméně staršího zisku všem společníkům A, B a C dohromady.

Podklady jsou od společníka z 22. prosince 2026. Soukromý výpis je ve `vypis.csv` a `poplatky.csv`.
Oba soubory zůstávají v původním znění, opravu říjnové srážky obsahuje až varianta „Bez výplaty“.

## Společné údaje

- Česká rezidence, základní sleva na poplatníka, žádné další slevy, odpočty ani příjmy.
- V A celoroční běžný pracovní poměr a podepsané prohlášení, žádné odměny jednatele.
- Výplaty z fondu jsou potvrzené zahraniční dividendy bez výdajů, v obecném základu, s prostým zápočtem.
- Výpis obsahuje všechny prodeje akcií. S opcemi nesouvisejí.
- Jednotné kurzy podle roku platby. Korunové částky odpovídají skutečným pohybům v den operace.

```berne
verze 1
rok 2026

osoba ja "Společník"
    prohlaseniU = a
    investicniVypis.metodaKurzu = jednotny
    investicniVypis.zaklad = obecny
    investicniVypis.vsechnyProdeje = ano
    investicniVypis.udalosti = csv vypis.csv
    investicniVypis.poplatky = csv poplatky.csv
    tokZVypisu = podleVypisu
    # Opce mimo výpis, skutečné platby v roce 2026
    dalsiTok.prijato = 180 000 Kč
    dalsiTok.zaplaceno = 120 000 Kč
    volbaVykladu.seskupeni = oddelene
    # Částky po posouzení osvobození, zbývá rozhodnout jen seskupení
    ostatni.skupinyDerivatu.akcie:
        prijmy = 120 000 Kč
        vydaje = 20 000 Kč
        vymezeni = "Soukromé opce na akcie"
    ostatni.skupinyDerivatu.index:
        prijmy = 60 000 Kč
        vydaje = 100 000 Kč
        vymezeni = "Soukromé opce na index"

firma a "Firma A"
    mzda.ja = 50 000 Kč
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 800 000 Kč
    vyplataZisku = 0 Kč

firma b "Firma B"
    ucast.ja.podilNaZisku = 50 %
    vysledekPredMzdou = 600 000 Kč
    starsiZisk = 600 000 Kč
    vyplataZisku = 0 Kč

firma c "Firma C"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 300 000 Kč
    starsiZisk = 400 000 Kč
    vyplataZisku = 0 Kč
```

## Varianty

„Před opravou“ zachycuje původní výpis. Broker pak opravil říjnovou srážku z 300 na 100 EUR
a rozdíl v říjnu skutečně připsal. Všechny možnosti výplaty vycházejí z opraveného stavu.

```berne
varianta "Před opravou"

varianta "Bez výplaty" z "Před opravou"
    ja.investicniVypis.udalosti.rijen.srazka = 100 zdroj "Oprava od brokera"

varianta "Vyšší mzda v A" z "Bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "Výplata z B" z "Bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Výplata z C" z "Bez výplaty"
    c.vyplataZisku = 300 000 Kč

prozkoumej "Čtvrt milionu navíc" z "Bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati: "Vyšší mzda v A"; "Výplata z B"; "Výplata z C"
    firmy: a b c
```

## Výsledek k 22. prosinci 2026

Ze čtyř možností splňuje cíl s nejnižší výplatou „Výplata z C“. Platí to pro společné i oddělené opce,
s korekcemi formulářů i bez nich. O zařazení opcí proto kvůli této volbě není nutné rozhodnout předem.

| Možnost | Čistý tok, opce společně | Čistý tok, opce odděleně | Přírůstek | Hrubá výplata všem |
| --- | ---: | ---: | ---: | ---: |
| Bez výplaty | 798 890 Kč | 792 890 Kč | 0 Kč | 0 Kč |
| Vyšší mzda v A | 975 050 Kč | 969 050 Kč | 176 160 Kč | 0 Kč |
| Výplata z B | 1 053 890 Kč | 1 047 890 Kč | 255 000 Kč | 600 000 Kč |
| Výplata z C | 1 053 890 Kč | 1 047 890 Kč | 255 000 Kč | 300 000 Kč |

Korekce formulářů částky v této tabulce nemění. Čistý tok je po celoroční dani a pojistném zaměstnance.

| Možnost | Letošní zisk po dani A / B / C | Zbytek staršího zisku A / B / C |
| --- | --- | --- |
| Bez výplaty | 945 830 / 474 000 / 237 000 Kč | 800 000 / 600 000 / 400 000 Kč |
| Vyšší mzda v A | 692 120 / 474 000 / 237 000 Kč | 800 000 / 600 000 / 400 000 Kč |
| Výplata z B | 945 830 / 474 000 / 237 000 Kč | 800 000 / 0 / 400 000 Kč |
| Výplata z C | 945 830 / 474 000 / 237 000 Kč | 800 000 / 600 000 / 100 000 Kč |

Přesně na cíl by z C stačilo rozdělit 294 117 Kč hrubého. Kontrola je v [hranice-c.md](hranice-c.md).

## Co zbývá

- Společník zatím žádnou možnost nezvolil. Výplata ani mzda nejsou v podkladech potvrzené jako provedené.
- Ověřit s účetní, zda C smí zisk rozdělit, zda má hotovost a zda stihne výplatu do konce roku 2026.
- Zvýšení mzdy od ledna 2026 je modelové srovnání. Zpětnou změnu mzdy výpočet neposuzuje.
- Před přiznáním posoudit seskupení opcí. Oddělené skupiny znamenají daň vyšší o 6 000 Kč.
- Zůstatky na účtu u brokera nebyly zadány, výpis proti nim tedy není ověřen.

## Jak navázat

Snímek porovnání je ve `snimek-vyplaty.json`.

```bash
./berne vyklady plan.md --pruzkum "Čtvrt milionu navíc" --subjekt ja --ucel tok --obe-korekce --striktni
./berne snimek porovnej snimek-vyplaty.json
```
