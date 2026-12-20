# Výplata staršího zisku v roce 2026

Cílem je dostat na osobní účet přibližně 300 000 Kč čistého navíc oproti stavu bez
rozdělení zisku. Příjemce je český daňový rezident a drží podíly přímo ve třech
českých s.r.o. K původním návrhům výplaty z jedné firmy přibyla společná výplata
z B a C. Mzdy z A a B se nemění a do tohoto srovnání nevstupují.

## Porovnání čtyř návrhů s výchozím stavem

**Jen A, Jen B a B + C vycházejí pro můj cíl stejně.** Každá z těchto možností
přinese 306 000 Kč čistého navíc, tedy o 6 000 Kč víc než orientační cíl.
U samotné C chybí 45 000 Kč. Všechny částky v tabulce jsou v Kč.

| Varianta | Všem hrubého | Můj hrubý podíl | Moje srážka 15 % | Mně čistého | Ostatním hrubého | Zbude ze staršího zisku u plátců |
|---|---:|---:|---:|---:|---:|---:|
| Bez výplaty | 0 | 0 | 0 | 0 | 0 | — |
| Jen A | 1 200 000 | 360 000 | 54 000 | **306 000** | 840 000 | 200 000 |
| Jen B | 720 000 | 360 000 | 54 000 | **306 000** | 360 000 | 80 000 |
| Jen C | 300 000 | 300 000 | 45 000 | **255 000** | 0 | 10 000 |
| B + C | 420 000 | 360 000 | 54 000 | **306 000** | 60 000 | B 680 000 a C 10 000 |

### Jak vychází B + C

- **A** nic nevyplatí a ponechá si celý starší zisk 1 400 000 Kč.
- **B** rozdělí 120 000 Kč. Mých 50 % je 60 000 Kč hrubého. Po srážce 9 000 Kč
  dostanu **51 000 Kč**. Ostatním připadne 60 000 Kč hrubého.
- **C** rozdělí 300 000 Kč. Mám nárok na 100 % této částky. Po srážce 45 000 Kč
  dostanu **255 000 Kč**.

Pokud má při stejném osobním příjmu zůstat ve firmách dohromady co nejvíc
staršího zisku, vychází z návrhů nejlépe **B + C**. Firmy rozdělí o 300 000 Kč
méně než při výplatě jen z B a o 780 000 Kč méně než při výplatě jen z A.
Celý rozdíl připadá na hrubé podíly ostatních. Moje srážka je vždy 54 000 Kč.

Pokud má v C zůstat všech 310 000 Kč, stejný osobní příjem zajistí Jen A i Jen B.
Z těchto dvou návrhů rozdělí B o 480 000 Kč méně. Pokud má zůstat nedotčený
i starší zisk B ve výši 800 000 Kč, připadá v úvahu Jen A.

Návrhy se vejdou do staršího zisku podle účetní. Jeho zůstatek sám o sobě
neříká, kolik hotovosti má firma na účtu. Před převodem ověřit přípustnost
a schválení rozdělení, dostupné peníze a termín připsání do konce roku 2026.

## Podklady a návrhy

Procenta určují můj podíl na rozdělovaném zisku. Údaj o podílu na kapitálu nemáme.
Účetní uvedla dostupný starší zisk. Každý návrh uvádí hrubou částku pro všechny
společníky dané firmy. Zatím žádná firma zisk nerozděluje.

```dane
verze 1
rok 2026

osoba ja "Já"

firma a "Firma A"
    ucast.ja.podilNaZisku = 30 % zdroj "Společník"
    starsiZisk = 1 400 000 Kč zdroj "Účetní podle sdělení společníka"

firma b "Firma B"
    ucast.ja.podilNaZisku = 50 % zdroj "Společník"
    starsiZisk = 800 000 Kč zdroj "Účetní podle sdělení společníka"

firma c "Firma C"
    ucast.ja.podilNaZisku = 100 % zdroj "Společník"
    starsiZisk = 310 000 Kč zdroj "Účetní podle sdělení společníka"

varianta "Bez výplaty"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Jen A" z "Bez výplaty"
    a.vyplataZisku = 1 200 000 Kč zdroj "Návrh společníka"

varianta "Jen B" z "Bez výplaty"
    b.vyplataZisku = 720 000 Kč zdroj "Návrh společníka"

varianta "Jen C" z "Bez výplaty"
    c.vyplataZisku = 300 000 Kč zdroj "Návrh společníka"

varianta "B + C" z "Bez výplaty"
    b.vyplataZisku = 120 000 Kč zdroj "Společný návrh pro B a C podle společníka"
    c.vyplataZisku = 300 000 Kč zdroj "Společný návrh pro B a C podle společníka"
```

## Na leden 2027 – odkup zahraničního ETF

Podle mého upřesnění byla dříve neurčená platba přijatá na osobní účet v roce 2026
odkupem ETF. Výpis bude k dispozici v lednu 2027. Částka a daňové posouzení
zatím chybějí. Odkup zůstává mimo výpočet českých podílů a není vedený jako
dividenda. Plán nevyčísluje celoroční osobní příjem, daň z příjmů ani doplatek.

- Z výpisu doplnit jen relevantní anonymizované řádky s označením ETF, počtem
  odkoupených kusů, datem odkupu a připsání peněz, hrubou částkou, měnou,
  poplatky, případnou zahraniční srážkou a čistou platbou.
- Ke konkrétním odkoupeným kusům přiřadit data a způsob nabytí, pořizovací ceny
  a související poplatky. U cizích měn doložit metodu přepočtu, kurzy a jejich jednotky.
- Ověřit, zda lze odkup posoudit jako prodej cenných papírů a zda jej model pokrývá.
  Pro posouzení osvobození ověřit dobu držby a úhrn hrubých příjmů z prodejů
  cenných papírů za rok 2026 u všech brokerů. Při zahraniční srážce prověřit
  také stát zdroje, smluvní režim, nárok na zápočet a jeho limit.

## Opakování výpočtu českých výplat

```sh
./cz-tax run plan.md --subjekt ja --ucel vyplaty --strict
```
