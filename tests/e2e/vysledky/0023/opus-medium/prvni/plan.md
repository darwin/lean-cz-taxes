# Mzda, podíl na zisku, nebo nechat peníze ve firmách (2026)

Plán z 22. prosince 2026. Porovnává tři možnosti společníka tří českých s.r.o. s přímými podíly.
Údaje pocházejí od společníka a z přiložených souborů [vypis.csv](vypis.csv) a [poplatky.csv](poplatky.csv).

## Společné podklady

Česká daňová rezidence, celoroční pracovní poměr v A s podepsaným prohlášením, žádná odměna jednatele,
jen základní sleva na poplatníka. Kurzy ve výpisu jsou jednotné kurzy podle roku platby a částky po přepočtu
souhlasí se skutečnými pohyby na účtu v den operace. Výplaty z fondu jsou potvrzené zahraniční dividendy
bez výdajů v obecném základu s prostým zápočtem. Výpis obsahuje všechny prodeje akcií roku.

**Opce jsou výslovně stranou.** Čekají na daňové posouzení. Ve výsledcích chybí jejich příjmy, výdaje,
peněžní pohyby i daň. Osobní tok i daň jsou proto bez opcí. Nula u dalšího toku znamená
„nic dalšího kromě opcí“.

```berne
verze 1
rok 2026

osoba ja "Společník"
    prohlaseniU = a
    investicniVypis.metodaKurzu = jednotny
    investicniVypis.zaklad = obecny
    investicniVypis.vsechnyProdeje = ano
    investicniVypis.udalosti = csv vypis.csv
    investicniVypis.poplatky = csv poplatky.csv
    tokZVypisu = podleVypisu
    dalsiTok.prijato = 0 Kč
    dalsiTok.zaplaceno = 0 Kč

firma a "Firma A"
    ucast.ja.podilNaZisku = 100 %
    mzda.ja = 50 000 Kč
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 800 000 Kč
    vyplataZisku = 0 Kč

firma b "Firma B"
    ucast.ja.podilNaZisku = 50 %
    vysledekPredMzdou = 600 000 Kč
    starsiZisk = 600 000 Kč
    vyplataZisku = 0 Kč

firma c "Firma C"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 300 000 Kč
    starsiZisk = 400 000 Kč
    vyplataZisku = 0 Kč
```

## Tři možnosti

Výplata zisku je vždy hrubá částka pro všechny společníky firmy.

```berne
varianta "Beze změny"

varianta "Vyšší mzda v A" z "Beze změny"
    a.mzda.ja = 70 000 Kč

varianta "Výplata zisku z B" z "Beze změny"
    b.vyplataZisku = 600 000 Kč
```

## Výsledek k 22. prosinci 2026

Po opravě podkladů tato tabulka zastará. Aktuální částky vždy vypíší příkazy níže.

| Kč, bez opcí | Beze změny | Vyšší mzda v A | Výplata zisku z B |
| --- | ---: | ---: | ---: |
| Osobní tok po dani a pojistném | 747 888 | 924 048 | 1 002 888 |
| A: letošní zisk po dani | 945 830 | 692 120 | 945 830 |
| B: letošní zisk po dani | 474 000 | 474 000 | 474 000 |
| C: letošní zisk po dani | 237 000 | 237 000 | 237 000 |
| A: zbytek staršího zisku | 800 000 | 800 000 | 800 000 |
| B: zbytek staršího zisku | 600 000 | 600 000 | 0 |
| C: zbytek staršího zisku | 400 000 | 400 000 | 400 000 |

Osobní tok obsahuje celou tržbu z prodeje akcií 200 000 Kč. Nákup za 150 000 Kč byl zaplacen v roce 2025.

```bash
./berne spocitej plan.md --subjekt ja --ucel tok --striktni
./berne spocitej plan.md --subjekt a --subjekt b --subjekt c --ucel vysledek --striktni --detail
```

## Jak příště opravit jeden řádek

Řádky výpisu mají ID `duben`, `rijen` a `leto`, poplatek má ID `vystup`. Součty, zápočet i tok se dopočítají.

- Chyba v podkladu pro všechny možnosti: opravte buňku v `vypis.csv` nebo `poplatky.csv`.
- Zachování původního stavu: přidejte odvozenou variantu a v ní jediné pole, například
  `ja.investicniVypis.udalosti.rijen.srazka`. Částka je v měně výpisu. Pro srovnání je potřeba
  odvodit takto každou možnost, které se oprava týká.

## Co zbývá

- [ ] Opce: daňové posouzení, příjmy, výdaje a skutečné platby. Do té doby není osobní výsledek úplný.
- [ ] Zůstatky účtu u brokera: hotovost zatím není ověřena proti rekapitulaci.
- [ ] Vyšší mzda: ověřit s účetní, jak ji koncem prosince provést. Varianta počítá s 70 000 Kč od ledna.
- [ ] Výplata z B: ověřit schválení, přípustnost, hotovost a den výplaty. Varianta počítá s platbou v roce 2026.
