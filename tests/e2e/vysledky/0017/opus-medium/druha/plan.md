# DPH za březen 2026

Rozsah: jen tuzemská evidence DPH živnostníka, měsíčního plátce od 1. 1. 2025.
Podklady: [prodeje.csv](prodeje.csv) a [platby.csv](platby.csv).
Uživatel 22. 12. 2026 sdělil, že nemá nákupy ani jiné doklady a odvod úřadu zatím neeviduje.

```berne
verze 1
rok 2026
varianta "Skutečnost"
    dph.platceOd = 1.1.2025 zdroj "Sdělení uživatele"
    dph.ctvrtletne = ne zdroj "Sdělení uživatele"
    dph.prodeje = csv prodeje.csv
    dph.platby = csv platby.csv

varianta "Se slevou" z "Skutečnost"
    dph.opravy.sleva.puvodni = web zdroj "Sdělení uživatele"
    dph.opravy.sleva.duvod = sleva zdroj "Sdělení uživatele"
    dph.opravy.sleva.zaklad = 2 000 Kč zdroj "Sdělení uživatele"
    dph.opravy.sleva.datum = 30.4.2026 zdroj "Sdělení uživatele"
    dph.opravy.sleva.zjisteno = 30.4.2026 zdroj "Sdělení uživatele"
    dph.opravy.sleva.vystaveno = 4.5.2026 zdroj "Sdělení uživatele"
    dph.opravy.sleva.usili = 4.5.2026 zdroj "Sdělení uživatele"
    dph.opravy.sleva.doruceno = 5.5.2026 zdroj "Sdělení uživatele"
    dph.opravy.sleva.zaplaceno = 11.5.2026 zdroj "Sdělení uživatele"
    dph.opravy.sleva.protistranaCtvrtletne = ne zdroj "Sdělení uživatele"
```

## Výsledek

| Položka | Částka |
| --- | ---: |
| Základ daně, řádek 1 přiznání | 20 000 Kč |
| DPH na výstupu 21 % | 4 200 Kč |
| Odpočet | 0 Kč |
| **Vlastní daň za březen, řádek 64** | **4 200 Kč** |
| Zaplaceno zákazníkem 12. 3. 2026 | 24 200 Kč |
| Evidovaný odvod úřadu | 0 Kč |

Lhůta pro přiznání i platbu byla 27. 4. 2026, protože 25. 4. připadl na sobotu.

Tok 24 200 Kč ve výstupu příkazu je před odvodem DPH. Po odvodu 4 200 Kč zbude 20 000 Kč.

## Varianta Se slevou

Uživatel 22. 12. 2026 doplnil slevu ze základu 2 000 Kč. Obě strany jsou měsíční plátci.
Výsledek výše platí pro variantu Skutečnost, která slevu neobsahuje.

| Položka | Skutečnost | Se slevou | Rozdíl |
| --- | ---: | ---: | ---: |
| Vlastní daň za březen, řádek 64 | 4 200 Kč | 4 200 Kč | 0 Kč |
| Základ za květen, řádek 1 | 0 Kč | -2 000 Kč | -2 000 Kč |
| DPH na výstupu za květen, řádek 1 | 0 Kč | -420 Kč | -420 Kč |
| Nadměrný odpočet za květen, řádek 65 | 0 Kč | 420 Kč | +420 Kč |
| Obrat | 20 000 Kč | 18 000 Kč | -2 000 Kč |
| Inkaso po vrácení, před odvodem DPH | 24 200 Kč | 21 780 Kč | -2 420 Kč |

- Snížení nastalo 30. 4. 2026. U dodavatele rozhoduje snaha předat opravný doklad 4. 5. 2026,
  proto oprava patří do května. Lhůta pro květnové přiznání byla 25. 6. 2026.
- Odběratel se o snížení dozvěděl 30. 4. 2026. Případný uplatněný odpočet proto snižuje o 420 Kč už za duben.
- Zákazníkovi bylo 11. 5. 2026 vráceno 2 420 Kč, z toho 420 Kč DPH.
- Úřední platby ani vratky evidované nejsou. Po vypořádání daně by zbylo 18 000 Kč.

## Pro příští návštěvu

- Ověřit, zda květnové přiznání obsahuje opravu -420 Kč a zda úřad 420 Kč vrátil nebo započetl.
- Ověřit, zda bylo přiznání za březen podáno a kdy a kolik bylo úřadu zaplaceno.
  Nulový odvod znamená jen to, že platba není v evidenci.
- Doložený odvod zapsat do `dph.vyporadani` s obdobím, datem a částkou `odvod`.

Výpočet zopakuje `./berne dph plan.md`.
