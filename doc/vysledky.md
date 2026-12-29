# Co model počítá a dokazuje

[Dokumentace](README.md) · [Jak číst výsledky](vystup.md) · [Hranice modelu](hranice-modelu.md) · [Ověření](overeni.md) · [Výkladové otázky](otazky.md)

Přehled rozsahu výpočtu, dokázaných vět a konkrétních částek, které z nich plynou. Předpoklady a vynechané případy uvádí
[Hranice modelu](hranice-modelu.md).

[Mzdy, DPPO a DPH](#mzdy-dppo-a-dph) · [Změna příjmu](#věty-o-změně-příjmu) · [Zdravotní](#zdravotní-pojistné-osvč-za-roky-2020-až-2027) · [Důchodové](#důchodové-pojistné-osvč-za-roky-2020-až-2027) · [Paušální režim](#paušální-režim-za-roky-2021-až-2027) · [Body zvratu](#kdy-se-paušální-režim-vyplatí) · [Skoky](#skoky)

## Čistý výpočet a výpočet podle formuláře

Věty v `CzLaw` platí pro čistý model (`"korekce": "zadne"`). Výchozí roční výstup DPFO používá [korekce podle EPO](hranice-modelu.md#korekce-podle-formulářů)
doložené pro období 2020 až 2026. [Samostatné věty](../model/CzFixes/Formulare/Zdp/Dpfo/Theorems.lean) dokazují, že celokorunové výdaje ve všech sazbách i nájmu ponechají
poplatníka beze změny a že zaokrouhlení posune každou částku nejvýše o půl koruny.

Každý rok v tabulce má větu `secondary_threshold_<rok>`. Základy po korekci potvrdilo EPO, pojistné za roky 2020 až 2025
i [přehled ČSSZ](overeni.md#pokrytí-podle-roku). Za rok 2026 ho zatím počítá jen model. Postup krok za krokem ukazuje [článek o 40 haléřích](halere.md).

| Celoroční vedlejší živnost, výdaje 60 % | Čistý základ § 7 | Čisté pojistné | Základ s korekcí | Pojistné s korekcí |
| --- | ---: | ---: | ---: | ---: |
| 2020, příjem 209 007 Kč | 83 602,80 Kč | 0 Kč | 83 603 Kč | 12 208 Kč |
| 2021, příjem 212 644 Kč | 85 057,60 Kč | 0 Kč | 85 058 Kč | 12 422 Kč |
| 2022, příjem 233 467 Kč | 93 386,80 Kč | 0 Kč | 93 387 Kč | 13 638 Kč |
| 2023, příjem 241 942 Kč | 96 776,80 Kč | 0 Kč | 96 777 Kč | 14 132 Kč |
| 2024, příjem 263 799 Kč | 105 519,60 Kč | 0 Kč | 105 520 Kč | 16 949 Kč |
| 2025, příjem 279 339 Kč | 111 735,60 Kč | 0 Kč | 111 736 Kč | 17 948 Kč |
| 2026, příjem 293 801 Kč | 117 520,40 Kč | 0 Kč | 117 520 Kč | 0 Kč |
| 2026, příjem 293 802 Kč | 117 520,80 Kč | 0 Kč | 117 521 Kč | 18 877 Kč |

Pro rok 2020 uvádí tabulka pojistné před snížením za březen až srpen. Po snížení zbývá
[6 100 Kč](../validation/formulare/cssz-osvc-2020.json).

## Rozsah výpočtu

Roční výpočet DPFO za roky 2020 až 2027 vede daňového rezidenta od dílčích základů § 6 až § 10 přes odpočty, daň a slevy
k předepsané dani podle § 38b. Které příjmy, odpočty a slevy zahrnuje, popisují [hranice modelu](hranice-modelu.md#poplatník-a-příjmy).

## Mzdy, DPPO a DPH

- U [souběžných zaměstnání](vstup/prijmy.md#více-vztahů-a-dpč) model přiřadí společný doplatek
  zdravotního pojistného jednomu z plátců. Věta [`allocate_once`](../model/CzLaw/Zdp/Mzdy/Model.lean)
  dokazuje, že při platném výběru plátce je součet přidělených částek roven jednomu doplatku.
- U [daně firmy](dppo.md) dává výpočet bez úprav a odpočtů stejnou daň jako samotná funkce `corporateTax` ([`unchanged`](../model/CzLaw/Zdp/Dppo/Model.lean)).
  [Věty o ztrátách](../model/CzLaw/Zdp/Dppo/Periods.lean) omezují součet uplatněných částek dostupným základem (`forward_bound`) a při zpětném uplatnění
  dostupnou ztrátou (`backward_bound`).
- [Odpisy](dppo.md#majetek) věci nebo stavby pořízené za více než 80 000 Kč dosáhnou přesně její ceny v posledním roce doby
  odpisování, ne dřív ani později. Platí to pro každou odpisovou skupinu a cenu, rovnoměrně
  ([`linear_exact`](../model/CzLaw/Zdp/Odpisy/Duration.lean)) i zrychleně (`accelerated_exact`). Z vozidla M1 s limitem
  se za celou dobu uzná nižší z ceny a 2 000 000 Kč ([`vehicle_limit`](../model/CzLaw/Zdp/Odpisy/Vehicle.lean)). Při
  vyřazení se do výdajů dostane celý zbytek ceny ([`sale_deducts_rest`](../model/CzLaw/Zdp/Odpisy/Annual.lean)).
- U [tuzemské DPH](dph.md) se při stejné sazbě daň ze záloh a doplatku před zaokrouhlením
  sečte na daň z celé zakázky ([`tax_once`](../model/CzLaw/Dph/Tuzemsko/Model.lean)).
  Pokud zálohy nepřesáhnou celkový základ, po vyúčtování se součet základů rovná základu zakázky
  (`settled_base`). V jednom [přiznání](../model/CzLaw/Dph/Tuzemsko/Periods.lean) nemohou současně
  vyjít kladná vlastní daň a kladný nadměrný odpočet (`exclusive`).
- U [služby ze zahraničí](dph.md#služby-ze-zahraničí) je v den vzniku daně příjemce vždy plátcem nebo identifikovanou
  osobou, ať má jakékoli další služby, platby předem a předchozí registraci
  ([`always_liable`](../model/CzLaw/Dph/PrijateSluzby/Model.lean)). Plátci s plným nárokem odpočet přiznanou daň přesně
  vyrovná (`neutral`), identifikované osobě žádný odpočet nevznikne (`no_deduction`). Zálohy, konce let a vyúčtování
  dají dohromady vždy celou cenu (`events_total`).
- [Služba v souhrnném hlášení](dph.md#služby-do-zahraničí) nikdy nevstoupí do obratu a neplátce se s ní vždy stane
  identifikovanou osobou ([`reported_abroad`](../model/CzLaw/Dph/PoskytnuteSluzby/Model.lean)). Hodnoty na řádcích 21 a 26
  nemění daň ani odpočet ([`untaxed_neutral`](../model/CzLaw/Dph/Tuzemsko/Periods.lean)).

Rozsah jednotlivých vět je užší než celý výpočet. [Porovnání s formuláři a příklady](overeni.md#pokrytí-podle-roku)
uvádí zvlášť, která čísla jsme ověřili na vnějších podkladech.

## Věty o změně příjmu

Z [vlastností sazby](../model/CzLaw/Zdp/Dpfo/Properties.lean) vycházejí důkazy
o [čistém příjmu zaměstnance](../model/CzLaw/Zdp/Dpfo/Employee.lean).

- Každých dalších 100 Kč základu zvýší daň podle § 16 nejvýše o 23 Kč.
- Zaměstnanci bez dětí se sraženou zálohou po dani zůstane uvnitř jedné stovky celý přírůstek mzdy. Po přechodu přes
  stovku může zbýt nejvýše o 22 Kč méně. Této meze dosáhne zvýšení mzdy z 2 000 099 na 2 000 100 Kč.
- S dětmi přibývá zánik bonusu pod 100 Kč. V roce 2026 pak může zaměstnanci se sraženou zálohou po zvýšení mzdy zbýt
  nejvýše o 121 Kč méně. Dokud mzda nepřesáhne hranici vyšší sazby, je to nejvýše 113 Kč (`parent_more_pays`). Platí to
  pro jakékoli děti a slevy podle § 35ba. Obě meze opravdu nastanou.

Podnikateli s celoroční hlavní činností a skutečnými výdaji v roce 2026 nezbude méně peněz nikdy, když zisk stoupne
aspoň o 418 Kč ([`more_profit_pays`](../model/CzLaw/Zdp/PausalniRezim/BreakEven.lean)). Platí to pro jakékoli slevy a
děti. Menší zvýšení může být ztrátové. Se základní slevou zbude ze zisku 207 000 Kč o 209 Kč méně než z 206 999 Kč,
protože [daň do 200 Kč](nastroje.md#rezervy-do-zákonných-hranic) se neplatí. Ztrátu vyrovná až zisk 207 239 Kč.
U vedlejší činnosti mez neplatí, [vznik účasti](#důchodové-pojistné-osvč-za-roky-2020-až-2027) na důchodovém pojištění
zvedne odvody víc.

U zaměstnance s jedním dítětem, základní slevou a sraženou zálohou známe pro rok 2026
[všechny poklesy](../model/CzLaw/Zdp/Dpfo/Cliffs.lean) až po hranici vyšší sazby (`one_kid_drops`). Méně může zbýt
jen po koruně, která doplní celou stovku.

| Roční mzda po zvýšení o korunu | O kolik zbude méně |
| --- | ---: |
| Do 205 600 Kč | nic |
| Každá stovka od 205 700 do 306 200 Kč | 14 Kč |
| 306 300 Kč, bonus klesne pod 100 Kč a zanikne | 113 Kč |
| Každá stovka od 306 400 do 306 900 Kč | nic |
| 307 000 Kč | 5 Kč |
| Každá další stovka do hranice vyšší sazby | 14 Kč |

Bez sražené zálohy přibude skok v místě, kde daň přesáhne [200 Kč podle § 38b](nastroje.md#rezervy-do-zákonných-hranic).
Vlastní variantu projde [průběh přes rozsah příjmu](nastroje.md#průběh-odvodů-přes-rozsah-příjmu), nejbližší zánik bonusu
ukážou [rezervy](nastroje.md#rezervy-do-zákonných-hranic).

Podnikateli, který v roce 2027 poprvé zaeviduje tržbu a uplatní jen základní slevu, vyjde nulová daň až do zisku
238 999 Kč ([`sales_registration_zero_tax`](../model/CzLaw/Zdp/Dpfo/CreditTheorems.lean)). Bez
[slevy na evidenci tržeb](vstup/prijmy.md#sleva-na-evidenci-tržeb) je to do 205 699 Kč.

## Zápočet zahraniční daně a volba základu

V [modulu pro § 38f](../model/CzLaw/Zdp/Dpfo/ForeignCredit.lean) věta `simpleCredit_bounds` omezuje zápočet za stát
zdola nulou a shora zaplacenou daní i českou daní připadající na daný příjem. Předpokládá nezápornou daň,
příjem a smluvní sazbu. Při nekladném základu je zápočet nulový. Strop zaokrouhlený podle formuláře musí
zůstat nezáporný.

Podle `foreignCredit_le_paid` nepřekročí zápočet za všechny státy úhrn zaplacených daní.
Věta `computeCredited_unclaimed_nonneg` dokazuje nezápornost nezapočtené částky za oba základy dohromady.
Pro tyto dvě meze stačí nezáporné zahraniční daně bez ohledu na způsob zaokrouhlení stropu.

Věta `dividend_choice_2026` porovnává [obě volby základu](vstup/prijmy.md#zahraniční-příjmy-a-zápočet)
u hrubé zahraniční dividendy 200 000 Kč při pouhé základní slevě na poplatníka.
Tabulka uvádí roční českou daň v Kč před vypořádáním záloh. Rozdíl je samostatný základ minus obecný.

| Mzda v Kč | Zahraniční srážka v Kč | Obecný základ | Samostatný základ | Rozdíl |
| ---: | ---: | ---: | ---: | ---: |
| 2 400 000 | 30 000 | 396 136 | 380 136 | −16 000 |
| 0 | 0 | 0 | 30 000 | +30 000 |

V prvním případě se při smluvní sazbě 15 % v obou variantách započte celá srážka. Přesun dividendy
z pásma 23 % do samostatného základu se sazbou 15 % ušetří osm procentních bodů z dividendy.
Ve druhém případě pokryje základní sleva celou daň v obecném základu. Proti dani ze samostatného základu
se sleva neuplatní.

Shodu dokládá [věta `equal_example`](../model/CzLaw/Zdp/Dpfo/DividendChoice.lean). Při mzdě 600 000 Kč,
dividendě 100 000 Kč a srážce 15 000 Kč vychází v obou případech 59 160 Kč.

### Jak vysvětlit rozdíl

Věta `difference_eq` porovnává roční daň `annualNet` podle pravidel od roku 2021 při mzdě a jedné způsobilé
dividendě s prostým zápočtem, včetně nulové srážky. Předpokládá jen základní slevu a žádné odpočty.
V obou variantách musí § 38b ponechat vypočtenou daň. Například u samotné dividendy 100 Kč bez srážky
v samostatném základu by v roce 2026 zrušil daň 15 Kč (`unassessed_example`).

**Samostatný základ minus obecný = S − Δ + G − Z + U − V.**

- S je daň podle § 16a a Δ přírůstek daně podle § 16 po přidání dividendy, obojí před zápočtem a slevou.
- G a Z jsou skutečná snížení daně zápočtem v obecném a samostatném základu, tedy rozdíl daně před zápočtem a po něm.
  Obě se na celé koruny zaokrouhlí nahoru zvlášť. Při různých zápočtech záleží i na rozdílu G − Z.
- U a V jsou nevyužité části základní slevy u samotné mzdy a u mzdy s dividendou po zápočtu.

Záporný výsledek znamená úsporu, nula shodu a kladný výsledek zvýšení (`comparison`). U dividendy
100 × n Kč se stejným účinným zápočtem platí dvě zvláštní pravidla. Dosáhl-li již zaokrouhlený základ mzdy
hranice vyšší sazby a sleva je v obou případech vyčerpaná, úspora je 8 × n Kč (`high`). Ve spodním pásmu
včetně dividendy je rozdíl U − V (`low`). Při stejné nevyužité slevě jsou obě daně shodné.

Věty platí pro čistý model. Nezahrnují bonus na děti ani vypořádání záloh. V `CzFixes` může zápočet změnit
[zaokrouhlení koeficientu a stropu](hranice-modelu.md#korekce-podle-formulářů) v obecném základu i strop 15 % příjmů v samostatném.
Dokládají to přílohy č. 3 a 4 [do roku 2023](../validation/formulare/dpfdp6-prilohy.json)
i [od roku 2024](../validation/formulare/dpfdp7-prilohy.json). Chování formuláře za rok 2027 z nich nevyvozujeme.

## Zdravotní pojistné OSVČ za roky 2020 až 2027

Modul [`model/CzLaw/ZdravotniPojistne/Osvc/`](../model/CzLaw/ZdravotniPojistne/Osvc/). Vyměřovacím základem je 50 % dílčího základu § 7, nejméně však minimální
vyměřovací základ. V příkladech za rok 2026 činí minimum 24 483,50 Kč za každý kalendářní měsíc, ve kterém pro OSVČ
platil, za celý rok 293 802 Kč. Pojistné činí 13,5 % a zaokrouhluje se na celé koruny nahoru. Částky v odrážkách platí
pro rok 2026.

- Věty dokazují, že pod hranicí minima už nižší základ pojistné nesníží: s minimem po celý rok činí pojistné 39 664 Kč
  až do dílčího základu 587 604 Kč včetně ztráty.
- Každých dalších 1 000 Kč základu zvýší pojistné nejvýše o 68 Kč.
- Živnosti s příjmy 1 500 000 Kč ušetří skutečné výdaje 1 000 000 Kč proti paušálu 15 000 Kč na dani. Na pojistném
  ušetří s minimem po celý rok jen 836 Kč, bez minima 6 750 Kč.

## Důchodové pojistné OSVČ za roky 2020 až 2027

Modul [`model/CzLaw/SocialniPojistne/Osvc/`](../model/CzLaw/SocialniPojistne/Osvc/). Pojistné na důchodové pojištění a příspěvek na státní politiku
zaměstnanosti činí 29,2 % vyměřovacího základu. Model vezme 55 % dílčího základu § 7, uplatní minimum a maximum a
zaokrouhlí vyměřovací základ na celé koruny nahoru (§ 5d). Částky v odrážkách platí pro rok 2026.

- Hlavní činnost zakládá účast na pojištění vždy. V příkladech za rok 2026 činí její celoroční minimální vyměřovací
  základ 205 668 Kč a pojistné z něj 60 056 Kč platí OSVČ až do dílčího základu 373 941 Kč včetně ztráty.
- Vedlejší činnost zakládá účast až od rozhodné částky a věty dokazují její přesnou hranici: při celoroční vedlejší
  činnosti a dílčím základu 117 520 Kč účast nevzniká a neplatí se nic, při 117 521 Kč vzniká a pojistné činí 18 877 Kč.
- Při šesti měsících hlavní a šesti měsících vedlejší činnosti bez vyloučených měsíců rozhoduje polovina ročního
  základu. Při celkovém základu 117 513 Kč vyjde roční pojistné 30 028 Kč, při 117 514 Kč už 39 466 Kč.
- Při jediném druhu činnosti zvýší každých dalších 1 000 Kč základu účastníkovi pojistné nejvýše o 161 Kč. Roční
  pojistné nepřekročí 686 322 Kč.
- Živnosti s příjmy 1 500 000 Kč ušetří skutečné výdaje 1 000 000 Kč proti paušálu na důchodovém pojistném 16 060 Kč.
- Věty rozlišují také měsíční minimální zálohy a roční pojistné. Při hlavní činnosti po celý rok zaplatí OSVČ na
  minimálních zálohách 5 720 Kč do června a 5 005 Kč od července celkem 64 350 Kč, o 4 294 Kč víc než roční pojistné. Na
  žádost podle zákona č. 90/2026 Sb. jí správa vrátí 4 290 Kč už v roce 2026.

## Paušální režim za roky 2021 až 2027

Modul [`model/CzLaw/Zdp/PausalniRezim/`](../model/CzLaw/Zdp/PausalniRezim/). Model určí rozhodné příjmy každého pásma podle skladby příjmů ze samostatné
činnosti, přípustná pásma, zda je daň rovna paušální dani a roční částku daně a pojistného.

- V příkladech za rok 2026 činí měsíční paušální zálohy 9 162, 16 745 a 27 139 Kč, shodně s částkami Finanční správy.
  Souhlasí i snížení zálohy prvního pásma z 9 984 Kč a přeplatek 4 932 Kč po šesti zálohách v původní výši.
- Dvanáct předepsaných záloh stejného pásma převýší roční částku modelu o 16, 4 a 2 Kč.
  [Vypořádání a zaokrouhlení](otazky.md#10-roční-pojistné-v-paušálním-režimu)
- U živnosti s výdaji 60 % končí první pásmo na příjmech 1 500 000 Kč. Při příjmu o korunu vyšším a včasném oznámení
  druhého pásma vzrostou roční daň a pojistné o 91 008 Kč. Bez oznámení se daň vypočte běžně.
- Živnosti s příjmy 1 500 000 Kč a platbami 1 000 000 Kč, které jsou zároveň skutečnými výdaji, zbude po řádném
  zaplacení dvanácti měsíčních záloh prvního pásma 390 056 Kč. Výpočet z ročních základů dává 390 072 Kč. Při běžném
  zdanění zbude se skutečnými výdaji 335 876 Kč a s výdaji paušálem 303 980 Kč.

## Kdy se paušální režim vyplatí

Pro rok 2026 a celoroční hlavní OSVČ s obecným minimem, bez dalších příjmů a odpočtů, udává tabulka první zisk v celých
Kč, při kterém je příslušné pásmo přísně výhodnější než běžné zdanění. Poplatník musí splnit podmínky pásma. Každá buňka
uvádí hranici podle roční částky modelu a podle dvanácti skutečně uhrazených záloh stejného pásma. Děti uplatňuje jeden
rodič v pořadí od prvního dítěte po celý rok, bez ZTP/P. [Důkaz pro libovolný zisk a nezáporné skutečné výdaje](../model/CzLaw/Zdp/PausalniRezim/BreakEven.lean)

| Celoroční nároky vedle základní slevy | I. pásmo | II. pásmo | III. pásmo |
| --- | ---: | ---: | ---: |
| Pouze základní sleva | 273 700 / 273 800 | 613 001 / 613 019 | 942 900 / 942 900 |
| Jedno dítě | 374 500 / 374 526 | 653 219 / 653 237 | 983 100 / 983 106 |
| Dvě děti | 446 344 / 446 400 | 712 273 / 712 291 | 1 042 149 / 1 042 161 |
| Tři děti | 536 000 / 536 015 | 785 900 / 785 900 | 1 115 800 / 1 115 800 |
| Manžel | 405 500 / 405 573 | 678 700 / 678 712 | 1 008 600 / 1 008 600 |
| Manžel a jedno dítě | 454 470 / 454 500 | 718 917 / 718 934 | 1 048 800 / 1 048 801 |
| Manžel a dvě děti | 526 300 / 526 395 | 777 970 / 777 986 | 1 107 846 / 1 107 852 |
| Manžel a tři děti | 610 900 / 610 928 | 851 600 / 851 600 | 1 181 497 / 1 181 500 |

Bez rodinných slev a při zisku 613 000 Kč se roční částka druhého pásma právě rovná běžným odvodům. Při příjmu 1 500 000
Kč přestává mít první pásmo výhodu v ročním srovnání od skutečných výdajů 1 226 301 Kč. Při 60% výdajovém paušálu
překročí běžné odvody roční částku prvního pásma v čistém modelu při příjmu 684 250 Kč. Výchozí režim za rok 2026 posune
tuto hranici na 684 249 Kč.

## První pásmo proti živnosti s 60% výdaji

Tabulka uvádí výsledek čistého modelu pro celoroční hlavní činnost s běžnými minimy, jedinou živností a základní slevou.
Od uvedené hranice je součet roční daně a obou pojistných přísně nižší. V letech 2021 a 2022 platí výsledek
do 1 000 000 Kč tržeb, od roku 2023 do 1 500 000 Kč včetně.

| Rok | Poslední tržby před hranicí | Běžné odvody před hranicí | První výhodnější tržby | Běžné odvody na hranici | Roční odvody prvního pásma |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2021 | 546 999 Kč | 65 618 Kč | 547 000 Kč | 65 633 Kč | 65 618 Kč |
| 2022 | 601 749 Kč | 71 911 Kč | 601 750 Kč | 71 926 Kč | 71 921 Kč |
| 2023 | 613 749 Kč | 74 476 Kč | 613 750 Kč | 74 491 Kč | 74 489 Kč |
| 2024 | 649 749 Kč | 89 966 Kč | 649 750 Kč | 89 981 Kč | 89 970 Kč |
| 2025 | 676 999 Kč | 104 575 Kč | 677 000 Kč | 104 590 Kč | 104 577 Kč |
| 2026 | 684 249 Kč | 109 920 Kč | 684 250 Kč | 109 935 Kč | 109 928 Kč |
| 2027 | 692 499 Kč | 115 906 Kč | 692 500 Kč | 115 921 Kč | 115 918 Kč |

`python3 tools/find_boundary.py --rok 2026` najde hranici průchodem celého pásma s vypnutými korekcemi a porovná ji s
výsledkem Leanu. Průchod sdílí se [zpětným výpočtem](nastroje.md#zpětný-výpočet). Věta `trade_flat_cheaper_iff` dokazuje ekvivalenci pro každý
celokorunový příjem v rozsahu pásma ve všech sedmi letech. Používá přesné zlomkové výdaje a roční zaokrouhlení
pojistného. Výstup připojí použité výklady včetně `flat-expenses.precision` a `flat-tax.rounding`.
[Důkaz hranice](../model/CzLaw/Zdp/PausalniRezim/TradeBoundary.lean) vychází z
[monotonie běžných odvodů](../model/CzLaw/Zdp/PausalniRezim/Levies.lean).

## Skoky

Při zvýšení ceny cenných papírů ze 100 000 na 100 001 Kč může po dani zbýt o 7 499 Kč méně. Modul `Cliffs.lean`
dokazuje i celé pásmo cen do bodu zvratu pro tento scénář.

## Nálezy v textu zákona

§ 35c odst. 7 odkazuje na „maximální výši daňového bonusu podle odstavce 3“, kterou odstavec 3 od 1. 1. 2021 neobsahuje.
Nález ověřuje [`tools/findings.py`](../tools/findings.py) při každém `just check`. [Otázka 7](otazky.md#7-osiřelý-odkaz-v--35c-odst-7)

§ 23a odst. 5 písm. c) a § 23c odst. 8 písm. c) odkazují i po 1. 1. 2026 na § 34 odst. 5, který od tohoto dne v zákoně
není. Další odkazy bez cíle v sousedních předpisech uvádí [evidence](../validation/odkazy.json), hledá je
[kontrola odkazů](overeni.md#odkazy-mezi-ustanoveními).
