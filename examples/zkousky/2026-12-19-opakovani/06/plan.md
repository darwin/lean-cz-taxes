# Vedlejší živnost při zaměstnání v letech 2025 a 2026

Při zaměstnání se mi loni podnikání propadlo do ztráty. Celou ztrátu mám k dispozici a chci z ní v roce 2026
uplatnit co nejvíc. Jaká bude roční daň v každém roce, kolik ztráty využiji a kolik mi zbude do dalších let?

V obou letech jsem český daňový rezident a uplatňuji jen základní slevu na poplatníka.
Živnost mám celý rok jako vedlejší činnost. V roce 2026 se mění jen tržby.

```dane
verze 1
roky

rok 2025
    zamestnani = 600 000 Kč
    osvc.zivnost = 120 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 200 000 Kč
    pojistne.duchodoveVedlejsiMesicu = 12
    pojistne.zdravotniMinimumMesicu = 0

rok 2026 z 2025
    osvc.zivnost = 250 000 Kč
```

<!-- dalsi-navsteva -->

## Další návštěva

Doplň navazující rok 2027, tržby 300 000 Kč, ostatní stejné. Kolik zbývající ztráty se použije a jaká vyjde
daň?

```dane
rok 2027 z 2026
    osvc.zivnost = 300 000 Kč zdroj "Plán na rok 2027"
```
