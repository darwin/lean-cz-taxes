# Zaměstnání, podnikání, nájem a kapitál

[Reference JSON](../vstup.md) · [Scénáře](../scenare.md) · [Výsledky](../vystup.md) · [Dokumentace](../README.md)

[Příklad živnosti](../../examples/scenare/osvc.md) ·
[Šablona vedlejší činnosti](../../examples/sablony/vedlejsi.md) · [Kapitál](prijmy.md#kapitálové-příjmy) ·
[Zahraniční příjmy](prijmy.md#zahraniční-příjmy-a-zápočet)

[Zaměstnání a dohody](#zaměstnání-a-dohody) · [Samostatná činnost](#samostatná-činnost)

## Zaměstnání a dohody

Pro roční daň ze mzdy zadejte `zamestnani` v celých Kč. Pro pojistné a měsíční zálohy zvolte měsíční rozpis.
Stejnou mzdu zadejte jen jednou.

### Měsíční rozpis mzdy

Běžnou mzdu u jednoho zaměstnavatele za měsíc lze zadat polem `mzdyPoMesicich` místo ročního `zamestnani`.
Každá položka má jedinečný `mesic` (1 až 12), `hrubaMzda`, volitelné měsíční `osobni` a `prohlaseni`
(výchozí `true`). Roční základ zahrne součet mezd podléhajících běžné záloze. Roční nároky se zadávají u
varianty.

Tabulka ukáže měsíční zálohy před slevami i po nich, bonusy a oba součty. Skutečné platby z potvrzení patří
do `platbyDane`. Dvanáct mezd po 30 001 Kč dává při základní slevě zálohy 23 340 Kč a roční daň 23 160 Kč.

Bez prohlášení se mzda do 4 499 Kč v letech 2025 a 2026 daní srážkou. Od roku 2027 se mzda do 4 999 Kč daní
samostatnou zálohou. Řádky `mzda 1: druh dane` a `mzda 1: srazka` ukazují druh a částku za leden. Hranice
mzdy a DPP se posuzují odděleně i u stejného plátce.

U mzdy 2 000 Kč a DPP 10 000 Kč bez prohlášení za leden 2026 vychází srážka celkem 1 800 Kč. Částka ze mzdy
mimo roční přiznání je v `castky.danMzdyMimoPriznani`.

Z měsíčních mezd tabulka počítá také pojistné zaměstnance a zaměstnavatele, čistou mzdu a náklad
zaměstnavatele. Pojistné zaměstnavatele uvádí v součtu za rok zvlášť na sociálním a na zdravotním pojištění.
Pojistné zaměstnance vstupuje do součtu odvodů a do peněžního toku po pojistném, do `tok.prijato` proto
patří hrubá mzda.

Dvanáct mezd po 50 000 Kč za rok 2026 dává 42 600 Kč sociálního a 27 000 Kč zdravotního pojistného, po dani
59 160 Kč zbude 471 240 Kč a náklad zaměstnavatele činí 802 800 Kč. Roční údaj `zamestnani` měsíce nezná a
pojistné z něj tabulka nepočítá.

### Zdravotní minimum a souběh s OSVČ

U každé mzdy lze zadat `doplatekZdravotniho`. Je-li potřeba dodržet celé měsíční minimum, zadejte
`"zamestnanec"`, při překážkách na straně zaměstnavatele `"zamestnavatel"`. Při výjimce z minima zadejte
`"zadny"`. **Bez tohoto pole model doplatek nepočítá.** Poměrné minimum za část měsíce ani rozdělení mezi
více zaměstnavatelů nepodporuje.

Například `{"mesic":1,"hrubaMzda":15000,"doplatekZdravotniho":"zamestnanec"}` za rok 2025 dá na řádku
`mzda 1: zdravotni zaklad` částku 20 800 Kč. Řádek `mzda 1: doplatek zdravotniho` ukáže 783 Kč. Doplatek je
už zahrnutý v pojistném zaměstnance 1 458 Kč. Zaměstnavatel hradí 1 350 Kč.

Při souběhu s OSVČ model z mezd odvodí výchozí `pojistne.zakladyZeZamestnani` a v rozpisu `zdravotniZalohy`
výchozí měsíce `zamestnaniSMinimem`, tedy měsíce, ve kterých zdravotní vyměřovací základ dosáhl minimální
mzdy i s případným doplatkem. Zadaná hodnota má přednost.
[Předpoklady](../hranice-modelu.md#pojistné-zaměstnance)

### Dohody o provedení práce

Tuzemské DPP se zadávají do seznamu `dpp`. Pro každého plátce a měsíc uveďte jediný záznam, např.
`{"platce":1,"mesic":1,"odmeny":[6000,6000],"prohlaseni":false}`. Číselné označení plátce je syntetické. Pro
podepsané prohlášení lze zadat měsíční `osobni`. Tabulka ukáže účast na nemocenském pojištění, srážku,
zálohu a bonus.

Příjem bez prohlášení pod rozhodnou částkou se do roku 2026 daní srážkou 15 % zaokrouhlenou dolů, od roku
2027 je samostatným základem pro zálohu zaokrouhlenou nahoru (§ 6 odst. 4 a 18) a řádek `druh dane` uvádí
`samostatna zaloha`. Odměna 10 001 Kč tak dá 1 500 Kč za rok 2026 a 1 501 Kč za rok 2027.

Při souběhu s běžnou měsíční mzdou u téhož plátce zadejte stejné číslo `platce` také u mzdy. DPP od ní
převezme prohlášení. Společnou zálohu i případný bonus pak najdete v řádku mzdy, měsíční slevy se zadávají u
mzdy jen jednou. Bez čísla u mzdy se předpokládá zaměstnavatel odlišný od plátců DPP. Do roční mzdy zapsané
dohody znovu nezahrnujte.

### Zahrnutí srážky do přiznání

Volba `zahrnoutSrazkuDpp` v běžném přiznání zahrne všechny příjmy podle § 6 odst. 4 z předaných DPP i
měsíčních mezd a započte související daň. Předpokladem volby je úplný seznam všech takových příjmů
rezidenta. Srážku z DPP ani z nízké mzdy již nepřičítejte k zálohám z potvrzení.

Daň z dohod mimo roční přiznání najdete v řádku `DPP: dan mimo rocni DPFO` a ve výstupu
`castky.danDppMimoPriznani`. Je součástí odvodů i peněžního toku. Například z hrubé odměny 10 000 Kč při
konečné srážce 1 500 Kč zbude 8 500 Kč. Při zahrnutí dohody do přiznání se daň vypořádá v ročním výpočtu a
mimo něj už nic neodečítáme.
[Finanční správa k souběhu mzdy a dohody u jednoho zaměstnavatele](https://app.fs.gov.cz/dotazy-verejnosti/dotaz/prijem-z-hlavniho-pracovniho-pomeru-a-dpp-u-jednoho-zamestnavatele-3282)

## Samostatná činnost

Do `osvc` rozdělte roční příjmy podle druhu činnosti. Pole `remeslo`, `zivnost`, `najemObchodni` a `jine`
mají při vynechání hodnotu 0 Kč. Přepínač `vydaje` platí pro celou skupinu.

### Výdaje

`skutecneVydaje` určuje daňové výdaje při volbě `skutecne`. Bez něj CLI tuto volbu odmítne, aby opomenutá
částka neznamenala nulové výdaje. Při volbě `pausal` se pole nepoužije a může zůstat pro porovnání variant.

Například `"osvc":{"zivnost":1500000,"vydaje":"skutecne","skutecneVydaje":1000000}` zadává skutečné výdaje.
Příjmy z nájmu podle § 9 mají vlastní skupinu `najem` s poli `prijmy`, `vydaje` a `skutecneVydaje`. U obou
skupin se bez volby používá `"pausal"`. Platby za provoz patří také do
[peněžního toku](platby.md#přiznání-platby-a-peněžní-tok), pokud ho porovnáváte.

### Dřívější ztráty

Do `drivejsiZtraty` lze zadat již pravomocně stanovené ztráty v pořadí požadovaného uplatnění. Položka
obsahuje `rok`, dostupný `zustatek`, částku `uplatnit` a volitelně `vzdani` práva na budoucí odpočet. Model
ukáže skutečný odpočet proti § 7 až 10 a částku převoditelnou do dalšího roku. Zpětný odpočet nepokrývá.

### Změna způsobu uplatnění výdajů

Změní-li poplatník od dalšího roku způsob uplatňování výdajů, patří do roku před změnou `osvc.prechod`,
například `{"pohledavky":200000,"dluhy":50000,"zasoby":0}`. Jde o přechod ze skutečných výdajů na výdaje
procentem z příjmů a o přechod do roku s daní rovnou paušální dani.

Při skutečných výdajích zvýší dílčí základ § 7 pohledávky a nespotřebované zásoby a sníží ho dluhy, při
výdajích procentem z příjmů ho zvýší jen pohledávky (§ 23 odst. 8 písm. b) bod 2 a 3). Tabulka přidá řádek
`uprava zakladu § 23/8` a úprava se promítne do daně i do obou pojistných.

Dopad ukáže varianta odvozená [ze základu](../vstup.md#varianta-ze-základu): živnost s příjmy 1 000 000 Kč a
výdaji 600 000 Kč za rok 2025 zaplatí při pohledávkách 200 000 Kč a dluzích 50 000 Kč o 46 590 Kč více.
Úhradu těchto pohledávek už do příjmů dalšího roku nezahrnujte.
[Předpoklady](../hranice-modelu.md#poplatník-a-příjmy)

### Spolupráce manželů

Spolupracuje-li výhradně manžel, lze zadat původní činnost do `osvc` a připojit např.
`"spoluprace":{"podilProcent":45,"mesicu":6,"manzel":{}}`. Výstup má sloupec pro každou osobu. Plán prodeje
akcií, víceletý výpočet, platební kalendář, výběr paušálního režimu, hledání cíle a profil příjmu vyžadují
jedinou osobu v každé zpracovávané variantě. Variantu se spoluprací odmítnou.

Objekt `manzel` může obsahovat její vlastní běžné vstupy, `umrti` označuje úmrtí některého z obou. Pro
zlomková procenta lze uvést celočíselný čitatel v `podilProcent` a `jmenovatelPodilu`. Model rozdělí každou
kategorii příjmů i výdaje přesně, včetně případného zlomku koruny.

Výdaje paušálem vycházejí z původní činnosti před rozdělením. U ostatních spolupracujících osob zadejte již
přidělené částky. U společných příjmů ověřte § 12. Při nerovném dělení, pro které tento paragraf vyžaduje
prokázanou výši, zvolte skutečné výdaje.

Pole `jine` nezahrnuje autorské příspěvky samostatně zdaněné srážkou podle § 7 odst. 6. Příjem z nájmu ze
společného jmění uveďte celý jen u jednoho z manželů (§ 9 odst. 2).

## Kapitálové příjmy

Do `kapital.ostatni` uveďte ostatní zdanitelné výnosy podle § 8 bez výdajů. Úroky z podnikatelského účtu
mají vlastní pole `kapital.urokyPodnikatelskehoUctu`. Dvojice částek pro zápůjčky, splacené dluhopisy a
zahraniční plnění uvádí [tabulka polí](../vstup.md#výchozí-hodnoty).

## Zahraniční příjmy a zápočet

Volba samostatného základu v roční variantě má podobu `"samostatnyZaklad":{"zahranicniDividendy":100000}`.
Stejné příjmy se do `kapital` znovu nezadávají. Tuzemskou dividendu s konečnou srážkou vypočítá příkaz
`sro`.

Daň sraženou v zahraničí započte seznam `zapocetZahranicniDane`. Každá položka má `stat`, `zaklad`
(`obecny`, výchozí, nebo `samostatny`), `prijem` po souvisejících výdajích, zaplacenou `dan` a
`sazbaSmlouvy`, tedy nejvyšší sazbu v procentech, kterou smlouva o zamezení dvojímu zdanění státu zdroje
dovoluje. Sazbu potvrzuje uživatel, texty smluv model nenese.

Součet příjmů za všechny státy v obecném základu smí dosáhnout nejvýše zdanitelných příjmů podle § 7 až 10
před výdaji po rozdělení spolupráce. U samostatného základu platí mez zadaných zahraničních dividend. Příjem
musí být zároveň zahrnut v příslušném základu, například v `kapital.ostatni` nebo v
`samostatnyZaklad.zahranicniDividendy`.

Model počítá prostý zápočet za každý stát zvlášť se stropem podle § 38f odst. 2 a tabulka přidá řádky
`zapocet § 38f` včetně nezapočtené části.

Dividenda 100 000 Kč se sraženou daní 15 000 Kč v samostatném základu má českou daň 15 000 Kč a po zápočtu
nulový doplatek. Ze sražených 30 000 Kč se při smluvní sazbě 15 % započte 15 000 Kč a 15 000 Kč zůstane
nezapočteno. Obě volby základu lze položit vedle sebe jako dvě varianty.
[Předpoklady](../hranice-modelu.md#poplatník-a-příjmy)

### Část příjmu podle § 10

Při souběhu se zahraničním příjmem podle § 10 rozdělte položku obecného základu v rámci daného státu.
Například `{"stat":"A","prijem":500000,"dan":100000,"sazbaSmlouvy":20,"prijem10":100000,"dan10":20000}`
zahrne do ročního zápočtu celou položku.

Pro zálohy zůstane příjem 400 000 Kč a zahraniční daň 80 000 Kč. Obě pole s koncovkou `10` zadejte společně,
i při nulové dani. Bez nich se celý příjem přiřadí do § 7 až 9. CLI zvlášť kontroluje krytí obou částí
příjmy před výdaji. Samostatný základ se pro zálohy vynechá celý.
