# Kolik získají manželé z rodinné firmy?

Obě roční mzdy pocházejí od jiných zaměstnavatelů. Sledujeme výplaty podílů po srážkách.

```alenka
verze 1
rok 2026
pouzij "spolecne/novakovi.md"

firma atelier "Ateliér"
    ucast.jan.podilNaZisku = 30 %
    ucast.eva.podilNaZisku = 70 %
    vysledekPredMzdou = 2 400 000 Kč
    starsiZisk = 1 000 000 Kč

varianta "Zisk zůstane ve firmě"
    jan.zamestnani = 600 000 Kč
    eva.zamestnani = 144 000 Kč
    rodina.deti.klara.uplatnuje = "jan"
    atelier.vyplataZisku = 0 Kč

varianta "Výplata oběma" z "Zisk zůstane ve firmě"
    atelier.vyplataZisku = 500 000 Kč
```
