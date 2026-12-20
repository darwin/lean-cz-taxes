# Kolik Radkovi zbude ze dvou mezd a podílu na zisku za rok 2026?

Radek pracuje celý rok v Papíru i v Tisku. U každé firmy uvádíme měsíční hrubou mzdu a roční výsledek
před náklady na Radkovu mzdu. Radek podepsal prohlášení v Papíru a další příjmy nemá.
Zisk rozděluje jen Papír. Kolik z jeho výplaty připadne ostatním společníkům před zdaněním?

```dane
verze 1
rok 2026

osoba radek "Radek"
    prohlaseniU = papir

firma papir "Papír"
    mzda.radek = 60 000 Kč
    ucast.radek.podilNaKapitalu = 25 %
    ucast.radek.podilNaZisku = 25 %
    vysledekPredMzdou = 2 200 000 Kč
    starsiZisk = 800 000 Kč

firma tisk "Tisk"
    mzda.radek = 32 000 Kč
    ucast.radek.podilNaKapitalu = 40 %
    ucast.radek.podilNaZisku = 40 %
    vysledekPredMzdou = 2 200 000 Kč
    starsiZisk = 600 000 Kč

varianta "Papír rozdělí část staršího zisku"
    papir.vyplataZisku = 400 000 Kč
    tisk.vyplataZisku = 0 Kč
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej možnost, že Papír nevyplatí zisk, ale od července mi zvýší mzdu na 66 000 Kč. Tisk rozdělí ze staršího
zisku celkem 250 000 Kč. Jak se změní moje čisté peníze, hrubé podíly ostatních a náklad Papíru na práci?

```dane
varianta "Papír přidá od července, Tisk vyplatí podíl" z "Papír rozdělí část staršího zisku"
    papir.mzda.radek: 6x60000 6x66000
    papir.vyplataZisku = 0 Kč
    tisk.vyplataZisku = 250 000 Kč
```
