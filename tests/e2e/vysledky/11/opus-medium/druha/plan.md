# Daň rodiny za rok 2026

Otázka: kolik Lea a Petr zaplatí na dani z příjmů za rok 2026 celkem (po daňovém bonusu),
když dceru Julii uplatní Petr za všech 12 měsíců.

Předpoklady: česká rezidence, pouze zaměstnání, u každého jen základní sleva na poplatníka,
žádné další slevy ani odpočty. Částky jsou roční hrubé mzdy podle uživatelky.

```dane
verze 1
rok 2026
pouzij rodina.md

varianta Julii uplatní Petr
    lea.zamestnani = 114 000 zdroj Uživatelka
    petr.zamestnani = 720 000 zdroj Uživatelka
    rodina.deti.julie.uplatnuje = petr
```

Srovnání: Julii uplatní Petr za leden až červen a Lea za červenec až prosinec.
Výsledek z 20.12.2026: Petr zaplatí 69 558 Kč místo 61 956 Kč a Lea zůstává na 0 Kč.
Domácnost tak zaplatí o 7 602 Kč více. Lea má po slevě na poplatníka nulovou daň a s příjmem
114 000 Kč nedosáhne na daňový bonus (§ 35c odst. 4: potřeba aspoň 134 400 Kč),
proto její polovina slevy na Julii propadne.

```dane
varianta Julie napůl z Julii uplatní Petr
    rodina.deti.julie.uplatnuje.petr: 1..6
    rodina.deti.julie.uplatnuje.lea: 7..12
```
