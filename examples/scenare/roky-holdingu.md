# Prosincové rozhodnutí, lednová výplata

Podle [prosincového rozhodnutí](holding/rozhodnuti.md) rozdělí Dílna půl milionu.
Z toho 400 000 Kč připadá Mostu a 100 000 Kč Haně před srážkou.
Most se mezitím přejmenuje. Ponecháme mu ID `most`, aby mu zůstala účetní historie.

```alenka
verze 1
roky
rok 2025
    prevezmi "holding/2025.md" variantu "Rozhodnutí"
rok 2026
    prevezmi "holding/2026.md" variantu "Výplata"
    mesicPrehledu = 4
rok 2027
    prevezmi "holding/2027.md" variantu "Kontrola"
    mesicPrehledu = 4
```

V [prvním roce](holding/2025.md) se sníží starší zisk Dílny a Most zaúčtuje svůj podíl.
Ve [druhém](holding/2026.md) přijdou peníze. Ve [třetím](holding/2027.md) je zaznamenané doložení držby.
Hana i Dílna přitom samostatně čerpají ztráty z prvního roku. Pro výpočet včetně přenosů spusťte
`./alenka roky examples/scenare/roky-holdingu.md --detail`.
