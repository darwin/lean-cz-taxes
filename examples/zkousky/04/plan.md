# Důchodové pojistné z vedlejší živnosti za rok 2025

Jak zaokrouhlení výdajů podle formuláře ovlivní účast na pojištění a roční pojistné? Pro srovnání používá [čistý model](cisty.md) totožné [údaje o živnosti](zivnost.md).

```dane
verze 1
rok 2025
korekce = "formulare"
varianta "Vedlejší živnost"
    pouzij "zivnost.md"
```

<!-- dalsi-navsteva -->

## Tržba o korunu nižší

Jak se při stejném zaokrouhlení výdajů podle formuláře změní účast na důchodovém pojištění? Nižší tržbu zkouším pouze v této variantě. Společný podklad i čistý výpočet ponechávám beze změny.

```dane
varianta "Vedlejší živnost s tržbou o korunu nižší" z "Vedlejší živnost"
    osvc.zivnost = 279 338 Kč
```
