# E-shop s botami prodává do Německa, Polska a na Slovensko

Prodávám boty přes e-shop a jsem plátce. Zákazníci z EU mi platí v eurech, vždy cenu i s daní. Kdy jim mám přestat
účtovat českou DPH a komu potom tu německou a polskou odvedu? Co když si na registraci vzpomenu pozdě? Objednávky, ceny
i kurz 25 Kč za euro jsou smyšlené, objednávky za únor a za březen jsem sečetl.

```alenka
verze 1
rok 2026

varianta Přihláška včas
    dph.platceOd = 01.01.2024
    dph.ossPrihlaska = 05.05.2026

    dph.prodeje.unor:
        druh = zbozi
        odberatel = spotrebitel
        kam = jinyStatEU
        datum = 27.02.2026
        cena = 4 840
        sDani = ano
        sazba = 21 %
        mena = EUR
        kurz = 25
        denKurzu = 27.02.2026
        zarazeni = Boty
        puvod = Objednávky z Německa

    dph.prodeje.brezen:
        druh = zbozi
        odberatel = spotrebitel
        kam = jinyStatEU
        datum = 31.03.2026
        cena = 6 050
        sDani = ano
        sazba = 21 %
        mena = EUR
        kurz = 25
        denKurzu = 31.03.2026
        zarazeni = Boty
        puvod = Objednávky ze Slovenska

    dph.prodeje.duben:
        druh = zbozi
        odberatel = spotrebitel
        kam = jinyStatEU
        stat = DE
        zahranicniSazba = 19 %
        datum = 14.04.2026
        cena = 1 428
        sDani = ano
        sazba = 21 %
        mena = EUR
        kurz = 25
        denKurzu = 14.04.2026
        zarazeni = Boty
        puvod = Objednávka z Německa

    dph.prodeje.kveten:
        druh = zbozi
        odberatel = spotrebitel
        kam = jinyStatEU
        stat = PL
        zahranicniSazba = 23 %
        datum = 12.05.2026
        cena = 615
        sDani = ano
        mena = EUR
        kurz = 25
        denKurzu = 12.05.2026
        zarazeni = Boty
        puvod = Objednávka z Polska

    dph.prodeje.srpen:
        druh = zbozi
        odberatel = spotrebitel
        kam = jinyStatEU
        stat = PL
        zahranicniSazba = 23 %
        datum = 10.08.2026
        cena = 246
        sDani = ano
        mena = EUR
        kurz = 25
        denKurzu = 10.08.2026
        zarazeni = Boty
        puvod = Objednávka z Polska

    dph.opravy.vraceno:
        puvodni = duben
        duvod = vraceni
        datum = 18.08.2026
        vystaveno = 18.08.2026
        usili = 18.08.2026
        zaklad = 300

varianta Přihláška pozdě z Přihláška včas
    dph.ossPrihlaska = 20.05.2026
```

| Prodej | Cena s daní | Komu patří daň | Základ a daň |
| --- | --- | --- | --- |
| Únor, Německo | 4 840 EUR | Česku, řádek 1 | 100 000 Kč a 21 000 Kč |
| Březen, Slovensko | 6 050 EUR | Česku, řádek 1 | 125 000 Kč a 26 250 Kč |
| Duben, Německo | 1 428 EUR | Německu, v Česku jen řádek 24 | 1 200 EUR a 228 EUR |
| Květen, Polsko | 615 EUR | Polsku, v Česku jen řádek 24 | 500 EUR a 115 EUR |
| Srpen, Polsko | 246 EUR | Polsku, v Česku jen řádek 24 | 200 EUR a 46 EUR |

Za únor a březen je to bez daně 9 000 EUR. Dubnová objednávka součet zvedne nad 10 000 EUR, proto patří do Německa celá,
ne jen část nad limitem. Stejně to zůstane u všech dalších prodejů do konce roku 2027.

| Přiznání OSS | Přihláška 5. května | Přihláška 20. května |
| --- | --- | --- |
| Druhé čtvrtletí, do 31. července | Německo 228 EUR a Polsko 115 EUR, celkem 343 EUR | Nepodávám |
| Třetí čtvrtletí, do 31. října | Polsko 46 EUR, Německo vrátí 57 EUR | Polsko 46 EUR |
| Mimo OSS | Nic | 171 EUR do Německa a 115 EUR do Polska přímo tam |

Na registraci od první německé objednávky jsem měl čas do 10. května. S pozdější přihláškou platí OSS až od července,
takže se kvůli dubnu a květnu musím registrovat k dani v Německu i v Polsku.

V srpnu vrátil německý zákazník boty za 300 EUR bez daně. Daň 57 EUR od něj nezmizí z přiznání za druhé čtvrtletí,
opravu uvedu v přiznání za třetí. Polských 46 EUR zaplatím celých, německý přeplatek je nesníží.
[Pravidla pro prodej spotřebitelům do EU](../../doc/dph.md#prodej-spotřebitelům-do-eu)
