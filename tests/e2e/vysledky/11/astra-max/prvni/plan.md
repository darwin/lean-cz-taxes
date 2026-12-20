# Daň z příjmů Ley a Petra za rok 2026

Počítáme součet ročních daní po bonusech. Oba manželé jsou českými
daňovými rezidenty, mají jen příjmy ze zaměstnání a každý uplatňuje
základní slevu na poplatníka. Petr uplatňuje zvýhodnění na Julii
od ledna do prosince. Rodinné údaje jsou v [rodina.md](rodina.md).

```dane
verze 1
rok 2026
pouzij "rodina.md"

varianta "Julii uplatňuje Petr"
    lea.zamestnani = 114 000 Kč
    petr.zamestnani = 720 000 Kč
    rodina.deti.julie.uplatnuje = petr
```

## Přepočet roční daně

```sh
./cz-tax run plan.md --subjekt rodina --ucel dan --strict
```

Součet nezahrnuje pojistné. Pro výpočet doplatku nebo přeplatku by byly
potřeba také údaje o zálohách a případných už vyplacených bonusech.
