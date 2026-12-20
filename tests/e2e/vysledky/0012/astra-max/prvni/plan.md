# Ota a Iva • Úroky z hypoték a daň za rok 2026

Manželé žijí ve společné domácnosti, jsou českými daňovými rezidenty a mají
jen příjmy ze zaměstnání. Každý uplatňuje základní slevu na poplatníka.
Nemají děti ani další slevy či odpočty.

Podle zadání obě bytové potřeby splňují podmínky odpočtu po celý rok.
U každé smlouvy uvádíme všechny zaplacené úroky před uplatněním limitů.
Nejdřív se započítá dům, potom se uznatelná část úroků za byt rozdělí napůl.

```dane
verze 1
rok 2026

osoba ota "Ota"
    zamestnani = 900 000 Kč zdroj "Zadání domácnosti"
osoba iva "Iva"
    zamestnani = 216 000 Kč zdroj "Zadání domácnosti"

domacnost rodina "Ota a Iva"
    clenove: ota iva
    manzele: ota iva

hypoteka dum "Dům"
    domacnost = rodina
    poradi = 1
    obstaranoDne = 5.5.2019
    dluznici: ota
    mesice: 1..12
    uroky = 210 000 Kč zdroj "Zadání domácnosti"
    uplatnuje = ota

hypoteka byt "Byt"
    domacnost = rodina
    poradi = 2
    obstaranoDne = 6.2.2023
    dluznici: ota iva
    mesice: 1..12
    uroky = 170 000 Kč zdroj "Zadání domácnosti"

varianta "Dům uplatní Ota, byt napůl"
    byt.uplatnuje = rovnymDilem
```

## Výpočet za rok 2026

Z úroků ve výši **380 000 Kč** si manželé odečtou od základů daně celkem
**300 000 Kč**. Jejich roční daň z příjmů po slevách činí **65 910 Kč**.

Při souběhu obou režimů počítá model podle metodiky Finanční správy se
společným ročním limitem 300 000 Kč za domácnost. V něm platí pro byt
obstaraný od roku 2021 dílčí limit 150 000 Kč. Přechodné ustanovení
souběh výslovně neřeší.

| Úvěr v pořadí uplatnění | Zaplacené úroky | Odpočet Oty | Odpočet Ivy | Nad limity |
|---|---:|---:|---:|---:|
| Dům (2019) | 210 000 Kč | 210 000 Kč | — | 0 Kč |
| Byt (2023) | 170 000 Kč | 45 000 Kč | 45 000 Kč | 80 000 Kč |
| **Celkem** | **380 000 Kč** | **255 000 Kč** | **45 000 Kč** | **80 000 Kč** |

U bytu vyřadí dílčí limit 20 000 Kč. Po odečtení úroků za dům zbývá
ve společném limitu 90 000 Kč, takže z částky 150 000 Kč odpadá dalších
60 000 Kč. Manželé si dělí až výsledných 90 000 Kč.

| Osoba | Základ po odpočtu | Daň při sazbě 15 % | Využitá sleva na poplatníka | Roční daň |
|---|---:|---:|---:|---:|
| Ota | 645 000 Kč | 96 750 Kč | 30 840 Kč | **65 910 Kč** |
| Iva | 171 000 Kč | 25 650 Kč | 25 650 Kč | **0 Kč** |

Iva má také nárok na slevu 30 840 Kč. Uplatní ji jen do výše své daně.
Výpočet nezahrnuje pojistné. Pro určení doplatku nebo přeplatku každého
z manželů by bylo třeba doplnit jeho sražené zálohy na daň.

## Opakování výpočtu

```sh
./cz-tax check plan.md --subjekt rodina --ucel dan --strict
./cz-tax run plan.md --subjekt rodina --ucel dan --strict --detail
```
