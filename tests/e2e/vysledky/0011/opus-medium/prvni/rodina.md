# Rodina

Společný podklad pro opakované použití. Obsahuje jen složení domácnosti a nárok na dceru.
Příjmy, rok a volba, kdo dceru uplatní, patří do jednotlivých plánů, například do [plan.md](plan.md).

- Lea a Petr jsou manželé a žijí s dcerou Julií ve společné domácnosti.
- Julie je jediné, tedy první dítě, bez ZTP/P. Podmínky pro uplatnění splňují oba rodiče.
- Údaje uvedla Lea pro celý rok 2026. Před použitím pro jiný rok ověřte, že stále platí.

```berne
verze 1

osoba lea "Lea"
osoba petr "Petr"
osoba julie "Julie"
    pouzeEvidence = ano

domacnost rodina "Rodina"
    clenove: lea petr julie
    manzele: lea petr
    deti.julie:
        rodice: lea petr
        poradi = 1
        ztpp = ne
```
