# Daňové přiznání a vypořádání daně

[Reference JSON](../vstup.md) · [Scénáře](../scenare.md) · [Výsledky](../vystup.md) · [Dokumentace](../README.md)

[Spustitelný příklad přeplatku](../vystup.md#proč-přeplatek-nesnižuje-roční-daň) ·
[Platební kalendář](../nastroje.md#platební-kalendář)

[Zaokrouhlení a předepsání daně](#zaokrouhlení-a-předepsání-daně) · [Přiznání, platby a peněžní tok](#přiznání-platby-a-peněžní-tok)

## Zaokrouhlení a předepsání daně

Čistý model zachová přesné zlomky koruny. Výchozí režim zaokrouhluje procentní výdaje § 7 po sazbách a § 9
na celé koruny, od poloviny nahoru. Strop darů zůstává přesný v obou režimech. Snížený základ se zaokrouhlí
na stovky dolů (§ 16 odst. 2). Rozdíl jedné stovky znamená na dani podle § 16 rozdíl 15 Kč, v horním pásmu
23 Kč ([otázka 9](../otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).

Daň podle § 16ab je roční vypočtená daň. Při dani do 200 Kč včetně nebo celkových zdanitelných příjmech do 50 000 Kč
včetně (do roku 2022 do 15 000 Kč) se podle § 38b daň nepředepíše. Pole `vybranoSrazkou: true` označuje výjimku
z obou hranic, kdy byla z těchto příjmů skutečně vybrána daň nebo záloha srážkou.

Hrubé příjmy, výdaje a odpočty se zadávají nezáporně, počet měsíců je 0 až 12. Ztráta může vzniknout až
rozdílem příjmů a uznatelných výdajů. Vratky vyžadující záporný vstup jsou mimo rozsah výpočtu.

## Přiznání, platby a peněžní tok

Řádek `podat priznani § 38g` uvede výsledek i důvod. V objektu `priznani` lze potvrdit `soubezniPlatci` a
`prohlaseniUVsech` pro zaměstnání podléhající záloze. Pokud jsou zaměstnání zadaná po měsících a plátci se v
žádném měsíci nepřekrývají, CLI rozpozná postupná zaměstnání. Při chybějících údajích tabulka pojmenuje
potřebný údaj.

V [rozpisu `prace`](prijmy.md#více-vztahů-a-dpč) určí model souběh podle jednotlivých dnů
a prohlášení podle vztahů. U navazujících zaměstnání v jednom měsíci tedy záleží na `od` a `do`.
Pokud uvedete i příznaky v `priznani`, musí odpovídat rozpisu. Výjimkou je `prohlaseniUVsech: true`.

Kdo prohlášení za chybějící měsíce podepsal dodatečně, nejpozději do 15. února následujícího roku, zadá u těchto
měsíců `prohlaseni: false` a v `priznani` hodnotu `prohlaseniUVsech: true` (§ 38k odst. 7). Měsíční zálohy zůstanou
bez slev a povinnost podat přiznání z důvodu chybějícího prohlášení nevznikne.

### Zaplacené zálohy

Pro řádek 91 běžného přiznání zadejte `platbyDane` s částkou `srazeneZalohy` před vrácením přeplatku,
případně `vracenyPreplatek`, `ostatniDanoveZalohy` a `vyplaceneBonusy`. Vynechané volitelné částky činí
nula. Při mzdě 600 000 Kč a zálohách 60 000 Kč vychází přeplatek 840 Kč.

Výslovná nula znamená známou nulovou platbu, vynechaný objekt ponechá řádek neurčený. Při nesplnění paušální
daně patří stejné údaje do `pausalniRezim.zaplaceneZalohy`.

### Roční zúčtování zaměstnavatelem

Kdo nemusí podat přiznání, může do 15. února požádat posledního zaměstnavatele o roční zúčtování. Do varianty přidejte
`rocniZuctovani` s povinným polem `zadost`. Model určí, zda zaměstnavatel zúčtování provede, a spočítá, kolik vyplatí.
Bez tohoto objektu výpočet zůstane u roční daně a `platbyDane`.

- `zadost` je `ano`, nebo `ne`. Bez žádosti i bez přiznání zůstane konečnou daní to, co zaměstnavatelé během roku
  srazili a vyplatili na bonusech (§ 38h odst. 9).
- `doklady` jsou ve výchozím stavu `ano`. Hodnota `ne` znamená, že potvrzení od předchozích zaměstnavatelů nebo doklady
  k nárokům do 15. února chyběly.
- `dodatecneProhlaseni` je seznam čísel plátců, u kterých jste prohlášení za nepodepsané měsíce doplnili po skončení
  roku (§ 38k odst. 7). Do ročního základu pak vstoupí i mzdy a dohody zdaněné srážkou u tohoto plátce a srážka se
  započte jako záloha. Do `platbyDane` ji nepřidávejte. Kdo prohlášení podepsal jen na část roku a nic nedoplňoval,
  použije `prohlaseniUVsech: true` jako výše.
- `priznani` je `zadne`, `misto`, nebo `pozdeji`. Volba `misto` zúčtování vyloučí. Volba `pozdeji` ho nechá proběhnout a
  v přiznání započte už vyplacené částky, takže se každá koruna vypořádá jednou.

U `prace`, `mzdyPoMesicich` a `dpp` sečte model sražené zálohy a vyplacené měsíční bonusy z výplat. Zadané `platbyDane`
mají přednost a u ročního `zamestnani` jsou povinné. Uveďte v nich stav před zúčtováním. Vratku a doplatek bonusu
dopočítá model, proto spolu s objektem nejde zadat `vracenyPreplatek`. Bez `rocniZuctovani` naopak patří do
`vyplaceneBonusy` i doplatek, který už zaměstnavatel vyplatil.

[Dvě práce a pauza mezi nimi](../../examples/scenare/zuctovani.md) ukazují, proč se žádost vyplatí. Měsíční bonus přišel jen v době zaměstnání, roční nárok
na děti platí za celý rok.

| Varianta | Vyplatí zaměstnavatel | Konečná daň po bonusu | Zbude za rok |
| --- | ---: | ---: | ---: |
| Zúčtování v práci | 22 788 Kč | −31 164 Kč | 255 496 Kč |
| Bez žádosti | 0 Kč | −8 376 Kč | 232 708 Kč |
| Přiznání místo zúčtování | 0 Kč | −31 164 Kč | 255 496 Kč |

Přiznání dá stejný výsledek jako zúčtování, peníze ale vrátí až finanční úřad.

Řádek `zuctovani: provede platce` vypíše všechny překážky. Souběh plátců, chybějící prohlášení a další příjmy nad limit
zároveň znamenají povinné přiznání, které ukazuje řádek `podat priznani § 38g`. Dohoda zdaněná srážkou u jiného
zaměstnavatele zúčtování nebrání a zůstane mimo ně.

- Úhrn vratky a doplatku do 50 Kč včetně se nevyplatí, nedoplatek zaměstnavatel nesráží (§ 35d odst. 8 a § 38ch
  odst. 5).
- Při ročních příjmech ze zaměstnání pod šestinásobkem minimální mzdy roční bonus nevznikne, vyplacené měsíční bonusy
  ale zůstanou (§ 35d odst. 6). Přiznání by je naopak vypořádalo, ve výsledku proto uvidíte doplatek.

Bez přiznání má řádek 91 pomlčku a do odvodů i do částky, která zbude, vstupuje konečná daň po zúčtování. JSON uvádí
mezivýsledky v `rocniZuctovani` a vyplacenou částku také v `platby.doplatekZuctovani`. Čistou mzdu, pojistné, daň
a náklad každého zaměstnavatele za rok najdete v `prace.zamestnavatele`. Lhůty doplní
[platební kalendář](../nastroje.md#platební-kalendář).

[Předpoklady zúčtování](../hranice-modelu.md#roční-daň-a-peněžní-tok)

### Další zálohové období

Řádky `zalohy § 38a` uvádějí poslední známou daňovou povinnost z tohoto výpočtu, počet záloh za obvyklé
dvanáctiměsíční zálohové období a výši jedné zálohy. Při změně lhůty přiznání určí skutečný počet a data
plateb [platební kalendář](../nastroje.md#platební-kalendář).

Tabulka je vypíše, jakmile aspoň jedné variantě zálohy vzniknou nebo některá uplatní zápočet v obecném
základu. Doklad JSON uvádí u každé varianty s vypočtenou poslední známou povinností i nulový počet záloh.
Při nulovém počtu má výše jedné zálohy hodnotu `null`.

Při dani 59 160 Kč bez příjmů ze zaměstnání a stejné tříměsíční lhůtě v obou letech jde o dvě zálohy po 23
700 Kč se splatností 15. června a 15. prosince. Výstup `--data` a doklad je uvádějí v
`platby.posledniZnamaDan` a `platby.zalohyDalsiObdobi` s měsícem splatnosti. Varianta s daní rovnou paušální
dani má pomlčky. [Předpoklady výpočtu záloh](../hranice-modelu.md#roční-daň-a-peněžní-tok)

### Přijaté a zaplacené peníze

**Zbude** to, co z přijatých peněz zůstane po zadaných platbách, dani a pojistném za celý rok. Stejně se jmenuje
sloupec v tabulkách. V JSON hledejte `tokPoOdvodech`, na příkazové řádce tuto částku porovná `--ucel tok`
a v průzkumu propojeného plánu cíl `nejvyssiCistyPrijem`.

Volitelný objekt `tok` obsahuje obě částky `prijato` a `zaplaceno` za rok v Kč, před DPFO. U ročního `zamestnani`
vyjděte z peněžní částky před sraženou DPFO. U `mzdyPoMesicich`, `dpp` a `prace` uveďte peněžní plnění před daní i
pojistným. Nepeněžní benefity do `prijato` nepatří. Do plateb zahrňte i peněžní dary, zaplacené úroky a letošní nákupy.
Směna či dřívější pořizovací cena do letošních plateb nevstupují.

Místo zaplacených záloh a doplatků se odečte roční daň po zohlednění nároku na bonus. Výsledek proto nemusí odpovídat
zůstatku na účtu. Při mzdě 600 000 Kč a peněžním daru 10 000 Kč dá `{"prijato":600000,"zaplaceno":10000}` po roční
DPFO 532 340 Kč. U samostatné roční varianty je k tomu potřeba objekt `tok`.
V [propojeném plánu](../propojene-scenare.md#co-když-jan-navíc-podniká) doplňte do `dalsiTok`
jen pohyby, které už model nezahrnul automaticky.

Odečte se také daň z mezd a dohod mimo přiznání a vypočtené pojistné.
Vratku sociálního pojistného zaměstnance uveďte výhradně v `prace.vraceno`. Díky ní zbude víc,
`castky.odvody` zůstanou stejné.
