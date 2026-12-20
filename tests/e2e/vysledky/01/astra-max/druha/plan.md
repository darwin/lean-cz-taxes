# Živnost za rok 2026

## Nabídka za 100 000 Kč navíc

S nabídkou mi za rok 2026 zůstane **769 664 Kč**, tedy **o 77 576 Kč víc**.
Počítám s tím, že zákazník letos zaplatí celých 100 000 Kč a já letos zaplatím
dalších 10 000 Kč za provozní výdaje. Ostatní podmínky zůstávají stejné.

| Položka za rok 2026 | Původní plán | S nabídkou | Rozdíl |
|---|---:|---:|---:|
| Přijato od zákazníků | 1 200 000 Kč | 1 300 000 Kč | +100 000 Kč |
| Skutečně zaplacené výdaje | −350 000 Kč | −360 000 Kč | −10 000 Kč |
| Zbývá před odvody | 850 000 Kč | 940 000 Kč | +90 000 Kč |
| Daň z příjmů po slevě na poplatníka | −41 160 Kč | −47 160 Kč | −6 000 Kč |
| Sociální pojištění | −77 088 Kč | −83 512 Kč | −6 424 Kč |
| Zdravotní pojištění | −39 664 Kč | −39 664 Kč | 0 Kč |
| **Čistý tok** | **692 088 Kč** | **769 664 Kč** | **+77 576 Kč** |

Při výdajovém paušálu 60 % vzrostou daňové výdaje o 60 000 Kč na 780 000 Kč.
Základ daně se zvýší o 40 000 Kč na 520 000 Kč. Skutečné náklady navíc 10 000 Kč
odečítám jen při výpočtu peněz, které mi zůstanou. Zdravotní pojištění v obou
variantách vychází z ročního minima. Daň a pojistné celkem vzrostou o 12 424 Kč
na 170 336 Kč.

## Původní plán bez nabídky

Po výdajích a ročních odvodech mi zůstane **692 088 Kč**, v průměru **57 674 Kč měsíčně**.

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

varianta "S nabídkou za 100 000 Kč" z "Výdajový paušál 60 %"
    osvc.zivnost = 1 300 000 Kč
    tok.prijato = 1 300 000 Kč
    tok.zaplaceno = 360 000 Kč
```

## Při příští návštěvě

Výpočet zopakuji příkazem `./cz-tax run plan.md --ucel tok --strict`.
Rozdíl oproti původnímu plánu ukáže `./cz-tax diff plan.md --ucel tok --strict --detail`.
Pro výpočet doplatků či přeplatků bude potřeba doplnit zaplacené zálohy
zvlášť za daň, sociální a zdravotní pojištění. Zálohy se od čistého toku znovu neodečítají.
