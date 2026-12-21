# Výpis ze souboru CSV

Stejné smyšlené údaje jako v [ručním zápisu](broker.md) načteme z [tabulky dividend](broker/dividendy.csv).
Ve třetí a čtvrté variantě přidáme [prodej](broker/prodeje.csv) a jeho [poplatky](broker/poplatky.csv).
Sloupec `prodej` spojuje oba poplatky s událostí `leto`.

```berne
verze 1
rok 2026

varianta Obecný
    zamestnani = 600 000 Kč
    broker.metodaKurzu = jednotny
    broker.zaklad = obecny
    broker.udalosti = csv broker/dividendy.csv

varianta Samostatný z Obecný
    broker.zaklad = samostatny

varianta Obecný s akciemi z Obecný
    broker.vsechnyProdeje = ano
    broker.udalosti = csv broker/prodeje.csv
    broker.poplatky = csv broker/poplatky.csv

varianta Samostatný s akciemi z Obecný s akciemi
    broker.zaklad = samostatny
```
