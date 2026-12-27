# Rodina a Ateliér

Jan a Eva pracují v Ateliéru. Janovi patří část firmy. Při uzávěrce máme v účetním výsledku
zahrnuté dvě akce pro klienty. Doklady za servis a náhradní díly načteme z [evidence](dph-csv.md).
Všechny údaje jsou smyšlené.

V první variantě uplatňuje zvýhodnění na Kláru Jan. Zajímá nás zvlášť vliv vyšší mzdy od července
a vliv přesunu zvýhodnění na Evu. Obě změny proto porovnáme se stejným základem.

```alenka
verze 1
rok 2026

osoba jan Jan
    prohlaseniU = atelier
osoba eva Eva
    prohlaseniU.atelier: 1..12
osoba klara Klára
    pouzeEvidence = ano

domacnost rodina Novákovi
    clenove: jan eva klara
    manzele: jan eva
    deti.klara:
        rodice = [jan eva]
        poradi = 1
        uplatnuje = jan

firma atelier Ateliér
    ucast.jan:
        podilNaKapitalu = 30 %
        podilNaZisku = 40 %
    mzda:
        jan = 60 000
        eva = 35_000
    vysledekPredMzdou = 2 400 000 Kč zdroj Účetní závěrka potvrzeno 15. 2. 2027
    starsiZisk = 1 000 000
    vyplataZisku = 0

    dppo.polozky:
        - id = jaro
          duvod = reprezentace
          castka = 10 000 zdroj Jarní setkání
        - id = podzim
          duvod = reprezentace
          castka = 5 000 zdroj Podzimní setkání

    dph:
        platceOd = 1.1.2025
        zahrnuto = ano
        prodeje = csv dph/prodeje.csv
        platby = csv dph/platby.csv
        nakupy = csv dph/nakupy.csv
        uplatneni = csv dph/uplatneni.csv

varianta Základ

varianta Vyšší mzda z Základ
    atelier.mzda.jan: 6x60000 6x90000

varianta Dítě u Evy z Základ
    rodina.deti.klara.uplatnuje = eva
```
