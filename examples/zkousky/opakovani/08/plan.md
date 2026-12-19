# Čistá mzda za rok 2026

Mám padesát tisíc měsíčně v práci, kolik mi zbude za rok po dani a pojistném zaměstnance?

U jediného zaměstnavatele mám celý rok běžný pracovní poměr a podepsané prohlášení poplatníka.
Každý měsíc dostávám 50 000 Kč hrubého. Uplatňuji jen základní slevu na poplatníka.
Zdravotní pojištění do minima nedoplácím. Do příjmů počítám všech dvanáct hrubých mezd.
Žádné další pohyby peněz nemám.

```dane
verze 1
rok 2026

varianta "Pracovní poměr"
    tok.prijato = 600 000 Kč
    tok.zaplaceno = 0 Kč
    mzdyPoMesicich:
        - mesic = 1
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 2
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 3
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 4
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 5
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 6
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 7
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 8
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 9
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 10
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 11
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 12
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej nabídku zvýšit hrubou mzdu na 55 000 Kč od července 2026 včetně. O kolik se zvýší roční čistý tok?

```dane
varianta "Nabídka od července" z "Pracovní poměr"
    tok.prijato = 630 000 Kč
    mzdyPoMesicich:
        - mesic = 1
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 2
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 3
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 4
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 5
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 6
          hrubaMzda = 50 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 7
          hrubaMzda = 55 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 8
          hrubaMzda = 55 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 9
          hrubaMzda = 55 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 10
          hrubaMzda = 55 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 11
          hrubaMzda = 55 000 Kč
          doplatekZdravotniho = zadny
        - mesic = 12
          hrubaMzda = 55 000 Kč
          doplatekZdravotniho = zadny
```
