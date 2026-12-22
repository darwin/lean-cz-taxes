# DPH za březen 2026

Živnostník, měsíční plátce DPH od 1. 1. 2025. Plán řeší jen evidenci DPH.
Podle sdělení z 22. 12. 2026 existuje jediná tuzemská služba a její úplná úhrada,
žádné nákupy ani jiné doklady. Odvod úřadu zatím není evidován.

Podklady: [prodeje.csv](prodeje.csv) a [platby.csv](platby.csv).

```berne
verze 1
rok 2026

varianta Skutečnost
    dph.platceOd = 1.1.2025 zdroj "Sdělení uživatele"
    dph.ctvrtletne = ne zdroj "Sdělení uživatele"
    dph.prodeje = csv prodeje.csv
    dph.platby = csv platby.csv
```

## Výsledek k 22. 12. 2026

- Základ 20 000 Kč, DPH 21 % 4 200 Kč (řádek 1 přiznání), odpočet 0 Kč.
- Vlastní daň za březen 4 200 Kč, lhůta 27. 4. 2026.
- Zákazník uhradil 24 200 Kč dne 12. 3. 2026, nic nedluží.
- Evidovaný odvod úřadu 0 Kč.

Výsledek zopakujete příkazem `./berne dph plan.md`.

## Příště

- Ověřit, zda byla daň 4 200 Kč úřadu zaplacena, kdy a v jaké výši. Úhradu pak doplnit
  do evidence jako `dph.vyporadani` s obdobím, datem a částkou odvodu.
- Ověřit, zda bylo přiznání za březen podáno.
