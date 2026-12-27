# Moje daň za rok 2026

Chci znát roční daň ze zaměstnání po slevách a zvýhodnění na děti.
Děti a úroky z úvěru na bydlení jsou ve sdíleném podkladu `rodina.md`.

Předpoklady: česká daňová rezidence, základní sleva na poplatníka, žádné další příjmy, slevy ani odpočty.
Děti splňují podmínky vyživovaného dítěte ve společné domácnosti.

Sražené zálohy a vyplacené měsíční bonusy tu zatím nejsou. Bez nich nelze určit doplatek ani přeplatek.

```alenka
verze 1
rok 2026
pouzij rodina.md

varianta "Výhled 2026"
    zamestnani = 700 000 Kč zdroj "Sdělení uživatele"
```

Při příští návštěvě doplním skutečné úroky podle potvrzení banky. Pro doplatek nebo přeplatek
přidám také údaje o zálohách a bonusech z potvrzení zaměstnavatele.

Přepočet: `./alenka spocitej plan.md --ucel dan --striktni`

Původní výsledek je ve snímku `snimek-2026.json`. Po aktualizaci Alenky ho nejdřív porovnám příkazem
`./alenka snimek porovnej snimek-2026.json --json --souhrn` a teprve potom změním zadání.
