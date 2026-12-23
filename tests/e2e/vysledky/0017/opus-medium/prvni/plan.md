# DPH za březen 2026

Evidence živnostníka, měsíčního plátce DPH od 1. 1. 2025. Obsahuje jedinou tuzemskou službu
a její úhradu. Nákupy ani jiné doklady podle uživatele nejsou.

Přílohy vedle plánu jsou `prodeje.csv` a `platby.csv`. Platba v nich je úhrada od zákazníka,
ne odvod finančnímu úřadu.

```berne
verze 1
rok 2026

varianta Skutečnost
    dph.platceOd = 1.1.2025
    dph.ctvrtletne = ne
    dph.prodeje = csv prodeje.csv
    dph.platby = csv platby.csv
```

## Výsledek k 23. 12. 2026

- Březnová daň k úhradě: 4 200 Kč ze základu 20 000 Kč. Odpočet je 0 Kč.
- Zákazník uhradil 24 200 Kč dne 12. 3. 2026, nic nedluží.
- Odvod finančnímu úřadu uživatel zatím neeviduje. Lhůta byla 27. 4. 2026.

Nula u `odvedeno` ve výstupu znamená jen to, že v evidenci žádný odvod není.
Přehled výpočtu platí pro uvedené doklady. Nové doklady za další měsíce je potřeba doplnit.

## Příště

- Zjistit, zda a kdy se 4 200 Kč finančnímu úřadu zaplatilo, a doplnit datum a částku.
- Výpočet zopakovat příkazem `./berne dph plan.md`.
