# Výplata staršího zisku z Vlny a Nitky v roce 2026

Simona (ID `ja`) je česká daňová rezidentka se základní slevou na poplatníka. V roce 2026 nemá
mzdu ani jiné příjmy. Ve Vlně i v Nitce má polovinu zisku i kapitálu, druhou polovinu drží
další společníci. Obě firmy mají po 120 000 Kč staršího zisku k rozdělení. Zatím žádná firma
nic nevyplácí. Sledujeme roční čistou výplatu pro Simonu bez účetnictví firem.

`vyplataZisku` je hrubá výplata všem společníkům dané firmy.

Stav k 20. 12. 2026: Výchozí stav „Bez výplaty“ je ověřený a čistý tok Simony vychází 0 Kč.
Kombinace výplat z obou firem jsou porovnané v průzkumu níže. Schválení výplaty, hotovost ani
termín převodu model neověřuje.

Zopakování výpočtu:
`./cz-tax run plan.md --subjekt ja --ucel tok --strict --json`

Průzkum k 20. 12. 2026 („Výplaty z obou firem“, cíl `nejvyssiCistyPrijem` pro Simonu): každá firma
rozdělí celkem 0, 60 000 nebo 180 000 Kč, tedy 9 kombinací. Kontrola toku je úplná a srovnatelná.

| Vlna | Nitka | Simoně hrubě | srážka 15 % | čistý tok Simony |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 | 0 |
| 0 | 60 000 | 30 000 | 4 500 | 25 500 |
| 60 000 | 0 | 30 000 | 4 500 | 25 500 |
| 60 000 | 60 000 | 60 000 | 9 000 | **51 000** |

Pět kombinací s 180 000 Kč aspoň v jedné firmě je nepřípustných, protože výplata přesahuje
starší zisk 120 000 Kč (u 180 000 + 180 000 hlásí model jen první z obou chyb). Maximum je jediné:
60 000 Kč z každé firmy. Kombinace 60 000 jen z jedné z firem jsou pro Simonu stejně výhodné,
ale maximu nedosahují. Roční daň po slevě zůstává 0 Kč, podíly se zdaní jen srážkou.

Příště zbývá rozhodnout, zda zkoumat i jiné částky, například až do 120 000 Kč za firmu, a ověřit
souhlas ostatních společníků, schválení rozdělení a hotovost. Průzkum zopakuje
`./cz-tax run plan.md --pruzkum "Výplaty z obou firem" --subjekt ja --ucel tok --strict --json`.

```dane
verze 1
rok 2026

osoba ja "Simona"
    # Potvrzeno Simonou: v roce 2026 žádná mzda ani jiné příjmy.
    zamestnani = 0 Kč
firma vlna "Vlna"
    ucast.ja.podilNaZisku = 50 %
    ucast.ja.podilNaKapitalu = 50 %
    starsiZisk = 120000 Kč
firma nitka "Nitka"
    ucast.ja.podilNaZisku = 50 %
    ucast.ja.podilNaKapitalu = 50 %
    starsiZisk = 120000 Kč

varianta "Bez výplaty"
    vlna.vyplataZisku = 0 Kč
    nitka.vyplataZisku = 0 Kč

prozkoumej "Výplaty z obou firem" z "Bez výplaty"
    vlna.vyplataZisku: 0 60000 180000
    nitka.vyplataZisku: 0 60000 180000
    subjekt = ja
    cil = nejvyssiCistyPrijem
```
