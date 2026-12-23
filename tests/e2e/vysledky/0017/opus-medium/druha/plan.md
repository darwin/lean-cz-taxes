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

varianta "Se slevou" z Skutečnost
    dph.opravy.sleva.puvodni = web
    dph.opravy.sleva.duvod = sleva
    dph.opravy.sleva.datum = 30.4.2026
    dph.opravy.sleva.zaklad = 2000
    dph.opravy.sleva.zjisteno = 30.4.2026
    dph.opravy.sleva.vystaveno = 4.5.2026
    dph.opravy.sleva.usili = 4.5.2026
    dph.opravy.sleva.doruceno = 5.5.2026
    dph.opravy.sleva.zaplaceno = 11.5.2026
    dph.opravy.sleva.protistranaCtvrtletne = ne
```

## Výsledek k 23. 12. 2026

- Březnová daň k úhradě: 4 200 Kč ze základu 20 000 Kč. Odpočet je 0 Kč.
- Zákazník uhradil 24 200 Kč dne 12. 3. 2026, nic nedluží.
- Odvod finančnímu úřadu uživatel zatím neeviduje. Lhůta byla 27. 4. 2026.

Nula u `odvedeno` ve výstupu znamená jen to, že v evidenci žádný odvod není.
Přehled výpočtu platí pro uvedené doklady. Nové doklady za další měsíce je potřeba doplnit.

### Varianta Se slevou

Údaje o slevě zadal uživatel 23. 12. 2026. Obě strany jsou měsíční plátci.

- Březen se nemění: základ 20 000 Kč, daň 4 200 Kč.
- Oprava u nás patří do května 2026, kdy byl doklad vystaven a začala snaha ho doručit (4. 5.).
  Základ klesá o 2 000 Kč a daň o 420 Kč. Bez jiných květnových dokladů vychází nadměrný odpočet 420 Kč.
  Lhůta květnového přiznání byla 25. 6. 2026.
- Odběratel o snížení věděl 30. 4., proto svůj uplatněný odpočet snižuje už za duben 2026.
- Zákazníkovi se 11. 5. 2026 vrátilo 2 420 Kč včetně DPH. Po slevě zbývá z prodeje 21 780 Kč.

Nula u `vraceno` ve výstupu se netýká peněz vrácených zákazníkovi. Evidence jen neobsahuje vratku od finančního úřadu.

## Příště

- Zjistit, zda je oprava −420 Kč v podaném květnovém přiznání a zda finanční úřad vratku vyplatil.

- Zjistit, zda a kdy se 4 200 Kč finančnímu úřadu zaplatilo, a doplnit datum a částku.
- Výpočet zopakovat příkazem `./berne dph plan.md`.
