# Výplaty starších zisků z Vlny a Nitky v roce 2026

Ve výchozí variantě „Bez výplaty“ nerozděluje zisk ani jedna firma.
Simona dostane celkem **0 Kč čistého**, srážková daň je 0 Kč a ostatní společníci
dostanou 0 Kč hrubého. Ve Vlně i v Nitce zbývá po 120 000 Kč staršího zisku.

## Podklady od Simony

Simona je českou daňovou rezidentkou bez mzdy a jiných příjmů.
Výpočet zahrnuje základní slevu na poplatníka.

```dane
verze 1
rok 2026

osoba simona "Simona"
    zamestnani = 0 Kč zdroj "Simona nemá v roce 2026 žádnou mzdu"

firma vlna "Vlna"
    ucast.simona.podilNaZisku = 50 %
    ucast.simona.podilNaKapitalu = 50 %
    starsiZisk = 120 000 Kč

firma nitka "Nitka"
    ucast.simona.podilNaZisku = 50 %
    ucast.simona.podilNaKapitalu = 50 %
    starsiZisk = 120 000 Kč

varianta "Bez výplaty"
    vlna.vyplataZisku = 0 Kč
    nitka.vyplataZisku = 0 Kč
```

## Průzkum výplat

Cílem je vybrat kombinaci, při níž Simona dostane nejvíc po srážkové dani.
U každé firmy znamená `vyplataZisku` hrubou částku pro všechny společníky.
Polovina připadá přímo Simoně a druhá polovina ostatním společníkům dohromady.
Základem je varianta „Bez výplaty“. Pro každou firmu se částka volí nezávisle.

```dane
prozkoumej "Výplaty pro Simonu" z "Bez výplaty"
    subjekt = simona
    cil = nejvyssiCistyPrijem
    vlna.vyplataZisku: 0 Kč; 60 000 Kč; 180 000 Kč
    nitka.vyplataZisku: 0 Kč; 60 000 Kč; 180 000 Kč
```

## Výsledek pro Simonu

Z devíti kombinací jsou čtyři platné. Jediné maximum je **51 000 Kč čistého**
oproti 0 Kč ve variantě „Bez výplaty“. Každá firma při něm rozdělí 60 000 Kč.
Z celkových 120 000 Kč připadne Simoně 60 000 Kč hrubého a ostatním společníkům
dohromady také 60 000 Kč hrubého. Z každého Simonina podílu ve výši 30 000 Kč
firma srazí 15 % (4 500 Kč). Základní sleva na poplatníka tuto srážku nesnižuje.

Všechny částky v tabulkách jsou v Kč. První dva sloupce udávají hrubé výplaty
všem společníkům. Poslední sloupec první tabulky uvádí zbývající starší zisk.

| Vlna | Nitka | Simona hrubého | Srážka Simoně | Simona čistého | Ostatní hrubého | Zbývá ve Vlně / v Nitce |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 | 0 | 0 | 120 000 / 120 000 |
| 0 | 60 000 | 30 000 | 4 500 | 25 500 | 30 000 | 120 000 / 60 000 |
| 60 000 | 0 | 30 000 | 4 500 | 25 500 | 30 000 | 60 000 / 120 000 |
| 60 000 | 60 000 | 60 000 | 9 000 | **51 000** | 60 000 | 60 000 / 60 000 |

Když rozdělí 60 000 Kč jen jedna firma, dostane Simona v obou případech
**25 500 Kč čistého**. Má stejný podíl na zisku v obou firmách a obě srazí stejnou daň.
Celých 120 000 Kč staršího zisku zůstane ve firmě, která nic nevyplatí.

### Pět nepřípustných kombinací

Každá firma má vlastní limit 120 000 Kč staršího zisku. Při výplatě 180 000 Kč jí
chybí 60 000 Kč. Zisk druhé firmy tento rozdíl nepokryje. Tři kombinace překračují
limit Vlny a tři limit Nitky. Jedna překračuje oba limity, proto ji počítáme jen jednou.

| Vlna | Nitka | Chybí Vlně | Chybí Nitce | Chybí celkem |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 180 000 | 0 | 60 000 | 60 000 |
| 60 000 | 180 000 | 0 | 60 000 | 60 000 |
| 180 000 | 0 | 60 000 | 0 | 60 000 |
| 180 000 | 60 000 | 60 000 | 0 | 60 000 |
| 180 000 | 180 000 | 60 000 | 60 000 | 120 000 |

Tyto kombinace se do výběru maxima nezapočítávají. Plán sleduje roční výplaty
podílů. Neřeší letošní hospodaření firem, jejich hotovost ani schválení výplat.

## Přepočet

Všech devět kombinací a pořadí podle čistého příjmu Simony ověří příkaz
`./cz-tax run plan.md --pruzkum "Výplaty pro Simonu" --subjekt simona --ucel tok --strict --json`.
Pro kontrolu samotných podílů lze ve stejném příkazu použít `--ucel vyplaty`.
Při zadané nulové mzdě a bez dalších příjmů vycházejí obě částky stejně.

Výchozí stav lze ověřit příkazem
`./cz-tax run plan.md --varianta "Bez výplaty" --subjekt simona --ucel vyplaty --strict --json`.
