# Daň z pronájmu bytu za rok 2026

Otázka: kolik zbude z ročního nájemného 360 000 Kč po dani z příjmů?

## Zadání

- Soukromý dlouhodobý nájem podle § 9, jediný příjem roku je 360 000 Kč.
- Výdaje procentem z příjmů (30 %), způsob uplatnění se mezi roky nemění.
- Předpokládá se česká rezidence a základní sleva na poplatníka.
- Žádné další slevy ani odpočty nebyly uvedeny.

Údaje uvedl uživatel 22. 12. 2026, doklady k nim nebyly předloženy.

```berne
verze 1
rok 2026

varianta "Nájem s paušálem"
    najem.prijmy = 360 000 Kč zdroj "Sdělení uživatele"
    najem.vydaje = pausal zdroj "Sdělení uživatele"
```

## Výsledek

| Položka | Kč |
| --- | ---: |
| Nájemné | 360 000 |
| Výdaje 30 % | 108 000 |
| Základ daně | 252 000 |
| Daň 15 % | 37 800 |
| Sleva na poplatníka | 30 840 |
| **Roční daň** | **6 960** |
| **Nájemné po dani** | **353 040** |

Poslední řádek je nájemné minus roční daň. Zahrnuje jen daň z příjmů. Zdravotní pojištění
ani skutečně zaplacené náklady na byt v něm nejsou.

## Příští návštěva

- Po konci roku potvrdit skutečně přijaté nájemné a případnou změnu zapsat do nové varianty.
- Ověřit, že nepřibyl jiný příjem, sleva nebo odpočet.
- Podle modelu vzniká povinnost podat daňové přiznání za rok 2026.

Výpočet zopakuje první příkaz, druhý přepočítá uložený snímek a ukáže případné změny:

```bash
./berne spocitej plan.md --ucel dan --striktni
./berne snimek porovnej snimek-2026.json
```
