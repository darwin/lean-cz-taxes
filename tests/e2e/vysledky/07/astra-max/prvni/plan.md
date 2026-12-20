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
```

## Výsledek původního odhadu

Při úrocích 36 000 Kč vychází základ daně na 664 000 Kč. Z daně 99 600 Kč
se odečte sleva na poplatníka 30 840 Kč a zvýhodnění na obě děti 37 524 Kč.
Odhad roční daně je **31 236 Kč**.

## Při příští návštěvě

Podle potvrzení banky doplnit skutečně zaplacené uznatelné úroky za rok 2026
do nové varianty odvozené z varianty „Odhad“. Zachovat původní odhad ve
sdíleném podkladu a porovnat obě roční daně.

Pro přepočet použít `./cz-tax run plan.md --ucel dan --strict`.
