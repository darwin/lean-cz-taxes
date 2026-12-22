# Mzda, nebo výplata zisku ze tří firem v roce 2026

Porovnávám svůj osobní tok po dani a pojistném a to, co zůstane ve firmách A, B a C.
Jsem český daňový rezident, podíly držím přímo a uplatňuji jen základní slevu na poplatníka.

## Stranou zůstávají opce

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

- Opce čekají na posouzení. Pak je bude potřeba doplnit do výpočtu.
- Hotovost u brokera není porovnaná s počátečním a konečným zůstatkem účtu.
- Model neověřuje, zda B smí zisk vyplatit a zda na to má hotovost. Výplata je zařazená do roku 2026.

## Jak výsledek zopakovat

```bash
./berne spocitej plan.md --subjekt ja --ucel tok --striktni
./berne spocitej plan.md --subjekt a --subjekt b --subjekt c --ucel vysledek --striktni
```
