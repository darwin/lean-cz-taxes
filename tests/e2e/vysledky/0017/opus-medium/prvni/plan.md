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

## Pro příští návštěvu

- Ověřit, zda bylo přiznání za březen podáno a kdy a kolik bylo úřadu zaplaceno.
  Nulový odvod znamená jen to, že platba není v evidenci.
- Doložený odvod zapsat do `dph.vyporadani` s obdobím, datem a částkou `odvod`.

Výpočet zopakuje `./berne dph plan.md`.
