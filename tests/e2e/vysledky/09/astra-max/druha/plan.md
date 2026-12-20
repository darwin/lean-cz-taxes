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

varianta "Tržby 950 000 Kč" z "Hlavní živnost"
    osvc.zivnost = ~950 000 Kč zdroj "Alternativní plán tržeb na rok 2028 podle zadání uživatele"
```

## Roční povinnost před započtením záloh

### Původní plán s tržbami 900 000 Kč

| Položka | Výpočet | Odhad za rok 2028 |
| --- | --- | ---: |
| Daň z příjmů | 54 000 Kč − 30 840 Kč (sleva na poplatníka) | 23 160 Kč |
| Sociální (důchodové) pojištění | Z minimálního ročního základu 227 844 Kč | 66 531 Kč |
| Zdravotní pojištění | Z minimálního ročního základu 325 482 Kč | 43 941 Kč |
| **Celkem** | | **133 632 Kč** |

Po odečtení paušálních výdajů 540 000 Kč zbývá základ daně 360 000 Kč.
Z něj vychází pro sociální pojištění základ 198 000 Kč a pro zdravotní
180 000 Kč. Oba jsou pod příslušným minimem, proto se použijí minima.

### Srovnání s variantou tržeb 950 000 Kč

| Roční odvody za rok 2028 | Tržby 900 000 Kč | Tržby 950 000 Kč | Změna |
| --- | ---: | ---: | ---: |
| Daň z příjmů po slevě | 23 160 Kč | 26 160 Kč | +3 000 Kč |
| Sociální (důchodové) pojištění | 66 531 Kč | 66 531 Kč | 0 Kč |
| Zdravotní pojištění | 43 941 Kč | 43 941 Kč | 0 Kč |
| **Celkem** | **133 632 Kč** | **136 632 Kč** | **+3 000 Kč** |

Při stejném 60% výdajovém paušálu zvýší dalších 50 000 Kč tržeb základ
daně o 20 000 Kč na 380 000 Kč. Při sazbě 15 % a stejné slevě tak daň
vzroste o 3 000 Kč. Základy vypočtené ze zisku pro sociální pojištění
(209 000 Kč) i zdravotní pojištění (190 000 Kč) zůstávají pod příslušnými
minimy, takže se pojistné nezmění.

## Při příštím přepočtu

Model pro rok 2028 odhaduje průměrnou mzdu na 54 247 Kč a minimální
mzdu na 25 647 Kč. Až budou známá pravidla a částky pro rok 2028,
ověřím podle nich obě minima a přepočítám odvody s aktuálními tržbami.
Výši doplatků lze určit až po započtení skutečně uhrazených záloh.

Odhad lze zopakovat příkazem `./cz-tax run plan.md --ucel odvody --strict --json`.
Rozdíl mezi variantami ověřím příkazem `./cz-tax diff plan.md --ucel odvody --strict --json`.
