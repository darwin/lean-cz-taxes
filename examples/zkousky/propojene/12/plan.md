# Jak se vejdou úroky ze dvou hypoték do limitů za rok 2026?

Ota a Iva jsou manželé bez dětí. Žijí ve společné domácnosti a mají pouze mzdy.
Obě bydlení splňují podmínky odpočtu. Kolik dohromady zaplatí na roční dani,
když Ota nejprve uplatní úroky na dům a potom si oba rozdělí odpočet na byt napůl?

```dane
verze 1
rok 2026

osoba ota "Ota"
    zamestnani = 900 000 Kč
osoba iva "Iva"
    zamestnani = 216 000 Kč

domacnost rodina "Ota a Iva"
    clenove: ota iva
    manzele: ota iva

hypoteka dum "Dům"
    domacnost = rodina
    dluznici: ota
    obstaranoDne = 5.5.2019
    mesice: 1..12
    uroky = 210 000 Kč

hypoteka byt "Byt"
    domacnost = rodina
    dluznici: ota iva
    obstaranoDne = 6.2.2023
    mesice: 1..12
    uroky = 170 000 Kč

varianta "Nejdřív dům, potom byt napůl"
    dum.poradi = 1
    dum.uplatnuje = ota
    byt.poradi = 2
    byt.uplatnuje = rovnymDilem
```

<!-- dalsi-navsteva -->

## Další návštěva

Nech stejnou prioritu domu, ale zkus u druhého úvěru uplatnit všechny úroky jen u Oty. Kolik z odpočtu
skutečně využijeme a kolik ušetříme dohromady proti původnímu rozdělení?

```dane
varianta "Nejdřív dům, potom celý byt u Oty" z "Nejdřív dům, potom byt napůl"
    byt.uplatnuje = ota
```
