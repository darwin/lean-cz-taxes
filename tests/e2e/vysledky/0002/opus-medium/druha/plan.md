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

varianta "S dary" z "Skutečnost"
    odpocty.dary = ~20 000 zdroj "Možnost podle uživatele, potvrzení o darech zatím není doložené"
```

Varianta „S dary“ ukazuje, co by se stalo, kdyby potvrzení doložilo uznatelné
dary 20 000 Kč. Ostatní údaje přebírá ze „Skutečnosti“.

Datum vystavení potvrzení zatím není zapsané.

Výpočet zopakuji příkazem:

    ./berne spocitej plan.md --ucel doplatek
