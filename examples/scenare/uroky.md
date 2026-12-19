# Jak rozdělit úroky a zvýhodnění na dítě?

Manželé splňují podmínky odpočtu. Pro každou mzdu Evy hledáme nejnižší daň rodiny zvlášť.

```dane
verze 1
rok 2026
pouzij "spolecne/novakovi.md"

hypoteka dum "Rodinný dům"
    domacnost = "rodina"
    dluznici = ["jan", "eva"]
    uroky = 120 000 Kč zdroj "Potvrzení banky"
    urokyMesicu = 12

varianta "Obojí uplatňuje Jan"
    jan.zamestnani = 600 000 Kč
    eva.zamestnani = 120 000 Kč
    rodina.deti.klara.uplatnuje = "jan"
    dum.uplatnuje = "jan"

varianta "Úroky napůl" z "Obojí uplatňuje Jan"
    dum.uplatnuje = "rovnymDilem"

prozkoumej "Rozdělení v rodině" z "Obojí uplatňuje Jan"
    rodina.deti.klara.uplatnuje = ["jan", "eva"]
    dum.uplatnuje = ["jan", "eva", "rovnymDilem"]
    eva.zamestnani = [120000, 144000, 240000]
    seskupitPodle = ["eva.zamestnani"]
    subjekt = "rodina"
    cil = "nejnizsiDan"
```
