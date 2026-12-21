# Kdo uplatní Klárku?

Porovnejte roční daně po bonusu. Zkuste změnit vyšší mzdu Evy na 134 399 Kč a potom na 134 400 Kč.

```berne
verze 1
rok 2026
pouzij "spolecne/novakovi.md"

varianta "Klárku uplatňuje Jan"
    jan.zamestnani = 600 000 Kč
    jan.platbyDane.srazeneZalohy = 59 160 Kč
    eva.platbyDane.srazeneZalohy = 0 Kč
    eva.zamestnani = 120 000 Kč
    rodina.deti.klara.uplatnuje = "jan"

varianta "Klárku uplatňuje Eva" z "Klárku uplatňuje Jan"
    rodina.deti.klara.uplatnuje = "eva"

varianta "Větší úvazek, dítě Jan" z "Klárku uplatňuje Jan"
    eva.zamestnani = 144 000 Kč

varianta "Větší úvazek, dítě Eva" z "Větší úvazek, dítě Jan"
    rodina.deti.klara.uplatnuje = "eva"
```
