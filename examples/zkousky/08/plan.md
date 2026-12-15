# Čistý příjem ze zaměstnání za rok 2026

Mám padesát tisíc měsíčně v práci, kolik mi zbude za rok?

Rok 2026, běžný pracovní poměr u jediného zaměstnavatele, hrubého 50 000 Kč v každém z dvanácti měsíců. Podepsané prohlášení, bez doplatku do minima. Chci čistý tok po dani a pojistném zaměstnance, žádné další pohyby peněz.

Počítám jen se základní slevou na poplatníka. Do přijatých peněz vstupuje součet hrubých mezd. Daň a pojistné zaměstnance se odečtou ve výpočtu.

```dane
verze 1
rok 2026
varianta "Celoroční pracovní poměr"
    mzdyPoMesicich = [
        {"mesic": 1, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 2, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 3, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 4, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 5, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 6, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 7, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 8, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 9, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 10, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 11, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 12, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"}
    ]
    tok.prijato = 600 000 Kč
    tok.zaplaceno = 0 Kč
```

<!-- dalsi-navsteva -->

## Nabídka zvýšení mzdy od července 2026

Za leden až červen zůstává hrubá mzda 50 000 Kč měsíčně.
Od července do prosince by činila 55 000 Kč měsíčně.
Přijatou částku zvyšuji o šest měsíčních rozdílů po 5 000 Kč.

```dane
varianta "Od července 55 000 Kč" z "Celoroční pracovní poměr"
    mzdyPoMesicich = [
        {"mesic": 1, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 2, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 3, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 4, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 5, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 6, "hrubaMzda": 50000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 7, "hrubaMzda": 55000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 8, "hrubaMzda": 55000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 9, "hrubaMzda": 55000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 10, "hrubaMzda": 55000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 11, "hrubaMzda": 55000, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 12, "hrubaMzda": 55000, "prohlaseni": true, "doplatekZdravotniho": "zadny"}
    ]
    tok.prijato = 630 000 Kč
```
