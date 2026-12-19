# Lea, Petr a Julie

Lea a Petr jsou manželé. S jedinou dcerou Julií žijí ve společné domácnosti celý rok.
Oba rodiče mohou Julii uplatnit po celý rok. Výběr rodiče a mzdy patří do plánu pro příslušný rok.

```dane
verze 1

osoba lea "Lea"
osoba petr "Petr"
osoba julie "Julie"
    pouzeEvidence = ano
    rodice: lea petr

domacnost rodina "Lea a Petr s Julií"
    clenove: lea petr julie
    manzele: lea petr
    deti.julie.rodice: lea petr
    deti.julie.poradi = 1
    deti.julie.ztpp = ne
```
