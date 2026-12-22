# Mzda, podíl na zisku, nebo nechat peníze ve firmách (2026)

Plán z 22. prosince 2026. Porovnává tři možnosti společníka tří českých s.r.o. s přímými podíly.
Aktuální závěr je v části [Druhá návštěva](#druhá-návštěva-opravená-srážka-a-opce).
Údaje pocházejí od společníka a z přiložených souborů [vypis.csv](vypis.csv) a [poplatky.csv](poplatky.csv).

## Společné podklady

Česká daňová rezidence, celoroční pracovní poměr v A s podepsaným prohlášením, žádná odměna jednatele,
jen základní sleva na poplatníka. Kurzy ve výpisu jsou jednotné kurzy podle roku platby a částky po přepočtu
souhlasí se skutečnými pohyby na účtu v den operace. Výplaty z fondu jsou potvrzené zahraniční dividendy
bez výdajů v obecném základu s prostým zápočtem. Výpis obsahuje všechny prodeje akcií roku.

**V původních třech možnostech jsou opce výslovně stranou.** Při první návštěvě čekaly na daňové
posouzení. V jejich výsledcích chybí příjmy, výdaje, peněžní pohyby i daň z opcí. Nula u dalšího toku
tam znamená „nic dalšího kromě opcí“. Opravené možnosti ve druhé části už opce zahrnují.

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

## Druhá návštěva: opravená srážka a opce

Původní tři možnosti výše zůstávají beze změny. Nové varianty mění jen toto:

- Broker opravil říjnovou srážku z 300 na 100 EUR. Rozdíl 200 EUR společník skutečně dostal v říjnu 2026.
- Opce jsou jeden samostatný druh v § 10, posouzený včetně osvobození. Zdanitelné příjmy 120 000 Kč
  a přiřazené výdaje 80 000 Kč se rovnají skutečným platbám roku 2026.

```berne
varianta "Po opravě srážky" z "Beze změny"
    ja.investicniVypis.udalosti.rijen.srazka = 100 zdroj "Oprava brokera"

varianta "Opraveno: bez výplaty" z "Po opravě srážky"
    ja.ostatni.derivaty.prijmy = 120 000 Kč zdroj "Potvrzené roční úhrny opcí"
    ja.ostatni.derivaty.vydaje = 80 000 Kč zdroj "Potvrzené roční úhrny opcí"
    ja.dalsiTok.prijato = 120 000 Kč zdroj "Skutečné platby za opce"
    ja.dalsiTok.zaplaceno = 80 000 Kč zdroj "Skutečné platby za opce"

varianta "Opraveno: vyšší mzda v A" z "Opraveno: bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "Opraveno: výplata zisku z B" z "Opraveno: bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Opraveno: výplata zisku z C" z "Opraveno: bez výplaty"
    c.vyplataZisku = 300 000 Kč

prozkoumej "Aspoň 250 tisíc navíc" z "Opraveno: bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati = ["Opraveno: vyšší mzda v A", "Opraveno: výplata zisku z B", "Opraveno: výplata zisku z C"]
    firmy: a b c
```

### Závěr: vyplatit 300 000 Kč hrubého z C

Cíl je aspoň 250 000 Kč čistého navíc proti „Opraveno: bez výplaty“ a co nejméně rozděleného staršího
zisku všech firem dohromady, včetně podílů ostatních společníků.

| Kč, včetně opcí | Bez výplaty | Vyšší mzda v A | Výplata z B | Výplata z C |
| --- | ---: | ---: | ---: | ---: |
| Osobní tok po dani a pojistném | 781 890 | 958 050 | 1 036 890 | 1 036 890 |
| Navíc proti opravenému stavu | 0 | 176 160 | 255 000 | 255 000 |
| Splní cíl | — | ne | ano | ano |
| Rozdělený starší zisk, hrubě všem | 0 | 0 | 600 000 | 300 000 |
| A: letošní zisk po dani | 945 830 | 692 120 | 945 830 | 945 830 |
| A: zbytek staršího zisku | 800 000 | 800 000 | 800 000 | 800 000 |
| B: zbytek staršího zisku | 600 000 | 600 000 | 0 | 600 000 |
| C: zbytek staršího zisku | 400 000 | 400 000 | 400 000 | 100 000 |

Letošní zisk po dani je ve všech možnostech 474 000 Kč v B a 237 000 Kč v C.
Kdyby se vyplácelo jen z C, stačí k cíli 294 117 Kč hrubého, 294 116 Kč už o korunu nestačí.

### Proč se změnil osobní tok bez výplaty

Z 747 888 Kč na 781 890 Kč, tedy o 34 002 Kč. Změny jsou v pořadí oprava srážky, potom opce.

| Kč | Peníze navíc | Česká daň navíc | Osobní tok |
| --- | ---: | ---: | ---: |
| Oprava srážky | 5 000 | 4 998 | +2 |
| Opce | 40 000 | 6 000 | +34 000 |
| Celkem | 45 000 | 10 998 | +34 002 |

Zápočet zahraniční daně klesl z přesných 14 998,725 Kč na 10 000 Kč, tedy o 4 998,725 Kč.
Daň po zaokrouhlení proto vzrostla o 4 998 Kč.

```bash
./berne spocitej plan.md --pruzkum "Aspoň 250 tisíc navíc" --subjekt ja --ucel tok --striktni
./berne porovnej plan.md --subjekt ja --ucel tok --striktni
```

## Co zbývá

- [x] Opce: roční úhrny, posouzení i skutečné platby potvrdil společník při druhé návštěvě.
- [ ] Výplata z C: ověřit schválení, přípustnost, hotovost a den výplaty. Varianta počítá s platbou v roce 2026.
- [ ] Zůstatky účtu u brokera: hotovost zatím není ověřena proti rekapitulaci.
- [ ] Vyšší mzda: ověřit s účetní, jak ji koncem prosince provést. Varianta počítá s 70 000 Kč od ledna.
- [ ] Výplata z B: ověřit schválení, přípustnost, hotovost a den výplaty. Varianta počítá s platbou v roce 2026.
