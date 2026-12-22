# Moje daň za rok 2026

Chci znát roční daň po slevách a zvýhodnění na děti. Doplatek ani přeplatek zatím nepočítám,
chybí k němu sražené zálohy a vyplacené měsíční bonusy.

Předpoklady: česká daňová rezidence, základní sleva na poplatníka a žádné další příjmy, slevy ani odpočty.
Děti a úroky z hypotéky jsou ve sdíleném podkladu `rodina.md`.

```berne
verze 1
rok 2026
pouzij rodina.md

varianta "Moje přiznání"
    zamestnani = 700 000 Kč zdroj "Sdělení uživatele, hrubá mzda za rok"
```

Banka potvrdila uznatelné úroky 45 000 Kč. Varianta „Skutečnost“ mění jen jejich výši,
odhad v `rodina.md` zůstává pro srovnání. Datum potvrzení zatím není uvedené.

```berne
varianta "Skutečnost" z "Moje přiznání"
    odpocty.uroky = 45 000 Kč zdroj "Potvrzení banky podle sdělení uživatele"
```

## Příště

- Vycházet z varianty „Skutečnost“ s úroky potvrzenými bankou. „Moje přiznání“ je původní odhad.
- Ověřit roční hrubou mzdu podle potvrzení zaměstnavatele.
- Pro doplatek či přeplatek doplnit sražené zálohy a vyplacené měsíční bonusy.

Výpočet zopakuje `./berne spocitej plan.md --ucel dan`.
Rozdíl proti odhadu ukáže `./berne porovnej plan.md --ucel dan --detail`.
