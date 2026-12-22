# Dvě hypotéky v domácnosti Oty a Ivy, rok 2026

Ota a Iva jsou manželé, mají společnou domácnost a žádné děti. Každý má jen mzdu a základní slevu
na poplatníka. Obě bytové potřeby podle nich splňují podmínky a oba úvěry běžely celý rok.

```berne
verze 1
rok 2026

osoba ota Ota
    zamestnani = 900 000 zdroj "Sdělení uživatele"

osoba iva Iva
    zamestnani = 216 000 zdroj "Sdělení uživatele"

domacnost rodina "Ota a Iva"
    clenove: ota iva
    manzele: ota iva

# Dům: dlužníkem je jen Ota.
hypoteka dum "Dům"
    domacnost = rodina
    dluznici: ota
    uroky = 210 000 zdroj "Sdělení uživatele"
    urokyMesicu = 12
    uplatnuje = ota
    obstaranoDne = 5.5.2019 zdroj "Sdělení uživatele"
    poradi = 1

# Byt: dlužníky jsou oba.
hypoteka byt "Byt"
    domacnost = rodina
    dluznici: ota iva
    uroky = 170 000 zdroj "Sdělení uživatele"
    urokyMesicu = 12
    uplatnuje = rovnymDilem
    obstaranoDne = 6.2.2023 zdroj "Sdělení uživatele"
    poradi = 2

varianta "Byt napůl"

varianta "Byt jen Ota" z "Byt napůl"
    byt.uplatnuje = ota
```

## Výsledek k 22. 12. 2026

Původní rozdělení je „Byt napůl“. Variantu „Byt jen Ota“ si uživatel při další návštěvě téhož dne nechal
spočítat. Dům má v obou variantách přednost. Konečnou volbu uživatel zatím nepotvrdil.

| | Byt napůl | Byt jen Ota |
| --- | ---: | ---: |
| Uznané úroky z domu | 210 000 Kč | 210 000 Kč |
| Uznané úroky z bytu | 90 000 Kč | 90 000 Kč |
| Odpočet Oty | 255 000 Kč | 300 000 Kč |
| Odpočet Ivy | 45 000 Kč | 0 Kč |
| Daň Oty | 65 910 Kč | 59 160 Kč |
| Daň Ivy | 0 Kč | 1 560 Kč |
| **Daň dohromady** | **65 910 Kč** | **60 720 Kč** |
| Odpočet, který opravdu sníží daň | 265 400 Kč | 300 000 Kč |

Varianta „Byt jen Ota“ ušetří dohromady 5 190 Kč: Ota zaplatí o 6 750 Kč méně, Iva o 1 560 Kč více.
Při dělení napůl stačí Ivě k nulové dani odpočet 10 400 Kč (1 560 Kč / 15 %). Zbylých 34 600 Kč
z jejích 45 000 Kč už daň nesníží. Ze zaplacených úroků 380 000 Kč se v obou variantách do limitu
nevejde 80 000 Kč z úroků na byt.

Přechodné ustanovení souběh starého a nového limitu výslovně neřeší. Model podle metodiky Finanční
správy uznává nové úvěry do 150 000 Kč a všechny úvěry dohromady do 300 000 Kč.

Zopakování výpočtu:

    ./berne porovnej plan.md --subjekt rodina --ucel dan --striktni

## Příště

- Nahradit částky úroků a mezd údaji z potvrzení bank a zaměstnavatelů.
- Potvrdit, zda úroky z bytu uplatní jen Ota. Iva by je pak za rok 2026 neuplatnila vůbec.
- Pro doplatek nebo přeplatek doplnit sražené zálohy na daň.
