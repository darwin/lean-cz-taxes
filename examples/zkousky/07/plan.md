# Roční daň zaměstnance za rok 2026

Jediným příjmem je mzda. Vedle základní slevy na poplatníka uplatňuji
děti a úroky ze sdíleného [podkladu domácnosti](rodina-2026.md).
Výše úroků je zatím odhad.

```dane
verze 1
rok 2026
pouzij "rodina-2026.md"

varianta "Mzda s dětmi a hypotékou"
    zamestnani = 700 000
```

<!-- dalsi-navsteva -->

## Skutečné úroky podle potvrzení banky

V původní variantě ponechávám odhad ze společného podkladu.
Banka potvrdila za stejných 12 měsíců uznatelné úroky 45 000 Kč.
Mzda i uplatnění obou dětí zůstávají stejné.

```dane
varianta "Úroky podle potvrzení banky" z "Mzda s dětmi a hypotékou"
    odpocty.uroky = 45 000 Kč
```
