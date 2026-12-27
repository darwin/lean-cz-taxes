# Projeví se čtyřicet haléřů v dani?

Fiktivní poplatník dostal hrubou zahraniční dividendu 10 000 Kč. Ve státě A zaplatil po přepočtu
1 000,40 Kč. Pro tento příklad předpokládáme prostý zápočet a smluvní limit 12,25 %.
Příjem už je zahrnutý v obecném základu. Otevřený je jen převod zahraniční daně na celé Kč.

```alenka
verze 1
rok 2026
varianta "Se mzdou"
    zamestnani = 600 000 Kč
    kapital.ostatni = 10 000 Kč
    zapocetZahranicniDane:
        - stat = "A"
          prijem = 10 000 Kč
          danPresne = 1 000,40 Kč zdroj "Přepočet srážky za stát A"
          sazbaSmlouvy = 12,25
varianta "Bez mzdy" z "Se mzdou"
    zamestnani = 0
```

Spusťte `./alenka vyklady examples/scenare/zapocet.md --ucel dan --obe-korekce`.
[Porovnání výkladů](../../doc/scenare.md#porovnání-výkladů) sloučí zaokrouhlení dolů a matematicky.
V obou režimech korekcí dostanete tyto částky.

| Varianta | Zápočet dolů nebo matematicky | Daň po bonusu | Zápočet nahoru | Daň po bonusu při zaokrouhlení nahoru |
| --- | ---: | ---: | ---: | ---: |
| Se mzdou | 1 000 Kč | 59 660 Kč | 1 001 Kč | 59 659 Kč |
| Bez mzdy | 1 000 Kč | 0 Kč | 1 001 Kč | 0 Kč |

Bez mzdy pokryje zbývající daň sleva na poplatníka. Shodný výsledek nerozhoduje o
[správném postupu](../../doc/otazky.md#16-celé-koruny-u-zahraničního-zápočtu).
Pro jeden výpočet nahraďte `danPresne` potvrzenou částkou `dan` v celých Kč se zdrojem.
