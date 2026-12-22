# Odhad odvodů ze živnosti v roce 2028

Chci znát součet roční daně z příjmů a obou pojistných při tržbách 900 000 Kč
a o kolik vzroste při tržbách 950 000 Kč.
Údaje jsou syntetické, zadané 22. 12. 2026.

- Běžná živnost, celý rok hlavní činnost, výdaje 60 % z příjmů.
- Dvanáct měsíců minima u důchodového i zdravotního pojištění.
- Česká rezidence, základní sleva na poplatníka, žádné další příjmy, slevy ani odpočty.
- Rok 2028 je odhad podle pravidel roku 2027. Předpokládám růst průměrné mzdy o 5 %
  a minimální mzdy o 3 %.

```berne
verze 1
rok 2028
odhad.pravidlaRoku = 2027
odhad.rustPrumerneMzdy = 5
odhad.rustMinimalniMzdy = 3

varianta "Živnost 2028"
    osvc.zivnost = ~900 000 Kč
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12

varianta "Tržby 950 000 Kč" z "Živnost 2028"
    osvc.zivnost = ~950 000 Kč
```

## Výsledek výpočtu z 22. 12. 2026

| Položka (Kč za rok) | Tržby 900 000 Kč | Tržby 950 000 Kč | Rozdíl |
| --- | ---: | ---: | ---: |
| Daň z příjmů po slevě na poplatníka | 23 160 | 26 160 | +3 000 |
| Důchodové pojistné | 66 531 | 66 531 | 0 |
| Zdravotní pojistné | 43 941 | 43 941 | 0 |
| **Celkem** | **133 632** | **136 632** | **+3 000** |

Obě pojistná vycházejí v obou variantách z minimálních základů. Předpokládaná průměrná mzda je 54 247 Kč
a minimální mzda 25 647 Kč. Dobrovolné nemocenské pojištění, zálohy a doplatky zde nejsou.

Výpočet zopakuje `./berne spocitej plan.md --ucel odvody`, rozdíl ukáže
`./berne porovnej plan.md --ucel odvody --detail`.

## Příště

- Až budou vyhlášené parametry pro rok 2028, nahradit odhad mezd a znovu ověřit pravidla.
- Nahradit odhad tržeb skutečností v nové variantě.
- Pro doplatek doplnit zaplacené zálohy na daň a obě pojistná.
