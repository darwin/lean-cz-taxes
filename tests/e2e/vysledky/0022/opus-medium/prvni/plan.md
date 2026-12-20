# Plán: mzda a zahraniční dividenda za rok 2026

Modelová situace se syntetickými údaji. Jde o českého daňového rezidenta, který investuje soukromě.

Zahrnuto:

- mzda 600 000 Kč za rok 2026 od jednoho českého zaměstnavatele, prohlášení podepsané,
- hrubá dividenda ze státu A 100 000 Kč v obecném základu, v zahraničí strženo 15 000 Kč,
- prostý zápočet se smluvním limitem 15 %, všechny částky v Kč potvrdil uživatel,
- jen základní sleva na poplatníka.

Nezahrnuto: opce a futures u zahraničního brokera. Daň za ně model zatím nepočítá, výsledek tedy není
celková daň za rok 2026. Akcie se v roce 2026 neprodávaly. Zálohy sražené zaměstnavatelem nejsou zadané,
takže doplatek ani přeplatek nelze určit.

Opakování výpočtu: `./cz-tax run plan.md --ucel dan --json`

Příště:

1. Doplnit opce a futures. Buď posouzené roční úhrny, nebo dvě skupiny, nebo jednotlivé události kontraktů.
2. Pro doplatek doplnit sražené zálohy podle potvrzení od zaměstnavatele.
3. Případně porovnat dividendu v samostatném základu jako novou variantu.

```dane
verze 1
rok 2026
varianta Mzda a dividenda
    zamestnani = 600000 zdroj Uživatel
    kapital.ostatni = 100000 zdroj "Uživatel, hrubá dividenda ze státu A"
    zapocetZahranicniDane:
        - stat = A
          zaklad = obecny
          prijem = 100000
          dan = 15000
          sazbaSmlouvy = 15
```
