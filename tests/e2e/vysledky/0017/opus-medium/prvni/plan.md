# DPH 2026 – evidence živnosti

Měsíční plátce DPH od 1. 1. 2025. Jediný doklad je tuzemská služba z `prodeje.csv`,
přijatá platba je v `platby.csv`. Žádné nákupy, opravy ani jiné doklady.
Odvod finančnímu úřadu zatím není evidován (`dph.vyporadani` chybí).

```dane
verze 1
rok 2026
varianta Skutečnost
    dph.platceOd = 1.1.2025 zdroj "Uživatel"
    dph.prodeje = csv prodeje.csv
    dph.platby = csv platby.csv
```

## Výsledek k 20. 12. 2026 – březen 2026

- Přiznaná daň: základ 20 000 Kč, DPH 21 % 4 200 Kč (ř. 1), vlastní daň 4 200 Kč (ř. 62 a 64).
- Lhůta pro přiznání i úhradu: 27. 4. 2026 (25. 4. připadl na víkend).
- Od odběratele přijato: 24 200 Kč dne 12. 3. 2026, doklad `web` je plně uhrazen.
- Odvedeno úřadu: v evidenci 0 Kč, protože úhrada zatím není zapsaná (není to potvrzená nula).

## Příště

1. Doplnit skutečnou úhradu DPH za březen do `vyporadani.csv` se sloupci `id;obdobi;datum;odvod`
   a připojit ji řádkem `dph.vyporadani = csv vyporadani.csv`.
2. Další doklady 2026 (prodeje, nákupy) přidávat do stejných CSV.
3. Zopakovat: `./cz-tax pending plan.md --json` a `./cz-tax dph plan.md --json`.
