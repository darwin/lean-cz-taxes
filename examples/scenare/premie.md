# Prémie v prosinci a odkup v lednu

Syntetický investor ve dvou letech. Za rok 2025 už přiznal celou prémii. V roce 2026 dokládá odkup
stejné pozice bez převodu práva. Oba výpisy jsou úplné. Roční zaměstnání je vždy 600 000 Kč.
Kurzy jsou smyšlené. Žádné jiné příjmy zbytkového druhu nemá.

```alenka
verze 1
roky
rok 2025
    zamestnani = 600000
    investicniVypis.metodaKurzu = jednotny
    investicniVypis.uplnyPocatek = ano
    investicniVypis.dalsiZbytkove.prijmy = 0
    investicniVypis.dalsiZbytkove.vydaje = 0
    investicniVypis.kontrakty = csv kontrakty/premie.csv
    volbaVykladu.kontrakty = podlePlneni zdroj "Varianta podle inkasa"
rok 2026 z 2025
    investicniVypis.metodaKurzu = denni
    investicniVypis.uplnyPocatek = ano
    investicniVypis.dalsiZbytkove.prijmy = 0
    investicniVypis.dalsiZbytkove.vydaje = 0
    investicniVypis.kontrakty = csv kontrakty/odkup.csv
    volbaVykladu.kontrakty = podlePlneni zdroj "Varianta podle inkasa"
```

[Prémie](kontrakty/premie.csv) 80 000 Kč a [odkup](kontrakty/odkup.csv) za 30 000 Kč zůstávají
vždy v roce platby. Daňové dopady porovnejte přes `./alenka porovnej examples/scenare/premie.md --vyklady --ucel dan`.
