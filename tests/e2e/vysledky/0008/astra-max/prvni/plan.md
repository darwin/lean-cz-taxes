# Čistá mzda za rok 2026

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

## Podklady pro výpočet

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

Při změně mzdy upravím také součet hrubých mezd v `tok.prijato`.
Výpočet zopakuji příkazem `./cz-tax run plan.md --ucel tok --strict`.
