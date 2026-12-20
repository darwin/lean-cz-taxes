# Dílna Kruh a dvě mzdy v roce 2026

Kolik Karlovi a Báře zůstane za rok po dani a pojistném? Kolik oba pracovní poměry stojí dílnu
a jakou daň z příjmů firma zaplatí?

Karel i Bára pracují v dílně po celý rok, oba tu podepsali prohlášení k dani. Mají pouze tuto mzdu
a základní slevu na poplatníka. Výsledek firmy ještě nezahrnuje hrubé mzdy ani odvody zaměstnavatele.
Další daňové úpravy nemá.

```dane
verze 1
rok 2026

osoba karel "Karel"
    prohlaseniU = kruh
osoba bara "Bára"
    prohlaseniU = kruh

firma kruh "Dílna Kruh"
    vysledekPredMzdou = 2 500 000 Kč
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč

varianta "Oba zaměstnanci po celý rok"
    kruh.mzda.karel = 45 000 Kč
    kruh.mzda.bara = 36 000 Kč
```

<!-- dalsi-navsteva -->

## Další návštěva

Co když od července zvýšíme Karlovi měsíční hrubou mzdu na 50 000 Kč? Přidej variantu a porovnej dopad na oba
zaměstnance i na roční náklad a daň firmy.

```dane
varianta "Karlovi od července 50 000 Kč" z "Oba zaměstnanci po celý rok"
    kruh.mzda.karel: 45 000 Kč; 50 000 Kč
```
