# Daň ze zaměstnání za rok 2026

Chci zjistit, jestli budu doplácet daň, nebo dostanu přeplatek.

Předpoklady: česká daňová rezidence, základní sleva na poplatníka, mzda jako
jediný příjem, žádné další slevy ani odpočty.

```berne
verze 1
rok 2026
varianta "Skutečnost"
    zamestnani = 600 000 zdroj "Sdělení uživatele, hrubá mzda za celý rok"
    platbyDane.srazeneZalohy = 62 000 zdroj "Potvrzení zaměstnavatele podle uživatele"
    platbyDane.ostatniDanoveZalohy = 0 zdroj "Sdělení uživatele, žádné jiné platby"
    platbyDane.vyplaceneBonusy = 0 zdroj "Sdělení uživatele, žádné vyplacené bonusy"
```

Datum vystavení potvrzení zatím není zapsané.

Výpočet zopakuji příkazem:

    ./berne spocitej plan.md --ucel doplatek
