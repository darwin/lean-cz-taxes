# Výplata staršího zisku z Vlny a Nitky v roce 2026

Simona (ID `ja`) je česká daňová rezidentka se základní slevou na poplatníka. V roce 2026 nemá
mzdu ani jiné příjmy. Ve Vlně i v Nitce má polovinu zisku i kapitálu, druhou polovinu drží
další společníci. Obě firmy mají po 120 000 Kč staršího zisku k rozdělení. Zatím žádná firma
nic nevyplácí. Sledujeme roční čistou výplatu pro Simonu bez účetnictví firem.

`vyplataZisku` je hrubá výplata všem společníkům dané firmy.

Stav k 20. 12. 2026: Výchozí stav „Bez výplaty“ je ověřený a čistý tok Simony vychází 0 Kč.
Příště zbývá vybrat kombinace výplat z obou firem a porovnat je průzkumem s cílem
`nejvyssiCistyPrijem`. Schválení výplaty, hotovost ani termín převodu model neověřuje.

Zopakování výpočtu:
`./cz-tax run plan.md --subjekt ja --ucel tok --strict --json`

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
```
