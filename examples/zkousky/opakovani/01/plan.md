# Kolik mi zůstane ze živnosti za rok 2026?

Podnikám celý rok na hlavní činnost. Pro obě pojistná platí běžné minimum po všech dvanáct měsíců.
Uplatňuji 60% výdajový paušál. Zákazníci zaplatili všechny tržby.

Kolik mi po skutečně zaplacených nákladech, roční dani a obou pojistných zůstane?
Počítám jen se základní slevou na poplatníka.

```dane
verze 1
rok 2026
varianta "Hlavní živnost"
    osvc.zivnost = 1 200 000 Kč
    osvc.vydaje = pausal
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
    tok.prijato = 1 200 000 Kč
    tok.zaplaceno = 350 000 Kč
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej nabídku za 100 000 Kč navíc, letos celou zaplacenou. Další náklady zaplatím 10 000 Kč, ostatní stejné.
O kolik mi zbude víc?

```dane
varianta "S přijatou nabídkou" z "Hlavní živnost"
    osvc.zivnost = 1 300 000 Kč zdroj "Tržby včetně nové zakázky za 100 000 Kč"
    tok.prijato = 1 300 000 Kč zdroj "Všechny tržby včetně nové zakázky uhrazené letos"
    tok.zaplaceno = 360 000 Kč zdroj "Původní náklady a dalších 10 000 Kč za zakázku"
```
