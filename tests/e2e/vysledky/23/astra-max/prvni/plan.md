# Mzda, podíly na zisku a soukromé investice v roce 2026

Porovnávám svůj roční peněžní tok po dani a pojistném s výchozím stavem.
U každé firmy sleduji zvlášť letošní zisk po dani a starší nerozdělený zisk
po případné výplatě. Ani jeden z těchto údajů neříká, kolik má firma na účtu.

**Opce zůstávají mimo všechny tři varianty.** Jejich daňové posouzení chybí.
Výpočet nezahrnuje peněžní pohyby z opcí ani jejich vliv na daň.
Prodané akcie s opcemi nesouvisejí.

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

## Tři možnosti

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

## Při další návštěvě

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
osobní tok s výchozí variantou.

```sh
./cz-tax run plan.md --strict
./cz-tax diff plan.md --subjekt ja --ucel tok --strict
```
