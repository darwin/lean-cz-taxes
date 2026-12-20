# Evidence DPH za březen 2026

Měsíční plátce od 1. 1. 2025. Podle zadání jde o jednu tuzemskou službu
bez nákupů a dalších dokladů. Oba soubory CSV patří vedle tohoto plánu.

```dane
verze 1
rok 2026
varianta Březen
    dph.platceOd = 1.1.2025 zdroj "Údaj plátce"
    dph.ctvrtletne = ne zdroj "Údaj plátce"
    dph.keDni = 31.3.2026
    dph.prodeje = csv prodeje.csv
    dph.platby = csv platby.csv
```

## Březnový výsledek podle přiložených podkladů

- Správa webu z 10. 3. 2026 má základ 20 000 Kč a DPH 4 200 Kč při sazbě 21 %.
  Bez odpočtů činí vlastní daň za březen **4 200 Kč** (řádek 64).
- Zákazník 12. 3. 2026 uhradil celých **24 200 Kč** včetně DPH. Platba
  `prevod` z druhého řádku `platby.csv` patří k prodeji `web` z druhého
  řádku `prodeje.csv`. Zbývá uhradit 0 Kč.
- Lhůta pro přiznání a úhradu DPH byla 27. 4. 2026. V evidenci je odvod
  finančnímu úřadu 0 Kč. Skutečnou úhradu ani případný nedoplatek zatím
  nelze z podkladů ověřit.

Při další návštěvě ověřit odvod za březen a podle dokladu doplnit datum
a částku do `dph.vyporadani`. Platba zákazníka zůstává v `platby.csv`.

Výpočet zopakuješ příkazem `./cz-tax dph plan.md --json`.
