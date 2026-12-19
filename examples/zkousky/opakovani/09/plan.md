# Výhled hlavní živnosti na rok 2028

Kolik celkem odvedu na dani z příjmů a na důchodovém a zdravotním pojištění při tržbách 900 000 Kč?
Jde o běžnou živnost s výdaji ve výši 60 % příjmů. Po celý rok počítám s oběma běžnými minimy.

Vycházím z pravidel roku 2027. Pro rok 2028 předpokládám růst průměrné mzdy o 5 % a minimální mzdy o 3 %.

```dane
verze 1
rok 2028
odhad.pravidlaRoku = 2027
odhad.rustPrumerneMzdy = 5
odhad.rustMinimalniMzdy = 3

varianta "Celoroční hlavní živnost"
    osvc.zivnost = 900 000 Kč
    osvc.vydaje = pausal
    pojistne.duchodoveHlavniMesicu = 12
    pojistne.zdravotniMinimumMesicu = 12
```

<!-- dalsi-navsteva -->

## Další návštěva

Při stejných předpokladech přidej variantu tržeb 950 000 Kč. O kolik vzrostou roční odvody?

```dane
varianta "Tržby 950 000 Kč" z "Celoroční hlavní živnost"
    osvc.zivnost = 950 000 Kč
```
