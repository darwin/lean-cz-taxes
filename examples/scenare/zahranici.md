# Tři zahraniční vztahy

Země, formy a podmínky jsou smyšlené. Sazby zde představují údaje z podkladů k ukázce.
Česká firma přijímá výnos od zahraniční dcery a samostatně vyplácí zisk zahraniční matce.
Hana dostává podíl od jiné české firmy a z cizího fondu.

```berne
verze 1
rok 2026

osoba hana "Hana"
    zamestnani = 600 000 Kč

firma servis "Servis"
    starsiZisk = 100 000 Kč
    vyplataZisku = 100 000 Kč
    ucast.hana.podilNaZisku = 100 %

firma most "Most"
    starsiZisk = 200 000 Kč
    vyplataZisku = 0 Kč
    vysledekPredMzdou = 300 000 Kč
    vynosyZahrnuty = false

zahranicniSubjekt dcera "Dceřiná společnost"
    rezidence = "XX"
    forma = "Ltd"
    role = "dcera"
    platby.jaro.protistrana = "most"
    platby.jaro.skutecnyPrijemce = "most"
    platby.jaro.statZdroje = "XX"
    platby.jaro.mena = "EUR"
    platby.jaro.kurz = 25
    platby.jaro.castka = 4000
    platby.jaro.srazka = 800
    platby.jaro.den = "2026-03-20"
    platby.jaro.smlouva = "XX, článek o dividendách, prostý zápočet"
    platby.jaro.sazbaSmlouvy = 10 %
    platby.jaro.osvobozeno = false

zahranicniSubjekt matka "Mateřská společnost"
    rezidence = "YY"
    forma = "AG"
    role = "matka"
    platby.leto.protistrana = "most"
    platby.leto.skutecnyPrijemce = "matka"
    platby.leto.statZdroje = "CZ"
    platby.leto.mena = "CZK"
    platby.leto.kurz = 1
    platby.leto.castka = 120000
    platby.leto.srazka = 12000
    platby.leto.den = "2026-07-01"
    platby.leto.smlouva = "YY, článek o dividendách"
    platby.leto.sazbaSmlouvy = 10 %
    platby.leto.osvobozeno = false

zahranicniSubjekt fond "Zahraniční fond"
    rezidence = "ZZ"
    forma = "Fond se samostatnou subjektivitou"
    role = "fond"
    platby.podzim.protistrana = "hana"
    platby.podzim.skutecnyPrijemce = "hana"
    platby.podzim.statZdroje = "ZZ"
    platby.podzim.mena = "EUR"
    platby.podzim.kurz = 25
    platby.podzim.castka = 2000
    platby.podzim.srazka = 100
    platby.podzim.den = "2026-10-12"
    platby.podzim.smlouva = "ZZ, článek o dividendách, prostý zápočet"
    platby.podzim.sazbaSmlouvy = 5 %

varianta "Podklad od správce"
    fond.klasifikace = "podilNaZisku" zdroj "Posudek pro příjemce"

varianta "Chybí posudek" z "Podklad od správce"
    odeber fond.klasifikace
```
