# Jak se změní daň z nájmu bytu?

V roce 2026 mám jediný příjem z dlouhodobého nájmu soukromého bytu podle § 9.
Chci porovnat dva způsoby uplatnění výdajů ve stejném roce. Způsob uplatnění mezi roky neměním.
Znám uznatelné výdaje, ale pohyby na účtu jsem zatím nesečetl. Příklad je smyšlený.

```alenka
verze 1
rok 2026

varianta "Paušální výdaje"
    najem.prijmy = 360 000 Kč zdroj "Přehled nájemného"
    najem.skutecneVydaje = 120 000 Kč zdroj "Soupis uznatelných výdajů"
    najem.vydaje = pausal

varianta "Skutečné výdaje" z "Paušální výdaje"
    najem.vydaje = skutecne
```

[Vyzkoušejte, na kterou otázku tyto podklady stačí](../../doc/spolehlivost.md).
