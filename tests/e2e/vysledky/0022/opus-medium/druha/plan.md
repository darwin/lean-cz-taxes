# Daň za rok 2026: mzda a zahraniční dividenda

Modelový příklad pro českého daňového rezidenta, který investuje soukromě. Otázka zní, kolik činí
roční česká daň. **Opce a futures v něm nejsou**, proto výsledek není celková daň za rok 2026.

Údaje jsou od uživatele z 23. 12. 2026. Všechny částky potvrdil v korunách.

- Mzda 600 000 Kč hrubého za celý rok, jeden český zaměstnavatel, podepsané prohlášení.
- Hrubá dividenda ze státu A 100 000 Kč, zahraniční srážka 15 000 Kč.
- Dividenda patří do obecného základu. Použije se prostý zápočet se smluvním limitem 15 %.
- Z odpočtů a slev jen základní sleva na poplatníka.
- Akcie uživatel v roce 2026 neprodával.

## Co kdyby: zahraniční srážka 10 000 Kč

Hypotéza uživatele z 23. 12. 2026, nikoli potvrzený údaj. Mění se jen zahraniční srážka.

| Varianta | Zahraniční srážka | Česká roční daň | Součet obou |
| --- | ---: | ---: | ---: |
| Mzda a dividenda bez derivátů | 15 000 Kč | 59 160 Kč | 74 160 Kč |
| Zahraniční srážka 10 000 Kč | 10 000 Kč | 64 160 Kč | 74 160 Kč |
| Rozdíl | -5 000 Kč | +5 000 Kč | 0 Kč |

V obou variantách se srážka vejde do limitu a započte se celá.

## Opce

Výsledek z opcí nepatří do `ostatni.cpBezTestu`, to pole je jen pro převody cenných papírů.
Do výpočtu proto zatím nevstupuje. K doplnění je potřeba vědět, zda jsou k dispozici posouzené
roční zdanitelné příjmy a výdaje, nebo jen výpis obchodů.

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

varianta "Zahraniční srážka 10 000 Kč" z "Mzda a dividenda bez derivátů"
    zapocetZahranicniDane:
        - stat = A
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Sdělení uživatele"
          dan = 10 000 Kč zdroj "Předpoklad uživatele, co kdyby"
          sazbaSmlouvy = 15 %
```
