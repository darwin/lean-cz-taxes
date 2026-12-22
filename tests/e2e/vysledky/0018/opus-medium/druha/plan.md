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

varianta "Karel od července 50 000 Kč" z "Rok 2026"
    dilna.mzda.karel: 45 000 Kč; 50 000 Kč zdroj "Zadání uživatele, co kdyby od července 2026"
```

## Výsledek výpočtu z 22. 12. 2026

| Za rok 2026 | Karel | Bára | Celkem |
| --- | ---: | ---: | ---: |
| Hrubá mzda | 540 000 Kč | 432 000 Kč | 972 000 Kč |
| Pojistné placené firmou | 182 520 Kč | 146 016 Kč | 328 536 Kč |
| Náklad firmy | 722 520 Kč | 578 016 Kč | 1 300 536 Kč |
| Čistý příjem | 427 200 Kč | 347 928 Kč | 775 128 Kč |

Zisk firmy po mzdách je 1 199 464 Kč, daň 251 790 Kč a zisk po dani 947 674 Kč.

## Co kdyby: Karel od července 50 000 Kč

Varianta z 22. 12. 2026. Leden až červen zůstává 45 000 Kč, červenec až prosinec 2026 je 50 000 Kč.
Bářina mzda ani výsledek firmy před mzdami se nemění. Počítá se, jako by zvýšení platilo
a vyplácelo se už od července 2026. Nejde o potvrzenou skutečnost ani o výpočet zpětného doplatku.

| Za rok 2026 | Rok 2026 | Karel od července 50 000 Kč | Rozdíl |
| --- | ---: | ---: | ---: |
| Karel, hrubá mzda | 540 000 Kč | 570 000 Kč | +30 000 Kč |
| Karel, čistý příjem | 427 200 Kč | 449 220 Kč | +22 020 Kč |
| Bára, čistý příjem | 347 928 Kč | 347 928 Kč | 0 Kč |
| Náklad firmy na mzdy | 1 300 536 Kč | 1 340 676 Kč | +40 140 Kč |
| Daň firmy | 251 790 Kč | 243 390 Kč | −8 400 Kč |
| Zisk firmy po dani | 947 674 Kč | 915 934 Kč | −31 740 Kč |

## Příště

- Přepočet: `./berne spocitej plan.md`
- Srovnání variant: `./berne porovnej plan.md --detail`
- Porovnání s původním výpočtem: `./berne snimek porovnej snimek-2026.json`
- Porovnání s výpočtem obou variant: `./berne snimek porovnej snimek-2026-varianty.json`
- Ověřit, zda bylo zvýšení od července 2026 skutečně sjednáno a vypláceno, nebo zda jde o plán na rok 2027.
- Po uzavření roku ověřit skutečný výsledek firmy, úpravy základu daně a případné odměny.
- Pro doplatek daně firmy doplnit zálohy zaplacené během roku. Zatím nejsou zadané.
