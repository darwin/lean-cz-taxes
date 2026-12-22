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

## Pro příští návštěvu

- Porovnat roční mzdy s potvrzeními zaměstnavatelů za rok 2026.
- Pro doplatek nebo přeplatek doplnit sražené zálohy a už vyplacené bonusy.
- Přepočet: `./berne spocitej plan.md --ucel dan --striktni`
