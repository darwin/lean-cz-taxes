# Dvě mzdy v Ateliéru

Jan v červenci přenese prohlášení do Dílny. Eva začne v Ateliéru v polovině února a skončí v listopadu.
Částky v krátkých měsících už odpovídají odpracované době. Základní sleva se používá u podepsaného plátce.

```dane
verze 1
rok 2026
pouzij "spolecne/novakovi.md"

firma atelier "Ateliér"
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    mzda.jan = 40 001 Kč
    mzda.eva = [0,{"od":15,"castka":18000,"sjednano":36001},36001,36001,36001,36001,41001,41001,41001,41001,{"do":10,"castka":14000,"sjednano":41001},0]

firma dilna "Dílna"
    vysledekPredMzdou = 900 000 Kč
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    mzda.jan = 30 000 Kč

varianta "Oba v Ateliéru"
    rodina.deti.klara.uplatnuje = "eva"
    jan.prohlaseniU.atelier = [1,2,3,4,5,6]
    jan.prohlaseniU.dilna = [7,8,9,10,11,12]
    eva.prohlaseniU.atelier = [2,3,4,5,6,7,8,9,10,11]

varianta "Zvýšení od července" z "Oba v Ateliéru"
    atelier.mzda.jan = [40001,50001]
```
