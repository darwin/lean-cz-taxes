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

## Druhá varianta se slevou za správu webu

Varianta „Sleva“ přebírá prodej `web` i březnovou platbu `prevod` beze změny.
Stav sledujeme do konce května 2026. Obě strany jsou měsíční plátci DPH.

```dane
varianta Sleva z Březen
    dph.keDni = 31.5.2026
    dph.opravy.sleva_web:
        puvodni = web zdroj "Prodej správy webu v prodeje.csv"
        duvod = sleva zdroj "Údaj plátce"
        zaklad = 2 000 Kč zdroj "Snížení základu podle plátce"
        datum = 30.4.2026 zdroj "Vznik slevy podle plátce"
        zjisteno = 30.4.2026 zdroj "Plátce uvedl, kdy se odběratel o slevě dozvěděl"
        vystaveno = 4.5.2026 zdroj "Vystavení opravného dokladu podle plátce"
        usili = 4.5.2026 zdroj "Pokus o předání podle plátce"
        doruceno = 5.5.2026 zdroj "Doručení podle plátce"
        zaplaceno = 11.5.2026 zdroj "Vrácení peněz zákazníkovi podle plátce"
        protistranaCtvrtletne = ne zdroj "Údaj plátce"
```

### Dopad na DPH a platbu zákazníka

| Období nebo částka | Březen (bez slevy) | Sleva |
| --- | ---: | ---: |
| Vlastní daň za březen (ř. 64) | 4 200 Kč | 4 200 Kč |
| Naše DPH na výstupu za duben | 0 Kč | 0 Kč |
| Naše DPH na výstupu za květen (ř. 1) | 0 Kč | −420 Kč |
| Nadměrný odpočet za květen (ř. 65) | 0 Kč | 420 Kč |
| Zákazníkovi vráceno 11. 5. | 0 Kč | 2 420 Kč |
| Inkaso po vrácení peněz včetně DPH | 24 200 Kč | 21 780 Kč |

- Březnový základ zůstává 20 000 Kč. Sleva vznikla až 30. 4., takže kvůli ní
  nepodáváme dodatečné přiznání za březen. Odběratel o slevě věděl 30. 4.
  Pokud uplatnil plný odpočet, sníží ho za duben o 420 Kč.
- Opravný doklad jsme vystavili a pokusili se předat 4. 5., včas před
  lhůtou 15. 5. Tento pokus určuje naše období opravy. Doklad byl doručen
  5. 5. V řádném přiznání za květen na ř. 1 snížíme základ o 2 000 Kč
  a DPH při sazbě 21 % o 420 Kč.
- Dne 11. 5. jsme zákazníkovi vrátili **2 420 Kč** (2 000 Kč + 420 Kč DPH).
  Z původních 24 200 Kč nám zůstalo **21 780 Kč** včetně DPH.

Při další návštěvě ověřit vedle březnového odvodu i vypořádání květnového
nadměrného odpočtu s finančním úřadem. Z podkladů zatím nevíme, zda úřad
částku 420 Kč vrátil nebo započetl.
