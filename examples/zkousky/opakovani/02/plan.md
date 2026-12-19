# Budu za rok 2026 doplácet daň ze mzdy?

Jediným příjmem byla hrubá mzda. Uplatňuji základní slevu na poplatníka.
Z potvrzení mám roční částku sražených záloh. Žádné další platby ani vyplacené bonusy nebyly.

```dane
verze 1
rok 2026
varianta "Zaměstnání"
    zamestnani = 600 000 Kč
    platbyDane.srazeneZalohy = 62 000 Kč zdroj "Potvrzení zaměstnavatele"
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej možnost, že potvrzení o uznatelných darech ukáže 20 000 Kč. Kolik by činil přeplatek oproti prvnímu
výpočtu?

```dane
varianta "Pokud se potvrdí dary" z "Zaměstnání"
    odpocty.dary = 20 000 Kč zdroj "Předpokládaná částka na potvrzení o uznatelných darech"
```
