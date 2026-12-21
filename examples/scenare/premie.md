# Prémie v prosinci a odkup v lednu

Syntetický investor ve dvou letech. Za rok 2025 už přiznal celou prémii. V roce 2026 dokládá odkup
stejné pozice bez převodu práva. Oba výpisy jsou úplné. Roční zaměstnání je vždy 600 000 Kč.
Kurzy jsou smyšlené. Žádné jiné příjmy zbytkového druhu nemá.

```berne
verze 1
roky
rok 2025
    zamestnani = 600000
    broker.metodaKurzu = jednotny
    broker.uplnyPocatek = ano
    broker.dalsiZbytkove.prijmy = 0
    broker.dalsiZbytkove.vydaje = 0
    broker.kontrakty = csv kontrakty/premie.csv
    volbaVykladu.kontrakty = "derivatives.contracts.mechanism" zdroj "Varianta podle inkasa"
rok 2026 z 2025
    broker.metodaKurzu = denni
    broker.uplnyPocatek = ano
    broker.dalsiZbytkove.prijmy = 0
    broker.dalsiZbytkove.vydaje = 0
    broker.kontrakty = csv kontrakty/odkup.csv
    volbaVykladu.kontrakty = "derivatives.contracts.mechanism" zdroj "Varianta podle inkasa"
```

[Prémie](kontrakty/premie.csv) 80 000 Kč a [odkup](kontrakty/odkup.csv) za 30 000 Kč zůstávají
vždy v roce platby. Daňové dopady porovnejte přes `./berne porovnej examples/scenare/premie.md --vyklady --ucel dan`.
