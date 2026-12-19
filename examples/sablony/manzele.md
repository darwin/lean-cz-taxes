# Kdo uplatní dítě v roce 2026?

Doplňte roční příjmy z potvrzení zaměstnavatelů. Ověřte společnou domácnost, podmínky pro oba
rodiče a pořadí dítěte. Do pole `rodice` patří seznam oprávněných osob, například `["a", "b"]`.
Pokud nárok netrvá celý rok, doplňte také `deti.dite.mesice`. Odstraňte variantu bez nároku.

```dane
verze 1
rok 2026

osoba a "První rodič"
    zamestnani = ?
osoba b "Druhý rodič"
    zamestnani = ?
osoba dite "Dítě"
    pouzeEvidence = true

domacnost rodina "Domácnost"
    clenove = ["a", "b", "dite"]
    manzele = ["a", "b"]
    deti.dite.rodice = ?
    deti.dite.poradi = ?

varianta "První rodič"
    rodina.deti.dite.uplatnuje = "a"

varianta "Druhý rodič" z "První rodič"
    rodina.deti.dite.uplatnuje = "b"
```
