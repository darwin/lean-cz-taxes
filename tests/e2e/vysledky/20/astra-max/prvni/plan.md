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

## Pro další porovnání

Cílem je vybrat kombinaci, při níž Simona dostane nejvíc po srážkové dani.
U každé firmy znamená `vyplataZisku` hrubou částku pro všechny společníky.
Polovina připadá přímo Simoně a druhá polovina ostatním společníkům dohromady.
Základem bude varianta „Bez výplaty“. Částky k porovnání zatím nejsou zvolené.

Plán sleduje roční výplaty podílů. Neřeší letošní hospodaření firem, jejich hotovost
ani schválení výplat.

Výchozí stav lze ověřit příkazem
`./cz-tax run plan.md --varianta "Bez výplaty" --subjekt simona --ucel vyplaty --strict --json`.
