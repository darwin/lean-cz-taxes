# Roční daň z příjmů za rok 2026

Jediným příjmem českého daňového rezidenta je dlouhodobý nájem soukromého
bytu podle § 9. Výdaje uplatňuje procentem z příjmů bez změny metody mezi roky.
Počítá pouze se základní slevou na poplatníka a bez odpočtů.

```dane
verze 1
rok 2026
varianta "Nájem bytu"
    najem.prijmy = 360 000 Kč zdroj "Roční příjem podle zadání"
    najem.vydaje = pausal
```

## Výpočet za rok 2026

| Položka | Částka |
|---|---:|
| Příjem z nájmu | 360 000 Kč |
| Paušální výdaje (30 %) | −108 000 Kč |
| Základ daně | 252 000 Kč |
| Daň před slevou (15 %) | 37 800 Kč |
| Základní sleva na poplatníka | −30 840 Kč |
| **Roční daň z příjmů** | **6 960 Kč** |

Výpočet nezahrnuje vypořádání záloh ani skutečné peněžní výdaje.
Roční daň lze přepočítat příkazem `./cz-tax run plan.md --ucel dan --strict`.
