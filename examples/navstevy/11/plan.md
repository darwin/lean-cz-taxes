# Kolik zaplatíme za rok 2026, když Julii uplatní Petr?

Počítáme součet ročních daní po případných bonusech. Máme jen mzdy a každý uplatňuje základní slevu
na poplatníka. Údaje o společné domácnosti jsou v [rodinném podkladu](rodina.md).

```dane
verze 1
rok 2026
pouzij "rodina.md"

varianta "Petr uplatní Julii celý rok"
    lea.zamestnani = 114 000 Kč
    petr.zamestnani = 720 000 Kč
    rodina.deti.julie.uplatnuje = petr
```

<!-- dalsi-navsteva -->

## Další návštěva

Co by se změnilo, kdyby Petr uplatnil jen leden až červen a já červenec až prosinec? Přidej takovou variantu a
porovnej nás i domácnost.

```dane
varianta "Petr první pololetí, Lea druhé" z "Petr uplatní Julii celý rok"
    rodina.deti.julie.uplatnuje.petr: 1..6
    rodina.deti.julie.uplatnuje.lea: 7..12
```
