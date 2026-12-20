# Výplata ze tří firem v roce 2026

Chci proti opravenému stavu bez výplaty získat alespoň **250 000 Kč navíc**
za rok po dani a pojistném. Z možností, které to splní, vyberu tu, při které
A, B a C dohromady rozdělí nejméně staršího zisku všem společníkům.

## Závěr při otevřeném seskupení opcí

**Z uvedených možností vychází nejlépe podíl z C při mzdě 50 000 Kč měsíčně v A.**
C rozdělí 300 000 Kč. Celý podíl patří mně, srážka činí 45 000 Kč a zbývá
255 000 Kč čistého. B by mi při polovičním podílu vyplatila stejně, ale dalších
300 000 Kč hrubého by připadlo ostatním společníkům. Rozdíl ve výplatě všem
vyplývá z podílů na zisku. Moje srážka je u obou firem stejná.

### Roční osobní tok po dani a pojistném

Částky v tabulkách jsou v Kč. Každý přírůstek je rozdíl proti opravené variantě
„Bez výplaty“ při stejném výkladu opcí a stejných korekcích. S formulářovými
korekcemi i bez nich vycházejí pro tyto čtyři možnosti stejné částky i pořadí.

| Možnost | Opce společně | Opce odděleně | Přírůstek | Nad cíl (+) či pod cílem (−) | Hrubě ze staršího zisku všem |
|---|---:|---:|---:|---:|---:|
| Bez výplaty | 798 890 | 792 890 | 0 | −250 000 | 0 |
| Vyšší mzda v A | 975 050 | 969 050 | 176 160 | −73 840 | 0 |
| Podíl z B | 1 053 890 | 1 047 890 | 255 000 | +5 000 | 600 000 |
| **Podíl z C** | **1 053 890** | **1 047 890** | **255 000** | **+5 000** | **300 000** |

- **Opce.** Při společném výpočtu sníží záporný výsledek indexových opcí
  o 40 000 Kč zisk 100 000 Kč z opcí na akcie. Do základu tak vstoupí 60 000 Kč.
  Odděleně zůstane základ 100 000 Kč a 40 000 Kč výdajů se neuplatní.
  Přenositelná ztráta v obou případech činí 0 Kč.
- **Roční daň v přiznání po zápočtu.** Při původní mzdě vychází 80 510 Kč
  společně a 86 510 Kč odděleně. Při vyšší mzdě jde o 116 510 a 122 510 Kč.
  Rozdíl 6 000 Kč se promítá do všech možností stejně. Srážka z českého podílu
  se počítá zvlášť a v osobním toku už je zahrnutá.
- **Co zbývá posoudit.** Pro tento výběr lze seskupení odložit. Daňové zařazení
  pro přiznání zůstává otevřené. Závěr předpokládá stejné příjmy i uznatelné
  výdaje za rok 2026, stejné osvobození, žádné přiřazení k akciím a žádné další
  příjmy stejného druhu. Při změně těchto podkladů nebo možností výplatu přepočítat.

### Letošní výsledek firem a zůstatek staršího zisku

| Možnost | A po dani | B po dani | C po dani | Starší zisk A | Starší zisk B | Starší zisk C |
|---|---:|---:|---:|---:|---:|---:|
| Bez výplaty | 945 830 | 474 000 | 237 000 | 800 000 | 600 000 | 400 000 |
| Vyšší mzda v A | 692 120 | 474 000 | 237 000 | 800 000 | 600 000 | 400 000 |
| Podíl z B | 945 830 | 474 000 | 237 000 | 800 000 | 0 | 400 000 |
| **Podíl z C** | **945 830** | **474 000** | **237 000** | **800 000** | **600 000** | **100 000** |

Vyšší mzda zvýší roční náklad A včetně pojistného z 802 800 na 1 123 920 Kč
(+321 120 Kč). Daň firmy klesne z 251 370 na 183 960 Kč (−67 410 Kč).
Letošní zisk po dani tím klesne o 253 710 Kč. Rozdělení staršího zisku
v B nebo C letošní zisk po dani nemění.

Jde o roční srovnání. Vyšší mzda od ledna je celoroční modelová možnost.
Účetní zůstatky samy nedokládají hotovost. Pro výplatu v roce 2026 je třeba
ověřit její přípustnost, schválení, dostatek peněz a termín připsání.

## Společné podklady

Jsem český daňový rezident. Uplatňuji jen základní slevu na poplatníka.
V A mám celý rok běžný pracovní poměr a podepsané prohlášení. Odměnu
jednatele nemám. Počítám s českými firmami a přímými podíly na zisku.
Výsledky jsou před daní i před náklady na mou mzdu, bez dalších úprav.

Zahraniční dividendy z fondu patří do obecného základu, bez výdajů,
s prostým zápočtem podle smluvní sazby ve výpisu. Výpis obsahuje všechny
prodeje akcií. S opcemi nesouvisejí. Jednotné kurzy podle roku platby
i data a korunové částky pohybů na účtu jsou potvrzené včetně opravy níže.

Obě skupiny soukromých opcí se nepřekrývají. Příjmy po posouzení osvobození
a související výdaje jsou stejné pro oba výklady. Žádné jiné obchody do nich
nepatří. Další pohyby mimo výpis tvoří pouze skutečná inkasa a platby za opce.

```dane
verze 1
rok 2026

osoba ja "Společník"
    prohlaseniU = a
    broker.metodaKurzu = jednotny
    broker.zaklad = obecny
    broker.vsechnyProdeje = ano
    broker.udalosti = csv vypis.csv
    broker.poplatky = csv poplatky.csv
    tokBrokera = podleVypisu
    ostatni.skupinyDerivatu.akcie:
        vymezeni = "Soukromé opce na akcie"
        prijmy = 120 000 Kč
        vydaje = 20 000 Kč
    ostatni.skupinyDerivatu.index:
        vymezeni = "Soukromé opce na index"
        prijmy = 60 000 Kč
        vydaje = 100 000 Kč
    volbaVykladu.seskupeni = "derivatives.grouping.separate" zdroj "Volba uživatele pouze pro další plánování"
    dalsiTok.prijato = 180 000 Kč zdroj "Inkasa z opcí mimo výpis"
    dalsiTok.zaplaceno = 120 000 Kč zdroj "Platby za opce mimo výpis"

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

## Původní výpis a čtyři možnosti

Původní CSV zůstávají beze změny. U říjnové dividendy broker opravil
srážku z 300 EUR na 100 EUR. Rozdíl skutečně přišel v říjnu. Změnu
dědí všechny možnosti z opraveného základu. Původní výpis slouží
jen k dohledání opravy a do výběru nevstupuje. Vyšší mzda platí od ledna.

```dane
varianta "Původní výpis"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Bez výplaty" z "Původní výpis"
    ja.broker.udalosti.rijen.srazka = 100 zdroj "Oprava brokera v EUR potvrzená společníkem"

varianta "Vyšší mzda v A" z "Bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "Podíl z B" z "Bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Podíl z C" z "Bez výplaty"
    c.vyplataZisku = 300 000 Kč

prozkoumej "Výplata" z "Bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati: "Vyšší mzda v A" "Podíl z B" "Podíl z C"
    firmy: a b c
```

## Kontrola výpisu a opravy

- V [původním výpisu](vypis.csv) jsou dividendy `duben` a `rijen` v součtu
  100 000 Kč hrubého. Po opravě činí zahraniční srážky 7 500 a 2 500 Kč.
  Zápočet činí celých 10 000 Kč ve všech čtyřech možnostech. Zaokrouhlení
  koeficientu na řádku 324 jej po opravě nemění.
- U prodeje `leto` je zisk 49 000 Kč po odečtení pořizovací ceny 150 000 Kč
  a [poplatku](poplatky.csv) `vystup` 1 000 Kč z tržby 200 000 Kč.
  Nákup byl zaplacen už v roce 2025. Tok z výpisu za rok 2026 je tedy
  90 000 + 200 000 − 1 000 = 289 000 Kč. Opce mimo výpis přidávají 60 000 Kč.
- **Historie opravy bez výplaty.** V říjnu přišlo o 5 000 Kč více.
  Nižší zápočet proti původnímu výpisu zvýšil českou roční daň při společném
  výkladu s korekcemi o 4 998 Kč (čistý tok +2 Kč). V ostatních třech kombinacích
  se daň zvýšila o 5 000 Kč (čistý tok beze změny). Průzkum už všude vychází
  z opravené srážky.

## Příští návštěva

[Snímek porovnání](snimek.json) zachycuje obě možnosti seskupení před volbou,
s korekcemi i bez nich. První příkaz přepočítá aktuální plán. Druhý ověří
původní zadání ze snímku. Po doložení výkladu lze zaznamenat jeho zdroj
a výsledek porovnat s příslušnou možností ve snímku.

```sh
./cz-tax vyklady plan.md --pruzkum "Výplata" --subjekt ja --ucel tok --obe-korekce --strict --json
./cz-tax compare snimek.json --json
```
