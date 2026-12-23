# Daň za rok 2026: mzda a zahraniční dividenda

Modelový příklad pro českého daňového rezidenta, který investuje soukromě. Otázka zní, kolik činí
roční česká daň. **Opce a futures v něm nejsou**, proto výsledek není celková daň za rok 2026.

Údaje jsou od uživatele z 23. 12. 2026. Všechny částky potvrdil v korunách.

- Mzda 600 000 Kč hrubého za celý rok, jeden český zaměstnavatel, podepsané prohlášení.
- Hrubá dividenda ze státu A 100 000 Kč, zahraniční srážka 15 000 Kč.
- Dividenda patří do obecného základu. Použije se prostý zápočet se smluvním limitem 15 %.
- Z odpočtů a slev jen základní sleva na poplatníka.
- Akcie uživatel v roce 2026 neprodával.

```berne
verze 1
rok 2026
varianta "Mzda a dividenda bez derivátů"
    zamestnani = 600 000 Kč zdroj "Sdělení uživatele"
    kapital.ostatni = 100 000 Kč zdroj "Sdělení uživatele, hrubá dividenda ze státu A"
    zapocetZahranicniDane:
        - stat = A
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Sdělení uživatele"
          dan = 15 000 Kč zdroj "Sdělení uživatele"
          sazbaSmlouvy = 15 %
```
