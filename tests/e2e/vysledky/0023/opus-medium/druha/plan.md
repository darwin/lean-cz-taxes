# Mzda, zisk, nebo peníze ve firmách v roce 2026

Porovnávám vyšší mzdu a výplaty ze staršího zisku. Zajímá mě můj osobní tok za rok po dani a pojistném
včetně investic a u každé firmy letošní zisk po dani a zbytek staršího zisku.

K rozhodnutí slouží [možnosti po opravě](#možnosti-po-opravě). Porovnání z první návštěvy zůstává
zachované v [původních možnostech](#původní-možnosti).

## Co je potvrzené

Údaje jsem uvedl v rozhovoru 22. 12. 2026.

- Jsem český daňový rezident, uplatňuji jen základní slevu na poplatníka a podíly držím přímo.
- V A mám celý rok běžný pracovní poměr a podepsané prohlášení. Odměny jednatele nemám.
- V A a C mi patří celý zisk, v B polovina. Druhá polovina patří ostatním společníkům.
- Výsledky firem jsou před daní a před náklady na moji mzdu, bez dalších úprav.
- Výplaty z fondu jsou zahraniční dividendy bez výdajů, v obecném základu a s prostým zápočtem.
- Ve výpisu jsou všechny letošní prodeje akcií a s opcemi nesouvisejí.
- Kurzy jsou jednotné podle roku platby. Přepočtené částky odpovídají skutečným pohybům na účtu.

## Co se změnilo při druhé návštěvě

Změny jsem uvedl v dalším rozhovoru 22. 12. 2026. Nic jiného se nezměnilo.

- Broker opravil říjnovou srážku z dividendy z 300 na 100 EUR. Rozdíl jsem v říjnu skutečně dostal.
- Soukromé opce za rok 2026 jsou jeden samostatný druh v § 10. Po posouzení osvobození mají
  zdanitelné příjmy 120 000 Kč a přiřazené výdaje 80 000 Kč. Stejné částky letos skutečně přišly a odešly.

Obě změny jsou jen ve variantě „Opravený stav“ a v možnostech, které z ní vycházejí.

**V původních možnostech opce chybějí a říjnová srážka je 300 EUR.** Jejich nuly v `dalsiTok`
znamenají, že mimo mzdu, podíly a výpis nebyly žádné jiné pohyby **kromě opcí**.

## Na co se příště podívat

- Jednotné kurzy pro rok 2026 porovnat s vyhlášenými po skončení roku. Pokud se po změně kurzu
  přepočet rozejde se skutečnými pohyby, nahradit `tokZVypisu = podleVypisu` skutečnými částkami.
- Zůstatky na účtu u brokera zatím nejsou ověřené proti rekapitulaci.
- Stát zdroje dividend je ve výpisu jen jako označení A. Pro přiznání bude potřeba skutečný stát.
- Zvýšení mzdy od ledna 2026 je modelová možnost. Ověřit, co se dá v prosinci skutečně provést.
- Model neověřuje, zda B a C smějí zisk rozdělit a mají na výplatu hotovost.

## Podklady

[Výpis](vypis.csv) a [poplatky](poplatky.csv) jsou společné pro obě porovnání a zůstávají v podobě
z první návštěvy. Další opravy řádků zapisuj do varianty „Opravený stav“, jinak se změní i původní
porovnání. Úhrny počítá model, nikam se nepřepisují. Původní zadání a výsledky uchovává
také [snímek](puvodni-porovnani.json). Výsledky zobrazí tyto příkazy.

```bash
./berne porovnej plan.md --subjekt ja --ucel tok --striktni
./berne spocitej plan.md --subjekt a --subjekt b --subjekt c --ucel vysledek --striktni
./berne spocitej plan.md --pruzkum "Aspoň 250 tisíc navíc" --subjekt ja --ucel tok --striktni
./berne snimek porovnej puvodni-porovnani.json
```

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
    dalsiTok.prijato = 0 Kč zdroj "Rozhovor, bez neposouzených opcí"
    dalsiTok.zaplaceno = 0 Kč zdroj "Rozhovor, bez neposouzených opcí"

firma a "Firma A"
    mzda.ja = 50 000 Kč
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

## Původní možnosti

`vyplataZisku` je hrubá částka pro všechny společníky dohromady.

```berne
varianta "Při starém"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Vyšší mzda v A" z "Při starém"
    a.mzda.ja = 70 000 Kč

varianta "Zisk z B" z "Při starém"
    b.vyplataZisku = 600 000 Kč
```

## Možnosti po opravě

```berne
varianta "Opravený stav" z "Při starém"
    ja.investicniVypis.udalosti.rijen.srazka = 100 zdroj "Oprava brokera"
    ja.ostatni.derivaty.prijmy = 120 000 Kč zdroj "Potvrzený roční úhrn opcí"
    ja.ostatni.derivaty.vydaje = 80 000 Kč zdroj "Potvrzený roční úhrn opcí"
    ja.dalsiTok.prijato = 120 000 Kč zdroj "Skutečné platby z opcí"
    ja.dalsiTok.zaplaceno = 80 000 Kč zdroj "Skutečné platby z opcí"

varianta "Vyšší mzda v A po opravě" z "Opravený stav"
    a.mzda.ja = 70 000 Kč

varianta "Zisk z B po opravě" z "Opravený stav"
    b.vyplataZisku = 600 000 Kč

varianta "Zisk z C po opravě" z "Opravený stav"
    c.vyplataZisku = 300 000 Kč
```

## Podle čeho vybírám

Chci mít aspoň 250 000 Kč čistého navíc proti opravenému stavu. Z možností, které to splní,
hledám nejnižší hrubou výplatu ze starších zisků všech tří firem včetně podílu ostatních společníků.

```berne
prozkoumej "Aspoň 250 tisíc navíc" z "Opravený stav"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati = ["Vyšší mzda v A po opravě", "Zisk z B po opravě", "Zisk z C po opravě"]
    firmy: a b c
```
