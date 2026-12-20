# Čistá mzda za rok 2026

Při zvýšení hrubé mzdy z 50 000 Kč na 55 000 Kč od července včetně by mi
za rok 2026 zůstalo **o 22 020 Kč více**. Od července do prosince by čistá
mzda vzrostla z 39 270 Kč na 42 940 Kč měsíčně, tedy o 3 670 Kč.

| Za rok 2026 | Bez zvýšení | S nabídkou | Rozdíl |
|---|---:|---:|---:|
| Hrubá mzda | 600 000 Kč | 630 000 Kč | +30 000 Kč |
| Daň po slevě na poplatníka | 59 160 Kč | 63 660 Kč | +4 500 Kč |
| Sociální pojištění zaměstnance | 42 600 Kč | 44 730 Kč | +2 130 Kč |
| Zdravotní pojištění zaměstnance | 27 000 Kč | 28 350 Kč | +1 350 Kč |
| **Čistý tok po odvodech** | **471 240 Kč** | **493 260 Kč** | **+22 020 Kč** |

## Původní varianta bez zvýšení mzdy

Z hrubé mzdy 600 000 Kč mi za rok zbude **471 240 Kč čistého**.

| Položka | Měsíčně | Za rok 2026 |
|---|---:|---:|
| Hrubá mzda | 50 000 Kč | 600 000 Kč |
| Daň po slevě na poplatníka | −4 930 Kč | −59 160 Kč |
| Sociální pojištění zaměstnance | −3 550 Kč | −42 600 Kč |
| Zdravotní pojištění zaměstnance | −2 250 Kč | −27 000 Kč |
| **Čistá mzda** | **39 270 Kč** | **471 240 Kč** |

Sleva na poplatníka sníží roční daň z 90 000 Kč o 30 840 Kč na 59 160 Kč.
Součet vypočtených měsíčních záloh odpovídá roční dani.

### Podklady pro výpočet

Počítám s jedním pracovním poměrem u stejného zaměstnavatele celý rok.
Hrubá mzda je každý měsíc 50 000 Kč. Prohlášení poplatníka je podepsané
po celý rok a zdravotní pojištění se nedoplácí do minima. Jako český daňový
rezident uplatňuji pouze základní slevu na poplatníka.

Do příjmů počítám součet hrubých mezd. Žádné jiné příjmy ani výdaje nemám.
Daň a pojistné zaměstnance odečte výpočet, proto je do výdajů nezadávám.

```dane
verze 1
rok 2026
varianta "Pracovní poměr"
    mzdyPoMesicich = [
        {"mesic": 1, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 2, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 3, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 4, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 5, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 6, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 7, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 8, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 9, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 10, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 11, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 12, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"}
    ] zdroj "Měsíční mzdy podle zadání"
    tok.prijato = 600 000 Kč zdroj "Součet 12 hrubých mezd po 50 000 Kč"
    tok.zaplaceno = 0 Kč zdroj "Bez dalších pohybů peněz podle zadání"
```

## Nabídka od července 2026

Od ledna do června zůstává hrubá mzda 50 000 Kč měsíčně. Od července
do prosince by činila 55 000 Kč měsíčně. Ostatní podmínky se nemění.

```dane
varianta "Nabídka od července" z "Pracovní poměr"
    mzdyPoMesicich = [
        {"mesic": 1, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 2, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 3, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 4, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 5, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 6, "hrubaMzda": 50000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 7, "hrubaMzda": 55000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 8, "hrubaMzda": 55000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 9, "hrubaMzda": 55000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 10, "hrubaMzda": 55000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 11, "hrubaMzda": 55000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"},
        {"mesic": 12, "hrubaMzda": 55000, "platce": 1, "prohlaseni": true, "doplatekZdravotniho": "zadny"}
    ] zdroj "Původní mzda za leden až červen a nabídka 55 000 Kč od července 2026 včetně"
    tok.prijato = 630 000 Kč zdroj "6 × 50 000 Kč + 6 × 55 000 Kč"
```

## Přepočet

Při změně mzdy upravím také součet hrubých mezd v `tok.prijato`.
Výpočet zopakuji příkazem `./cz-tax run plan.md --ucel tok --strict`.
Rozdíl mezi variantami ověřím příkazem `./cz-tax diff plan.md --ucel tok --strict`.
