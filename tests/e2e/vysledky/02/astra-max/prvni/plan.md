# Vypořádání daně ze zaměstnání za rok 2026

Chci zjistit, zda budu po započtení záloh doplácet daň z příjmů.
Jsem český daňový rezident. Jediným příjmem byla hrubá mzda za celý rok.
Uplatňuji pouze základní slevu na poplatníka a žádné odpočty.

```dane
verze 1
rok 2026
varianta "Skutečnost"
    zamestnani = 600 000 Kč zdroj "Roční hrubá mzda podle uživatele"
    platbyDane.srazeneZalohy = 62 000 Kč zdroj "Potvrzení zaměstnavatele podle uživatele"
    platbyDane.vracenyPreplatek = 0 Kč zdroj "Žádné jiné platby podle uživatele"
    platbyDane.ostatniDanoveZalohy = 0 Kč zdroj "Žádné jiné platby podle uživatele"
    platbyDane.vyplaceneBonusy = 0 Kč zdroj "Žádné vyplacené bonusy podle uživatele"
```

## Výsledek za rok 2026

Vychází **přeplatek 2 840 Kč**. Daň z hrubé mzdy činí 90 000 Kč.
Základní sleva na poplatníka 30 840 Kč ji snižuje na 59 160 Kč.
Zaměstnavatel srazil na zálohách 62 000 Kč.

Výpočet lze zopakovat příkazem `./cz-tax run plan.md --ucel doplatek --strict`.
Záporná částka na řádku 91 znamená přeplatek.
