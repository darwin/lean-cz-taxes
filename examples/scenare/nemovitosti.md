# Byt, garáž a zahrada

Mám byt v domě s podílem na pozemku, garáž ve stejném domě a třetinu zahrady ve vedlejší obci.
Přiznání podávám jen za svou třetinu. Zhruba čtvrtinu zahrady zabírá ekologicky významný prvek, který je osvobozený.
Chci vědět, kolik zaplatím a co se změní, když obec příští rok zvýší místní koeficient na trojnásobek.
Všechny údaje v tomto příběhu jsou smyšlené.

Koeficienty obce a cenu půdy najdete ve [vyhledávači Finanční správy](https://adisspr.mfcr.cz/pmd/vyhledani-koeficientu).

```alenka
verze 1
rok 2026

varianta Dnes
    nemovitosti.uzemi.mesto:
        koeficientObce = 2,5
        mistniKoeficient = 1

    nemovitosti.uzemi.ves:
        cenaPudy = 8,37 Kč

    nemovitosti.jednotky.byt:
        uzemi = mesto
        druh = byt
        podlahovaPlocha = 80
        podilNaPozemku = ano

    nemovitosti.jednotky.garaz:
        uzemi = mesto
        druh = garaz
        podlahovaPlocha = 18,2
        podilNaPozemku = ano

    nemovitosti.pozemky.zahrada:
        uzemi = ves
        druh = zahrada
        vymera = 1 250
        podil.citatel = 1
        podil.jmenovatel = 3
        osvobozeni.pismeno = k
        osvobozeni.vymera = 333

varianta Vyšší koeficient z Dnes
    nemovitosti.uzemi.mesto.mistniKoeficient = 3
```
