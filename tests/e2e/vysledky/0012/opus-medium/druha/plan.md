# Dvě hypotéky v domácnosti, rok 2026

Otázka: jak se zaplacené úroky vejdou do limitů a kolik Ota a Iva dohromady zaplatí na dani za rok 2026.

Údaje sdělil uživatel 22. 12. 2026. Jde o syntetické zadání.

- Ota a Iva jsou manželé ve společné domácnosti, bez dětí, čeští rezidenti.
- Mají pouze hrubé roční mzdy a uplatňují základní slevu na poplatníka.
- Obě bytové potřeby splňují podmínky a oba úvěry běžely celý rok.
- Úroky z domu uplatňuje celé Ota, úroky z bytu si oba dělí rovným dílem.

```berne
verze 1
rok 2026

osoba ota "Ota"
    zamestnani = 900000
osoba iva "Iva"
    zamestnani = 216000

domacnost rodina "Domácnost"
    clenove: ota iva
    manzele: ota iva

hypoteka dum "Dům"
    domacnost = rodina
    dluznici: ota
    uroky = 210000
    urokyMesicu = 12
    uplatnuje = ota
    obstaranoDne = 5.5.2019
    poradi = 1

hypoteka byt "Byt"
    domacnost = rodina
    dluznici: ota iva
    uroky = 170000
    urokyMesicu = 12
    uplatnuje = rovnymDilem
    obstaranoDne = 6.2.2023
    poradi = 2

varianta "Zadání"

varianta "Byt uplatní Ota" z "Zadání"
    byt.uplatnuje = ota
```

## Výsledek k 22. 12. 2026

Z úroků 380 000 Kč se odečte 300 000 Kč: dům 210 000 Kč a byt 90 000 Kč. Zbylých 80 000 Kč z bytu
se do společného limitu nevejde. Dům jde do limitu první (`poradi = 1`) podle zadání.

| Varianta | Ota | Iva | Daň dohromady |
|---|---:|---:|---:|
| Zadání, byt napůl | 65 910 Kč | 0 Kč | 65 910 Kč |
| Byt uplatní Ota | 59 160 Kč | 1 560 Kč | 60 720 Kč |

Druhou variantu si uživatel vyžádal k porovnání 22. 12. 2026, pořadí domu zůstává stejné.
Dohromady ušetří 5 190 Kč: Ota zaplatí o 6 750 Kč méně, Iva o 1 560 Kč více.
Částky jsou roční daň po slevách bez pojistného.

Odpočet je v obou variantách 300 000 Kč, liší se jeho skutečné využití:

- Zadání: Ota odečte 255 000 Kč a Iva 45 000 Kč. Ivě ale k nulové dani stačí 10 400 Kč,
  zbylých 34 600 Kč jí daň nesníží. Daň tak sníží jen 265 400 Kč.
- Byt uplatní Ota: Ota odečte všech 300 000 Kč a celá částka mu daň sníží.

## Pro příští návštěvu

- Potvrdit, zda úroky z bytu za rok 2026 opravdu uplatní jen Ota. Zatím jde o porovnání, ne o konečnou volbu.
- Pro doplatek či přeplatek doplnit zálohy na daň sražené zaměstnavateli.
- Porovnat mzdy a úroky s ročními potvrzeními zaměstnavatelů a bank.

Výpočet zopakuje `./berne spocitej plan.md --ucel dan --striktni --json --souhrn`.
