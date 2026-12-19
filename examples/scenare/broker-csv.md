# Výpis ze souboru CSV

Stejné smyšlené údaje jako v [ručním zápisu](broker.md) načteme z [tabulky dividend](broker/dividendy.csv).

```dane
verze 1
rok 2026

varianta Obecný
    zamestnani = 600 000 Kč
    broker.metodaKurzu = jednotny
    broker.zaklad = obecny
    broker.udalosti = csv broker/dividendy.csv

varianta Samostatný z Obecný
    broker.zaklad = samostatny
```
