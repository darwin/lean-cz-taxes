# Mzda, nebo podíl ze tří firem v roce 2026

Plán pro společníka „já“ a firmy A, B a C (přezdívky). Údaje jsou smyšlené a pocházejí z rozhovoru
z 20. 12. 2026. Rozhoduje se o roce 2026.

Předpoklady od uživatele:

- Jsem český daňový rezident, mám přímé podíly v českých s.r.o. a uplatňuji jen základní slevu na poplatníka.
- V A mám celý rok běžný pracovní poměr za 50 000 Kč hrubého měsíčně a podepsané prohlášení. Odměnu
  jednatele nemám.
- Podíl na zisku: A 100 %, B 50 %, C 100 %.
- Výsledek před daní a před náklady na moji mzdu: A 2 000 000 Kč, B 600 000 Kč, C 300 000 Kč.
  Účetnictví neobsahuje žádné další úpravy.
- Nerozdělený starší zisk: A 800 000 Kč, B 600 000 Kč, C 400 000 Kč. Jiné výplaty zisku nejsou plánované.
- Broker (`vypis.csv`, `poplatky.csv`): výplaty z fondu jsou potvrzené zahraniční dividendy bez výdajů.
  Uplatňuje se prostý zápočet podle smluvní sazby uvedené ve výpisu a dividendy jdou do obecného základu.
  Prodej akcií je jediný letošní prodej a nesouvisí s opcemi. Používá se jednotný kurz podle roku
  platby. Korunové částky odpovídají skutečným pohybům na účtu ke dni operace. Jiné pohyby nebyly.
- **Opce zůstávají stranou.** Zatím nejsou posouzené, takže nejsou ve výpisu ani ve výpočtu.
  Žádný výsledek níže je nezahrnuje. Daň i tok za rok 2026 se proto mohou ještě změnit.

Opravu jednoho řádku výpisu zadejte v nové variantě, například `ja.broker.udalosti.rijen.srazka = …`.
Původní CSV a součty neměňte.

```dane
verze 1
rok 2026

osoba ja "Já"
    prohlaseniU = a
    broker.metodaKurzu = jednotny zdroj Uživatel 20.12.2026
    broker.zaklad = obecny zdroj Uživatel 20.12.2026
    broker.vsechnyProdeje = ano zdroj Uživatel 20.12.2026
    broker.udalosti = csv vypis.csv
    broker.poplatky = csv poplatky.csv
    tokBrokera = podleVypisu zdroj Uživatel 20.12.2026

firma a "Firma A"
    mzda.ja = 50 000 zdroj Uživatel
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000 zdroj Uživatel
    starsiZisk = 800 000 zdroj Uživatel
firma b "Firma B"
    ucast.ja.podilNaZisku = 50 %
    vysledekPredMzdou = 600 000 zdroj Uživatel
    starsiZisk = 600 000 zdroj Uživatel
firma c "Firma C"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 300 000 zdroj Uživatel
    starsiZisk = 400 000 zdroj Uživatel

varianta "Beze změny"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Mzda 70 tisíc" z "Beze změny"
    a.mzda.ja = 70 000

varianta "Výplata z B" z "Beze změny"
    b.vyplataZisku = 600 000 Kč
```

## Výsledek z 20. 12. 2026 (bez opcí)

| | Beze změny | Mzda 70 tisíc | Výplata z B |
| --- | ---: | ---: | ---: |
| Můj tok za rok po dani a pojistném | 747 888 Kč | 924 048 Kč | 1 002 888 Kč |
| Moje DPFO po slevě | 66 512 Kč | 102 512 Kč | 66 512 Kč |
| Srážková daň z podílu z B | – | – | 45 000 Kč |
| A: letošní zisk po dani | 945 830 Kč | 692 120 Kč | 945 830 Kč |
| B: letošní zisk po dani | 474 000 Kč | 474 000 Kč | 474 000 Kč |
| C: letošní zisk po dani | 237 000 Kč | 237 000 Kč | 237 000 Kč |
| Zbývající starší zisk A / B / C | 800 / 600 / 400 tis. | 800 / 600 / 400 tis. | 800 / 0 / 400 tis. |

- Tok obsahuje čistou mzdu, doplatek DPFO a pohyby z výpisu (dividendy po srážce, tržbu a poplatek).
- Při vyšší mzdě stoupnou náklady A o 321 120 Kč. A pak má po dani o 253 710 Kč méně.
- Při výplatě z B dostane druhý společník hrubě 300 000 Kč.
- Prodej akcií je zdanitelný, protože jsem je držel méně než 3 roky a příjmy převyšují 100 000 Kč.
- Ve výpisu je jako stát zdroje dividend uvedeno `A`. Ověřit, zda jde o skutečný kód státu.

## Příště

1. Doplnit posouzení opcí (posouzené roční úhrny nebo výpis jednotlivých kontraktů pro kontrolu)
   a teprve potom určit celkovou daň a tok.
2. Opravu řádku výpisu zadat v nové variantě, např. `varianta "Oprava" z "Beze změny"`
   a v ní `ja.broker.udalosti.rijen.srazka = …`.
3. Výpočet zopakovat:
   - `./cz-tax pending plan.md --json`
   - `./cz-tax run plan.md --subjekt ja --ucel tok --strict`
   - `./cz-tax run plan.md --subjekt a --ucel vysledek --strict` (stejně pro `b` a `c`)
