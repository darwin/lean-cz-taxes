# Mzda, výplaty starších zisků a dvě skupiny opcí

Syntetický plán českého rezidenta na rok 2026. Držím podíly přímo. V A mám celý rok běžné zaměstnání
s podepsaným prohlášením a základní slevou na poplatníka. Výsledky firem uvádím před mzdou a daní.
Hledám nejnižší hrubou výplatu staršího zisku všem společníkům, při které mi zbude aspoň o 250 000 Kč víc.

Příjmy z dividendy a prodeje akcií uvádím podle výpisu. Potvrzuji uvedené kurzy, smluvní sazbu, prostý zápočet
a shodu korunových pohybů s účtem. Akcie jsem koupil loni, takže jejich nákup do letošních plateb nevstupuje.

U opcí jsem ověřil zdanitelné příjmy i výdaje. Příjmy a platby mimo výpis uvádím v `dalsiTok`.
Pro samostatný výpočet volím oddělené skupiny. Při
[porovnání obou výkladů](../../doc/propojene-scenare.md#změní-výklad-výběr-firmy)
zjistím, jestli se změnou výkladu změní i výběr firmy.

```alenka
verze 1
rok 2026

osoba ja "Já"
    prohlaseniU = a
    investicniVypis.metodaKurzu = jednotny
    investicniVypis.zaklad = obecny
    investicniVypis.vsechnyProdeje = ano
    investicniVypis.udalosti.rijen:
        druh = dividenda
        den = 15. 10. 2026
        statZdroje = A
        mena = EUR
        castka = 4 000
        srazka = 400
        kurz = 25
        jednotek = 1
        sazbaSmlouvy = 15 %
        prostyZapocet = ano
    investicniVypis.udalosti.leto:
        druh = prodejAkcie
        prodanaCast = "10 akcií z nákupu N1"
        primeNabyti = ano
        prirazeno = ano
        den = 8. 7. 2026
        mena = USD
        castka = 10 000
        srazka = 0
        kurz = 20
        jednotek = 1
        nakup:
            den = 2. 1. 2025
            mena = EUR
            castka = 6 000
            kurz = 25
            jednotek = 1
        poplatky.vystup:
            den = 8. 7. 2026
            mena = USD
            castka = 50
            kurz = 20
            jednotek = 1
    tokZVypisu = podleVypisu
    ostatni.skupinyDerivatu.a.vymezeni = "Opce na akcie"
    ostatni.skupinyDerivatu.a.prijmy = 120 000 Kč zdroj "Přehled A"
    ostatni.skupinyDerivatu.a.vydaje = 20 000 Kč zdroj "Přehled A"
    ostatni.skupinyDerivatu.b.vymezeni = "Opce na index"
    ostatni.skupinyDerivatu.b.prijmy = 60 000 Kč zdroj "Přehled B"
    ostatni.skupinyDerivatu.b.vydaje = 100 000 Kč zdroj "Přehled B"
    dalsiTok.prijato = 180 000 Kč zdroj "Skutečná inkasa za opce"
    dalsiTok.zaplaceno = 120 000 Kč zdroj "Skutečné platby za opce"
    volbaVykladu.seskupeni = oddelene zdroj "Pracovní volba"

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

varianta "Bez výplaty"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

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
