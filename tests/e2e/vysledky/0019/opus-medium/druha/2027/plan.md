# Rok 2027: Jeřáb servis v zisku

Firma Jeřáb se přejmenovala na Jeřáb servis. ID `jerab` zůstává stejné, aby řada let navázala
na evidenci ztrát. Ostatní údaje jsou stejné jako ve spolecne.md: Magda drží 100 % na kapitálu
i zisku, nemá mzdu ani jiné příjmy a firma nerozděluje zisk.

Výsledek 170 000 Kč, bez mezd a dalších úprav. Zbývající ztráta z roku 2025 se přebírá z řady let v ../plan.md.

```dane
verze 1
rok 2027
osoba magda Magda
    zamestnani = 0 zdroj Magda
firma jerab "Jeřáb servis"
    vyplataZisku = 0 zdroj Magda
    ucast.magda:
        podilNaKapitalu = 100 %
        podilNaZisku = 100 %

varianta Plán
    jerab.starsiZisk = 0 zdroj Magda
    jerab.vysledekPredMzdou = 170 000 zdroj Magda
```
