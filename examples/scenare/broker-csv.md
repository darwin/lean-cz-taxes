# Výpis ze souboru CSV

Stejné smyšlené údaje jako v [ručním zápisu](broker.md) načteme z [tabulky dividend](broker/dividendy.csv).
Ve třetí a čtvrté variantě přidáme [prodej](broker/prodeje.csv) a jeho [poplatky](broker/poplatky.csv).
Sloupec `prodej` spojuje oba poplatky s událostí `leto`.

```alenka
verze 1
rok 2026

varianta Obecný
    zamestnani = 600 000 Kč
    investicniVypis.metodaKurzu = jednotny
    investicniVypis.zaklad = obecny
    investicniVypis.udalosti = csv broker/dividendy.csv

varianta Samostatný z Obecný
    investicniVypis.zaklad = samostatny

varianta Obecný s akciemi z Obecný
    investicniVypis.vsechnyProdeje = ano
    investicniVypis.udalosti = csv broker/prodeje.csv
    investicniVypis.poplatky = csv broker/poplatky.csv

varianta Samostatný s akciemi z Obecný s akciemi
    investicniVypis.zaklad = samostatny
```
