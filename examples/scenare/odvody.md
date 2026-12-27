# Měsíční odvody pekárny

Pekárna zaměstnává Danu, Petra a na zkrácený úvazek Lenku. Dana je pojištěná u VZP, Petr od července přešel ke ČPZP.
Lenka vychovává tři děti a zaměstnavatel jí s výplatou posílá daňový bonus. Za leden už pekárna platby odeslala, u
sociálního pojistného omylem sečetla dvě zvlášť zaokrouhlené částky. Každé čtvrtletí platí také zákonné pojištění
odpovědnosti, první platba vychází ze mzdových základů za říjen až prosinec 2025. Jména, částky i platby jsou smyšlené.

```alenka
verze 1
rok 2026

osoba dana Dana
    pojistovna = vzp
    prohlaseniU = pekarna

osoba petr Petr
    pojistovna.vzp: 1..6
    pojistovna.cpzp: 7..12
    prohlaseniU = pekarna

osoba lenka Lenka
    pojistovna = cpzp
    prohlaseniU = pekarna
    detiUPlatce = ano

osoba ema Ema
    pouzeEvidence = ano
osoba filip Filip
    pouzeEvidence = ano
osoba hugo Hugo
    pouzeEvidence = ano

domacnost doma U Lenky
    clenove: lenka ema filip hugo
    deti.ema.rodice: lenka
    deti.ema.uplatnuje = lenka
    deti.ema.poradi = 1
    deti.filip.rodice: lenka
    deti.filip.uplatnuje = lenka
    deti.filip.poradi = 2
    deti.hugo.rodice: lenka
    deti.hugo.uplatnuje = lenka
    deti.hugo.poradi = 3

firma pekarna Pekárna
    vysledekPredMzdou = 3 000 000 Kč
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    mzda.dana = 40 001 Kč
    mzda.petr = 36 001 Kč
    mzda.lenka = 24 000 Kč
    rozpisOdvodu = ano
    urazovePojisteni.okec = "15.81"
    urazovePojisteni.zakladMinulehoCtvrtleti = 290 000 Kč

varianta Zkrácený úvazek
    pekarna.uhrazeneOdvody = [
      {"druh":"socialni","mesic":1,"castka":31904},
      {"druh":"zdravotni","mesic":1,"castka":10262,"pojistovna":"vzp"},
      {"druh":"zdravotni","mesic":1,"castka":3240,"pojistovna":"cpzp"}]

varianta Od července plný úvazek z Zkrácený úvazek
    pekarna.mzda.lenka: 24 000; 40 000
```
