# Změní seskupení derivátů výši daně?

Fiktivní zaměstnanec má vedle mzdy zahraniční příjem a dvě skupiny obchodů. Na první vydělal 100 000 Kč,
na druhé prodělal 40 000 Kč. Příjmy v obou skupinách už posoudil jako zdanitelné. Chce zjistit, jak by
se změnil výsledek, kdyby se výdaje omezovaly u každé skupiny zvlášť.

```berne
verze 1
rok 2026
varianta "Stejné obchody"
    zamestnani = 589 000 Kč
    kapital.ostatni = 100 000 Kč
    zapocetZahranicniDane:
        - stat = "A"
          zaklad = obecny
          prijem = 100 000 Kč
          dan = 15 000 Kč
          sazbaSmlouvy = 15
    ostatni.skupinyDerivatu.a.vymezeni = "Obchody s podkladem X"
    ostatni.skupinyDerivatu.a.prijmy = 120 000 Kč
    ostatni.skupinyDerivatu.a.vydaje = 20 000 Kč
    ostatni.skupinyDerivatu.b.vymezeni = "Obchody s podkladem Y"
    ostatni.skupinyDerivatu.b.prijmy = 60 000 Kč
    ostatni.skupinyDerivatu.b.vydaje = 100 000 Kč
    volbaVykladu.seskupeni = "derivatives.grouping.joint" zdroj "Pro porovnání"
```

Uložená volba slouží pro samostatný výpočet. Pro porovnání ji můžete vynechat. V obou případech
příkaz `vyklady` spočítá obě hypotézy. Účel `dan` označuje daň po bonusu. Roční mzda v této ukázce
nestačí na porovnání odvodů včetně pojistného zaměstnance.

<!-- overit -->
```bash
./berne spocitej examples/scenare/vyklady.md --ucel dan --striktni
./berne vyklady examples/scenare/vyklady.md --ucel dan --striktni --obe-korekce
./berne zprava examples/scenare/vyklady.md --vyklady --ucel dan --obe-korekce --html
```

| Způsob omezení výdajů | Příspěvek k § 10 | Neuplatněné výdaje | Daň bez korekcí | Daň s korekcemi |
| --- | ---: | ---: | ---: | ---: |
| Společně | 60 000 Kč | 0 Kč | 66 510 Kč | 66 512 Kč |
| Odděleně | 100 000 Kč | 40 000 Kč | 72 510 Kč | 72 516 Kč |

Rozdíl v dani činí bez korekcí 6 000 Kč. Po zaokrouhlení koeficientu zahraničního zápočtu podle
formuláře činí 6 004 Kč. Porovnání neřeší, [která plnění patří do stejného druhu](../../doc/otazky.md#17-deriváty-v--10).
