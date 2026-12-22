# Mzda, zisk, nebo peníze ve firmách v roce 2026

Porovnávám tři možnosti. Zajímá mě můj osobní tok za rok po dani a pojistném včetně investic
a u každé firmy letošní zisk po dani a zbytek staršího zisku.

## Co je potvrzené

Údaje jsem uvedl v rozhovoru 22. 12. 2026.

- Jsem český daňový rezident, uplatňuji jen základní slevu na poplatníka a podíly držím přímo.
- V A mám celý rok běžný pracovní poměr a podepsané prohlášení. Odměny jednatele nemám.
- V A a C mi patří celý zisk, v B polovina. Druhá polovina patří ostatním společníkům.
- Výsledky firem jsou před daní a před náklady na moji mzdu, bez dalších úprav.
- Výplaty z fondu jsou zahraniční dividendy bez výdajů, v obecném základu a s prostým zápočtem.
- Ve výpisu jsou všechny letošní prodeje akcií a s opcemi nesouvisejí.
- Kurzy jsou jednotné podle roku platby. Přepočtené částky odpovídají skutečným pohybům na účtu.

## Co ve výsledku chybí

**Opce nejsou posouzené a v žádné částce nejsou zahrnuté.** Chybí jejich daň i peněžní pohyby.
Nuly v `dalsiTok` znamenají, že mimo mzdu, podíly a výpis nebyly žádné jiné pohyby **kromě opcí**.
Daň ani osobní tok proto zatím nejsou konečné.

## Na co se příště podívat

- Opce, tedy podklady a jejich posouzení. Po doplnění je třeba znovu projít i `dalsiTok`.
- Jednotné kurzy pro rok 2026 porovnat s vyhlášenými po skončení roku. Pokud se po změně kurzu
  přepočet rozejde se skutečnými pohyby, nahradit `tokZVypisu = podleVypisu` skutečnými částkami.
- Zůstatky na účtu u brokera zatím nejsou ověřené proti rekapitulaci.
- Stát zdroje dividend je ve výpisu jen jako označení A. Pro přiznání bude potřeba skutečný stát.
- Zvýšení mzdy od ledna 2026 je modelová možnost. Ověřit, co se dá v prosinci skutečně provést.
- Model neověřuje, zda B smí zisk rozdělit a má na výplatu hotovost.

## Podklady

Jednotlivé řádky opravuj přímo ve [výpisu](vypis.csv) a v [poplatcích](poplatky.csv).
Úhrny z nich počítá model, nikam se nepřepisují. Výsledky zobrazí tyto příkazy.

```bash
./berne porovnej plan.md --subjekt ja --ucel tok --striktni
./berne spocitej plan.md --subjekt a --subjekt b --subjekt c --ucel vysledek --striktni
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

## Možnosti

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
