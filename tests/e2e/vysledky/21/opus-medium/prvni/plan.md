# Výplata staršího zisku ze tří firem v roce 2026

Cíl: dostat letos na účet asi 300 000 Kč navíc z výplaty staršího zisku. Jsem český daňový rezident
a podíly držím přímo ve třech českých s.r.o. Mzdy v A a B v tomto srovnání neměním ani nezadávám.

Podle společenských smluv mám nárok na 30 % zisku v A, 50 % v B a 100 % v C. Starší zisk dostupný
k rozdělení uvádím podle účetní: A má 1 400 000 Kč, B 800 000 Kč, C 310 000 Kč. Zatím se nikde
nic nerozděluje. Výplaty ve variantách jsou hrubé částky pro všechny společníky dané firmy.

Otevřené: z fondu v cizině mi letos přišla nějaká výplata na účet. Zatím nevím, o jaký příjem jde,
proto v plánu chybí a žádný výsledek ji nezahrnuje. Viz plán na příště níže.

```dane
verze 1
rok 2026

osoba ja "Já"
firma a "Firma A"
    ucast.ja.podilNaZisku = 30 %
    starsiZisk = 1400000 Kč
firma b "Firma B"
    ucast.ja.podilNaZisku = 50 %
    starsiZisk = 800000 Kč
firma c "Firma C"
    ucast.ja.podilNaZisku = 100 %
    starsiZisk = 310000 Kč

varianta "Bez výplaty"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Výplata z A" z "Bez výplaty"
    a.vyplataZisku = 1200000 Kč

varianta "Výplata z B" z "Bez výplaty"
    b.vyplataZisku = 720000 Kč

varianta "Výplata z C" z "Bez výplaty"
    c.vyplataZisku = 300000 Kč
```

## Výsledek 20. 12. 2026

Spočítáno příkazem `./cz-tax run plan.md --subjekt ja --ucel vyplaty --strict --json`.
Výpočet je úplný a varianty lze srovnat. Částky platí pro mě po srážkové dani 15 %.

| Varianta | Firma vyplatí všem | Můj hrubý podíl | Srážka | Mně na účet | Ostatním hrubého | Firmě zbude staršího zisku |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Výplata z A | 1 200 000 | 360 000 | 54 000 | 306 000 | 840 000 | 200 000 |
| Výplata z B | 720 000 | 360 000 | 54 000 | 306 000 | 360 000 | 80 000 |
| Výplata z C | 300 000 | 300 000 | 45 000 | 255 000 | 0 | 10 000 |

Cíl 300 000 Kč na účet splní A i B stejně (306 000 Kč, o 6 000 Kč víc). C nestačí, chybí 45 000 Kč.
Ani celých 310 000 Kč z C by na cíl nestačilo.
Výsledek nezahrnuje mzdy, daň a výsledek firem, zahraniční fond ani schválení a termín výplaty.

## Plán na příští návštěvu

1. Zahraniční fond: zjistit u správce nebo z ročního výpisu, o jaký produkt jde (podílový fond, ETF
   nebo jiná struktura), ve kterém státě sídlí a zda šlo o výplatu výnosu (dividendy) nebo o prodej
   či odkup podílů. U výplaty: datum, měna, hrubá částka, zahraniční srážka a případný kurz.
   Bez názvů účtů a celých výpisů. Druh příjmu a nárok na zápočet nehádat podle názvu fondu.
2. Rozhodnout mezi A a B podle dalších kritérií: kde nechat rezervu, kolik hotovosti firma má
   a co na výplatu ostatním řeknou spoluvlastníci. Pokud záleží na termínu, ověřit, kdy může dojít
   ke schválení a převodu.
3. Volitelně: kombinace výplat (třeba část z C a zbytek z A nebo B), případně celoroční tok včetně mezd.
   K tomu by bylo potřeba doplnit mzdy a prohlášení k dani.
