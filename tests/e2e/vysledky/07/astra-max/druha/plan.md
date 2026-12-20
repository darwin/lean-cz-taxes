# Roční daň z příjmů za rok 2026

Počítám s českou daňovou rezidencí, příjmem pouze ze zaměstnání, základní
slevou na poplatníka a údaji o dětech a hypotéce z [rodinného podkladu](rodina.md).
Výpočet určuje roční daň před vypořádáním záloh ze mzdy.

```dane
verze 1
rok 2026
pouzij "rodina.md"

varianta "Odhad"
    zamestnani = 700 000 Kč zdroj "Roční hrubá mzda podle poplatníka"

varianta "Skutečnost" z "Odhad"
    odpocty.uroky = 45 000 Kč zdroj "Potvrzení banky o uznatelných úrocích za rok 2026"
```

## Výsledek původního odhadu

Při úrocích 36 000 Kč vychází základ daně na 664 000 Kč. Z daně 99 600 Kč
se odečte sleva na poplatníka 30 840 Kč a zvýhodnění na obě děti 37 524 Kč.
Odhad roční daně je **31 236 Kč**.

## Skutečnost podle potvrzení banky

Banka potvrdila uznatelné úroky 45 000 Kč. Po odpočtu je základ daně
655 000 Kč a daň před slevami 98 250 Kč. Sleva na poplatníka i zvýhodnění
na děti zůstávají stejné. Roční daň je **29 886 Kč**, tedy **o 1 350 Kč méně**
než v odhadu. Rozdíl odpovídá 15 % z dodatečného odpočtu 9 000 Kč.

## Při příští návštěvě

Pro rok 2026 vycházet z varianty „Skutečnost“. Varianta „Odhad“ dál čerpá
původní částku z `rodina.md`. Obě daně přepočítá `./cz-tax run plan.md --ucel dan --strict`
a rozdíl ukáže `./cz-tax diff plan.md --ucel dan --strict`.
