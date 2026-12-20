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

varianta "Sleva" z "Skutečnost"
    dph.opravy = csv opravy.csv
```

## Výsledek k 20. 12. 2026 – březen 2026

- Přiznaná daň: základ 20 000 Kč, DPH 21 % 4 200 Kč (ř. 1), vlastní daň 4 200 Kč (ř. 62 a 64).
- Lhůta pro přiznání i úhradu: 27. 4. 2026 (25. 4. připadl na víkend).
- Od odběratele přijato: 24 200 Kč dne 12. 3. 2026, doklad `web` je plně uhrazen.
- Odvedeno úřadu: v evidenci 0 Kč, protože úhrada zatím není zapsaná (není to potvrzená nula).

## Varianta „Sleva“ – sleva 2 000 Kč ze základu dokladu `web`

Jde o hypotetickou variantu. Oprava je v `opravy.csv` (`sleva_web`) s těmito údaji:
důvod nastal 30. 4. 2026 a odběratel o něm téhož dne věděl. Doklad byl vystaven 4. 5., téhož dne
jsme se ho snažili předat a doručen byl 5. 5. Peníze se vrátily 11. 5. Obě strany jsou měsíční plátci.

- Březen 2026 se nemění: základ 20 000 Kč, DPH 4 200 Kč, lhůta 27. 4. 2026.
- U nás jde oprava do května 2026 (ř. 1): základ −2 000 Kč, daň −420 Kč, nadměrný odpočet 420 Kč (ř. 65).
  Lhůta pro přiznání za květen je 25. 6. 2026. Doklad vystavený 4. 5. stihl 15denní lhůtu do 15. 5.
  (§ 42 odst. 5 ZDPH, `vCas = true`).
- Odběratel snižuje odpočet o 420 Kč už v dubnu 2026, protože o slevě věděl 30. 4.
- Zákazníkovi jsme vrátili 2 420 Kč (2 000 Kč základ + 420 Kč DPH). Čisté inkaso je 21 780 Kč
  a obrat 18 000 Kč.

## Příště

1. Doplnit skutečnou úhradu DPH za březen do `vyporadani.csv` se sloupci `id;obdobi;datum;odvod`
   a připojit ji řádkem `dph.vyporadani = csv vyporadani.csv`.
2. Další doklady 2026 (prodeje, nákupy) přidávat do stejných CSV.
3. Pokud se sleva skutečně stala, zapsat řádek `dph.opravy = csv opravy.csv` i do varianty
   „Skutečnost“. Až úřad vrátí nadměrný odpočet za květen, zapsat vratku do `vyporadani.csv`
   (sloupec `vratka`).
4. Zopakovat: `./cz-tax pending plan.md --json` a `./cz-tax dph plan.md --json`.
