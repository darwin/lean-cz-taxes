# Vypsaná opce přes konec roku

Přepisuji smyšlený výpis za rok 2026. V březnu jsem vypsal put a v dubnu ho odkoupil.
V říjnu jsem vypsal dva cally. Všechny prémie mi byly definitivně připsány. Na začátku roku
jsem žádné pozice nedržel. Podle pravidel trhu šlo u putu o zánik závazku. Kurz je smyšlený.
[Události](kontrakty/otevrene.csv) doplňuje samostatný [přehled na konci roku](kontrakty/konec.csv).

```berne
verze 1
rok 2026
varianta Prosinec
    zamestnani = 600000
    broker.metodaKurzu = denni
    broker.uplnyPocatek = ano
    broker.dalsiZbytkove.prijmy = 0
    broker.dalsiZbytkove.vydaje = 0
    broker.kontrakty = csv kontrakty/otevrene.csv
    broker.konecnePozice = csv kontrakty/konec.csv
    broker.overitHotovost = ano
    broker.zustatky.dolary.mena = USD
    broker.zustatky.dolary.pocatek = 5000
    broker.zustatky.dolary.konec = 8600
    broker.zustatky.dolary.pocet = 3
```

Na účet přibylo 3 600 USD, po přepočtu 72 000 Kč. Ve větvi podle plnění vstupuje letošní prémie
z obou otevřených kusů do roku 2026. Ve větvi podle uzavření čeká na vypořádání.
