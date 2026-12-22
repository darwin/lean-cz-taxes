# Odhad odvodů ze živnosti v roce 2028

Chci znát součet roční daně z příjmů a obou pojistných při tržbách 900 000 Kč.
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
```

## Výsledek výpočtu z 22. 12. 2026

| Položka | Kč za rok |
| --- | ---: |
| Daň z příjmů po slevě na poplatníka | 23 160 |
| Důchodové pojistné | 66 531 |
| Zdravotní pojistné | 43 941 |
| **Celkem** | **133 632** |

Obě pojistná vycházejí z minimálních základů. Předpokládaná průměrná mzda je 54 247 Kč
a minimální mzda 25 647 Kč. Dobrovolné nemocenské pojištění, zálohy a doplatky zde nejsou.

Výpočet zopakuje `./berne spocitej plan.md --ucel odvody`.

## Příště

- Až budou vyhlášené parametry pro rok 2028, nahradit odhad mezd a znovu ověřit pravidla.
- Nahradit odhad tržeb skutečností v nové variantě.
- Pro doplatek doplnit zaplacené zálohy na daň a obě pojistná.
