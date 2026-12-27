# Dvě smlouvy a předání nároku v červenci

Manželé mají starší dům a novější byt. Obě bytové potřeby splňují podmínky, oba úvěry platí celý rok.
Nejdřív chtějí využít odpočet na dům, potom na byt.

```alenka
verze 1
rok 2026
pouzij "spolecne/novakovi.md"

hypoteka dum "Dům"
    domacnost = "rodina"
    dluznici = ["jan"]
    obstaranoDne = "2018-10-12"
    poradi = 1
    uroky = 220 000 Kč
    uplatnuje = "jan"

hypoteka byt "Byt"
    domacnost = "rodina"
    dluznici = ["jan", "eva"]
    obstaranoDne = "2024-02-20"
    poradi = 2
    uroky = 180 000 Kč
    uplatnuje = "rovnymDilem"

varianta "Červenec"
    jan.osvc.zivnost = 1 800 000 Kč
    eva.zamestnani = 480 000 Kč
    rodina.deti.klara.uplatnuje.jan = [1,2,3,4,5,6]
    rodina.deti.klara.uplatnuje.eva = [7,8,9,10,11,12]

varianta "Spolupráce" z "Červenec"
    rodina.spoluprace.podnikatel = "jan"
    rodina.spoluprace.manzel = "eva"
    rodina.spoluprace.mesicu = 12
    rodina.spoluprace.podilProcent = 20
```
