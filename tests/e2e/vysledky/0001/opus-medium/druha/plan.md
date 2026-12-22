# Živnost v roce 2026

Chci vědět, kolik mi z živnosti zbyde po dani a pojistném za celý rok.

- Běžná živnost, výdaje paušálem 60 % z příjmů, běžné přiznání (ne paušální daň).
- Hlavní činnost celý rok, obě minima pojistného platí všech 12 měsíců.
- Přišlo 1 200 000 Kč. Zaplaceno bylo 350 000 Kč, beru je jako výdaje na podnikání
  bez záloh na daň a pojistné.
- Zvažovaná nabídka: dalších 100 000 Kč, celé zaplacené ještě v roce 2026, a k nim
  dalších 10 000 Kč zaplacených nákladů. Ostatní beze změny, výdaje dál paušálem.
- Česká rezidence, základní sleva na poplatníka, žádné další příjmy, slevy ani odpočty.

```berne
verze 1
rok 2026
varianta "Výdajový paušál"
    osvc.zivnost = 1 200 000 Kč
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
    tok.prijato = 1 200 000 Kč
    tok.zaplaceno = 350 000 Kč

varianta "S nabídkou navíc" z "Výdajový paušál"
    osvc.zivnost = 1 300 000 Kč
    tok.prijato = 1 300 000 Kč
    tok.zaplaceno = 360 000 Kč
```

## Výsledek k 22. 12. 2026

| Položka | Původní plán (Kč) | S nabídkou navíc (Kč) | Rozdíl (Kč) |
|---|---:|---:|---:|
| Přijato | 1 200 000 | 1 300 000 | +100 000 |
| Zaplacené výdaje | −350 000 | −360 000 | −10 000 |
| Daň z příjmů po slevě na poplatníka | −41 160 | −47 160 | −6 000 |
| Důchodové (sociální) pojistné | −77 088 | −83 512 | −6 424 |
| Zdravotní pojistné | −39 664 | −39 664 | 0 |
| **Zbyde po ročních odvodech** | **692 088** | **769 664** | **+77 576** |

Jde o povinnosti za rok 2026, ne o doplatky. Ty zálohy zaplacené během roku nezahrnují.
Zdravotní pojistné vychází z minimálního základu 293 802 Kč, protože polovina základu daně
je jen 240 000 Kč, s nabídkou 260 000 Kč. Nabídka ho proto nezvýší.

## Pro příští návštěvu

- Potvrdit, že 350 000 Kč neobsahuje zálohy na daň a pojistné.
- Potvrdit, zda nabídka platí a zda všech 100 000 Kč přišlo do 31. 12. 2026.
- Po konci roku ověřit konečné příjmy a zaplacené výdaje.
- Pro výpočet doplatků doplnit zaplacené zálohy na daň, sociální a zdravotní.

Výpočet zopakuje `./berne spocitej plan.md --ucel tok --striktni`, srovnání variant
`./berne porovnej plan.md --ucel tok --striktni`.
