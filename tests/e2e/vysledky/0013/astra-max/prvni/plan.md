# Radek a dvě s.r.o. v roce 2026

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
```

## Přepočet

První příkaz ověří celoroční čistý příjem, druhý samotné podíly po srážce.
Hrubý podíl ostatních uvádí výstup u každé firmy v poli `ostatnimHrube`.

```sh
./cz-tax run plan.md --subjekt radek --ucel tok --strict --json
./cz-tax run plan.md --subjekt radek --ucel vyplaty --strict --json
```
