# Daň rodiny za rok 2026

Otázka: kolik Lea a Petr zaplatí dohromady na dani po bonusech, když Julii uplatní Petr?

```berne
verze 1
rok 2026
pouzij rodina.md

varianta "Julii uplatní Petr"
    lea.zamestnani = 114 000 Kč zdroj "Sdělení Ley"
    petr.zamestnani = 720 000 Kč zdroj "Sdělení Ley"
    rodina.deti.julie.uplatnuje = petr

varianta "Julii uplatní každý půl roku" z "Julii uplatní Petr"
    rodina.deti.julie.uplatnuje:
        petr: 1..6
        lea: 7..12
```

## Výsledek výpočtu z 22. 12. 2026

| | Lea | Petr |
|---|---:|---:|
| Hrubá mzda | 114 000 Kč | 720 000 Kč |
| Daň 15 % | 17 100 Kč | 108 000 Kč |
| Základní sleva na poplatníka | −30 840 Kč | −30 840 Kč |
| Zvýhodnění na Julii | – | −15 204 Kč |
| **Daň po bonusu** | **0 Kč** | **61 956 Kč** |

Dohromady **61 956 Kč**. Bonus nevzniká ani jednomu. Leina sleva daň převyšuje, zbytek propadá.

Částka je roční daň, nikoli doplatek. Nezahrnuje sociální a zdravotní pojištění.
Zálohy sražené zaměstnavateli zadané nejsou.

## Porovnání: Julii uplatní každý půl roku

Petr leden až červen, Lea červenec až prosinec. Mzdy jsou stejné. Výpočet z 22. 12. 2026.

| Daň po bonusu | Julii uplatní Petr | Každý půl roku | Změna |
|---|---:|---:|---:|
| Lea | 0 Kč | 0 Kč | 0 Kč |
| Petr | 61 956 Kč | 69 558 Kč | +7 602 Kč |
| **Domácnost** | **61 956 Kč** | **69 558 Kč** | **+7 602 Kč** |

Petrovi zbude polovina zvýhodnění, 7 602 Kč. Lea druhou polovinu nevyužije: daň jí vynuluje
už základní sleva a na bonus její příjem 114 000 Kč nestačí. Hranice pro rok 2026 je 134 400 Kč.

## Pro příští návštěvu

- Pokud se Leina roční mzda bude lišit od 114 000 Kč, porovnat ji s hranicí 134 400 Kč pro bonus.

- Porovnat roční mzdy s potvrzeními zaměstnavatelů za rok 2026.
- Pro doplatek nebo přeplatek doplnit sražené zálohy a už vyplacené bonusy.
- Přepočet: `./berne spocitej plan.md --ucel dan --striktni`
