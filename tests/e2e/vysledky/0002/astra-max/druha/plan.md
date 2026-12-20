# Vypořádání daně ze zaměstnání za rok 2026

Chci zjistit, zda budu po započtení záloh doplácet daň z příjmů.
Jsem český daňový rezident. Jediným příjmem byla hrubá mzda za celý rok.
V prvním výpočtu uplatňuji pouze základní slevu na poplatníka a žádné odpočty.
Ve druhé variantě zkouším, jak se změní přeplatek, pokud potvrzení doloží
uznatelné dary ve výši 20 000 Kč.

```dane
verze 1
rok 2026
varianta "Skutečnost"
    zamestnani = 600 000 Kč zdroj "Roční hrubá mzda podle uživatele"
    platbyDane.srazeneZalohy = 62 000 Kč zdroj "Potvrzení zaměstnavatele podle uživatele"
    platbyDane.vracenyPreplatek = 0 Kč zdroj "Žádné jiné platby podle uživatele"
    platbyDane.ostatniDanoveZalohy = 0 Kč zdroj "Žádné jiné platby podle uživatele"
    platbyDane.vyplaceneBonusy = 0 Kč zdroj "Žádné vyplacené bonusy podle uživatele"

varianta "Dary 20 000 Kč" z "Skutečnost"
    odpocty.dary = 20 000 Kč zdroj "Možná výše darů podle uživatele, zatím nepotvrzená"
```

## Výsledek za rok 2026

Bez odpočtu darů vychází **přeplatek 2 840 Kč**. Daň z hrubé mzdy činí 90 000 Kč.
Základní sleva na poplatníka 30 840 Kč ji snižuje na 59 160 Kč.
Zaměstnavatel srazil na zálohách 62 000 Kč.

Pokud se potvrdí dary 20 000 Kč, základ pro výpočet daně klesne na 580 000 Kč.
Při sazbě 15 % se daň po slevě sníží o 3 000 Kč na 56 160 Kč.
Při stejných zálohách by přeplatek činil **5 840 Kč**, tedy **o 3 000 Kč více**.

Obě varianty lze přepočítat příkazem `./cz-tax run plan.md --ucel doplatek --strict`.
Rozdíl ukáže `./cz-tax diff plan.md --ucel doplatek --strict --detail`.
Záporná částka na řádku 91 znamená přeplatek.
