# Vedlejší živnost v roce 2025

Za rok 2025 mám z vedlejší živnosti 279 339 Kč. Budu z ní platit důchodové pojistné?
Jak se výsledek podle formuláře liší od [čistého modelu](model.md)?

Oba výpočty vycházejí ze [stejných údajů o živnosti](zivnost.md).

```dane
verze 1
rok 2025
korekce = formulare

varianta "Podle formuláře"
    pouzij "zivnost.md"
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej do původního scénáře hypotézu s tržbou o korunu nižší. Ukaž, co se stane s účastí při obvyklé korekci.

```dane
varianta "Tržba o korunu nižší" z "Podle formuláře"
    osvc.zivnost = 279 338 Kč
```
