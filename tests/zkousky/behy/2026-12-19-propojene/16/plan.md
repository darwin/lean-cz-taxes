# Podíl na zisku od Modré Ltd v roce 2026

Česká Vlna s.r.o. přijala podíl na zisku od zahraniční dcery ve smyšleném státě XY.
Vlna je skutečným příjemcem a podíl není osvobozený. V účetním výsledku zatím chybí.
Vlna nemá mzdy ani další úpravy a sama zisk nerozděluje.

Stačí podklady k určení české daně Vlny za rok 2026? Smlouvu ani smluvní sazbu zatím nemáme.

```dane
verze 1
rok 2026

firma vlna "Vlna s.r.o."
    vysledekPredMzdou = 510 000 Kč
    vynosyZahrnuty = ne
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč

zahranicniSubjekt modra "Modrá Ltd"
    rezidence = XY
    forma = Ltd
    role = dcera

varianta "Březnový podíl"
    modra.platby.brezen:
        protistrana = vlna
        skutecnyPrijemce = vlna
        statZdroje = XY
        den = 11.3.2026
        mena = EUR
        kurz = 25
        castka = 5000
        srazka = 750
        osvobozeno = ne
```

<!-- dalsi-navsteva -->

## Další návštěva

Podle nového smyšleného podkladu „XY, článek 10, prostý zápočet“ je strop 10 %. Doplň jako novou variantu.
Kolik lze započíst a kolik teď podle modelu vychází daň firmy? Ověř zvlášť úplnost nové varianty.

```dane
varianta "Doložená smlouva XY" z "Březnový podíl"
    modra.platby.brezen:
        smlouva = "XY, článek 10, prostý zápočet"
        sazbaSmlouvy = 10 % zdroj "XY, článek 10, prostý zápočet"
```
