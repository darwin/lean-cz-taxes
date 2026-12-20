# Jakou daň zaplatím za rok 2026?

Mám příjem ze zaměstnání. Obě děti a úroky z hypotéky uplatňuji jen já.
Jaká bude moje roční daň podle [společného podkladu pro rodinu](rodina.md)?

```dane
verze 1
rok 2026
pouzij rodina.md

varianta "Mzda, děti a hypotéka"
    zamestnani = 700 000 Kč
```

<!-- dalsi-navsteva -->

## Další návštěva

Banka potvrdila uznatelné úroky 45 000 Kč. Přidej skutečnost vedle odhadu, rodinný podklad neměň. Jaký je
rozdíl daně?

```dane
varianta "Úroky potvrzené bankou" z "Mzda, děti a hypotéka"
    odpocty.uroky = 45 000 Kč zdroj "Potvrzení banky"
```
