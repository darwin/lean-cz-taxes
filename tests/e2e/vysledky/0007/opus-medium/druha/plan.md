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

varianta "Úroky podle banky" z "Výhled 2026"
    odpocty.uroky = 45 000 Kč zdroj "Potvrzení banky, sdělil uživatel"
```

Varianta „Výhled 2026“ drží původní odhad úroků 36 000 Kč z `rodina.md`. Varianta „Úroky podle banky“
ho nahrazuje potvrzenou částkou 45 000 Kč, ostatní údaje přebírá. Datum potvrzení banky neznám.

Pro doplatek nebo přeplatek při příští návštěvě přidám údaje o zálohách a bonusech z potvrzení
zaměstnavatele. Podle něj ověřím i roční hrubý příjem.

Porovnání: `./alenka porovnej plan.md --ucel dan --striktni`

Původní výsledek před potvrzením banky je ve snímku `snimek-2026.json`, výsledek obou variant
ve snímku `snimek-2026-banka.json`. Po aktualizaci Alenky nejdřív porovnám novější snímek příkazem
`./alenka snimek porovnej snimek-2026-banka.json --json --souhrn` a teprve potom změním zadání.
