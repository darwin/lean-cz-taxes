# Společná domácnost Ley a Petra

Lea a Petr jsou manželé a žijí se svou jedinou dcerou Julií. Oba splňují
podmínky pro daňové zvýhodnění na Julii po celý rok. Kdo zvýhodnění
uplatní, určuje roční plán.

```dane
verze 1

osoba lea Lea
osoba petr Petr
osoba julie Julie
    pouzeEvidence = ano

domacnost rodina Rodina
    clenove: lea petr julie
    manzele: lea petr
    deti.julie:
        rodice: lea petr
        poradi = 1
        ztpp = ne
        mesice: 1..12
```
