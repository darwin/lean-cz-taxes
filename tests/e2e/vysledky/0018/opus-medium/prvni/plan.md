# Dílna Kruh a dva zaměstnanci, rok 2026

Syntetické údaje podle sdělení uživatele z 22. 12. 2026.

- Karel a Bára pracují celý rok v běžném pracovním poměru a mají u firmy podepsané prohlášení.
- Oba jsou čeští rezidenti, uplatňují jen základní slevu na poplatníka a nemají jiné příjmy.
- Výsledek firmy 2 500 000 Kč je před náklady na obě mzdy, tedy před hrubými mzdami i pojistným firmy.
- Firma nemá další úpravy základu daně, starší zisk ani výplatu zisku. Zdaňuje kalendářní rok.
- Předpokládáme, že zaměstnanci nemají benefity. Uživatel byl na tento předpoklad upozorněn.

```berne
verze 1
rok 2026

osoba karel "Karel"
    prohlaseniU = dilna

osoba bara "Bára"
    prohlaseniU = dilna

firma dilna "Dílna Kruh"
    vysledekPredMzdou = 2 500 000 Kč zdroj "Sdělení uživatele"
    starsiZisk = 0 Kč zdroj "Sdělení uživatele"
    vyplataZisku = 0 Kč zdroj "Sdělení uživatele"
    mzda.karel = 45 000 Kč zdroj "Sdělení uživatele"
    mzda.bara = 36 000 Kč zdroj "Sdělení uživatele"

varianta "Rok 2026"
```

## Výsledek výpočtu z 22. 12. 2026

| Za rok 2026 | Karel | Bára | Celkem |
| --- | ---: | ---: | ---: |
| Hrubá mzda | 540 000 Kč | 432 000 Kč | 972 000 Kč |
| Pojistné placené firmou | 182 520 Kč | 146 016 Kč | 328 536 Kč |
| Náklad firmy | 722 520 Kč | 578 016 Kč | 1 300 536 Kč |
| Čistý příjem | 427 200 Kč | 347 928 Kč | 775 128 Kč |

Zisk firmy po mzdách je 1 199 464 Kč, daň 251 790 Kč a zisk po dani 947 674 Kč.

## Příště

- Přepočet: `./berne spocitej plan.md`
- Porovnání s uloženým výpočtem: `./berne snimek porovnej snimek-2026.json`
- Po uzavření roku ověřit skutečný výsledek firmy, úpravy základu daně a případné odměny.
- Pro doplatek daně firmy doplnit zálohy zaplacené během roku. Zatím nejsou zadané.
