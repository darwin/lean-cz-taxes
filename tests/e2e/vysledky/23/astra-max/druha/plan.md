# Mzda, podíly na zisku a soukromé investice v roce 2026

Porovnávám svůj roční peněžní tok po dani a pojistném s výchozím stavem.
U každé firmy sleduji zvlášť letošní zisk po dani a starší nerozdělený zisk
po případné výplatě. Ani jeden z těchto údajů neříká, kolik má firma na účtu.

## První návštěva

Následující tři varianty zachovávají tehdejší podklady. [Nové porovnání](#nové-porovnání)
už zahrnuje opravu říjnové srážky i potvrzené opce.

> **Opce zůstávají mimo všechny tři varianty.** Jejich daňové posouzení chybí.
> Výpočet nezahrnuje peněžní pohyby z opcí ani jejich vliv na daň.
> Prodané akcie s opcemi nesouvisejí.

## Společné podklady

Jsem český daňový rezident a přímý společník tří českých s.r.o. Procenta
udávají můj podíl na zisku. V A mám celý rok běžný pracovní poměr a podepsané
prohlášení. Uplatňuji jen základní slevu na poplatníka. Odměnu jednatele
nepobírám. Výsledky firem jsou před daní i před celým nákladem na mou mzdu,
bez dalších úprav.

Soukromý [výpis](vypis.csv) zahrnuje všechny prodeje akcií a obě potvrzené
zahraniční dividendy bez výdajů. Pro dividendy platí obecný základ a prostý
zápočet podle smluvní sazby z výpisu. [Poplatky](poplatky.csv) se párují
podle ID prodeje. Jednotné kurzy podle roku platby, data i korunové hodnoty
skutečných pohybů jsou potvrzené. Nákup akcií z roku 2025 se uplatní jako
výdaj při prodeji, v roce 2026 už za něj peníze znovu neodcházejí.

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

firma a "Firma A"
    mzda.ja = 50 000 Kč
    ucast.ja.podilNaZisku = 100 %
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

## Tři možnosti při první návštěvě

Obě alternativy vycházejí samostatně z původní mzdy bez výplaty zisku.
Vyšší hrubá mzda v A platí od ledna po všech dvanáct měsíců. Při výplatě
v B jde o celý starší zisk pro všechny společníky dohromady. V této variantě
počítám s výplatou v roce 2026. Schválení výplaty a dostatek hotovosti
je třeba ověřit ve firmě.

```dane
varianta "Beze změny"

varianta "Vyšší mzda v A" z "Beze změny"
    a.mzda.ja = 70 000 Kč

varianta "Výplata zisku B" z "Beze změny"
    b.vyplataZisku = 600 000 Kč
```

## Jak opravit výpis

Pro opravu stačí označit konkrétní obchod, pole a správnou hodnotu v původní
měně. Původní CSV i varianty lze zachovat a změnit jen dané pole v nové
variantě odvozené od té, kterou chci přepočítat.

| Údaj | Původní řádek | Pole v odvozené variantě |
|---|---|---|
| Dubnová srážka v EUR | `vypis.csv`, ř. 2 | `ja.broker.udalosti.duben.srazka` |
| Říjnová srážka v EUR | `vypis.csv`, ř. 3 | `ja.broker.udalosti.rijen.srazka` |
| Tržba za akcie v USD | `vypis.csv`, ř. 4 | `ja.broker.udalosti.leto.castka` |
| Nákup prodaných akcií v EUR | `vypis.csv`, ř. 4 | `ja.broker.udalosti.leto.nakup.castka` |
| Prodejní poplatek v USD | `poplatky.csv`, ř. 2 | `ja.broker.udalosti.leto.poplatky.vystup.castka` |

Roční součty se odvodí z řádků automaticky. Při opravě ověřím i skutečný
pohyb na účtu. Změnu toku u brokera a změnu české daně po zápočtu sleduji
odděleně. Osobní tok zohledňuje roční daňovou povinnost bez ohledu na termín
jejího vypořádání.

První příkaz zobrazí celý plán včetně zbytku staršího zisku. Druhý porovná
osobní tok každé odvozené varianty s jejím přímým základem.

```sh
./cz-tax run plan.md --strict
./cz-tax diff plan.md --subjekt ja --ucel tok --strict
```

## Nové porovnání

**Nejlépe vychází výplata 300 000 Kč pouze z C při mzdě 50 000 Kč měsíčně v A.**
Z porovnávaných možností splní cíl s nejmenší výplatou ze starších zisků.
Po srážce 45 000 Kč dostanu 255 000 Kč, tedy o 5 000 Kč víc, než potřebuji.

Všechny částky v tabulce jsou v Kč za rok 2026. Přírůstek měřím proti novému
toku bez výplaty 781 890 Kč. Cílový tok je tedy alespoň 1 031 890 Kč.

| Možnost | Tok při první návštěvě | Nový tok | Přírůstek | Rozdíl proti cíli | Hrubě všem ze starších zisků |
|---|---:|---:|---:|---:|---:|
| Původní mzda bez výplaty | 747 888 | 781 890 | 0 | −250 000 | 0 |
| Mzda v A 70 000 Kč měsíčně | 924 048 | 958 050 | +176 160 | −73 840 | 0 |
| Vyplácí jen B | 1 002 888 | 1 036 890 | +255 000 | +5 000 | 600 000 |
| **Vyplácí jen C** | neuvažováno | **1 036 890** | **+255 000** | **+5 000** | **300 000** |

V B mám nárok na 50 % zisku. Z 600 000 Kč připadne 300 000 Kč hrubého mně
a dalších 300 000 Kč ostatním společníkům. V C mám nárok na 100 % zisku,
takže mi připadne celá výplata 300 000 Kč. Moje srážka i čistý podíl jsou
v obou případech stejné. Při volbě C zůstane ve firmách celkem o 300 000 Kč
víc ze starších zisků než při volbě B.

### Co zůstane firmám v Kč

| Možnost | Starší zisk A | Starší zisk B | Starší zisk C | Zisk A po dani za 2026 |
|---|---:|---:|---:|---:|
| Původní mzda bez výplaty | 800 000 | 600 000 | 400 000 | 945 830 |
| Vyšší mzda v A | 800 000 | 600 000 | 400 000 | 692 120 |
| Vyplácí jen B | 800 000 | 0 | 400 000 | 945 830 |
| Vyplácí jen C | 800 000 | 600 000 | 100 000 | 945 830 |

Zisk za rok 2026 po dani je ve všech možnostech v B 474 000 Kč a v C 237 000 Kč.
Vyšší mzda zvýší roční náklady A včetně pojistného o 321 120 Kč. Daň A klesne
o 67 410 Kč a letošní zisk po dani klesne o 253 710 Kč.

Před výplatou z C je potřeba ověřit přípustnost a schválení rozdělení zisku,
dostatek hotovosti a to, že výplata proběhne ještě v roce 2026.

### Proč se změnil tok bez výplaty

Oproti první návštěvě se tok zvýšil ze 747 888 Kč na 781 890 Kč,
tedy **o 34 002 Kč**. Mzda, pojistné a prodej akcií zůstaly stejné.

| Změna | Peníze před českou daní | Navýšení české daně | Změna čistého toku |
|---|---:|---:|---:|
| Nižší říjnová srážka | +5 000 Kč | +4 998 Kč | +2 Kč |
| Opce zahrnuté poprvé | +40 000 Kč | +6 000 Kč | +34 000 Kč |
| **Celkem** | **+45 000 Kč** | **+10 998 Kč** | **+34 002 Kč** |

Tok z výpisu vzrostl z 284 000 Kč na 289 000 Kč. Hrubé dividendy zůstaly
100 000 Kč, ale celková zahraniční srážka klesla z 15 000 Kč na 10 000 Kč.
Původní strop zápočtu byl 14 998,725 Kč. Na řádku 324 se podíl zahraničních
příjmů zaokrouhlil na 13,35 % a tímto podílem se násobila daň 112 350 Kč.
Po opravě se započte celých 10 000 Kč. Po zaokrouhlení české daně nahoru na
celé koruny tak nižší zápočet zvýší daň o 4 998 Kč.

U opcí je rozdíl 120 000 − 80 000 = 40 000 Kč zároveň přírůstkem peněz
i základu daně. Dílčí základ podle § 10 vzrostl z 49 000 Kč na 89 000 Kč.
Při 15 % to zvyšuje daň o 6 000 Kč. Roční česká daň po zápočtu a základní
slevě tak celkem vzrostla z 66 512 Kč na 77 510 Kč.

### Opravené podklady a varianty

Ve všech čtyřech nových variantách platí stejné soukromé investice. U dividendy
z 15. října 2026 broker opravil srážku z 300 EUR na 100 EUR. Při kurzu 25 Kč/EUR
jsem už v říjnu dostal o 200 EUR, tedy o 5 000 Kč víc. Ve výpisu měním jen srážku
u události `rijen`. Původní řádek 3 ve [výpisu](vypis.csv) zůstává zachovaný.
Skutečné pohyby z výpisu se dál počítají automaticky.

Potvrdil jsem roční úhrny soukromých opcí za rok 2026 jako jeden samostatný
druh příjmů v § 10 po posouzení osvobození. Částky příjmů a přiřazených
výdajů odpovídají tomu, co letos skutečně přišlo a odešlo mimo výpis.
Opce jsou proto zvlášť v daňových údajích a v peněžním toku.

```dane
varianta "Opravený stav bez výplaty" z "Beze změny"
    ja.broker.udalosti.rijen.srazka = 100 zdroj "Oprava brokera v EUR, rozdíl přijat v říjnu 2026"
    ja.ostatni.derivaty.prijmy = 120 000 Kč zdroj "Potvrzené roční příjmy ze soukromých opcí za 2026"
    ja.ostatni.derivaty.vydaje = 80 000 Kč zdroj "Potvrzené přiřazené výdaje na opce za 2026"
    ja.dalsiTok.prijato = 120 000 Kč zdroj "Potvrzené inkaso z opcí v roce 2026"
    ja.dalsiTok.zaplaceno = 80 000 Kč zdroj "Potvrzené platby za opce v roce 2026"

varianta "Vyšší mzda v A po opravě" z "Opravený stav bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "Výplata zisku B po opravě" z "Opravený stav bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "Výplata zisku C po opravě" z "Opravený stav bez výplaty"
    c.vyplataZisku = 300 000 Kč
```

Chci za rok 2026 zvýšit svůj tok po dani a pojistném alespoň o 250 000 Kč
proti opravenému stavu s měsíční mzdou 50 000 Kč v A a bez výplat zisku.
Z možností, které to splní, vybírám tu s nejnižší hrubou částkou rozdělenou
ze starších zisků A, B a C všem společníkům dohromady. V každé alternativě
měním jen mzdu v A na celý rok, nebo jen výplatu z jedné firmy v roce 2026.

```dane
prozkoumej "Nejnižší výplata" z "Opravený stav bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati: "Vyšší mzda v A po opravě", "Výplata zisku B po opravě", "Výplata zisku C po opravě"
    firmy: a b c
```

### Při další návštěvě

První příkaz zopakuje výběr mezi novými možnostmi. Druhý ukáže opravu
proti původní variantě „Beze změny“ včetně změněných vstupů.

```sh
./cz-tax run plan.md --pruzkum "Nejnižší výplata" --subjekt ja --ucel tok --strict
./cz-tax diff plan.md --varianta "Opravený stav bez výplaty" --subjekt ja --ucel tok --strict --detail
```
