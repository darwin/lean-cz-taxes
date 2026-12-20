# Živnost za rok 2026

Po výdajích a ročních odvodech mi zůstane **692 088 Kč**, v průměru **57 674 Kč měsíčně**.

| Položka | Za rok 2026 |
|---|---:|
| Přijato od zákazníků | 1 200 000 Kč |
| Skutečně zaplacené výdaje | −350 000 Kč |
| Zbývá před odvody | 850 000 Kč |
| Daň z příjmů po slevě na poplatníka | −41 160 Kč |
| Sociální pojištění | −77 088 Kč |
| Zdravotní pojištění | −39 664 Kč |
| **Čistý tok** | **692 088 Kč** |

Výdajový paušál 60 % představuje 720 000 Kč. Základ daně je tedy 480 000 Kč.
Daň 72 000 Kč snižuje sleva na poplatníka o 30 840 Kč. U zdravotního pojištění
se uplatnilo roční minimum, u sociálního vyšel vyměřovací základ nad minimem.
Do čistého toku vstupují skutečné výdaje 350 000 Kč a celkové roční odvody 157 912 Kč.

## Podklady od uživatele

Jde o běžnou živnost s výdajovým paušálem 60 % v daňovém přiznání.
Činnost byla hlavní po celý rok a obě minima platila všech 12 měsíců.
Počítám s českou daňovou rezidencí, pouze s příjmy ze živnosti, se základní
slevou na poplatníka a bez dalších slev a odpočtů.

```dane
verze 1
rok 2026
varianta "Výdajový paušál 60 %"
    osvc.zivnost = 1 200 000 Kč
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
    tok.prijato = 1 200 000 Kč
    tok.zaplaceno = 350 000 Kč    # provozní výdaje bez daně z příjmů a pojistného
```

## Při příští návštěvě

Výpočet zopakuji příkazem `./cz-tax run plan.md --ucel tok --strict`.
Pro výpočet doplatků či přeplatků bude potřeba doplnit zaplacené zálohy
zvlášť za daň, sociální a zdravotní pojištění. Zálohy se od čistého toku znovu neodečítají.
