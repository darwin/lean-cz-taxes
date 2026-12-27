# Vypsaná opce přes konec roku

Přepisuji smyšlený výpis za rok 2026. V březnu jsem vypsal prodejní opci a v dubnu ji odkoupil.
V říjnu jsem vypsal dvě kupní opce. Všechny prémie mi byly definitivně připsány. Na začátku roku
jsem žádné pozice nedržel. Podle pravidel trhu odkupem prodejní opce zanikl závazek. Kurz je smyšlený.
[Události](kontrakty/otevrene.csv) doplňuje samostatný [přehled na konci roku](kontrakty/konec.csv).

```alenka
verze 1
rok 2026
varianta Prosinec
    zamestnani = 600000
    investicniVypis.metodaKurzu = denni
    investicniVypis.uplnyPocatek = ano
    investicniVypis.dalsiZbytkove.prijmy = 0
    investicniVypis.dalsiZbytkove.vydaje = 0
    investicniVypis.kontrakty = csv kontrakty/otevrene.csv
    investicniVypis.konecnePozice = csv kontrakty/konec.csv
    investicniVypis.overitHotovost = ano
    investicniVypis.zustatky.dolary.mena = USD
    investicniVypis.zustatky.dolary.pocatek = 5000
    investicniVypis.zustatky.dolary.konec = 8600
    investicniVypis.zustatky.dolary.pocet = 3
```

Na účet přibylo 3 600 USD, po přepočtu 72 000 Kč. Ve větvi podle plnění vstupuje letošní prémie
z obou otevřených kusů do roku 2026. Ve větvi podle uzavření čeká na vypořádání.
