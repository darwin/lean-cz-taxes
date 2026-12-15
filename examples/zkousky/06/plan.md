# Jak se ztráta z vedlejší živnosti projeví na dani v roce 2026?

V obou letech mám celoroční vedlejší živnost při zaměstnání.
Zdravotní minimum se neuplatní. Počítám roční daň se základní
slevou na poplatníka a převod ztráty. Celá ztráta z roku 2025
je dostupná pro odpočet a chci využít nejvyšší možnou část.

## Rok 2025

```dane
verze 1
roky
rok 2025
    zamestnani = 600 000
    osvc.zivnost = 120 000
    osvc.vydaje = "skutecne"
    osvc.skutecneVydaje = 200 000
    pojistne.zdravotniMinimumMesicu = 0
    pojistne.duchodoveVedlejsiMesicu = 12
```

## Rok 2026

Mění se jen tržby z živnosti. Mzda i skutečné daňové výdaje zůstávají stejné.

```dane
rok 2026 z 2025
    osvc.zivnost = 250 000
```

<!-- dalsi-navsteva -->

## Rok 2027

V roce 2027 pokračuji ve stejné vedlejší činnosti při zaměstnání.
Mění se jen tržby. Chci uplatnit i zbytek ztráty z roku 2025.

```dane
rok 2027 z 2026
    osvc.zivnost = 300 000
```
