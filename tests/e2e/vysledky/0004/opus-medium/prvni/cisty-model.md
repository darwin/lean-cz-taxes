# Čistý model bez korekcí formuláře

Slouží jen k porovnání s [plánem](plan.md). Oba soubory čtou stejný [podklad](podklad-2025.md).

```berne
verze 1
rok 2025
korekce = "zadne"
pouzij podklad-2025.md

varianta "Skutečnost"

varianta "O korunu méně" z "Skutečnost"
    osvc.zivnost = 279 338 Kč

varianta "O korunu více" z "Skutečnost"
    osvc.zivnost = 279 340 Kč
```
