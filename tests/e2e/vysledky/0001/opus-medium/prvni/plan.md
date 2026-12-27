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
```

## Jak navázat

Ze složky s plánem zopakujte výpočet příkazem
`./alenka spocitej plan.md --ucel tok --striktni`.

Zaplacené zálohy zde nejsou. Doplňte je, až bude potřeba zjistit doplatky nebo přeplatky.
Výsledek ze dne zápisu je ve snímku `plan-snimek.json`. Po aktualizaci Alenky ho porovnejte příkazem
`./alenka snimek porovnej plan-snimek.json --json --souhrn`.
