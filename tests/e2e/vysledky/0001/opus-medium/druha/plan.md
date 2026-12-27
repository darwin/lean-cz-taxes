# Živnost v roce 2026

Otázka zní: kolik mi zbyde ze živnosti po dani, sociálním a zdravotním pojištění za rok 2026.

Údaje pocházejí z rozhovoru 27. prosince 2026. Příjmy jsou z běžné živnosti a výdaje se uplatňují
procentem (60 %), nejde o paušální daň. Činnost byla celý rok hlavní, obě pojistná mají minimum
po všech 12 měsíců. Skutečně zaplacené výdaje daň nemění, snižují jen peníze, které zbydou.

Předpokládá se česká daňová rezidence, základní sleva na poplatníka a žádné další příjmy, slevy
ani odpočty.

```alenka
verze 1
rok 2026
varianta "Výdajový paušál"
    osvc.zivnost = 1 200 000 Kč zdroj "Sdělení uživatele"
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = 12 zdroj "Sdělení uživatele"
    pojistne.duchodoveHlavniMesicu = 12 zdroj "Sdělení uživatele"
    tok.prijato = 1 200 000 Kč zdroj "Sdělení uživatele"
    tok.zaplaceno = 350 000 Kč zdroj "Sdělení uživatele"

varianta "S nabídkou" z "Výdajový paušál"
    osvc.zivnost, tok.prijato += 100 000 Kč zdroj "Sdělení uživatele"
    tok.zaplaceno += 10 000 Kč zdroj "Sdělení uživatele"
```

Varianta „S nabídkou“ přidává nabídku za 100 000 Kč, celou zaplacenou v roce 2026, a další
skutečné náklady 10 000 Kč. Ostatní údaje přebírá z původního plánu. Předpokládá, že nabídka patří
do stejné běžné živnosti s výdaji 60 %.

## Jak navázat

Ze složky s plánem zopakujte výpočet příkazem
`./alenka spocitej plan.md --ucel tok --striktni`. Rozdíl mezi variantami ukáže
`./alenka porovnej plan.md --ucel tok --striktni`.

Zaplacené zálohy zde nejsou. Doplňte je, až bude potřeba zjistit doplatky nebo přeplatky.
Výsledek obou variant je ve snímku `plan-snimek-nabidka.json`. Po aktualizaci Alenky ho porovnejte příkazem
`./alenka snimek porovnej plan-snimek-nabidka.json --json --souhrn`.
Původní výsledek bez nabídky zůstává ve snímku `plan-snimek.json`.
