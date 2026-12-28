# Kdo uplatní dítě a kdo dostane podíl na zisku?

Z jedné změny v [ročním scénáři](scenare.md#propojený-plán) zjistíte dopad na oba manžele,
na domácnost i na jednotlivé firmy. Každý příklad má vlastní spustitelný soubor s vymyšlenými údaji
za rok 2026. Příkazy spouštějte z kořene projektu po `./alenka sestav`.

[Jeden živnostník](#kdy-stačí-jeden-člověk) · [Dítě](#kdo-uplatní-klárku) ·
[Hypotéka](#co-změní-společná-hypotéka) · [Dvě firmy](#ze-které-firmy-vyplatit-zisk) ·
[Soukromý výpis](#jak-připojit-soukromý-výpis) · [Mzdy a živnost](#co-když-jan-navíc-podniká) ·
[Společná firma](#když-jsou-manželé-také-společníci) · [Fond a holding](fond-a-holding.md)

[Rodina a Ateliér](../examples/scenare/rucne.md) spojuje v jednom dokumentu mzdy, volbu rodiče,
firemní výdaje a doklady DPH. Podrobnosti najdete v [pravidlech ručního zápisu](scenare.md#ruční-zápis).

## Kdy stačí jeden člověk

Jan chce vědět, zda se mu vyplatí doložit skutečné výdaje. V [dnešním scénáři](../examples/scenare/osvc.md)
patří živnost, pojistné a peněžní tok témuž člověku. Jan je v takovém souboru jediným poplatníkem,
i když jeho jméno nikde nestojí. Soubor může dál používat beze změny.

<!-- overit -->
```bash
./alenka porovnej examples/scenare/osvc.md
```

Co když do plánu přidá Evu? U každé částky potřebujeme vědět, **komu patří**.
V zápisu `osoba jan "Jan"` je `jan` stálé označení osoby a `"Jan"` jméno do přehledu.

| Údaj ve variantě | Jan sám | Jan a Eva |
| --- | --- | --- |
| Janův příjem ze živnosti | `osvc.zivnost = 1 500 000 Kč` | `jan.osvc.zivnost = 1 500 000 Kč` |
| Janův způsob uplatnění výdajů | `osvc.vydaje = "pausal"` | `jan.osvc.vydaje = "pausal"` |
| Evina roční mzda | — | `eva.zamestnani = 120 000 Kč` |

Kdyby Jan vedle živnosti pobíral mzdu ze dvou firem, všechny tři příjmy by se sešly v jeho
jednom ročním výpočtu. Eva by měla vlastní. Dokument používá stejné bloky `alenka`.
Mezi ně můžete napsat, proč danou variantu zvažujete. Další příklady začínají vždy vlastním zadáním.

## Kdo uplatní Klárku

> Jan má roční hrubou mzdu 600 000 Kč. Eva se vrátila na částečný úvazek a vydělá 120 000 Kč.
> Když si zvýhodnění na dceru místo Jana uplatní Eva, kolik to rodinu stojí? A co když jí přidají?

Jan a Eva jsou manželé. Oba splňují podmínky pro uplatnění jediné vyživované dcery po celý rok.
Žijí spolu v ČR, Klárka nemá průkaz ZTP/P. Počítáme jen uvedené mzdy a základní slevy na poplatníka.
Během roku nikdo nečerpal měsíční bonus. Zajímá nás **součet ročních daní po bonusu**.
K výpočtu čistých mezd by bylo potřeba doplnit měsíční údaje pro pojistné.

### Jeden společný podklad

V souboru `spolecne/novakovi.md` stačí Klárku uvést jednou. V tomto příběhu pro ni nepočítáme vlastní přiznání.
Pořadí dítěte je společné pro domácnost. Volbu rodiče necháme až na jednotlivé varianty.

[Otevřete společný podklad Novákových](../examples/scenare/spolecne/novakovi.md).
Pod hlavičkou `domacnost rodina Novákovi` je `deti.klara.poradi = 1` a
`deti.klara.rodice: jan eva`. U Klárky je `pouzeEvidence = ano`.

### Dvě rozhodnutí pro rok 2026

Do souboru `dite.md` vložíme rodinu a postupně změníme vždy jednu věc. Po zvýšení mzdy
porovnáme rodiče znovu. Čtvrtou variantu už jen [složíme](scenare.md#skládání-variant) z předchozích dvou.
Všechny čtyři odkazují na stejnou Klárku.

V [plánu rodičů](../examples/scenare/dite.md) změňte `rodina.deti.klara.uplatnuje` z `"jan"` na `"eva"`.
S filtrem uvidíte dopad na celou rodinu, bez něj také obě osoby.

<!-- overit -->
```bash
./alenka porovnej examples/scenare/dite.md --subjekt rodina --ucel dan --striktni
```

| Roční mzda Evy | Kdo uplatní Klárku | Jan po bonusu | Eva po bonusu | Rodina celkem |
| ---: | --- | ---: | ---: | ---: |
| 120 000 Kč | Jan | 43 956 Kč | 0 Kč | **43 956 Kč** |
| 120 000 Kč | Eva | 59 160 Kč | 0 Kč | 59 160 Kč |
| 144 000 Kč | Jan | 43 956 Kč | 0 Kč | **43 956 Kč** |
| 144 000 Kč | Eva | 59 160 Kč | −15 204 Kč | **43 956 Kč** |

Při nižší mzdě už Evě po základní slevě nezbývá daň ke snížení a nedosáhne na roční bonus.
Při vyšší mzdě může dostat celý bonus. Záporná částka v tabulce patří Evě.
Jan zaplatí o stejnou částku víc, takže pro rodinu vyjdou obě volby stejně.

**Zkuste ještě změnu o korunu.** Při mzdě Evy 134 399 Kč zaplatí rodina o 15 204 Kč méně,
pokud Klárku uplatní Jan. Při 134 400 Kč už obě volby vyjdou stejně.
Právě tady leží hranice pro roční bonus v tomto příkladu za rok 2026.
[Finanční správa vysvětluje roční i měsíční podmínky](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/zamestnanci-zamestnavatele/obecne-informace).

## Co změní společná hypotéka

> Když je při větším úvazku jedno, kdo uplatní Klárku, platí to i pro úroky?

Oba manželé jsou jedinými zletilými účastníky smlouvy. Předpokládáme, že oba splňují
[podmínky odpočtu](vstup/rodina.md#úroky-z-úvěrů-na-bydlení). Bytovou potřebu obstarali po roce 2020.
Za dvanáct měsíců doložili 120 000 Kč způsobilých úroků. V samostatném plánu se stejnou rodinou
zkusíme šest rozdělení pro každou ze tří mezd Evy.

[Plán úroků](../examples/scenare/uroky.md) načítá stejné Novákovy. Volba `dum.uplatnuje = "rovnymDilem"`
rozdělí částku po uplatnění stropu. Příkaz bez `--pruzkum` porovná dvě pojmenované varianty.
Následující příkaz projde všech 18 možností. Ukáže součet daní obou manželů po bonusu, každá mzda Evy
má vlastní sloupec.

<!-- overit -->
```bash
./alenka spocitej examples/scenare/uroky.md --pruzkum "Rozdělení v rodině"
```

<!-- vysledek: uroky -->
```text
Rozdělení v rodině  ·  2026  ·  rodina  ·  Daň po bonusu  ·  v Kč
Základ  Obojí uplatňuje Jan  ·  25 956

                                                          eva.zamestnani
rodina.deti.klara.uplatnuje  dum.uplatnuje   120 000   144 000   240 000  Nejvyšší možná ztráta
───────────────────────────────────────────────────────────────────────────────────────────────
jan                          jan            25 956 *  25 956 *  31 116 *                      0
jan                          eva            43 956    43 956    43 956                   18 000
jan                          rovnymDilem    34 956    34 956    34 956                    9 000
eva                          jan            41 160    25 956 *  31 116 *                 15 204
eva                          eva            59 160    43 956    43 956                   33 204
eva                          rovnymDilem    50 160    34 956    34 956                   24 204

* nejlepší výsledek v dané situaci

Ve všech situacích vychází nejlépe „rodina.deti.klara.uplatnuje = jan, dum.uplatnuje = jan“.
```

Kdo uplatní Klárku, je při obou vyšších mzdách jedno. **Na úrocích ale záleží.** Při dělení napůl Jan odečte
o 60 000 Kč méně. Pokud Eva vydělá 120 000 nebo 144 000 Kč, svou daň už dále nesníží a rodina zaplatí o 9 000 Kč víc.
U každé mzdy hledáme nejlepší rozdělení zvlášť. Z nejnižší daně napříč všemi 18 kombinacemi bychom těžko poznali, zda
se Evě vyplatí větší úvazek.

Při mzdě 240 000 Kč už Eva část odpočtu využije. Dělení napůl pak vyjde proti uplatnění všech úroků Janem jen
o 3 840 Kč dráž.

## Předání nároku a dvě smlouvy

V [příkladu s domem a bytem](../examples/scenare/stehovani.md) má Jan prvních šest měsíců a Eva zbylé.
Cesty `deti.klara.uplatnuje.jan` a `deti.klara.uplatnuje.eva` musí pokrýt zadané měsíce právě jednou.
Seznam `rodice` určuje oprávněné osoby. `clenove` zahrnuje i členy bez výpočtu. U každé domácnosti lze
omezit členství pomocí `clenstvi.eva = [1,2,3,4,5,6]`. Jedna osoba může mít v měsíci jedinou domácnost.

Volba `manzele` dokládá vazbu pro `spoluprace.podnikatel` a `spoluprace.manzel`. Každý má i po rozdělení
příjmů a výdajů podle § 13 jeden roční výpočet. Pro slevu na manžela potvrďte samostatně
[osobní podmínky](vstup/rodina.md#měsíce-nároku) a jeho roční příjem. Program ověřuje společné měsíce,
příjem pro tuto slevu z přiznání neodhaduje.

Každá smlouva má vlastní ID a seznam dlužníků. U více smluv uveďte `obstaranoDne`, pořadí čerpání `poradi`
a při části roku seznam `mesice`. U jediné smlouvy bez data platí novější režim. Po odečtení 220 000 Kč na dům
zbývá ze společného limitu na byt 80 000 Kč. Při volbě `rovnymDilem` dostane každý 40 000 Kč.

## Dva zaměstnanci

V [Ateliéru](../examples/scenare/atelier.md) má Jan dvě souběžná zaměstnání. `prohlaseniU.atelier` a
`prohlaseniU.dilna` jsou disjunktní seznamy měsíců. Prázdný objekt znamená žádné prohlášení.
V seznamu dvanácti mezd použijte nulu pro měsíc bez smlouvy, částku za celý měsíc nebo objekt
`{"od":15,"castka":18000,"sjednano":36001}`. Pole `od` a `do` jsou dny včetně obou mezí.

Řádky `mzdoveMesice` ukazují hrubé mzdy, odvody obou stran, zálohy, srážky a náklad firmy.
Odvody jsou po [slevách na pojistném](vstup/prijmy.md#slevy-na-sociálním-pojistném), slevu firmy uvádí `slevaFirmy`.
Pokud už v `vysledekPredMzdou` leží některé z těchto nákladů, uveďte jejich původní částku
v `zauctovaneMzdy` včetně odvodů zaměstnavatele. Do výsledku vstoupí pouze `zmenaNakladu`.
Skutečně sražené zálohy pro přiznání dál dokládá poplatník.

### Měsíční odvody firmy

Kolik a kdy firma pošle úřadům za všechny zaměstnance? S `rozpisOdvodu = ano` u firmy rozepíše výstup
v `mzdoveOdvody` každou platbu zvlášť. U každé osoby se mzdou zadejte `pojistovna`: `vzp`, `vozp`, `cpzp`, `ozp`,
`zpskoda`, `zpmv` nebo `rbp`. Při změně během roku uveďte měsíce, třeba `petr.pojistovna.vzp: 1..6`
a `petr.pojistovna.cpzp: 7..12`. [Pekárna](../examples/scenare/odvody.md) má tři zaměstnance a dvě pojišťovny.

| `druh` | Jak platba vznikne | Splatnost za mzdu daného měsíce |
| --- | --- | --- |
| `socialni` | Pojistné firmy z úhrnu základů, zaokrouhlené jednou, a součet pojistného sraženého jednotlivým zaměstnancům. Obojí po slevách. | 20. den následujícího měsíce |
| `zdravotni` | Pojistné zaokrouhlené za každého zaměstnance a sečtené zvlášť pro každou pojišťovnu. | 20. den následujícího měsíce |
| `zalohy` | Úhrn sražených záloh snížený o vyplacené měsíční bonusy. | 20. den následujícího měsíce |
| `srazky` | Daň sražená z malých příjmů bez prohlášení (§ 6 odst. 4). Od roku 2027 patří do záloh. | Konec druhého následujícího měsíce |
| `sporeni` | [Povinný příspěvek na spoření](vstup/prijmy.md#riziková-práce-a-příspěvek-na-spoření) za rizikovou práci od roku 2026, rozepsaný podle zaměstnanců v `zamestnanci`. Příjemcem jsou penzijní společnosti. | Konec následujícího měsíce, bez posunu na pracovní den |

Lhůta, která skončí o víkendu nebo ve svátek, se posune na nejbližší pracovní den. Mzdu podle modelu firma zúčtuje
a vyplatí v následujícím měsíci. Všechny lhůty roku vrací i příkaz `terminy` v `mzdoveOdvody`.

Pojistné firmy z úhrnu může být nižší než součet částek zaokrouhlených po zaměstnancích. Mzdy 40 001 a 36 001 Kč dávají
dohromady 18 849 Kč, odděleně 9 921 a 8 929 Kč. `slozky` rozdělí sociální pojistné před slevami na nemocenské, důchodové
a politiku zaměstnanosti. Platí-li firma i vyšší sazbu, uvedou `zaklady` úhrn pro každou sazbu. Co přidalo zaokrouhlení,
stojí zvlášť, součet složek proto platbu nikdy nezvýší.

Měsíční záloha počítá jen se základní slevou. S `detiUPlatce = ano` u rodiče uplatní plátce s prohlášením i děti
z [domácnosti](#kdo-uplatní-klárku). Roční daň ani to, kolik rodiči za rok zbude, se tím nemění. Změní se zálohy
a firma může vyplácet bonus. Když na něj zálohy měsíce nestačí, `zbyvaBonus` sníží další odvody téhož roku.

Skutečné platby zadejte do `uhrazeneOdvody`. `mesic` je měsíc mzdy, ne den platby:

```alenka
rok 2026
firma pekarna Pekárna
    rozpisOdvodu = ano
    uhrazeneOdvody = [
      {"druh":"socialni","mesic":1,"castka":31904},
      {"druh":"zdravotni","mesic":1,"castka":10262,"pojistovna":"vzp"}]
varianta Leden
    pekarna.vyplataZisku = 0 Kč
```

U zapsané platby výstup přidá `uhrazeno` a `rozdil`, kladný znamená přeplatek. Více úhrad téhož odvodu se sečte.
Odvod bez záznamu se neporovnává. `zaRok` sčítá platby podle druhu. Náklad firmy na mzdy se rovná čistým mzdám
v `cisteMzdy` a odvodům v `celkem` po odečtení bonusu, který do konce roku nic nepokrylo. Že žádná koruna nechybí ani
se neplatí dvakrát, dokazuje pro libovolný počet zaměstnanců a pojišťoven věta
[`wage_cost_paid`](../model/CzLaw/Zdp/Mzdy/Cost.lean). Zadané [úrazové pojištění](#úrazové-pojištění-zaměstnanců) se
k nákladu přičte zvlášť.
Co rozpis nezahrnuje, uvádějí [hranice modelu](hranice-modelu.md#propojené-roční-plány).

### Úrazové pojištění zaměstnanců

Každý zaměstnavatel platí čtvrtletně zákonné pojištění odpovědnosti za pracovní úrazy a nemoci z povolání. Do nákladu
firmy ho zahrne `urazovePojisteni` s převažující činností a základem za poslední čtvrtletí předchozího roku:

```alenka
rok 2026
firma pekarna Pekárna
    urazovePojisteni.okec = "15.81"
    urazovePojisteni.zakladMinulehoCtvrtleti = 290 000 Kč
varianta Rok
    pekarna.vyplataZisku = 0 Kč
```

`okec` je kód podle starší klasifikace OKEČ, na které stojí [příloha č. 2 vyhlášky č. 125/1993 Sb.](../sources/esbirka/sb-1993-125/2012-01-01.md)
Kódy CZ-NACE jsou jiné, převede je [převodník pojišťovny](https://www.koop.cz/file/edee/2026/03/OkecPrevodnikPDF.pdf). Pokud se sazby uvnitř zadaného oddílu
liší, výpočet požádá o podrobnější kód. Znáte-li sazbu, zadejte místo kódu `sazbaPromile`. Pro rizikové činnosti se
sazbou 10,5 ‰ je to jediná možnost, protože jim vyhláška žádný kód nepřiřazuje.

Pojistné za čtvrtletí se počítá ze základů všech zaměstnanců za čtvrtletí předchozí. Roční strop sociálního
pojistného základ nesnižuje. Výsledek se zaokrouhlí na celé koruny nahoru a činí nejméně 100 Kč, i když
základ vyjde nulový. Splatnost je 31. ledna, 30. dubna, 31. července a 31. října. O víkendu se neposouvá.

- **První zaměstnanec:** nastavte `novyZamestnavatel = ano`, pokud firma v posledním čtvrtletí minulého roku nikoho
  nezaměstnávala. První pojistné se počítá zpětně ze základu téhož čtvrtletí a je splatné spolu s následujícím.
- **Zaměstnanci mimo plán:** dohody pod hranicí pojištění, neplacené volno nebo zbytek týmu patří do `dalsiZamestnanci`,
  například `[{"mesice":[1,2,3],"zaklad":0}]`. `zaklad` je vyměřovací základ za jeden měsíc.
- **Čtvrtletí bez zaměstnance:** pojistné se neplatí. Při dalším náboru firma začíná znovu jako nový zaměstnavatel.

Výstup `urazovePojisteni` uvádí `sazbaPromile`, `platby` se základem, částkou a splatností a součet `zaRok`. V `zaklady`
jsou úhrny za čtvrtletí tohoto roku, poslední z nich přejde do dalšího roku [řady](vstup/roky.md#přenosy-podle-id). Pojistné
sníží výsledek firmy před daní, čistou mzdu ani měsíční odvody nemění. V `mzdoveMesice` proto není.
[Pekárna](../examples/scenare/odvody.md) zaplatí za první čtvrtletí 1 624 Kč. Lhůty vrací i příkaz `terminy`.
Zjednodušení popisují [hranice modelu](hranice-modelu.md#propojené-roční-plány).

## Ze které firmy vyplatit zisk

> Pracuji pro dvě české společnosti. Z rozdělovaného zisku Ateliéru mi náleží 30 %, z Dílny 50 %.
> Kolik musí každá z nich rozdělit, abych dostal stejnou částku? Co to znamená pro ostatní společníky?

Toto je samostatný plán. Jan má dva běžné pracovní poměry a podepsal prohlášení v Ateliéru.
Měsíční částky jsou hrubé. Každá firma zná letošní výsledek před daní a před nákladem na Janovu mzdu.
Ostatní náklady už v něm jsou. Obě firmy mají ze starších let zisk dostupný k rozdělení.
Schválení výplaty a dostatek peněz předpokládáme. [Rozsah modelu](hranice-modelu.md#propojené-roční-plány)

[Plán společníka](../examples/scenare/spolecnik.md) vyzkoušejte nejdřív s pěti variantami mezd
a podílů. V posledních dvou přibude živnost. Pak se zaměřte na dopad zvýšení mzdy na jednu firmu.

<!-- overit -->
```bash
./alenka porovnej examples/scenare/spolecnik.md --varianta "Vyšší mzda od července" --subjekt atelier
```

Chcete si výplaty vyzkoušet sami? Následující příkaz vytvoří v novém souboru samostatnou zprávu.
Otevřete ji v prohlížeči. Začne nabídkou, při které Jan dostane nejvíc. Snižte `atelier.vyplataZisku`
na 500 000 Kč a stiskněte **Použít jako základ**. Potom vraťte Ateliéru milion a místo něj snižte
`dilna.vyplataZisku` na 300 000 Kč. Janovi zbude stejně. Zkuste i mzdu, která se zvýší až
ve druhém pololetí.

```bash
./alenka zprava examples/scenare/spolecnik.md --pruzkum "Výplaty" --html --vystup ~/vyplaty.html
```

Všech 288 možností připraví Lean předem. Zpráva funguje bez internetu a obsahuje i údaje dalších osob
a firem. U vlastních scénářů vyberte nový soukromý soubor mimo repozitář.
Volba `--vystup` vytvoří soubor přístupný jen vám a odmítne přepsat starší zprávu.

`vyplataZisku` je hrubá částka pro **všechny** společníky dané firmy. Janův podíl se z ní teprve určí
podle `ucast.jan.podilNaZisku`. Samotná účast ve firmě Janovi žádné peníze na účet nepřidá.
Ve dvojici mezd patří první měsíční částka lednu až červnu a druhá červenci až prosinci.

| Varianta | Janovi z podílu po srážce | Ostatním hrubého | Janovi zbude za rok |
| --- | ---: | ---: | ---: |
| Současný stav | 0 Kč | 0 Kč | 823 560 Kč |
| Vyplácí Ateliér | 127 500 Kč | 350 000 Kč | **951 060 Kč** |
| Vyplácí Dílna | 127 500 Kč | 150 000 Kč | **951 060 Kč** |
| Vyšší mzda od července | 0 Kč | 0 Kč | 955 680 Kč |
| Vyšší mzda i podíl | 127 500 Kč | 150 000 Kč | 1 083 180 Kč |

**Jan dostane stejně, ostatním připadne z Ateliéru o 200 000 Kč víc.** Po výplatě jen z Ateliéru tam ze staršího
zisku zbude 500 000 Kč a v Dílně 600 000 Kč. Při výplatě jen z Dílny zůstane v Ateliéru milion
a v Dílně 300 000 Kč. Jde o zbylý starší zisk. Stav bankovního účtu z těchto údajů neznáme.

**Zvýšení mzdy** přidá Janovi za rok 132 120 Kč čistého. Náklad Ateliéru stoupne o 240 840 Kč,
jeho daň klesne o 50 610 Kč. Letošní výsledek po dani proto klesne o 190 230 Kč.
V Dílně se nezmění nic. V poslední variantě už vůči vyšší mzdě přibude pouze výplata z Dílny.

Ve zprávě zkuste zapnout i zahraniční dividendu. Při modelovém příjmu 100 000 Kč, zahraniční
srážce 10 000 Kč a zadaném smluvním limitu 15 % vyjde zápočet 10 000 Kč. Janovi zbude
o 85 000 Kč víc při každé nabídce mezd a výplat.

## Změní výklad výběr firmy?

V [plánu tří firem](../examples/scenare/vyplata.md) má společník dostat alespoň
250 000 Kč čistého navíc. Z variant splňujících cíl chce vybrat tu s nejnižší hrubou výplatou staršího zisku
**všem společníkům**. U soukromých opcí zbývá posoudit, zda obě [skupiny](vstup/ostatni.md#porovnání-dvou-skupin)
tvoří jeden druh příjmu. Pro oba výklady doložil i skutečná inkasa a platby mimo výpis v `dalsiTok`.

<!-- overit -->
```bash
./alenka vyklady examples/scenare/vyplata.md --pruzkum "Výplata" --obe-korekce --striktni
```

**Výplata C vyhrává v obou výkladech i v obou režimech korekcí.** Bez výplaty společníkovi zbude 798 890 Kč
při společném seskupení a 792 890 Kč při odděleném. Vyšší mzda A přidá v obou případech jen 176 160 Kč. Výplaty B a C
přidají každá 255 000 Kč, ale v B se o zisk dělí i další společníci. B rozdělí 600 000 Kč, C jen 300 000 Kč.

Takto je zapsaný cíl za poslední variantou plánu.

```alenka
prozkoumej "Výplata" z "Bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati = ["Mzda A", "Výplata B", "Výplata C"]
    firmy = [a, b, c]
```

- Za `z` patří jméno srovnávacího základu. Pořadí variant ani jejich dědění tento základ nemění.
  `kandidati` obsahují jiné pojmenované varianty. Každou uveďte jen jednou.
- Přírůstek `osoby.ja.tokPoOdvodech` musí dosáhnout cíle na haléře včetně přesné hranice.
  Pro všechny uvedené firmy se sčítá `firmy.<id>.vyplaceno`. Zvažte, které firmy do součtu patří.
  Náklady na mzdy, letošní zisk a schopnost rozdělit zisk posuzujte zvlášť.
- Investice, pohyby v `dalsiTok` i uloženou volbu udržte shodné. Změnu výpisu nebo částek opcí
  nejdřív promítněte do společného základu nového porovnání.
- Použijte `--ucel tok` nebo výchozí `auto`. Do limitu 1 024 kombinací se počítají i výklady a režimy korekcí, zde tedy
  4 × 2 × 2 = 16. [Uložení a návrat](podklady.md#snímek-porovnání-výkladů)

Na výkladu může záležet, i když pořadí podle toho, kolik zbude, zůstane stejné. Při mzdách 100 000 a 128 500 Kč místo 50
000 a 70 000 Kč zvýšení mzdy přidá společně 251 016 Kč a odděleně 248 760 Kč. V první větvi vyhrává mzda A s nulovou
výplatou zisku, ve druhé C. [Doklad](vystup.md#jak-číst-porovnání-výkladů) uvádí důvody pro každou možnost.

## Jak připojit soukromý výpis

[Eva porovnává mzdu a podíl z Dílny](../examples/scenare/investor.md). Do stejného plánu si k osobě
`eva` přidala [výpis brokera](vstup/prijmy.md#výpis-brokera). Z účtu doložila, že částky v Kč po přepočtu
i data odpovídají skutečným platbám. Proto zadala `tokZVypisu = podleVypisu`.

- Z dividend jí po zahraniční srážce zůstalo 121 000 Kč.
- Letos prodala akcie za 200 000 Kč, zaplatila za ně 150 000 Kč a na poplatcích dalších 1 000 Kč.
  Kdyby nákup uhradila loni, počítala by se letos jen tržba a letošní poplatky.
- Z výpisu tedy přibylo 170 000 Kč před českou daní. I se mzdou jí za rok zbude 631 884 Kč,
  po rozdělení zisku Dílny 801 884 Kč.

Ve třetí variantě stačí opravit `eva.investicniVypis.udalosti.rijen.srazka`. Eva tehdy skutečně dostala o 2 500 Kč víc.
Po přepočtu zápočtu vyšla česká daň vyšší o 2 494 Kč. Celkem zůstalo 801 890 Kč.
Původní CSV i první dvě varianty se zachovaly.

Pokud zatím znáte jen haléřové úhrny za stát, vynechte příslušné `eva.investicniVypis.potvrzeni`.
Spusťte `./alenka vyklady PLÁN.md --subjekt eva --ucel tok --obe-korekce`. Uvidíte dopad
[převodu na celé Kč](vstup/prijmy.md#porovnání-celých-korun) na zápočet, na daň i na to, kolik zbude.
Pohyby na účtu před českou daní zůstávají stejné.

```bash
./alenka porovnej examples/scenare/investor.md --subjekt eva --ucel tok --striktni --detail
./alenka ukaz examples/scenare/investor.md --json
./alenka katalog osoba tokZVypisu --json
```

**Když skutečné platby nesouhlasí s daňovým přepočtem**, zadejte místo `podleVypisu` celkové přijaté
a vydané Kč za tyto obchody v daném roce do `tokZVypisu.prijato` a `tokZVypisu.zaplaceno`.
Obě částky uveďte na haléře. U dividend odečtěte zahraniční srážku jen jednou.
Stejně postupujte při zadání [dalších pohybů](kontrakty.md#kontrola-hotovosti) v `investicniVypis.pohyby`.
U nich model kontroluje hotovost v původní měně. Převod mezi vlastními účty nezmění, kolik vám zbude.
Po změně výpisu ověřte, zda se změnily i tyto částky. Bez doložení toku lze stále spočítat daň.

Mzdu a podíly z firem plán přidá sám. Jiné pohyby, třeba skutečné platby za zvlášť posouzené
[deriváty](vstup/ostatni.md#deriváty), patří do `dalsiTok` také na haléře. Daňové příjmy a výdaje derivátů zadejte
samostatně přes `ostatni.derivaty`. Ověřte, že se žádná platba v těchto údajích o toku neopakuje.

## Co když Jan navíc podniká

> Jan má stále obě mzdy. Může si k nim přidat živnost z prvního příkladu a znovu porovnat výdaje?

Navážeme na `"Současný stav"` se mzdami 60 000 a 30 000 Kč měsíčně bez výplaty zisku.
Předpokládáme celoroční vedlejší činnost a splněné podmínky, aby Jan nemusel dodržet
[zdravotní minimum OSVČ](vstup/pojistne.md). V obou variantách podnikáním skutečně přijal
1 500 000 Kč a zaplatil 1 000 000 Kč. Do `dalsiTok` patří jen peníze mimo mzdy z firem.

V [tomtéž souboru](../examples/scenare/spolecnik.md) přejděte na poslední dvě varianty.
U obou ponechte `jan.dalsiTok.zaplaceno = 1 000 000 Kč`. Měňte jen `jan.osvc.vydaje`.

<!-- overit -->
```bash
./alenka porovnej examples/scenare/spolecnik.md --varianta "Navíc živnost, skutečné výdaje" --subjekt jan --ucel tok --striktni
```

**Při doložení skutečných výdajů zůstane Janovi o 37 810 Kč víc.** Roční daň klesne o 15 000 Kč,
důchodové pojistné OSVČ o 16 060 Kč a zdravotní o 6 750 Kč. I se mzdami Janovi zbude
1 134 510 Kč místo 1 096 700 Kč. Obě firmy mají pořád stejné mzdové náklady.

## Když jsou manželé také společníci

> Co se změní, když zbývajících 70 % z výplaty Ateliéru náleží Evě?

Vrátíme se k podkladu `spolecne/novakovi.md`. V této ukázce mají oba manželé mzdu od jiných zaměstnavatelů.
Zajímá nás pouze přírůstek z rozdělení staršího zisku. Předpokládáme přímé podíly dvou českých fyzických osob
ve stejné české společnosti jako v [příkladu výplaty](plany.md#výplata-ze-sro).

[Rodinná firma](../examples/scenare/rodinna-firma.md) uvádí vedle Janových 30 % také
`ucast.eva.podilNaZisku = 70 %`. Ve výpisu uvidíte jednu výplatu rozdělenou mezi dva příjemce.

<!-- overit -->
```bash
./alenka ukaz examples/scenare/rodinna-firma.md --varianta "Výplata oběma"
./alenka porovnej examples/scenare/rodinna-firma.md --subjekt rodina --ucel vyplaty --striktni
```

| Příjemce | Hrubý podíl | Srážka | Čistý podíl |
| --- | ---: | ---: | ---: |
| Jan | 150 000 Kč | 22 500 Kč | 127 500 Kč |
| Eva | 350 000 Kč | 52 500 Kč | 297 500 Kč |
| Rodina | 500 000 Kč | 75 000 Kč | **425 000 Kč** |

Janovi zůstane stejných 127 500 Kč jako v příkladu se dvěma firmami. Tentokrát ale známe i příjemkyni
zbývající části. V rodinném přehledu je 425 000 Kč po srážkách. Přičíst k tomu ještě
Janův podíl nebo zbylý zisk firmy by nadhodnotilo rodinný příjem.

## Kam pokračovat

Co když část podílu drží další firma nebo je součástí majetku svěřenského fondu?
V [příbězích Hany a Filipa](fond-a-holding.md) sledujeme, kdo peníze skutečně obdrží
a kdy se výplata projeví v osobním příjmu.
