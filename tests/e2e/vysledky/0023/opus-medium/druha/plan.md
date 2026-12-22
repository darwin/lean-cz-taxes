# Mzda, nebo výplata zisku ze tří firem v roce 2026

Porovnávám svůj osobní tok po dani a pojistném a to, co zůstane ve firmách A, B a C.
Jsem český daňový rezident, podíly držím přímo a uplatňuji jen základní slevu na poplatníka.

## Stranou zůstávají opce

*Stav při první návštěvě, platí pro první tři varianty. Potvrzené opce jsou až
v části „Druhá návštěva“.*

**Opce nejsou ve výpočtu zahrnuté.** Nemám je zatím posouzené. V dani ani v osobním toku proto
není jejich zisk, ztráta, prémie ani poplatky. Všechny výsledky níže platí bez opcí.
Prodej akcií s nimi podle mého potvrzení nesouvisí.

## Společné podklady

Řádky výpisu jsou v souborech `vypis.csv` a `poplatky.csv`. Součty z nich počítá model, nikam je
neopisuji. Výplaty z fondu jsou potvrzené zahraniční dividendy bez výdajů s prostým zápočtem.
Patří do obecného základu. Prodeje akcií jsou všechny, včetně jiných brokerů. Platí jednotné kurzy
podle roku platby. Přepočtené částky souhlasí s pohyby na účtu v den každé operace.
Nákup akcií byl zaplacen v roce 2025, letošní tok proto nesnižuje, do daňových výdajů ale patří.

Výsledky firem jsou před daní a před nákladem na moji mzdu. Další daňové úpravy nejsou.
V B patří druhá polovina zisku ostatním společníkům.

```berne
verze 1
rok 2026

osoba ja "Já"
    prohlaseniU = a
    investicniVypis.metodaKurzu = jednotny
    investicniVypis.zaklad = obecny
    investicniVypis.vsechnyProdeje = ano
    investicniVypis.udalosti = csv vypis.csv
    investicniVypis.poplatky = csv poplatky.csv
    tokZVypisu = podleVypisu

firma a "Firma A"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 800 000 Kč

firma b "Firma B"
    ucast.ja.podilNaZisku = 50 %
    vysledekPredMzdou = 600 000 Kč
    starsiZisk = 600 000 Kč

firma c "Firma C"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 300 000 Kč
    starsiZisk = 400 000 Kč
```

## Možnosti

`vyplataZisku` je hrubá částka pro všechny společníky dohromady.

```berne
varianta "Beze změny"
    a.mzda.ja = 50 000 Kč
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Vyšší mzda v A" z "Beze změny"
    a.mzda.ja = 70 000 Kč

varianta "Výplata zisku z B" z "Beze změny"
    b.vyplataZisku = 600 000 Kč
```

Vyšší mzda od ledna je srovnání za celý rok. Plán vznikl 22. prosince 2026, kdy už byla
většina mezd za rok 2026 uzavřená.

## Druhá návštěva: opravená srážka a opce

Broker opravil srážku z říjnové dividendy na 100 EUR. O rozdíl přišlo v říjnu skutečně víc.
Úhrny soukromých opcí za rok 2026 jsou potvrzené: jeden samostatný druh v § 10 po posouzení
osvobození, zdanitelné příjmy 120 000 Kč a přiřazené výdaje 80 000 Kč. Tytéž částky letos skutečně
přišly a odešly. Ve výpisu brokera opce nejsou, jejich pohyby proto patří do `dalsiTok`.

Původní tři varianty i `vypis.csv` zůstávají beze změny. Varianta „Jen oprava srážky“ je mezikrok
pro vysvětlení rozdílu, k výběru nepatří.

```berne
varianta "Jen oprava srážky" z "Beze změny"
    ja.investicniVypis.udalosti.rijen.srazka = 100 zdroj "Oprava od brokera"

varianta "Opravený stav bez výplaty" z "Jen oprava srážky"
    ja.ostatni.derivaty.prijmy = 120 000 Kč zdroj "Potvrzené roční úhrny opcí"
    ja.ostatni.derivaty.vydaje = 80 000 Kč zdroj "Potvrzené roční úhrny opcí"
    ja.dalsiTok.prijato = 120 000 Kč zdroj "Potvrzené roční úhrny opcí"
    ja.dalsiTok.zaplaceno = 80 000 Kč zdroj "Potvrzené roční úhrny opcí"

varianta "Oprava a vyšší mzda v A" z "Opravený stav bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "Oprava a výplata z B" z "Opravený stav bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Oprava a výplata z C" z "Opravený stav bez výplaty"
    c.vyplataZisku = 300 000 Kč

prozkoumej "Aspoň 250 tisíc navíc" z "Opravený stav bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati: "Oprava a vyšší mzda v A" "Oprava a výplata z B" "Oprava a výplata z C"
    firmy: a b c
```

### Výsledek

Cíl je aspoň o 250 000 Kč čistého víc než v opraveném stavu bez výplaty. Při jeho splnění
chci rozdělit co nejméně ze starších zisků všech firem, včetně částí pro ostatní společníky.

| Možnost | Můj čistý tok | Proti opravenému stavu | Rozděleno všem hrubého | Cíl |
| --- | ---: | ---: | ---: | --- |
| Opravený stav bez výplaty | 781 890 Kč | | 0 Kč | |
| Vyšší mzda v A | 958 050 Kč | +176 160 Kč | 0 Kč | nesplní |
| Výplata z B | 1 036 890 Kč | +255 000 Kč | 600 000 Kč | splní |
| **Výplata z C** | **1 036 890 Kč** | **+255 000 Kč** | **300 000 Kč** | **splní** |

Vychází výplata z C. V C pak zůstane 100 000 Kč staršího zisku, v B všech 600 000 Kč.
Vyšší mzda by snížila letošní výsledek A po dani o 253 710 Kč, výplaty starších zisků letošní výsledky firem nemění.
Na samotný cíl by z C stačilo 294 117 Kč hrubého, tedy přesně +250 000 Kč. Při 294 116 Kč chybí 1 Kč.

### Proč se změnil tok bez výplaty

Z 747 888 Kč na 781 890 Kč, tedy o 34 002 Kč. V pořadí oprava srážky a potom opce:

| Změna | Peníze navíc | Česká daň navíc | Dopad na tok |
| --- | ---: | ---: | ---: |
| Srážka 300 → 100 EUR | +5 000 Kč | +4 998 Kč | +2 Kč |
| Opce | +40 000 Kč | +6 000 Kč | +34 000 Kč |

Nižší zahraniční srážka snížila i zápočet z 14 998 Kč na 10 000 Kč, česká daň proto o tolik vzrostla.

## Jak opravit jeden řádek

Řádky výpisu mají ID `duben`, `rijen` a `leto`, poplatek u prodeje `leto` má ID `vystup`.
Součty ani daň se nepřepisují, model je spočítá znovu.

Pro srovnání stavu před opravou a po ní přidejte do bloku scénáře novou variantu. CSV zůstane
beze změny. Částka 200 EUR je jen ukázka, tento blok se nepočítá.

```text
varianta "Oprava říjnové srážky" z "Beze změny"
    ja.investicniVypis.udalosti.rijen.srazka = 200
```

Oprava přímo ve `vypis.csv` nebo `poplatky.csv` změní všechny varianty najednou.

## Co zbývá ověřit

- Vyřešeno při druhé návštěvě: opce jsou posouzené a doplněné v nových variantách.
- Hotovost u brokera není porovnaná s počátečním a konečným zůstatkem účtu.
- Model neověřuje, zda B nebo C smí zisk vyplatit a zda na to má hotovost. Výplata je zařazená do roku 2026.

## Jak výsledek zopakovat

```bash
./berne spocitej plan.md --subjekt ja --ucel tok --striktni
./berne spocitej plan.md --subjekt a --subjekt b --subjekt c --ucel vysledek --striktni
./berne spocitej plan.md --pruzkum "Aspoň 250 tisíc navíc" --subjekt ja --ucel tok --striktni
./berne snimek porovnej snimek-pred-opravou.json
./berne snimek porovnej snimek-po-oprave.json
```

`snimek-pred-opravou.json` obsahuje původní tři varianty před druhou návštěvou,
`snimek-po-oprave.json` všech osm variant po ní.
