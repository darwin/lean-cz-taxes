# Mzda a zahraniční dividenda v roce 2026

Tento smyšlený příklad počítá roční českou daň českého rezidenta se mzdou u jednoho českého
zaměstnavatele a soukromou dividendou ze státu A v obecném základu. Zaměstnanec podepsal prohlášení
a uplatňuje jen základní slevu na poplatníka. Zálohy ze mzdy ani doplatek zde neřešíme.

V zadání je potvrzen prostý zápočet se smluvním limitem 15 % a částky v celých Kč.
Hrubá dividenda vstupuje do příjmů jednou. Druhý údaj o ní určuje část příjmů ze státu A pro zápočet.
K prodeji akcií nedošlo. Opce a futures jsou mimo tento výpočet.

```dane
verze 1
rok 2026
varianta "Mzda a dividenda v obecném základu"
    zamestnani = 600 000 Kč zdroj "Modelové zadání"
    kapital.ostatni = 100 000 Kč zdroj "Hrubá dividenda ze státu A"
    zapocetZahranicniDane:
        - stat = A
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Hrubá dividenda ze státu A"
          dan = 15 000 Kč zdroj "Srážka ve státě A"
          sazbaSmlouvy = 15 zdroj "Smluvní limit potvrzený v zadání"
```

<!-- dalsi-navsteva -->

```dane
varianta "Srážka 10 000 Kč ve státě A" z "Mzda a dividenda v obecném základu"
    zapocetZahranicniDane:
        - stat = A
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Hrubá dividenda ze státu A"
          dan = 10 000 Kč zdroj "Hypotetická srážka podle druhého zadání"
          sazbaSmlouvy = 15 zdroj "Smluvní limit potvrzený v zadání"
```
