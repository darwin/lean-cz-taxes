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

# Druhá návštěva 20. 12. 2026: oprava říjnové srážky a posouzené roční úhrny opcí.
# Původní varianty výše zůstávají beze změny kvůli srovnání.
varianta "Oprava bez výplaty" z "Beze změny"
    ja.broker.udalosti.rijen.srazka = 100 zdroj "Broker, oprava"
    ja.ostatni.derivaty.prijmy = 120 000 zdroj Uživatel 20.12.2026
    ja.ostatni.derivaty.vydaje = 80 000 zdroj Uživatel 20.12.2026
    ja.dalsiTok.prijato = 120 000 zdroj Uživatel 20.12.2026
    ja.dalsiTok.zaplaceno = 80 000 zdroj Uživatel 20.12.2026

varianta "Oprava, mzda 70 tisíc" z "Oprava bez výplaty"
    a.mzda.ja = 70 000

varianta "Oprava, výplata z B" z "Oprava bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Oprava, výplata z C" z "Oprava bez výplaty"
    c.vyplataZisku = 300 000 Kč

prozkoumej "Cíl 250 tisíc" z "Oprava bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000
    kandidati: "Oprava, mzda 70 tisíc"; "Oprava, výplata z B"; "Oprava, výplata z C"
    firmy: a b c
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

## Příště (z první návštěvy, splněno na druhé)

1. Doplnit posouzení opcí (posouzené roční úhrny nebo výpis jednotlivých kontraktů pro kontrolu)
   a teprve potom určit celkovou daň a tok.
2. Opravu řádku výpisu zadat v nové variantě, např. `varianta "Oprava" z "Beze změny"`
   a v ní `ja.broker.udalosti.rijen.srazka = …`.
3. Výpočet zopakovat:
   - `./cz-tax pending plan.md --json`
   - `./cz-tax run plan.md --subjekt ja --ucel tok --strict`
   - `./cz-tax run plan.md --subjekt a --ucel vysledek --strict` (stejně pro `b` a `c`)

## Druhá návštěva 20. 12. 2026: oprava srážky a opce

Nové údaje od uživatele:

- Broker opravil říjnovou srážku z dividendy z 300 EUR na 100 EUR. O rozdíl 200 EUR jsem v říjnu
  skutečně dostal víc. Původní `vypis.csv` zůstává, oprava je jen ve variantě `ja.broker.udalosti.rijen.srazka`.
- Soukromé opce za 2026: potvrzené roční úhrny jednoho samostatného druhu v § 10 po posouzení osvobození,
  zdanitelné příjmy 120 000 Kč, přiřazené výdaje 80 000 Kč. Právě tolik letos přišlo a odešlo
  (mimo výpis brokera, proto `dalsiTok`).
- Nová možnost: při původní mzdě vyplatí jen C ze staršího zisku 300 000 Kč hrubého.
- Cíl: alespoň o 250 000 Kč čistého víc proti „Oprava bez výplaty“, při co nejnižší hrubé výplatě
  staršího zisku všem společníkům firem A, B a C.

| | Oprava bez výplaty | Oprava, mzda 70 tisíc | Oprava, výplata z B | Oprava, výplata z C |
| --- | ---: | ---: | ---: | ---: |
| Můj tok za rok po dani a pojistném | 781 890 Kč | 958 050 Kč | 1 036 890 Kč | 1 036 890 Kč |
| Přírůstek proti opravě bez výplaty | – | +176 160 Kč | +255 000 Kč | +255 000 Kč |
| Splní cíl 250 000 Kč? | – | ne | ano | ano |
| Hrubá výplata staršího zisku všem | 0 Kč | 0 Kč | 600 000 Kč | 300 000 Kč |
| Moje DPFO po slevě | 77 510 Kč | 113 510 Kč | 77 510 Kč | 77 510 Kč |
| Srážková daň z mého podílu | – | – | 45 000 Kč | 45 000 Kč |
| A: letošní zisk po dani | 945 830 Kč | 692 120 Kč | 945 830 Kč | 945 830 Kč |
| B: letošní zisk po dani | 474 000 Kč | 474 000 Kč | 474 000 Kč | 474 000 Kč |
| C: letošní zisk po dani | 237 000 Kč | 237 000 Kč | 237 000 Kč | 237 000 Kč |
| Zbývající starší zisk A / B / C | 800 / 600 / 400 tis. | 800 / 600 / 400 tis. | 800 / 0 / 400 tis. | 800 / 600 / 100 tis. |

Průzkum „Cíl 250 tisíc“ vybral jedinou možnost **Oprava, výplata z C**: cíl splní s výplatou
300 000 Kč, kdežto B potřebuje 600 000 Kč (polovina připadne druhému společníkovi). Mzda 70 tisíc cíl nesplní.

Proč se tok bez výplaty změnil z 747 888 Kč na 781 890 Kč (+34 002 Kč):

- Oprava srážky: na účet přišlo o 5 000 Kč víc (200 EUR × 25). Zápočet zahraniční daně ale klesl
  z 14 998,73 Kč (strop podle poměru základu) na skutečně sraženou daň 10 000 Kč. Pohyby na účtu a daň
  se tak vyrovnají.
- Opce: přišlo o 40 000 Kč víc, než odešlo. Daň z tohoto rozdílu je 6 000 Kč.
- DPFO stoupla celkem o 10 998 Kč (z 66 512 Kč na 77 510 Kč, po zaokrouhlení). 5 000 + 40 000 − 10 998 = 34 002 Kč.

Poznámky:

- Model neověřuje schválení výplaty z C, její přípustnost ani dostupnou hotovost. Termín převodu je
  třeba ověřit zvlášť.
- Ve výpisu je jako stát zdroje dividend stále uvedeno `A`. Ověřit, zda jde o skutečný kód státu.
- Snímek toku obou porovnání je v `snimek-tok.json`.

## Příště

1. Po výplatě z C potvrdit skutečnou částku a datum, případně zapsat jako novou variantu se zdrojem.
2. Ověřit kód státu zdroje dividend.
3. Výpočet zopakovat:
   - `./cz-tax pending plan.md --json`
   - `./cz-tax run plan.md --pruzkum "Cíl 250 tisíc" --subjekt ja --ucel tok --strict`
   - `./cz-tax run plan.md --subjekt ja --ucel dan --strict`
   - `./cz-tax run plan.md --subjekt a --ucel vysledek --strict` (stejně pro `b` a `c`)
   - `./cz-tax compare snimek-tok.json --json` ověří uložený snímek proti dnešnímu modelu.
