# Daň z příjmů Ley a Petra za rok 2026

## Výchozí plán

Počítáme součet ročních daní po bonusech. Oba manželé jsou českými
daňovými rezidenty, mají jen příjmy ze zaměstnání a každý uplatňuje
základní slevu na poplatníka. Petr uplatňuje zvýhodnění na Julii
od ledna do prosince. Rodinné údaje jsou v [rodina.md](rodina.md).

## Varianty uplatnění zvýhodnění na Julii

```dane
verze 1
rok 2026
pouzij "rodina.md"

varianta "Julii uplatňuje Petr"
    lea.zamestnani = 114 000 Kč
    petr.zamestnani = 720 000 Kč
    rodina.deti.julie.uplatnuje = petr

varianta "Petr leden až červen, Lea červenec až prosinec" z "Julii uplatňuje Petr"
    rodina.deti.julie.uplatnuje.petr: 1..6
    rodina.deti.julie.uplatnuje.lea: 7..12
```

## Roční daň po bonusech za rok 2026

| Kdo uplatňuje Julii | Lea | Petr | Domácnost celkem |
| --- | ---: | ---: | ---: |
| Petr celý rok | 0 Kč | 61 956 Kč | 61 956 Kč |
| Petr leden až červen, Lea červenec až prosinec | 0 Kč | 69 558 Kč | 69 558 Kč |
| **Změna při rozdělení** | **0 Kč** | **+7 602 Kč** | **+7 602 Kč** |

Pro domácnost je o **7 602 Kč výhodnější**, když Julii uplatní Petr celý rok.
Petr tak využije celých 15 204 Kč. Za první pololetí využije jen 7 602 Kč.

Lea má daň 17 100 Kč, kterou plně pokryje základní sleva na poplatníka.
Zvýhodnění 7 602 Kč za druhé pololetí proto její daň dál nesníží.
Při ročním příjmu 114 000 Kč jí do hranice 134 400 Kč pro roční daňový
bonus chybí 20 400 Kč. Ani v jedné variantě nevzniká rodičům roční bonus.

## Přepočet roční daně

```sh
./cz-tax run plan.md --subjekt rodina --ucel dan --strict
./cz-tax diff plan.md --subjekt lea --subjekt petr --subjekt rodina --ucel dan --strict
```

Součet nezahrnuje pojistné. Pro výpočet doplatku nebo přeplatku by byly
potřeba také údaje o zálohách a případných už vyplacených bonusech.
