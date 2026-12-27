# Mzdy a starší zisk dvou firem v roce 2026

Pro české s.r.o. doplňte hrubou měsíční mzdu, výsledek před nákladem na tuto mzdu a dostupný
starší zisk podle účetních podkladů. Zadejte ID celoročního zaměstnavatele, třeba `prohlaseniU = prvni`.
Podíly ověřte ve společenské smlouvě. Podle rozhodnutí o rozdělení zisku zadejte celou výplatu
všem společníkům každé firmy, případně výslovnou nulu.

```alenka
verze 1
rok 2026

osoba ja "Společník"
    prohlaseniU = ?
firma prvni "První firma"
    mzda.ja = ?
    ucast.ja.podilNaZisku = ?
    vysledekPredMzdou = ?
    starsiZisk = ?
firma druha "Druhá firma"
    mzda.ja = ?
    ucast.ja.podilNaZisku = ?
    vysledekPredMzdou = ?
    starsiZisk = ?

varianta "Bez výplaty"
    prvni.vyplataZisku = 0 Kč
    druha.vyplataZisku = 0 Kč

varianta "Rozdělení zisku" z "Bez výplaty"
    prvni.vyplataZisku = ?
    druha.vyplataZisku = ?
```
