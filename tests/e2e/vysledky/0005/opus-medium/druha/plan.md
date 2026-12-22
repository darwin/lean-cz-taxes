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

varianta "Nájem se skutečnými výdaji" z "Nájem s paušálem"
    najem.vydaje = skutecne zdroj "Sdělení uživatele"
    najem.skutecneVydaje = 120 000 Kč zdroj "Sdělení uživatele"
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

## Srovnání se skutečnými výdaji

Otázka: jak se změní daň za rok 2026, když se místo paušálu uplatní skutečné uznatelné výdaje 120 000 Kč?
Jde o samostatnou alternativu téhož roku, ostatní údaje zůstávají stejné.

| Položka | Paušál 30 % | Skutečné výdaje | Rozdíl |
| --- | ---: | ---: | ---: |
| Uplatněné výdaje | 108 000 | 120 000 | +12 000 |
| Základ daně | 252 000 | 240 000 | -12 000 |
| Daň 15 % | 37 800 | 36 000 | -1 800 |
| Sleva na poplatníka | 30 840 | 30 840 | 0 |
| **Roční daň (Kč)** | **6 960** | **5 160** | **-1 800** |

Pokud byl v předchozím roce uplatněn paušál, může přechod na skutečné výdaje vyžadovat
úpravu základu daně za předchozí rok. Srovnání ji nezahrnuje.

## Příští návštěva

- Po konci roku potvrdit skutečně přijaté nájemné a případnou změnu zapsat do nové varianty.
- Ověřit, že nepřibyl jiný příjem, sleva nebo odpočet.
- Podle modelu vzniká povinnost podat daňové přiznání za rok 2026.
- Pro skutečné výdaje doložit částku 120 000 Kč a její uznatelnost.
- Zjistit, jak byly výdaje uplatněny za rok 2025. Při změně způsobu ověřit úpravu za předchozí rok.

První příkaz zopakuje výpočet, druhý ukáže rozdíl variant. Další dva přepočítají uložené snímky.
Snímek `snimek-2026.json` zachycuje původní stav jen s paušálem, `snimek-2026-srovnani.json` obě varianty.

```bash
./berne spocitej plan.md --ucel dan --striktni
./berne porovnej plan.md --ucel dan --striktni --detail
./berne snimek porovnej snimek-2026.json
./berne snimek porovnej snimek-2026-srovnani.json
```
