# Rodina

Společná domácnost po celý rok. Lea a Petr jsou manželé, Julie je jejich jediné a první dítě,
bez průkazu ZTP/P. Oba rodiče splňují podmínky pro uplatnění dítěte po celý rok.
Rozdělení nároku na dítě a příjmy patří do ročního plánu.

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
```
