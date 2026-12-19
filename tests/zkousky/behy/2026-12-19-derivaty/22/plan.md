# Roční česká daň za rok 2026 ze mzdy a zahraniční dividendy

Smyšlený příklad pro českého daňového rezidenta, který investuje soukromě.
Má jednoho českého zaměstnavatele, u něj podepsané prohlášení a uplatňuje jen základní slevu na poplatníka.
Akcie v roce 2026 neprodal. Obchody s opcemi a futures zůstávají mimo tento dílčí výpočet.

Hrubá dividenda ze státu A patří do obecného základu. Pro příklad uživatel potvrdil metodu prostého zápočtu
a smluvní limit 15 %. Částka u zápočtu označuje stejnou dividendu, kterou zahrnuji do kapitálových příjmů.
Sleduji roční daň před vypořádáním záloh.

```dane
verze 1
rok 2026
varianta "Mzda a dividenda v obecném základu"
    zamestnani = 600 000 Kč zdroj "Modelové zadání"
    kapital.ostatni = 100 000 Kč zdroj "Modelové zadání"
    zapocetZahranicniDane:
        - stat = A
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Modelové zadání"
          dan = 15 000 Kč zdroj "Modelové zadání"
          sazbaSmlouvy = 15 % zdroj "Potvrzení uživatele pro modelový příklad"
```

<!-- dalsi-navsteva -->

```dane
varianta "Zahraniční srážka 10 000 Kč" z "Mzda a dividenda v obecném základu"
    zapocetZahranicniDane:
        - stat = A
          zaklad = obecny
          prijem = 100 000 Kč zdroj "Modelové zadání"
          dan = 10 000 Kč zdroj "Hypotéza uživatele"
          sazbaSmlouvy = 15 % zdroj "Potvrzení uživatele pro modelový příklad"
```
