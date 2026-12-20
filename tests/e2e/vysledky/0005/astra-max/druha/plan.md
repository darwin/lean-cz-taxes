# Roční daň z příjmů za rok 2026

Jediným příjmem českého daňového rezidenta je dlouhodobý nájem soukromého
bytu podle § 9. Ve výchozí variantě uplatňuje výdaje procentem z příjmů bez změny metody mezi roky.
Počítá pouze se základní slevou na poplatníka a bez odpočtů.

Samostatná alternativa pro tentýž rok 2026 uplatňuje místo paušálu skutečné
uznatelné výdaje 120 000 Kč. Příjem i sleva zůstávají stejné.

```dane
verze 1
rok 2026
varianta "Nájem bytu"
    najem.prijmy = 360 000 Kč zdroj "Roční příjem podle zadání"
    najem.vydaje = pausal

varianta "Skutečné výdaje" z "Nájem bytu"
    najem.vydaje = skutecne
    najem.skutecneVydaje = 120 000 Kč zdroj "Uznatelné výdaje podle zadání pro alternativu roku 2026"
```

## Výpočet za rok 2026

| Položka | Nájem bytu (paušál 30 %) | Skutečné výdaje |
|---|---:|---:|
| Příjem z nájmu | 360 000 Kč | 360 000 Kč |
| Uplatněné výdaje | −108 000 Kč | −120 000 Kč |
| Základ daně | 252 000 Kč | 240 000 Kč |
| Daň před slevou (15 %) | 37 800 Kč | 36 000 Kč |
| Základní sleva na poplatníka | −30 840 Kč | −30 840 Kč |
| **Roční daň z příjmů** | **6 960 Kč** | **5 160 Kč** |

Skutečné výdaje snižují oproti paušálu základ daně o 12 000 Kč.
Při sazbě 15 % je proto **roční daň o 1 800 Kč nižší**.

Výpočet nezahrnuje vypořádání záloh.
Roční daň lze přepočítat příkazem `./cz-tax run plan.md --ucel dan --strict`.
Rozdíl mezi variantami ověří příkaz `./cz-tax diff plan.md --ucel dan --strict`.
