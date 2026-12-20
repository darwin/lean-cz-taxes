# Odhad ročních odvodů OSVČ za rok 2028

Počítám s českou daňovou rezidencí a jediným příjmem z běžné živnosti.
Živnost je hlavní činností celý rok. Pro obě pojistná platí běžná minima
všech 12 měsíců. V přiznání uplatňuji 60% výdajový paušál a pouze základní
slevu na poplatníka.

Tržby 900 000 Kč jsou plán na rok 2028. Pro odhad parametrů roku 2028
vycházím z pravidel roku 2027 a předpokládám meziroční růst průměrné mzdy
o 5 % a minimální mzdy o 3 %.

```dane
verze 1
rok 2028
odhad.pravidlaRoku = 2027
odhad.rustPrumerneMzdy = 5
odhad.rustMinimalniMzdy = 3

varianta "Hlavní živnost"
    osvc.zivnost = ~900 000 Kč zdroj "Plán tržeb na rok 2028"
    osvc.vydaje = pausal
    pojistne.duchodoveHlavniMesicu = 12
    pojistne.zdravotniMinimumMesicu = 12
```

## Roční povinnost před započtením záloh

| Položka | Výpočet | Odhad za rok 2028 |
| --- | --- | ---: |
| Daň z příjmů | 54 000 Kč − 30 840 Kč (sleva na poplatníka) | 23 160 Kč |
| Sociální (důchodové) pojištění | Z minimálního ročního základu 227 844 Kč | 66 531 Kč |
| Zdravotní pojištění | Z minimálního ročního základu 325 482 Kč | 43 941 Kč |
| **Celkem** | | **133 632 Kč** |

Po odečtení paušálních výdajů 540 000 Kč zbývá základ daně 360 000 Kč.
Z něj vychází pro sociální pojištění základ 198 000 Kč a pro zdravotní
180 000 Kč. Oba jsou pod příslušným minimem, proto se použijí minima.

Model pro rok 2028 odhaduje průměrnou mzdu na 54 247 Kč a minimální
mzdu na 25 647 Kč. Až budou známá pravidla a částky pro rok 2028,
ověřím podle nich obě minima a přepočítám odvody s aktuálními tržbami.
Výši doplatků lze určit až po započtení skutečně uhrazených záloh.

Odhad lze zopakovat příkazem `./cz-tax run plan.md --ucel odvody --strict --json`.
