# Úroky ze dvou hypoték a daň domácnosti za rok 2026

Manželé Ota a Iva žijí ve společné domácnosti a mají jen mzdy, nemají děti. Každý uplatňuje
základní slevu na poplatníka. Obě hypotéky slouží k bytovým potřebám splňujícím podmínky
a úroky se platily celý rok 2026.

- Dům: smlouva uzavřena 5. 5. 2019, dlužníkem je jen Ota, uplatňuje všech 210 000 Kč úroků.
- Byt: smlouva uzavřena 6. 2. 2023, dlužníci jsou oba, 170 000 Kč úroků dělí rovným dílem.

Zdroj: údaje uživatele z 20. 12. 2026. Sražené zálohy zatím neznáme, proto plán počítá roční
daň, ne doplatek ani přeplatek.

```dane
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
    obstaranoDne = 5.5.2019
    poradi = 1
    uplatnuje = ota

hypoteka byt "Byt"
    domacnost = rodina
    dluznici: ota iva
    uroky = 170000
    obstaranoDne = 6.2.2023
    poradi = 2
    uplatnuje = rovnymDilem

varianta "Skutečnost"
```
