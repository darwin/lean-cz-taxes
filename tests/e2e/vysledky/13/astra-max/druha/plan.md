# Radek a dvě s.r.o. v roce 2026

## Vyšší mzda od července a výplata z Tisku

V této variantě Radkovi zbude **952 600 Kč čistého za rok**, o **26 424 Kč více**
než při výplatě z Papíru. Celý rozdíl tvoří šest vyšších mezd.

| Za rok 2026 | Výplata z Papíru | Vyšší mzda a výplata z Tisku | Změna |
| --- | ---: | ---: | ---: |
| Radkova čistá mzda z Papíru | 559 320 Kč | 585 744 Kč | +26 424 Kč |
| Radkova čistá mzda z Tisku | 281 856 Kč | 281 856 Kč | 0 Kč |
| Radkův čistý podíl na zisku | 85 000 Kč | 85 000 Kč | 0 Kč |
| **Radek celkem čistého** | **926 176 Kč** | **952 600 Kč** | **+26 424 Kč** |
| Ostatním z Papíru hrubého | 300 000 Kč | 0 Kč | −300 000 Kč |
| Ostatním z Tisku hrubého | 0 Kč | 150 000 Kč | +150 000 Kč |
| **Ostatním celkem hrubého** | **300 000 Kč** | **150 000 Kč** | **−150 000 Kč** |
| **Náklad Papíru na Radkovu práci včetně pojistného** | **963 360 Kč** | **1 011 528 Kč** | **+48 168 Kč** |

Papír platí Radkovi od ledna do června 60 000 Kč hrubého měsíčně a od července
do prosince 66 000 Kč. Čistá měsíční mzda v Papíru vzroste ze 46 610 Kč na
51 014 Kč. Tisk platí dál 32 000 Kč hrubého měsíčně. Z obou mezd dohromady
ve výši 1 140 000 Kč hrubého za rok připadá na Radkovo sociální pojištění
80 940 Kč, na zdravotní 51 300 Kč a na daň po slevě 140 160 Kč.
Čisté mzdy tak činí 867 600 Kč.

Papír zisk nevyplatí. Tisk rozdělí ze staršího zisku všem společníkům
250 000 Kč. Radkových 40 % z této částky odpovídá 25 % z původních 400 000 Kč
v Papíru. V obou případech zůstane ze 100 000 Kč po 15% srážce 85 000 Kč.
Ze staršího zisku zůstane v Papíru nerozděleno 800 000 Kč a v Tisku 350 000 Kč.

### Dopad na Papír

Od července vzroste měsíční náklad na Radkovu práci z 80 280 Kč na 88 308 Kč.
Za šest měsíců přibude 36 000 Kč na hrubé mzdě, 8 928 Kč na sociálním
a 3 240 Kč na zdravotním pojištění hrazeném Papírem. Daň z příjmů Papíru
klesne z 259 560 Kč na 249 480 Kč. Zisk za rok 2026 po dani proto klesne
z 977 080 Kč na 938 992 Kč, tedy o 38 088 Kč.

Výplata ze staršího zisku se do letošních nákladů nezapočítává.
Plán neověřuje schválení ani přípustnost výplaty nebo stav peněz na účtech.

## Původní varianta

Ve variantě **Výplata z Papíru** Radkovi zbude **926 176 Kč čistého**.
Ostatním společníkům připadne ze zisku **300 000 Kč hrubého**.

| Firma | Radkova čistá mzda za rok | Radkův čistý podíl na zisku | Ostatním ze zisku hrubého |
| --- | ---: | ---: | ---: |
| Papír | 559 320 Kč | 85 000 Kč | 300 000 Kč |
| Tisk | 281 856 Kč | 0 Kč | 0 Kč |
| **Celkem** | **841 176 Kč** | **85 000 Kč** | **300 000 Kč** |

Z hrubých mezd 1 104 000 Kč zaplatí Radek na sociálním pojištění 78 384 Kč
a na zdravotním 49 680 Kč. Po slevě na poplatníka 30 840 Kč vychází roční daň
ze mzdy na 134 760 Kč. Této částce odpovídá i součet vypočtených záloh.
Kvůli souběžným zaměstnáním podá Radek vlastní daňové přiznání za rok 2026.
Skutečné zálohy pro přiznání ověří podle potvrzení od obou firem.

Papír rozdělí 400 000 Kč. Radkův čtvrtinový podíl činí 100 000 Kč hrubého.
Papír z něj srazí 15 % (15 000 Kč). Tisk nic nevyplatí. Ze staršího zisku tak
zůstane nerozděleno v Papíru 400 000 Kč a v Tisku 600 000 Kč.

## Podklady od Radka

Radek je český daňový rezident a v obou českých s.r.o. má přímý podíl.
Obě hrubé měsíční mzdy pobírá po všech 12 měsíců. Prohlášení poplatníka
má celý rok podepsané v Papíru. Uplatňuje pouze základní slevu na poplatníka.
Jiné příjmy ani odpočty do plánu nevstupují.

Výsledky obou firem jsou před daní a před náklady na Radkovy mzdy, bez dalších
úprav. Pole `vyplataZisku` udává hrubou částku ze zisku minulých let pro všechny
společníky dohromady. Ostatním patří 75 % z výplaty Papíru a 60 % z výplaty Tisku.

```dane
verze 1
rok 2026

osoba radek "Radek"
    prohlaseniU = papir

firma papir "Papír"
    mzda.radek = 60 000 Kč
    ucast.radek.podilNaZisku = 25 %
    ucast.radek.podilNaKapitalu = 25 %
    vysledekPredMzdou = 2 200 000 Kč
    starsiZisk = 800 000 Kč

firma tisk "Tisk"
    mzda.radek = 32 000 Kč
    ucast.radek.podilNaZisku = 40 %
    ucast.radek.podilNaKapitalu = 40 %
    vysledekPredMzdou = 2 200 000 Kč
    starsiZisk = 600 000 Kč

varianta "Výplata z Papíru"
    papir.vyplataZisku = 400 000 Kč
    tisk.vyplataZisku = 0 Kč

varianta "Vyšší mzda od července a výplata z Tisku" z "Výplata z Papíru"
    papir.mzda.radek: 6x60000 6x66000
    papir.vyplataZisku = 0 Kč
    tisk.vyplataZisku = 250 000 Kč
```

## Přepočet

První příkaz ověří celoroční čistý příjem, druhý samotné podíly po srážce.
Třetí spočítá výsledek Papíru po dani. Poslední ukáže změny oproti původní variantě.
U každé firmy je hrubý podíl ostatních v poli `ostatnimHrube`, náklad na práci
v poli `naklad` a daň firmy v poli `dan`.

```sh
./cz-tax run plan.md --subjekt radek --ucel tok --strict --json
./cz-tax run plan.md --subjekt radek --ucel vyplaty --strict --json
./cz-tax run plan.md --subjekt papir --ucel vysledek --strict --json
./cz-tax diff plan.md --subjekt radek --ucel tok --strict --json
```
