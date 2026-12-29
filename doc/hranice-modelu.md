# Hranice modelu

[Dokumentace](README.md) · [Jak číst výsledky](vystup.md) · [Ověření](overeni.md) · [Výkladové otázky](otazky.md)

Co model předpokládá, co přebírá ze vstupu a co nepočítá. Formát vstupního souboru a jednotlivá pole popisuje
[Vstupní JSON](vstup.md), výkladová rozhodnutí [Výkladové otázky](otazky.md).

Roční výpočet DPFO včetně mezd a dohod, pojistného OSVČ a OBZP pokrývá roky 2020–2027. Paušální režim začíná rokem 2021.
Pro roky 2020–2027 lze samostatně spočítat registraci k DPH i daň z dokladů včetně služeb přes hranice. U DPPO rozhoduje
začátek kalendářního, hospodářského nebo kratšího přechodného období. Co se v roce 2027 liší, shrnuje [Rok 2027](#rok-2027).
Číselné příklady níže bez vyznačeného roku odpovídají výchozímu období 2026.

## Která omezení se mě týkají?

Začněte u své situace. Podrobnosti o jednotlivých polích najdete v [referenci vstupu](vstup.md).
[Přehled podle roku](overeni.md#pokrytí-podle-roku) odlišuje zavedené parametry od porovnání s formulářem.

| Situace | Zkontrolujte před výpočtem | Podrobnosti |
| --- | --- | --- |
| Příjmy domácnosti | Rezidentství, druh příjmu, souběhy a oprávnění k odpočtům | [Poplatník a příjmy](#poplatník-a-příjmy) · [Nezdanitelné části základu](#nezdanitelné-části-základu) · [Slevy a zvýhodnění na děti](#slevy-a-zvýhodnění-na-děti) |
| Prodeje a dary | Roční úhrny, délku držby a výjimky z osvobození | [Ostatní příjmy a osvobození](#ostatní-příjmy-a-osvobození) |
| Mzda a dohody | Měsíční rozpis, zdravotní minimum a další krytí | [Pojistné zaměstnance](#pojistné-zaměstnance) · [Zdravotní pojistné OBZP](#zdravotní-pojistné-obzp) |
| Podnikání | Druh činnosti, výjimky z minima a měsíce pro každé pojistné | [Zdravotní pojistné OSVČ](#zdravotní-pojistné-osvč) · [Důchodové pojistné OSVČ](#důchodové-pojistné-osvč) |
| Změna režimu nebo formy | Podmínky pásma, rozpočet společnosti a vznik plátcovství | [Paušální režim](#paušální-režim) · [Mzda a dividenda jednočlenné s.r.o.](#mzda-a-dividenda-jednočlenné-sro) · [Obrat pro registraci k DPH](#obrat-pro-registraci-k-dph) |
| Daň firmy | Délku období, úpravy výsledku hospodaření, odpisy a pořadí ztrát | [Daň z příjmů právnických osob](#daň-z-příjmů-právnických-osob) |
| DPH | Vznik plátcovství, data plnění a plateb, nárok na odpočet, místo plnění | [Doklady, odpočet a platby](#doklady-odpočet-a-platby) · [Služby přes hranice](#služby-přes-hranice) · [Prodej spotřebitelům do EU](#prodej-spotřebitelům-do-eu) |
| Daň z nemovitých věcí | Koeficienty obce, stav k 1. lednu a podmínky osvobození | [Daň z nemovitých věcí](#daň-z-nemovitých-věcí) |
| Kolik a kdy zaplatím | Zaplacené zálohy, peněžní tok a použitou lhůtu | [Roční daň a peněžní tok](#roční-daň-a-peněžní-tok) · [Lhůty a splatnost](#lhůty-a-splatnost) |
| Rok a zdroje údajů | Omezení roku 2027 a předpoklady dalších let | [Rok 2027](#rok-2027) · [Rok bez vyhlášených parametrů](#rok-bez-vyhlášených-parametrů) |
| Výsledek se liší od formuláře | Použitou korekci a výkladové předpoklady v dokladu | [Korekce podle formulářů](#korekce-podle-formulářů) · [Identifikátory výkladů v dokladu](#identifikátory-výkladů-v-dokladu) |

## Parametry jednotlivých let

| Vybrané hodnoty | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | 2027 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Průměrná mzda pro zákonné limity | 34 835 Kč | 35 441 Kč | 38 911 Kč | 40 324 Kč | 43 967 Kč | 46 557 Kč | 48 967 Kč | 51 663 Kč |
| Měsíční minimální mzda | 14 600 Kč | 15 200 Kč | 16 200 Kč | 17 300 Kč | 18 900 Kč | 20 800 Kč | 22 400 Kč | 24 900 Kč |
| Roční hranice vyšší sazby DPFO | solidární zvýšení nad 1 672 080 Kč | 1 701 168 Kč | 1 867 728 Kč | 1 935 552 Kč | 1 582 812 Kč | 1 676 052 Kč | 1 762 812 Kč | 1 859 868 Kč |
| Základní sleva na poplatníka | 24 840 Kč | 27 840 Kč | 30 840 Kč | 30 840 Kč | 30 840 Kč | 30 840 Kč | 30 840 Kč | 30 840 Kč |
| Roční zvýhodnění na druhé dítě | 19 404 Kč | 22 320 Kč | 22 320 Kč | 22 320 Kč | 22 320 Kč | 22 320 Kč | 22 320 Kč | 22 320 Kč |
| Roční zvýhodnění na třetí a každé další dítě | 24 204 Kč | 27 840 Kč | 27 840 Kč | 27 840 Kč | 27 840 Kč | 27 840 Kč | 27 840 Kč | 27 840 Kč |
| Nejvyšší odpočet darů ze základu | 30 % | 30 % | 30 % | 30 % | 30 % | 30 % | 30 % | 15 % |
| Limit příležitostných příjmů | 30 000 Kč | 30 000 Kč | 30 000 Kč | 30 000 Kč | 50 000 Kč | 50 000 Kč | 50 000 Kč | 50 000 Kč |
| Limit příležitostných darů od jednoho dárce | 15 000 Kč | 15 000 Kč | 15 000 Kč | 15 000 Kč | 50 000 Kč | 50 000 Kč | 50 000 Kč | 50 000 Kč |
| Přiznání při příjmech nad | 15 000 Kč | 15 000 Kč | 15 000 Kč | 50 000 Kč | 50 000 Kč | 50 000 Kč | 50 000 Kč | 100 000 Kč |
| Přiznání zaměstnance při jiných příjmech nad | 6 000 Kč | 6 000 Kč | 6 000 Kč | 20 000 Kč | 20 000 Kč | 20 000 Kč | 20 000 Kč | 40 000 Kč |
| Sociální pojistné zaměstnance | 6,5 % | 6,5 % | 6,5 % | 6,5 % | 7,1 % | 7,1 % | 7,1 % | 7,1 % |
| Měsíční hranice účasti u DPP | nad 10 000 Kč | nad 10 000 Kč | nad 10 000 Kč | nad 10 000 Kč | nad 10 000 Kč | 11 500 Kč | 12 000 Kč | [12 500 Kč](../sources/esbirka/sb-2026-184/2026-10-13.md) |
| Měsíční hranice účasti u DPČ | 3 000 Kč | 3 500 Kč | 3 500 Kč | 4 000 Kč | 4 000 Kč | 4 500 Kč | 4 500 Kč | 5 000 Kč |
| Celoroční rozhodná částka vedlejší OSVČ | 83 603 Kč | 85 058 Kč | 93 387 Kč | 96 777 Kč | 105 520 Kč | 111 736 Kč | 117 521 Kč | 123 991 Kč |
| Důchodový základ OSVČ z dílčího základu § 7 | 50 % | 50 % | 50 % | 50 % | 55 % | 55 % | 55 % | 55 % |
| Důchodové minimum hlavní OSVČ z průměrné mzdy | 25 % | 25 % | 25 % | 25 % | 30 % | 35 % | 35 % | 35 % |
| Paušální záloha prvního pásma po vypořádání změn během roku | nevznikla | 5 469 Kč | 5 994 Kč | 6 208 Kč | 7 498 Kč | 8 716 Kč | 9 162 Kč | 9 661 Kč |
| Sazba daně firmy | 19 % | 19 % | 19 % | 19 % | 21 % | 21 % | 21 % | 21 % |
| Sazby DPH | 21, 15 a 10 % | 21, 15 a 10 % | 21, 15 a 10 % | 21, 15 a 10 % | 21 a 12 % | 21 a 12 % | 21 a 12 % | 21 a 12 % |

Předpoklady jednotlivých funkcí označuje v kódu komentář `-- MODEL:`.

## Rok 2020

- [Mzda](vstup/prijmy.md#zaměstnání-a-dohody) vstupuje do základu § 6 včetně povinného pojistného zaměstnavatele.
  Bez potvrzení odhadujeme pojistné z ročního úhrnu u jednoho zaměstnavatele. Měsíční rozpis umožňuje
  zohlednit účast na pojištění, zaokrouhlení jednotlivých měsíců a dosažení maxima. Slevy na pojistném základ nesnižují
  (§ 6 odst. 12). Příspěvky zaměstnavatele na povinné pojištění v jiném státě EU, EHP nebo Švýcarsku měsíční rozpis
  nepočítá, u ročního `zamestnani` je zadejte do `povinnePojistne`.
- Solidární zvýšení činí 7 % z části součtu hrubých příjmů podle § 6 a výsledku § 7 nad roční hranicí z tabulky.
  Letošní ztrátu ze samostatné činnosti pro tento účel uplatňujeme vždy. Uplatněná ztráta z minulých let snižuje součet
  nejvýše o výsledek § 7 ([otázka 34](otazky.md#34-ztráta-z-minulých-let-a-solidární-zvýšení-v-roce-2020--16a)). Při měsíční záloze je hranice 139 340 Kč.
  Povinnost podat přiznání vyvolá až roční zvýšení. Při zápočtu zahraniční daně do výpočtu vstupuje včetně haléřů.
- Bonus na děti je omezen 60 300 Kč ročně a 5 025 Kč měsíčně. Samostatný základ pro zahraniční dividendy
  i paušální režim nabídne až rok 2021.
- U [pojistného OSVČ](vstup/pojistne.md#březen-až-srpen-2020) rozlišujeme snížení ročního důchodového pojistného
  podle [zákona č. 136/2020 Sb.](../sources/esbirka/sb-2020-136/2020-03-27.md) a zápočet zdravotních záloh
  podle [§ 28c](../sources/esbirka/sb-1992-592/2020-06-01.md). Zkrácený vstup předpokládá minimální zálohu
  právě v měsících s minimem. Pro jinou výši záloh zadejte rozpis. Zálohu zaplacenou za březen 2020 zákon přesouvá na
  září (§ 28c odst. 7), v ročním úhrnu `zaplaceno` se tím nic nemění.
- Uvádíme zákonné lhůty pro přiznání a přehledy. Pro zdravotní pojišťovnu platí
  [zvláštní lhůta podle § 28d](../sources/esbirka/sb-1992-592/2021-04-10.md) do 2. srpna 2021.
  [Prominutí sankcí při pozdějším podání](https://financnisprava.gov.cz/cs/financni-sprava/novinky/novinky-2021/danova-priznani-rozcestnik-terminu)
  zákonnou lhůtu neposouvá. Model neposuzuje splnění podmínek prominutí.
- U firmy volíme pro majetek pořízený a technické zhodnocení dokončené v roce 2020 limit 80 000 Kč
  a mimořádné odpisy připouštíme už při pořízení v tomto roce podle
  [čl. XII bodů 14 a 16 zákona č. 609/2020 Sb.](../sources/esbirka/sb-2020-609/2021-01-01.md).

<a name="rok-2021"></a><a name="rok-2022"></a><a name="rok-2023"></a><a name="rok-2024"></a>

## Roky 2021 až 2024

- **2021** · Vyšší zvýhodnění na druhé a další dítě zavedl během roku
  [čl. IV zákona č. 285/2021 Sb.](../sources/esbirka/sb-2021-285/2021-07-28.md) U záloh se včetně prosince používá
  dvanáctina dřívějších 19 404 Kč a 24 204 Kč. Bonus na výplatní pásce je nejvýše 5 025 Kč.
  Roční bonus tento strop nemá.
- **2021 a 2022** · [Paušální režim](#paušální-režim) má jedinou zálohu a nižší hranice příjmů.
- **Do roku 2023** · Slevu na studenta, školkovné a samostatné odpočty na penzi a životní pojištění popisují
  [odpočty a slevy](vstup/rodina.md#rok-2023). Splnění podmínek potvrzuje zadavatel.
- **Do roku 2024** · [Obrat pro registraci k DPH](dph.md#obrat-v-letech-2020-až-2024) se sčítá až za dvanáct měsíců
  a v listopadu 2022 se změnil limit. Samotný roční příjem OSVČ nestačí, proto vynecháváme
  orientační upozornění `obratDph`.
- **Do roku 2024** · Převody [kryptoaktiv](vstup/ostatni.md#kryptoaktiva-do-roku-2025) nemají osvobození podle hodnoty
  ani délky držby. Na dlouhodobé cenné papíry a podíly se ještě nevztahuje strop 40 mil. Kč.
- **2024** · Oznámení prostředků na bydlení po prodeji nemovitosti se řídí
  [přechodným ustanovením](../sources/esbirka/sb-2024-163/2024-07-01.md).
- **2024** · [Přiznání v EPO](../validation/formulare/dpfdp7-prilohy.json) a
  [přehled ČSSZ](../validation/formulare/cssz-osvc-2024.json) dokládají dopad zaokrouhlení výdajů na účast vedlejší
  OSVČ. Pro [čistý model](vstup.md#korekce-podle-formulářů) zvolte `korekce = "zadne"`.
  [Čtyřletý příklad](../examples/scenare/roky-2024.md) ukazuje přenos přehledů.

## Korekce podle formulářů

Právní model `CzLaw` počítá přesně podle výkladů popsaných níže. Při [výchozí volbě](vstup.md#korekce-podle-formulářů) `"korekce": "formulare"` používá
roční výpočet DPFO navíc modul [`CzFixes.Formulare`](../model/CzFixes/Formulare.lean). Korekce dokládají [běhy EPO za období 2020 až 2026](overeni.md#pokrytí-podle-roku). Pro jiné roky
a odhady je použití stejného postupu neověřené. Volba `"korekce": "zadne"` ponechá jen čistý model.

- `formular.vydaje-7` a `formular.vydaje-9` zaokrouhlí výdaje po uplatnění stropu na celé koruny od poloviny nahoru.
  Vstup v celých Kč má jednu částku za sazbu. Více řádků stejné sazby v EPO může po jednotlivém zaokrouhlení dát
  jiný součet. Každá změna má v dokladu vlastní řádek, i když se rozdíly v součtu vyruší. Skutečné výdaje,
  úspěšný paušální režim a ručně vyplňovaný odpočet darů zůstávají beze změny.
- Při spolupráci zaokrouhlíme vlastní výdaje každého z manželů před rozdělením. Podíl může být opět zlomkem koruny.
  Řádky 107 a 108 vyplňuje poplatník, proto podíl dál nezaokrouhlujeme. Změnu převáděných výdajů uvádějí oba sloupce.
  Z výsledného základu se počítá i pojistné. Zvláštní zaokrouhlení pro přenos do přehledu není doložené.
- `formular.koeficient-zapoctu` zaokrouhlí pro každý stát v obecném základu podíl na řádku 324 na dvě desetinná místa
  procent a strop na řádku 325 na haléře.
  V [doložených bězích](../validation/formulare/dpfdp7-prilohy.json) se zápočet proti čistému modelu lišil nejvýše o 5 Kč.
  Při přepočtu záloh se zaokrouhlení použije jen při nezměněném základu a zahraničním příjmu.
  Nový podíl po vyloučení § 10 počítají oba režimy přesně. Výše zálohy odpovídá
  [dvěma hraničním běhům EPO za rok 2026](otazky.md#12-poslední-známá-daňová-povinnost-pro-zálohy--38a).
- `formular.zapocet-samostatny` omezí v samostatném základu zápočet 15 % zahraničního příjmu, za roky 2021 a 2022
  v celých korunách. Čistý model podle § 38f odst. 2 bere poměrnou část daně a ta vychází ze základu zaokrouhleného
  na celá sta dolů. U základu mimo celé stovky proto může uznat o několik korun méně. Příloha č. 4 má jediný strop
  pro příjmy ze všech států. Model ho počítá za každý stát zvlášť (§ 38f odst. 8),
  [doložené běhy](../validation/formulare/dpfdp6-prilohy.json) mají stát jediný.

## Poplatník a příjmy

Vstupy · [Zaměstnání a dohody](vstup/prijmy.md#zaměstnání-a-dohody) · [Samostatná činnost](vstup/prijmy.md#samostatná-činnost)

Při nesplnění paušální daně se za roky 2021 až 2025 důvod k podání přiznání vyhodnotí podle obecných podmínek § 38g. Od
roku 2026 zakládá povinnost přímo odstavec 7.

- Model DPFO pokrývá rezidenta (§ 2 odst. 2) s tuzemskými příjmy a se zahraničními kapitálovými příjmy v obecném základu
  nebo od roku 2021 s volbou samostatného základu pro zahraniční dividendy. Paušální režim (§ 2a, § 7a) počítá
  samostatný model popsaný [níže](#paušální-režim). Výpočet nezahrnuje účast společníků v. o. s. a komplementářů k. s. ani ostatní
  zahraniční příjmy. Model počítá také zdravotní a důchodové pojistné OSVČ, zálohy a zdravotní pojistné OBZP podle
  statusu v jednotlivých měsících. Pojistné obou stran počítá z [měsíčních mezd a dohod](#pojistné-zaměstnance) i při srovnání s.r.o.
  Nemocenské pojištění OSVČ zůstává mimo model.
- Do § 8 vstupují zdanitelné příjmy připadající rezidentovi po osvobození a rozdělení mezi manžely (§ 8 odst. 7), v Kč
  před případnou zahraniční daní. Tuzemské dividendy a běžné úroky ze soukromých účtů zdaněné konečnou srážkou se
  vynechají (§ 8 odst. 3), stejně tak výnosy směnky, kterou banka zajistila váš vklad (odst. 5). Zahraniční dividendy a
  další hrubé výnosy v obecném základu patří do `kapital.ostatni`. Při volbě podle § 8 odst. 8 patří všechny způsobilé
  zahraniční dividendy do `samostatnyZaklad.zahranicniDividendy`. Vstup předpokládá, že jiné příjmy podléhající téže
  volbě poplatník nemá. Částka je hrubá v Kč, zápočet zahraniční daně podle § 38f popisuje následující odrážka. Obecné
  slevy se uplatní proti dani podle § 16, zbývající roční bonus může snížit daň podle § 16a (§ 16ab odst. 2 a 3).
  Zvláštní sazbu podle § 36 model počítá u tuzemských DPP zadaných do seznamu `dpp`.
- [Výpis brokera](vstup/prijmy.md#výpis-brokera) přijímá za roky 2020–2027 soukromé dividendy jednoho rezidenta bez souvisejících výdajů. Druh příjmu,
  datum, kurz (§ 38), stát a použití smlouvy (§ 37) potvrzuje uživatel. [Směr zaokrouhlení](otazky.md#16-celé-koruny-u-zahraničního-zápočtu) úhrnů za stát na celé Kč
  zůstává otevřený. Potvrzené částky se nemění, u nepotvrzených lze [porovnat dopad](vstup/prijmy.md#částky-po-přepočtu-měny).
- [U osoby ve společném plánu](propojene-scenare.md#jak-připojit-soukromý-výpis) se výpis nekombinuje se spoluprací manželů. Aby šlo určit, kolik zbude, potvrzuje
  uživatel skutečná data a korunové částky nebo zadává skutečné příjmy a platby zvlášť. Pohyby mimo dividendy, uzavřené
  prodeje a [kontrakty](kontrakty.md) doplní sám, včetně nákupů dosud držených akcií.
- [Kontrola hotovosti](kontrakty.md#kontrola-hotovosti) porovnává pohyby s dodanými zůstatky a mezisoučty. Shoda sama nezaručuje úplnost ani věcnou
  správnost, společný součet neodhalí záměnu druhů uvnitř skupiny. Další pohyby slouží jen ke kontrole, daňově je
  [posuzuje uživatel](kontrakty.md#posouzení-dalších-pohybů). Roční výpočet vyžaduje podklady do 31. prosince.
- [Spárované prodeje](vstup/prijmy.md#spárované-prodeje-akcií) vyžadují úplný výpis za rok, přímé nabytí, přiřazené náklady a nulovou zahraniční srážku. Výběr
  kusů a přeměny model neřeší. Celá dávka vázaná na opci patří do [vypořádání akciemi](kontrakty.md#vypořádání-akciemi).
- [Výklady celých Kč](rozhodnuti/0028-2026-12-20-zapocet.md) pro roky 2020–2027 používají společný směr
  pro všechny státy, daně i příjmy v porovnání. U ručních výdajů v obecném základu zkoušejí také zaokrouhlení
  obou úhrnů před odečtením. Ručně zadané příjmy v dílčích základech i částky podle § 10 zůstávají pevné.
  Porovnání pokrývá jeden rok a jednoho investora bez spolupráce manželů. Nelze ho spojit s kontrakty ani se skupinami
  derivátů, ani když mají uloženou volbu. EPO vyžaduje samostatně potvrzené částky.
- Zápočet zahraniční daně (§ 38f) počítá model jen jako prostý zápočet ze zadaných položek `zapocetZahranicniDane`.
  Příjem po souvisejících výdajích, zaplacenou daň a smluvní sazbu přebírá ze vstupu. CLI odmítne součet zahraničních
  příjmů v obecném základu přesahující zdanitelné příjmy § 7 až 10 před výdaji. Smluvní strop počítáme z `hrubyPrijem`,
  bez něj z příjmu po výdajích, což zápočet spíš sníží. Zda jednotlivé částky skutečně patří do
  zadaných příjmů, potvrzuje uživatel. Daňovou povinností pro strop je daň podle § 16 před slevami včetně haléřů,
  v samostatném základu daň podle § 16a. Čistý model počítá podíl přesně a na celé koruny nahoru zaokrouhlí až daň
  po zápočtu. Odlišný postup formuláře popisují [korekce](#korekce-podle-formulářů). Zápočet snižuje daň ještě
  před slevami podle § 35ba a zvýhodněním na děti, stejně jako řádky 330 a 58 přiznání, a může tak zvýšit daňový bonus
  ([otázka 36](otazky.md#36-zápočet-zahraniční-daně-a-daňový-bonus--35c-odst-3)).
  Metodu vynětí, státy bez smlouvy, zahraniční příjmy ze zaměstnání (§ 38f odst. 4), úplný
  zápočet a pozdější uplatnění nezapočtené daně jako výdaje (§ 24 odst. 2 písm. ch)) model nepočítá. Zálohy počítají oba
  režimy po zápočtu. U každého státu uživatel oddělí příjmy a daň podle § 10, jinak model předpokládá, že vše patří do §
  7 až 9. Obě části mají stejnou smluvní sazbu. [Výklad § 38a](otazky.md#12-poslední-známá-daňová-povinnost-pro-zálohy--38a).
- U zápůjčky nebo úvěru model odečte jen zaplacený úrok z částek použitých na jeho poskytnutí, u každé zápůjčky zvlášť a
  nejvýše do výše přijatého úroku. Při splacení dluhopisu nebo vkladního listu tvoří příjem již kladný rozdíl proti
  pořizovací ceně každého papíru (§ 8 odst. 2). U dluhopisu nabytého bezúplatně místo ní zadejte cenu podle zákona o
  oceňování majetku ke dni nabytí. Prodej cenného papíru patří do § 10. U zahraničních penzijních a pojistných plnění se
  zadává již přidělená část zákonného snížení podle § 8 odst. 6. Model u jedné výplaty uplatní snížení nejvýše do její
  výše. [Finanční správa – kapitálové příjmy](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/fyzicke-osoby/kapitalove-prijmy)
- Soukromé převody cenných papírů přijímají tržby, náklady a roční úhrny s přesností na haléře. Při nákladech 80 000 Kč
  a prodeji za 100 000 Kč je příjem osvobozen. Při prodeji za 100 000,01 Kč už do § 10 vstoupí 20 000,01 Kč. Přesná
  částka se přenese do základu, zaokrouhlení se uplatní až podle § 16 odst. 2. Ostatní částky mají přesnost uvedenou u
  daného vstupu.
- U § 7 a § 9 předpokládáme jednoduchý případ, ve kterém stačí od připravených příjmů odečíst uznatelné výdaje podle §
  23 až 33. Odpis může být daňovým výdajem bez letošní platby. Osobní útrata patří pouze do peněžního toku. Varianty
  paušálu a skutečných výdajů porovnávají jeden rok. Přechod mezi roky vyžaduje podle § 23 odst. 8 úpravu předchozího
  základu. Model ji počítá ze stavů pohledávek, dluhů a zásob zadaných v `osvc.prechod` u roku před změnou, bez nich
  předpokládá rok beze změny. Zákon říká jen, že se rozdíl příjmů a výdajů o tyto hodnoty upraví: model pohledávky a
  zásoby přičítá a dluhy odečítá. Rezervy, finanční leasing, účetnictví (bod 1), opačný směr změny, přerušení či
  ukončení činnosti a nájem podle § 9 nepočítá. Zda pohledávka či dluh podmínky splňují a že jejich pozdější úhrada do
  základu podruhé nevstoupí (§ 23 odst. 4 písm. d)), ponechává na vstupu. Zbývající letošní ztrátu model vypíše.
- Druh příjmu určuje uživatel volbou pole. Model nezkoumá, zda jde o závislou činnost (§ 6 odst. 1), samostatnou činnost
  (§ 7 odst. 1) nebo nájem (§ 9 odst. 1). Úrok z prodlení se zaplacením mzdy od roku 2026 mezi příjmy ze závislé
  činnosti nepatří.
- Zaměstnanecké podíly a opce s odloženým zdaněním (§ 6 odst. 14 až 16) ani kvalifikované zaměstnanecké opce od roku
  2026 (§ 4 odst. 1 písm. q), § 6a a § 10 odst. 1 písm. q)) nepočítáme. Mají vlastní okamžik zdanění, nezapisujte je
  jako mzdu ani jako [kontrakt](kontrakty.md).

## Ostatní příjmy a osvobození

Vstupy · [Ostatní příjmy](vstup/ostatni.md#ostatní-příjmy)

- Osvobozený příjem nad 5 000 000 Kč se oznamuje do konce lhůty pro podání přiznání (§ 38v), jinak hrozí pokuta (§ 38w).
  Výpočet ani kalendář na to neupozorní.
- [Kontrola kontraktů](kontrakty.md) vyžaduje jedno otevření, doložený mechanismus, počáteční stav a platby. [U dílčích uzávěrek](kontrakty.md#otevřené-pozice-a-dílčí-uzávěrky)
  předpokládáme potvrzené poměrné rozdělení stejných kusů. Otevřený zbytek vyžaduje doložený konečný stav.
  [Porovnávané výklady](kontrakty.md#porovnání-dopadu-na-daň) jsou pracovní hypotézy a nenahrazují individuální posouzení.
- Při [přelomu let](kontrakty.md#přelom-let) nelze z výpisu zjistit, co bylo přiznáno. Výpočet sám neopravuje podaná přiznání. U
  [skutečného převodu koupeného práva](derivaty.md#převod-koupeného-práva) předpokládáme průkaznost pořizovací ceny a souvisejících poplatků.
- U [vypořádání akciemi](kontrakty.md#vypořádání-akciemi) posuzujeme jedinou dávku. Datum připsání a budoucí převod dokládá uživatel.
- U [derivátů](vstup/ostatni.md#deriváty) přijímá model za roky 2020–2027 roční úhrny jediného potvrzeného
  samostatného druhu v § 10. Uživatel potvrzuje zařazení, období, posouzení osvobození i přiřazení výdajů
  ke zdanitelným příjmům (`derivatives.scope`). Model neuplatňuje na tyto úhrny limit 50 000 Kč ani testy
  cenných papírů. Z ročních úhrnů nevyhodnotí jednotlivé kontrakty ani vztah prémie k pořizovací nebo
  prodejní ceně akcií. [Otázka 17](otazky.md#17-deriváty-v--10) zůstává otevřená.
- U jednoho investora za rok lze místo úhrnu [porovnat dvě skupiny](vstup/ostatni.md#porovnání-dvou-skupin). Obě hypotézy přebírají zdanitelnost, výdaje a
  vymezení nepřekrývajících se obchodů. Nezahrnují společný druh s jinými příjmy ani případnou změnu osvobození. Shoda
  výsledků platí jen za těchto předpokladů. Ani uložená volba neumožňuje export do pracovního XML.
- [Výběr firmy pro výplatu](propojene-scenare.md#změní-výklad-výběr-firmy) počítá s jedním investorem bez spolupráce manželů a se stejnými investicemi ve všech
  možnostech. [Věta o výběru](../model/CzTax/Linked/Decision.lean) zaručuje dosažení cíle a optimalitu společného vítěze jen mezi zadanými možnostmi v
  neprázdném výběru větví. Správnost podkladů, daňového zařazení a přípustnost výplaty musí uživatel posoudit zvlášť.
- Strop 40 mil. Kč se v roce 2025 po hodnotovém testu rozděluje poměrně mezi dlouhodobé převody cenných papírů,
  kryptoaktiv a podílů podle § 4 odst. 1 písm. q). Od roku 2026 se týká jen kryptoaktiv. Rozpis výdajů připíše ztrátové
  skupině nejvýše vlastní příjmy a zisk druhé skupiny téhož druhu.
- U podílů bez cenného papíru model posuzuje překročení pěti let od přímého nabytí, bez dědictví, výměny podílů, přeměn,
  dodatečných vkladů, přikoupení podílu od jiného člena, obchodního majetku a budoucích převodů. Hodnotový test se
  nepoužije. U splátky po časovém testu se výdaj krátí podílem zdanitelné části splátky na ceně celého převodu podle
  [jarního klíče KDP](../validation/priklady/kdp-zkousky-2025-jaro.json). Zda lze v roce první splátky odečíst víc, zůstává otevřené ([otázka 41](otazky.md#41-výdaje-u-první-splátky-za-podíl--10-odst-5)). Model nevede historii
  splátek ani nevyčerpané výdaje z minulých let. Převod před 31. prosincem 2024 oceňuje ke dni převodu podle
  [podzimního klíče](../validation/priklady/kdp-zkousky-2025-podzim.json).
- Příjem z podílů připadajících na podílové listy při zrušení podílového fondu má v § 4 odst. 1 písm. t) vlastní limit
  100 000 Kč. Model ho nepočítá a do `cpPrijmy` ani `cpUhrn` nepatří. Pořadí obou testů dokládá Finanční správa jen pro
  cenné papíry, u kryptoaktiv jde o analogii modelu. Zda do úhrnu patří i převody bez nároku na osvobození, zůstává
  otevřené ([otázka 2](otazky.md#2-co-se-počítá-do-limitu-100-000-kč-u-cenných-papírů-a-kryptoaktiv--4-odst-1-písm-t-a-zj)).
- Limit 50 000 Kč (do roku 2023 pouze 30 000 Kč) se v tomto modelu vztahuje na úhrn běžných příležitostných příjmů podle
  § 10 odst. 1 písm. a). Na zbytkový druh ho od roku 2024 zkouší jen [porovnání kontraktů](kontrakty.md#porovnání-dopadu-na-daň). Převody podle písm. b) a c)
  mají jiné podmínky. Zvláštní výdaje zemědělské výroby ani zákonný příjem 1 000 Kč na včelstvo při nejvýše 50
  včelstvech nejsou zahrnuty. U zdanitelných prodejů zahrňte prokazatelné výdaje podle § 10 odst. 4 a 5, u papírů také
  příslušnou nabývací či pořizovací cenu a související poplatky při nákupu a prodeji. Náklady osvobozené části se do
  daňových výdajů nezapočtou, u částečného osvobození je rozdělte poměrně.
- Ze zdanitelných převodů jiných věcí podle § 10 odst. 1 písm. b) bodu 3 jsou podporována kryptoaktiva a u
  [jednotlivých kontraktů](kontrakty.md#porovnání-dopadu-na-daň) převody derivátových práv. Rozsah společného započtení s jinými věcmi řeší [otázka 5](otazky.md#5-kryptoaktiva-jako-druh-příjmu-v--10).
- Přehled držených nákupů akcií (`tools/share_lots.py`) prodává vždy celý nákup za zadaný odhad tržní ceny. Částečný
  prodej nákupu ani pořadí podle účetní metody brokera nezkouší. Daní prodeje rozumí změnu ročních odvodů proti variantě
  bez prodeje. Rozdělení přes konec roku počítá druhý rok se stejnými ostatními příjmy a bez letošních prodejů. Na
  nákupy se vztahují stejná omezení jako na `ostatni.akcie`: dědictví, opce, kmenové listy a obchodní majetek zůstávají
  mimo.
- Prodej nemovité věci (`ostatni.nemovitosti`) pokrývá věc koupenou do soukromého majetku jedním poplatníkem. Obchodní
  majetek, dědictví se započtením doby zůstavitele, výměnu pozemků, právo stavby, vypořádání spoluvlastnictví a smlouvu
  o budoucím prodeji model nepočítá. U společného jmění manželů stačí splnění podmínek jedním z nich, model ale posuzuje
  jen zadaného prodávajícího a celý příjem přičte jemu. Dnem prodeje rozumí den převodu vlastnického práva a předpokládá
  příjem v témže roce. Bydliště bere jako nepřerušené od zadaného dne do prodeje a jeho dva roky i dobu od nabytí počítá
  podle § 605 odst. 2 občanského zákoníku. Den výročí už dobu nejméně 2 let splňuje, dobu 10 let přesáhne až den
  následující. Věc nabytá před 1. lednem 2021 se podle čl. IV bodu 2 zákona č. 386/2020 Sb. řídí dobou 5 let a použití
  prostředků na bytovou potřebu ji bez bydliště neosvobodí. Splnění podmínek bytové potřeby včetně lhůt a oznámení
  správci daně potvrzuje vstup. Všechny prodeje nemovitých věcí v roce tvoří jeden druh příjmu, ztráta z nich základ
  nesníží (§ 10 odst. 4).
- Výhry, výživné, důchody, likvidační a vypořádací podíly a další druhy příjmů podle § 10 odst. 1, které nemají vlastní
  pole, nepočítáme. Neposuzujeme proto ani limit 50 000 Kč pro jednotlivý příjem v samostatném základu daně, ani zákaz
  odečíst výdaje u zahraničních výher (§ 10 odst. 3 písm. a) a odst. 4). Nepočítáme ani plnění z rodinné fundace (§ 8
  odst. 1 písm. i) a § 10 odst. 3 písm. c) bod 4).

## Nezdanitelné části základu

Vstupy · [Odpočty](vstup/rodina.md#odpočty)

Úroky připadající na podíl v bytovém družstvu podle novely č. 176/2025 Sb. lze do uznatelného vstupu zahrnout od roku
2026. Za roky 2024 a 2025 platí pro úroky § 15 odst. 3 a 4 a pro příspěvky na stáří § 15 odst. 5 a 6.

- Za roky 2020 až 2026 lze u darů odečíst až 30 % základu. Pro roky 2020 a 2021 to stanoví zákon č. 39/2021 Sb., pro
  další období § 1 odst. 1 zákona č. 128/2022 Sb. Do `dary` patří doložená hodnota po ověření příjemce, účelu, ocenění a
  podílu poplatníka na společném daru (§ 15 odst. 1). Model ponechává procentní strop přesný až do zaokrouhlení
  sníženého základu podle § 16 odst. 2. Při základu 300 142 Kč je 30 % přesně 90 042,60 Kč. Po maximálním odpočtu se
  zdaní 210 000 Kč. Řádek 46 přiznání je v celých Kč a elektronický formulář strop sám nepočítá ani jeho překročení při
  zápisu nehlásí. S 90 042 Kč vyjde základ 210 100 Kč a daň o 15 Kč vyšší než v modelu, s 90 043 Kč vyjde daň stejně
  ([otázka 9](otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2), [řádky formuláře](../validation/formulare/dpfdp7.json)).
- Společný strop 300 000 Kč model krátí podle `urokyDomacnostMesicu`, počtu měsíců, ve kterých domácnost platila úroky z
  kteréhokoli úvěru. Při šesti měsících nového úvěru s úroky 75 000 Kč a šesti měsících starého s úroky 150 000 Kč lze
  uplatnit 150 000 Kč, pokud se měsíce kryjí (`"urokyDomacnostMesicu": 6`), a 225 000 Kč, pokud na sebe navazují
  (`"urokyDomacnostMesicu": 12`). Souběh zákon výslovně neřeší a krácení společného stropu je čtení modelu, viz
  [otázka 8](otazky.md#8-souběh-starých-a-nových-úvěrů-na-bydlení--15-odst-4).
- Zánik odpočtu úroků a zdanění dřívějších odpočtů nepočítáme. Nastanou, nezačne-li výstavba do 4 let od nabytí pozemku,
  u bytových potřeb obstaraných před rokem 2021 od uzavření úvěrové smlouvy (§ 15 odst. 4).
- Zda je spoření na stáří nebo pojištění dlouhodobé péče daňově podporované (§ 15a až § 15c), přebíráme ze vstupu.
  Navrácení dřívější podpory podle § 15b výpočet nepokrývá. Stejně tak nepočítáme zánik nároku a zdanění dřívějších
  odpočtů při předčasném ukončení penzijního spoření nebo životního pojištění podle § 15 odst. 5 a 6 ve znění do konce
  roku 2023.

## Slevy a zvýhodnění na děti

Vstupy · [Manžel a děti](vstup/rodina.md#manžel-a-děti)

- Slevu na invaliditu počítáme za rok v jediném stupni (`personal.invalidity`). Změní-li se během roku druhý stupeň na
  třetí nebo naopak, náleží každé části roku jiná částka (§ 35ba odst. 1 písm. c) a d) a odst. 3).
- Slevu na evidenci tržeb do roku 2022 (§ 35bc) nepočítáme.
- Před osobními slevami předpokládáme nulový odpočet na podporu výzkumu a vývoje i odborného vzdělávání (§ 34 odst. 4) a
  žádné slevy podle § 35, § 35a ani § 35b. Uplatnění slevy podle § 35a nebo § 35b navíc vylučuje zvýhodnění na dítě (§
  35c odst. 1).
- Pro bonus vstupují do součtu § 6 a § 7 hrubé příjmy po výlukách v § 35c odst. 4. Vyřaďte osvobozené příjmy, příjmy
  vyňaté podle § 38f a příjmy zdaněné srážkou, ledaže se uplatní § 36 odst. 6 nebo 7. Zahraniční a zvláštní srážkové
  režimy vyžadující další výpočty model nepokrývá.
- Rozdělení v domácnosti (`tools/household.py`) přiřazuje každé dítě na všechny jeho zadané měsíce jednomu z manželů.
  Střídání rodičů po měsících nezkouší. Úroky dělí jen třemi způsoby, které připouští § 15 odst. 4, a při rovném dílu
  zadá každému polovinu odpočtu po omezení v celých korunách dolů. Slevu na manžela a její podmínky přebírá ze vstupu
  každé osoby a nerozhoduje o ní. Podíl spolupráce zkouší jen v zadaných procentech a přípustnost podle § 13 nechává na
  modelu. Při nulovém podílu manžel bez vlastní `osvc` nepodniká a jeho `pojistne` se nepoužije. Případné
  [pojistné osoby bez zdanitelných příjmů](vstup/pojistne.md#zdravotní-pojistné-obzp) nástroj nepřidá. Zda dítě, bytová potřeba a spolupráce splňují zákonné
  podmínky, nástroj neposuzuje.

## Roční daň a peněžní tok

Vstupy · [Přiznání, platby a peněžní tok](vstup/platby.md#přiznání-platby-a-peněžní-tok)

- Posouzení povinnosti podat přiznání podle § 38g pokrývá tuzemské příjmy rezidenta, vykázanou ztrátu, zaměstnaneckou
  výjimku a paušální režim. Zvláštní povinnosti z důvodu zahraničních příjmů a dodanění dřívějších osvobození vyžadují
  samostatné posouzení. Zaměstnanec navíc podává přiznání, když dostal mzdu za uplynulá léta, odečítá dar do zahraničí
  (odst. 2), zaměstnavatel oznámil dluh na dani, který zavinil zaměstnanec (odst. 4), nebo mu vznikl příjem z předčasně
  ukončeného spoření na stáří (odst. 5). Žádný z těchto důvodů model nezná.
- Do odvodů i do částky, která zbude, zahrnujeme vedle roční daně také srážku z DPP a nízké mzdy ponechanou mimo
  přiznání, od roku 2027 samostatnou zálohu. Při dani rovné paušální dani se tyto příjmy v ročním přiznání nevypořádají.
  Řádky samotné roční daně a doplatku zůstávají oddělené.
- Roční nárok na bonus a rozdíl předepsané daně a tohoto nároku jsou výsledky za celý rok. U dvou dětí činí při příjmu
  134 400 Kč roční bonus 37 524 Kč. Skutečná platba či vratka závisí také na zálohách, již vyplacených měsíčních
  bonusech a žádosti o výplatu (§ 35c odst. 11 a 12).
- [Roční zúčtování](vstup/platby.md#roční-zúčtování-zaměstnavatelem) posuzuje žádost, doklady a dodatečné prohlášení
  jako splněné skutečnosti ze vstupu. Den žádosti ani obsah dokladů podle § 38l neověřuje. Žádost u správce daně po
  zániku plátce (§ 38ch odst. 2) a zúčtování za zemřelého nepočítáme.
- Zaměstnavatel v zúčtování vychází jen ze mzdy, odpočtů a slev. Ostatní příjmy, ztráty a zápočet zahraniční daně do
  něj nevstupují. Všechny odpočty a slevy varianty považujeme za doložené poslednímu zaměstnavateli.
- Při příjmech pod šestinásobkem minimální mzdy ponecháváme rozdíl na bonusu nulový podle § 35d odst. 6 a tiskopisu 25
  5460/1. Opravy chybného zúčtování a dlužnou daň podle § 38i nepočítáme.
- Vykázanou ztrátou, která zakládá povinnost podat přiznání (§ 38g odst. 1), rozumíme ztrátu, která zbude po započtení
  proti příjmům podle § 7 až 10.
- Zálohy na další zálohové období podle § 38a vycházejí z daně po zápočtu a slevách vypočtené z téhož vstupu bez příjmů
  a výdajů podle § 10 a bez samostatného základu. Od roku 2027 při nesplnění § 7a přirážka podle § 16ab odst. 4 až 6
  nejprve sníží přepočtený bonus a zbývající část zvýší poslední známou daň. Jde o výklad [otázky 12](otazky.md#12-poslední-známá-daňová-povinnost-pro-zálohy--38a) dosud neověřený
  formulářem. Přesnost koeficientu popisují [korekce](#korekce-podle-formulářů). Model předpokládá řádné přiznání za celé zdaňovací období. Pro
  určení podílu zaměstnání podle § 38a odst. 5 předpokládá, že plátce měl povinnost srazit zálohy podle § 38h ze všech
  příjmů § 6 ve vstupu kromě příjmů podle § 6 odst. 4 zahrnutých do přiznání. Ty do roku 2026 zdanil srážkou, a proto v
  čitateli podílu nejsou. Ve jmenovateli zůstávají. Od roku 2027 z nich plátce sráží samostatnou zálohu podle § 38h a v
  čitateli jsou ([otázka 12](otazky.md#12-poslední-známá-daňová-povinnost-pro-zálohy--38a)). Podíl se měří na celém základu daně včetně § 10, i když poslední známá daň příjmy podle
  § 10 vynechává. Poplatník, jehož základ tvoří jen dílčí základ § 6, zálohy neplatí (odst. 9). Změny poslední známé
  daňové povinnosti během období, ukončení činnosti (§ 38a odst. 7 a 8), konec záloh při úmrtí poplatníka
  (§ 38a odst. 2 písm. c)), stanovení záloh jinak rozhodnutím správce daně a závislou činnost ze zahraničí (odst. 9)
  nepočítá. Rok s daní rovnou paušální dani zálohy podle § 38a nezakládá.
  [Otázka k řádku přiznání](otazky.md#12-poslední-známá-daňová-povinnost-pro-zálohy--38a)
- Výpočet přes více let (`tools/years.py`) sleduje jednu variantu v po sobě jdoucích letech, které model obsahuje.
  Přenáší ztrátu, zálohy na daň podle § 38a a základy pro zálohy obou pojistných. Předpokládá, že zálohy byly zaplaceny
  v předepsané výši a přehledy podány v zadaném měsíci. Ztrátu a základy přenáší v celých Kč dolů. V roce s daní rovnou
  paušální dani je prostor pro odpočet ztrát nulový. Původní rok ztráty se nemění. Do roku v paušálním režimu se běžné
  zálohy na daň nepřenášejí. U zaměstnání a dohod bez `platbyDane` se také [přenos záloh](vstup/roky.md#výstup-a-přednost-vlastních-údajů) vynechá, protože chybí údaje o
  sražených zálohách. Rozhodné příjmy pro přípustná pásma paušálního režimu ani zvýšení podle § 2b mezi roky nepřenáší,
  pásmo každého roku zůstává vstupem. Doklad ročního výpočtu původ přenesené hodnoty nezná, uvádí ho jen výstup
  nástroje.

## Pojistné zaměstnance

Vstupy · [Zaměstnání a dohody](vstup/prijmy.md#zaměstnání-a-dohody)

- Pojistné zaměstnance a zaměstnavatele počítá model z `mzdyPoMesicich`, `dpp` a `prace`. U každého zaměstnavatele
  počítá z hrubé mzdy běžné pojistné v pracovním poměru se sazbami 7,1 % (do roku 2023 jen 6,5 %) a 24,8 % na sociálním
  pojištění (§ 7 odst. 1 zákona č. 589/1992 Sb.) a třetinou z 13,5 % na zdravotním (§ 9 odst. 2 zákona č. 48/1997 Sb.).
  Pojistné zaokrouhluje každý měsíc.
- Sociální pojistné se platí do ročního maxima, které se načítá po měsících (§ 15a odst. 1 a 2).
- Nízkou mzdu bez prohlášení ([hranice podle roku](vstup/prijmy.md#měsíční-rozpis-mzdy)) model daní srážkou, od roku
  2027 samostatnou zálohou (§ 6 odst. 4 písm. b). U odhadu hranici počítáme z předpokládané mzdy (§ 6 odst. 2 zákona
  č. 187/2006 Sb.) a zachováme alespoň hranici výchozího období. Ve zkráceném zápisu mezd počítáme s pojištěným
  pracovním poměrem.
  [Finanční správa, dotaz č. 457](https://app.fs.gov.cz/dotazy-verejnosti/dotaz/pouziti-dane-vybirane-srazkou-podle-zvlastni-sazby-dane-pri-nizkem-prijmu-s-odvodem-zdravotniho-a-socialni-pojisteni-4600)
- U `mzdyPoMesicich` přebírá model z pole [`doplatekZdravotniho`](vstup/prijmy.md#zdravotní-minimum-a-souběh-s-osvč),
  zda se u tohoto zaměstnavatele uplatní celé měsíční minimum a kdo hradí doplatek 13,5 % z rozdílu proti skutečné mzdě.
  Důvod výjimky z minima nezjišťuje. Bez zadání počítá jen pojistné ze skutečné mzdy.
  [§ 3 odst. 4, 6 a 8 až 10 zákona č. 592/1992 Sb.](../sources/esbirka/sb-1992-592/2026-11-01.md#-3) ·
  [Výklad VZP](https://www.vzp.cz/platci/informace/zamestnavatel/vymerovaci-zaklad-a-vypocet-pojistneho/kdy-se-provadi-doplatek-do-minimalniho-vymerovaciho-zakladu)
- Pojistné ze mzdy a doplatek z rozdílu základů zaokrouhlujeme podle § 2 odst. 2 každý zvlášť nahoru. Součet tak může o
  korunu překročit pojistné vypočtené přímo z minima. U mzdy 22 399 Kč v roce 2026 vychází běžné pojistné 3 024 Kč a
  doplatek z jedné koruny 1 Kč. [Příklad samostatného zaokrouhlení v časopise Poradce](https://www.i-poradce.cz/dokument/zamestnavani/160159)
- Při [souběhu s OSVČ](vstup/prijmy.md#zdravotní-minimum-a-souběh-s-osvč) odvodí model z mezd úhrn základů pro společné
  maximum (§ 15a odst. 6) a měsíce se zdravotním minimem (§ 3 odst. 6 a § 3a odst. 3 písm. b) zákona č. 592/1992 Sb.).
  Zaměstnání musí pokrýt celý měsíc.
- Měsíce s prohlášením a slevami přebíráme ze vstupu. Včasný podpis a doložení nároku (§ 38k odst. 1 a 4)
  nekontrolujeme. Dodatečné prohlášení podle odstavců 5 a 7 [potvrzuje uživatel](vstup/platby.md#přiznání-platby-a-peněžní-tok).
  Ovlivní jen povinnost podat přiznání, měsíční zálohy se nezmění.
- [Rozpis vztahů](vstup/prijmy.md#více-vztahů-a-dpč) počítá jednoho tuzemského zaměstnance ve variantě.
  V letech 2020–2027 sčítá v měsíci po plátcích DPP samostatně, pro zdravotní pojištění DPČ
  samostatně a pro sociální všechna zaměstnání malého rozsahu společně. Daň mimo DPP
  vychází ze zúčtovaného příjmu, účast na sociálním pojištění závisí i na sjednané částce.
  U navazujících zaměstnání lze podepsat dvě prohlášení a použít jen jednu měsíční slevu
  ([pokyn GFŘ D-59](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf#page=42)).
- Zákonný nárok, ocenění a splnění podmínek benefitů podle § 6 odst. 9 přebíráme z dokladu. Limity má každý
  zaměstnavatel vlastní ([metodická informace Finanční správy](https://financnisprava.gov.cz/assets/cs/prilohy/f-novinky/Metodicka-informace-k-zamestnaneckym-benefitum-od-1-ledna-20.pdf#page=12)). Čerpání u plátce začíná v lednu. V roce 2024 je limit
  společný i se zdravotními benefity, do roku 2023 zdravotní benefity limit nemají. U rekreace a zájezdů sledujeme v
  letech 2024 až 2026 polovinu průměrné mzdy, v ostatních letech samostatných 20 000 Kč. Podporujeme jen uvedené druhy
  benefitů. Zlomek z limitu ponecháme v rozpisu a pro celočíselnou mzdu zaokrouhlíme měsíční základ nahoru. Ocenění je
  současně nákladem plátce. Osvobození spropitného ve stravovacích službách od roku 2027 (písm. g) model nepočítá.
  Dodatečná odměna v témže roce se pro test účasti z dohody nebo malého rozsahu přiřadí měsíci skončení. Výplata zůstane
  v měsíci zúčtování.
- Mzdu vyplacenou najednou za více měsíců téhož roku daníme v měsíci zúčtování. Výhodnější rozdělení zálohy do
  jednotlivých měsíců (§ 38h odst. 8) nepočítáme. Mzdu za minulý rok vyplacenou do konce ledna zahrňte do minulého roku
  sami (§ 5 odst. 4).
- Snížený zdravotní základ zaměstnance s invalidním důchodem u zaměstnavatele, který zaměstnává víc než 50 % osob se
  zdravotním postižením (§ 3 odst. 7 zákona č. 592/1992 Sb.), nepočítáme.
- Zdravotní minimum vychází ze sjednocení pojištěných dnů po odečtení výjimek. Zohlední i
  celé měsíce státu v rozpisu záloh OSVČ. Překážku zaměstnavatele zadávejte, pokud vysvětluje
  celý nedoplatek. Při více příčinách ho nedělíme. OBZP vyžaduje samostatný vstup, dny
  pojištěných zaměstnání a státu z rozpisu blokují souběžný předpis.
- Rozpis zná jen pracovní poměr a dohody. Odměnu člena družstva, společenství vlastníků ani jednatele nepočítáme.
- Odměna z dohody o provedení práce pod měsíční hranicí nevstupuje do zdravotního základu ani tehdy, když má
  zaměstnanec u téhož zaměstnavatele i pracovní poměr
  ([Práce a mzda](https://www.praceamzda.cz/clanky/3591/dohody-a-zdravotni-pojisteni)).
- Sociální maximum sledujeme po plátcích ([otázka 42](otazky.md#42-roční-maximum-sociálního-pojistného-u-více-zaměstnavatelů--15a)). Ze součtu sražených základů určujeme prostor pro OSVČ a
  přeplatek zaměstnance, který vyžaduje žádost s potvrzeními ([postup ČSSZ](https://www.cssz.gov.cz/web/cz/maximalni-vymerovaci-zaklad)). Podat ji lze do pěti let po konci roku, ve
  kterém přeplatek vznikl (§ 17 odst. 3). Splatný dluh u správy sociálního zabezpečení, na který se přeplatek použije
  přednostně (§ 17 odst. 1), model nezná. Roční částku `zamestnani` nerozepisujeme. Zkrácený zápis `dpp` počítá pojistné
  ze skutečného základu, bez samostatného předpisu minima.
- Právního nástupce zaměstnavatele model nepozná. Pro účast z dohod a zaměstnání malého rozsahu se jeho příjmy sčítají
  s předchůdcem (§ 7 odst. 4 a § 7a odst. 3 zákona č. 187/2006 Sb.).
- Úhrn více dohod přesně 10 000 Kč účast do roku 2024 nezakládá. § 7a odst. 3 zákona č. 187/2006 Sb. sice mluví o
  „aspoň“ této částce, odst. 1 ale žádá příjem vyšší.
- [Slevy na sociálním pojistném](vstup/prijmy.md#slevy-na-sociálním-pojistném) podle § 7a až § 7g zákona č. 589/1992 Sb. počítáme jen z podrobného rozpisu `prace` a
  z mezd v propojeném plánu. `mzdyPoMesicich`, `dpp`, příkaz `sro` ani `dppo` slevy nenesou.
- Podmínky slev, které závisí na osobě zaměstnance nebo druhu zaměstnavatele, potvrzuje uživatel obdobím nároku. Patří k
  nim i vyloučení zaměstnavatele na chráněném trhu práce, příspěvek v době částečné práce (§ 7a odst. 3 písm. d) a e)) a
  vzdání se slevy (§ 23g odst. 3 a § 23n). U sezónní dohody jde o podmínky § 6 zákona o zemědělství, tedy práci výlučně
  od 1. 4. do 30. 11. a nejvýš 1 280 hodin.
- Limit 138 hodin u zaměstnance mladšího 21 let neposuzujeme ani za rok 2023, kdy to zákon výslovně neuváděl. Při
  více poměrech v části měsíce krátíme limit hodin podle nejdelšího z nich a bez odpracované hodiny považujeme limit
  hodinového výdělku za splněný. Vycházíme z [výkladu ČSSZ](https://www.cssz.gov.cz/slevy-na-pojistnem).
- Uplatňuje-li slevu na téhož zaměstnance více zaměstnavatelů, dostane ji ten s dřívějším `oznameno`, i když v daném
  měsíci jiné podmínky nesplní. Hodinu oznámení nesledujeme. Při stejném dni má přednost nárok zadaný dřív.
- V měsíci se slevou u sezónní dohody nepočítáme u téhož plátce slevu starobního důchodce ani z jeho ostatních příjmů
  ([otázka 20](otazky.md#20-souběh-dvou-slev-zaměstnance-u-téhož-plátce--23o)). Sezónní slevu počítáme jen z odměny z této dohody. Její podmínky musí platit po dobu trvání dohody v
  měsíci, důchodce je musí splnit po celý měsíc. U doplatku po skončení práce rozhoduje měsíc, ve kterém skončila (§ 7d
  odst. 2 a § 7f odst. 2). Po dosažení ročního maxima slevu počítáme nejvýš z částky, z níž se pojistné ještě platí
  ([otázka 43](otazky.md#43-sleva-zaměstnavatele-nad-ročním-maximem--7b)).
- Slevu, kterou důchodce neuplatnil včas, vrací ČSSZ na žádost (§ 23j). Tento přeplatek nepočítáme. Přeplatek nad ročním
  maximem u více plátců odmítneme, pokud některý z nich odečetl slevu zaměstnance, protože zákon neurčuje, ze kterého
  základu se vrací.
- [Vyšší sazbu za náročnou práci a povinný příspěvek na spoření](vstup/prijmy.md#riziková-práce-a-příspěvek-na-spoření) počítáme jen z podrobného rozpisu `prace` a z mezd v
  propojeném plánu. Zkrácené zápisy, příkaz `sro` ani `dppo` je nenesou.
  - **activity.category** · Zařazení do čtvrté kategorie (§ 37d odst. 2 zákona č. 155/1995 Sb.) a činnost záchranáře
    nebo podnikového hasiče dokládá uživatel. Na jeden vztah a měsíc připadá jedna taková činnost.
  - **activity.blank** · Měsíc bez údaje `narocnaPrace` znamená, že šlo jen o jinou práci.
  - **activity.previous** · V měsíci bez odpracované hodiny přebíráme poměr z předchozího měsíce i za roky 2023 a 2024,
    pro které to zákon ještě neurčoval.
  - **activity.rounding** · Základy se pro každou sazbu sčítají za všechny zaměstnance a pojistné se u každé sazby
    zaokrouhluje zvlášť. Tak postupuje [tiskopis Přehled o výši pojistného](https://eportal.cssz.cz/documents/20122/35802/PVPOJ_2025.pdf).
  - **activity.maximum** · Dosáhne-li zaměstnanec s více vztahy u plátce ročního maxima, omezí se vztahy v pořadí
    zadání.
  - **savings.category** · Zařazení práce do třetí kategorie pro vibrace, chlad, teplo nebo celkovou fyzickou zátěž
    dokládá uživatel. Jiné faktory, například hluk, příspěvek nezakládají.
  - **savings.majority** · „Převážnou část“ směny čteme podle MPSV jako víc než polovinu.
  - **savings.notice** · K oznámení podanému před účinností zákona, tedy v roce 2025, nepřihlížíme ([otázka 38](otazky.md#38-příspěvek-na-spoření-oznámený-už-v-roce-2025--4)).
  - **savings.employer** · Směny i základy z více vztahů u téhož zaměstnavatele sčítáme ([otázka 23](otazky.md#23-příspěvek-na-spoření-při-více-vztazích-u-zaměstnavatele)).
  - **savings.maximum** · Příspěvek vychází ze základu před ročním maximem. Shodně to vykládají MPSV a Ministerstvo
    financí.
  - **savings.due** · Lhůta je poslední den následujícího měsíce. Posun na pracovní den zákon č. 324/2025 Sb.
    neupravuje.
  - **savings.payment** · Zaměstnavatel zaplatí v měsíci splatnosti a příspěvek nad limitem 50 000 Kč vstoupí do základů
    téhož měsíce. Nákladem je v měsíci, za který náleží. Dřívější ani pozdní platbu nepočítáme.
  - Informační povinnosti, potvrzení, evidenci směn ani sankce nekontrolujeme.

## Zdravotní pojistné OBZP

Vstupy · [Zdravotní pojistné OBZP](vstup/pojistne.md#zdravotní-pojistné-obzp)

Za každý celý měsíc bez zaměstnání zakládajícího účast, samostatné činnosti nebo platby státem vyjde při trvalém pobytu
v ČR v roce 2026 částka 3 024 Kč. Příjem z nájmu výsledek neurčuje. O roční součet pojistného OBZP zbude méně. Při
paušálním režimu po část roku se pojistné OBZP za zbývající měsíce promítne také do částky, která zbude po úhradě
paušálních záloh. Platí se do osmého dne následujícího měsíce (§ 10 zákona č. 592/1992 Sb.), platební kalendář tyto
platby neuvádí. [VZP k pojistnému OBZP](https://www.vzp.cz/platci/informace/obzp) Bez trvalého pobytu vyjde nula. Děti cizinců s dlouhodobým pobytem, které
pojistné platí samy (§ 5 písm. d) zákona č. 48/1997 Sb.), nepočítáme. Pracovní poměr, ze kterého plynou jen osvobozené
příjmy, zaměstnání pro zdravotní pojištění nezakládá (§ 5 písm. a) bod 1). Totéž platí pro žáka nebo studenta, který má
jen odměnu za praktický výcvik (bod 2). Do `prace` ho nezadávejte. Některé důvody platby státem musíte pojišťovně do
osmi dnů oznámit, do konce roku 2025 to platilo pro všechny (§ 10 odst. 5 zákona č. 48/1997 Sb.). Bez oznámení může
pojistné chtít po vás ([5 Ad 4/2026-113](https://vyhledavac.nssoud.cz/DokumentOriginal/Html/784710)). Splnění této povinnosti model neposuzuje.

## Zdravotní pojistné OSVČ

Vstupy · [Zdravotní pojistné OSVČ](vstup/pojistne.md#zdravotní-pojistné-osvč)

- Model počítá pojistné OSVČ za zvolený kalendářní rok (§ 2, § 3a a § 4 odst. 2 zákona č. 592/1992 Sb.). Daňovým
  základem je dílčí základ § 7 z modelu DPFO, tedy jen tuzemské příjmy. Pojistné OSVČ, jejíž daň je rovna paušální dani,
  popisuje oddíl [Paušální režim](#paušální-režim). Kdo je OSVČ podle § 5 písm. b) zákona č. 48/1997 Sb., posoudí uživatel.
- Za rok 2020 vycházíme z příjmů po odpočtu výdajů. Úprava základu daně při změně způsobu uplatňování výdajů
  (`osvc.prechod`) pojistné tehdy neměnila. Předpokládáme OSVČ bez účetnictví, která není společníkem v. o. s. ani
  komplementářem k. s. (`health.income-2020`). Těm už tehdy pojistné určoval základ daně.
- Zálohu počítáme v měsících s minimem aspoň z letošního minimálního základu (`health-advance.minimum`), jak ji žádá
  VZP. Zákon mluví jen o průměru z loňského základu (§ 8 odst. 2). [Otázka 44](otazky.md#44-záloha-osvč-na-zdravotní-pojištění-pod-letošním-minimem--8)
- Počet měsíců s minimem určí model z rozpisu `zdravotniZalohy` nebo ze zadaného počtu `zdravotniMinimumMesicu`. Podle
  tohoto počtu krátí roční minimum (§ 3a odst. 4). Zda některá skutečnost podle § 3a odst. 3 a 4 nastala a trvala celý
  kalendářní měsíc, neposuzuje. Přímo zadaný počet ani neporovnává s ostatními údaji varianty. V rozpisu záloh odvodí
  měsíce kryté zaměstnáním z mezd.
- Při ztrátě a bez minima vychází vyměřovací základ i pojistné nulové. Zákon záporný základ neupravuje. Přehled OSVČ v
  takovém případě zapíše jako vyměřovací základ minimální základ, tedy nulu, a vzorce VZP uvádějí: „V případě záporného
  výsledku se výsledná hodnota nahrazuje nulou.“ [VZP – vzorce pro výpočet pojistného](https://www.vzp.cz/platci/informace/osvc/vymerovaci-zaklad-a-vypocet-pojistneho/vypocet-vyse-pojistneho/vzorce-pro-vypocet-pojistneho)
- CLI vypočte roční pojistné. Při zadání skutečných plateb v běžném rozpisu záloh nebo v přehledu po nesplnění § 7a
  ukáže i doplatek či přeplatek. [Pojistné ze souběžného zaměstnání](#pojistné-zaměstnance) počítá z měsíčních mezd zvlášť. Změnu pojišťovny
  během roku, při které přehled dělí pojistné podle měsíců pojištění (řádek 5), scénář nepopíše. Oba přehledy pak dají
  dohromady nejvýš o korunu víc (`two_insurers`).
- Řádky tabulky odpovídají [přehledu ČPZP](../validation/formulare/cpzp-osvc.json). Odchylky o korunu u zlomků koruny popisuje
  [porovnání se skripty tří pojišťoven](overeni.md#haléře-v-přehledu-za-rok-2025). Dílčí základ § 7 je řádek 3 přehledu (řádek 37 přiznání a řádek 113 přílohy č.
  1), počet měsíců s minimem řádek 6, minimální základ řádek 9, vyměřovací základ řádek 14 a pojistné řádek 16. Výpočet
  přebírá dílčí základ ze zvoleného režimu. Při zlomku koruny může být pojistné v přehledu o korunu jiné ([otázka 9](otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).
  [Přehled OSVČ za rok 2025](https://www.vzp.cz/formulare/prehled-osvc-2025.pdf) · [Poučení k přehledu](https://www.vzp.cz/formulare/prehled-osvc-2025-pouceni.pdf)
- [Přehled pro zdravotní pojišťovnu](vstup/pojistne.md#přehled-pro-zdravotní-pojišťovnu) počítáme podle tiskopisu, který
  se od zákona na třech místech liší. Roční výpočet se vždy drží zákona.
  - Přehledy za roky 2020 až 2024 počítaly novou zálohu bez minima z daňového základu, § 8 odst. 2 vychází
    z vyměřovacího základu, který mohl být minimální. Kdo měl za rok 2024 zisk 50 000 Kč a celoroční minimum, platil by
    podle tiskopisu 282 Kč měsíčně a podle zákona 2 968 Kč (věta `newAdvance_gap_2025`). Příkaz ukáže obě částky.
    Od záloh na rok 2026 je bez minima nulová záloha podle obou.
  - Po nesplnění podmínek paušálního režimu počítá poučení VZP minimum jen za měsíce činnosti, § 3a odst. 7 krácení
    vylučuje. U režimu jen po část roku proto přehled nesestavíme.
  - Za rok 2020 oceňuje řádek 41a měsíce bez minima zálohou ze zisku roku 2020, zákon zálohou, kterou by OSVČ platila
    (§ 28c odst. 6). Přehled za rok 2020 proto sestavíme jen s minimem po celý rok.
- Pojistné OSVČ není daňovým výdajem (§ 25 odst. 1 písm. g) zákona o daních z příjmů), do `skutecneVydaje` proto
  nepatří. Do výpočtu, kolik zbude, model sám zahrne roční pojistné. Platby pojistného a záloh
  do `tok.zaplaceno` nezahrnujte.

## Důchodové pojistné OSVČ

Vstupy · [Důchodové pojistné OSVČ](vstup/pojistne.md#důchodové-pojistné-osvč)

- Model počítá pojistné na důchodové pojištění a příspěvek na státní politiku zaměstnanosti OSVČ za zvolený kalendářní
  rok (§ 5b, § 6 odst. 2, § 7 odst. 1 písm. e) bod 1 a § 15a odst. 5 zákona č. 589/1992 Sb.). Daňovým základem je dílčí
  základ § 7 z modelu DPFO, tedy jen tuzemské příjmy. Pojistné OSVČ, jejíž daň je rovna paušální dani, popisuje oddíl
  [Paušální režim](#paušální-režim). Kdo je OSVČ podle § 9 zákona č. 155/1995 Sb., posoudí uživatel.
  Pojistné osob dobrovolně účastných důchodového pojištění a zahraničních zaměstnanců (§ 5c) nepočítáme.
- Druh činnosti a počet jejích měsíců přebírá model ze vstupu. Zda je činnost vedlejší podle § 9 odst. 6 zákona č.
  155/1995 Sb. a které měsíce se započtou, neposuzuje. Při změně během roku rozdělí model dílčí základ § 7 podle
  započtených měsíců. Pro účast za vedlejší činnost použije měsíce podle § 10 odst. 2 a 3 zákona č. 155/1995 Sb., pro
  pojistné měsíce podle § 5b odst. 1 a 2 zákona č. 589/1992 Sb. Pokud po vyloučení nezbude pro některý z poměrů žádný
  měsíc, CLI umí rozdělit jen nulový základ. [Otázka k nulovému počtu měsíců](otazky.md#11-rozdělení-základu-bez-započteného-měsíce)
- Účast na pojištění při vedlejší činnosti vzniká, když daňový základ dosáhne rozhodné částky (§ 10 odst. 2 a 3 zákona
  č. 155/1995 Sb.). Ta za rok 2026 činí 117 521 Kč a za každý nezapočtený měsíc se snižuje o 9 794 Kč. Přihlášku k
  účasti podle § 10 odst. 4 přebírá model ze vstupu jen v roce s jediným druhem činnosti a její lhůtu neposuzuje. Bez ní
  vyměří pod rozhodnou částkou pojistné pouze za případnou hlavní činnost. [ČSSZ – OSVČ v kostce](https://www.cssz.gov.cz/web/cz/osvc-v-kostce)
- Pro rozhodnou částku podle § 10 odst. 3 zákona č. 155/1995 Sb. se k nároku na výplatu nemocenského počítá také prvních
  14 dnů dočasné pracovní neschopnosti. Počet měsíců pro minimum podle § 5b odst. 2 zákona č. 589/1992 Sb. se proto může
  lišit. Při základu 110 000 Kč a 12 měsících pro minimum vychází při 12 měsících pro rozhodnou částku pojistné 0 Kč,
  při 11 měsících 18 877 Kč. Oba počty přebírá model ze vstupu. [ČSSZ – povinná účast OSVČ](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast)
- Dvanáct zaokrouhlených dvanáctin převyšuje rozhodnou částku o 7 Kč. Bez jediného započteného měsíce tak vychází
  rozhodná částka záporná, při nulovém počtu měsíců i pro minimum to pojistné neovlivní (věta
  `secondary_without_months_2026`).
- Při jediném druhu činnosti vychází model z 55 % (do roku 2023 z 50 %) daňového základu a uplatní příslušné minimum.
  Podle § 5d se vyměřovací základ zaokrouhlí na celé koruny nahoru. Například při dílčím základu 373 953 Kč a celoroční
  hlavní činnosti vyjde 55 % na 205 674,15 Kč. Pojistné z 205 675 Kč činí 60 058 Kč. Vyšší základ, který si OSVČ může
  určit (§ 5b odst. 1), přebírá model ze vstupu v roce s jediným druhem činnosti. Dopad na výši důchodu a nemocenské
  pojištění OSVČ jsou mimo výpočet. Nejnižší měsíční vyměřovací základ činí při hlavní činnosti 35 % průměrné mzdy, tedy
  17 139 Kč, a při vedlejší 11 %, tedy 5 387 Kč. Od roku 2024 se při zahájení po dvaceti kalendářních letech bez SVČ
  za hlavní měsíce uplatní nižší základ v roce zahájení a dvou následujících letech, za rok 2026 činí 12 242 Kč.
  Do `pojistne.zahajeniOsvc` zadejte `rok` zahájení a případně `posledniPredchoziRok` výkonu před zahájením.
  Počítá se i vedlejší činnost. Vynechaný předchozí rok znamená první zahájení.
  Bez objektu platí obecné minimum. Zproštění záloh po pětileté
  přestávce trvá jen v roce zahájení a následujícím roce mimo paušální režim. Roční pojistné se vypočte i při zproštění.
  [ČSSZ k zahájení činnosti](https://www.cssz.gov.cz/web/cz/zalohy-na-pojistne-na-duchodove-pojisteni)
- Při změně druhu činnosti model podle pokynů ČSSZ zaokrouhluje 55 % (do roku 2023 polovinu) z poměrného daňového
  základu každého pojištěného druhu zvlášť nahoru. Při účasti i za vedlejší činnost porovná tři částky. První je součet
  obou takto vypočtených základů, druhá je součet minim za hlavní a vedlejší měsíce a třetí je hlavní minimum plus
  vypočtený základ z vedlejší činnosti. Na nejvyšší z nich uplatní roční maximum. Například při šesti měsících každého
  druhu a základu 240 000 Kč rozhodne třetí částka, tedy 102 834 + 66 000 = 168 834 Kč. Bez účasti za vedlejší měsíce
  použije model jen hlavní podíl a jeho minimum. [Pokyny ČSSZ k přehledu za rok 2025, řádky 25 až 27](https://eportal.cssz.cz/documents/20122/35805/OSVC_2025_Pokyny%2Bk%2Bvypln%C4%9Bn%C3%AD.pdf#page=2)
- Zákon č. 90/2026 Sb. snížil od 1. 7. 2026 nejnižší měsíční vyměřovací základ při hlavní činnosti ze 40 % na 35 %
  průměrné mzdy. Podle jeho čl. II bodu 5 se roční vyměřovací základ za rok 2026 počítá z nižšího základu ve všech
  měsících. Model proto cituje obě podoby § 14 odst. 5 i přechodné ustanovení ([otázka 6](otazky.md#6-které-znění-platí-pro-rok-2026)).
  [ČSSZ – změna pojistného od 1. 7. 2026](https://www.cssz.gov.cz/web/cz/-/informace-pro-osvc-o-zmene-pojistneho-na-duchodove-pojisteni-od-1-7-2026)
- Maximální vyměřovací základ je 48násobek průměrné mzdy, tedy 2 234 736 Kč v roce 2025 a 2 350 416 Kč v roce 2026. Při
  souběhu odvodí model úhrn vyměřovacích základů z `mzdyPoMesicich`, `dpp` a `prace`. U ročního `zamestnani` ho zadejte
  do `pojistne.zakladyZeZamestnani` podle potvrzení zaměstnavatelů, jinak se počítá s nulou. Přesáhla-li by mzda spolu s
  podnikáním maximum, `over` i `spocitej` na chybějící úhrn upozorní. Pro základ OSVČ zbude nejvýše rozdíl do maxima, i
  kdyby byl nižší než minimum. Při vyčerpání maxima zaměstnáním činí pojistné OSVČ nula. Přeplatek zaměstnance u více
  plátců ukazuje `prace.preplatek`. [ČSSZ – vyměřovací základy a zálohy v roce 2026](https://www.cssz.gov.cz/zalohy-na-pojistne-na-duchodove-pojisteni)
- V běžném přehledu lze od roku 2025 zadat `pojistne.starobniDuchodMesicu`, počet měsíců výkonu s důchodovým věkem a
  nárokem na výplatu plného starobního důchodu po celý měsíc. Podmínku za měsíc úmrtí lze splnit od jeho počátku do dne
  úmrtí. Výstup ukáže pojistné před slevou, poměrnou část konečného základu, slevu zaokrouhlenou nahoru a pojistné po
  slevě. Při základu 198 000 Kč a devíti celých měsících z dvanácti je sleva 9 653 Kč. Samostatnou žádost o slevu při
  dani rovné paušální dani ani slevu uplatněnou až po podání přehledu (§ 23l) model nepokrývá. [Příklad ČSSZ](https://www.cssz.gov.cz/web/cz/sleva-na-pojistnem-pro-osvc-ktera-je-pozivatelem-starobniho-duchodu)
- Věty pro důchodové pojištění určují výši minimálních záloh. Při hlavní činnosti činí v roce 2025 po celý rok 4 759 Kč,
  do června 2026 pak 5 720 Kč a od července 5 005 Kč, protože zálohy za dřívější měsíce se podle čl. II bodu 1 zákona č.
  90/2026 Sb. stanoví podle dosavadního znění. Při vedlejší činnosti činí 1 496 Kč v roce 2025 a 1 574 Kč v roce 2026.
  Zálohu zaokrouhluje model na celé koruny nahoru jako pojistné (§ 7 odst. 3), částky ČSSZ tomu odpovídají. Při zadání
  historie činnosti určí CLI také zproštění záloh podle § 14 odst. 9, které se vztahuje na zahájení od 1. ledna 2025.
- Rozpis záloh podle podaného přehledu (§ 14 odst. 2 a 6) vychází z daňového základu předchozího roku a z měsíce podání,
  které model přebírá ze vstupu. Měsíce, za které se záloha platí, určuje vstup: u vedlejší činnosti zakládá povinnost
  účast z příjmu předchozího roku (§ 13a odst. 1) a měsíce s nárokem na dávky vylučuje § 14 odst. 8. Snížení zálohy na
  žádost (§ 14 odst. 4 a 7), zproštění při dosažení maxima v zaměstnání (§ 15a odst. 7), slevu pracujícího důchodce v
  zálohách a rok se změnou druhu činnosti rozpis nepočítá. Bez dosavadní zálohy platí do podání přehledu minimální
  záloha.
- Přeplatek nižší než 100 Kč vrátí správa sociálního zabezpečení jen výjimečně (§ 17 odst. 5), model ho ukáže celý.
- Vypořádání (§ 14 odst. 11 a 12) odečte od ročního pojistného zaplacené zálohy bez částky vrácené na žádost podle čl.
  II bodu 2 zákona č. 90/2026 Sb. Vratku za měsíce do června počítá model jen pro OSVČ, která by i podle nového znění
  platila minimální zálohu, tedy 715 Kč za měsíc. Při hlavní činnosti po celý rok s minimálními zálohami vznikne
  přeplatek 4 294 Kč. O vratku je nutné písemně požádat do 31. prosince 2026. Po vratce 4 290 Kč zbývají 4 Kč,
  o které dvanáct zaokrouhlených záloh 5 005 Kč převýší roční pojistné
  (věta `minimum_advances_settlement_2026`). Novela tak OSVČ s minimem po celý rok ušetří 8 577 Kč, stejně jak
  uvádí ČSSZ (věta `amendment_saving_2026`). Při celoroční hlavní činnosti něco ušetří každý s dílčím
  základem do 427 347 Kč, od 427 348 Kč se pojistné nemění (věta `amendment_impact_2026`).
- U celoroční vedlejší činnosti může zaokrouhlení rozhodnout o účasti. V roce 2026 při příjmech 293 801 Kč a paušálu 60
  % dává čistý model základ 117 520,40 Kč a výchozí režim 117 520 Kč. Při 293 802 Kč dává čistý model 117 520,80 Kč bez
  účasti, výchozí režim 117 521 Kč s pojistným 18 877 Kč ([otázka 9](otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).
- Pojistné není daňovým výdajem (§ 25 odst. 1 písm. g) zákona o daních z příjmů), do `skutecneVydaje` proto nepatří.
  Do výpočtu, kolik zbude, model sám zahrne ta roční pojistná, o která varianta žádá. Platby pojistného a záloh
  do `tok.zaplaceno` nezahrnujte.

## Paušální režim

Vstupy · [Paušální režim](vstup/pausalni-rezim.md#paušální-režim) · [Měsíční paušální záloha](vstup/pausalni-rezim.md#měsíční-paušální-záloha)

Paušální režim začíná rokem 2021. V letech 2021 a 2022 vyjadřuje `pasmo = 1` jedinou možnou zálohu. Příjmy ze
samostatné činnosti včetně úroku z podnikatelského účtu tehdy smí dosáhnout 1 000 000 Kč, příjmy podle § 8 až 10
celkem 15 000 Kč. Vstup do režimu a splnění ostatních podmínek potvrzuje zadavatel.
Výběr ze tří pásem, oznámení jiné výše i následující popis pásem se týkají let od roku 2023.

Při nesplnění podmínek tabulka vypíše všechna posuzovaná pásma a jednotlivé důvody podle § 7a odst. 1. Překročení pásma,
příjem ze zaměstnání a překročení úhrnu § 8 až 10 se vyhodnotí samostatně.

Body zvratu proti běžnému zdanění uvádí [přehled výsledků](vysledky.md#kdy-se-paušální-režim-vyplatí).

- Model počítá rok poplatníka, který je na konci roku v paušálním režimu (§ 2a, § 7a a § 38lk zákona o daních z příjmů).
  Podmínky vstupu kromě rozhodných příjmů přebírá ze vstupu: OSVČ v důchodovém i zdravotním pojištění, žádná registrace
  k DPH, žádná účast v v. o. s. či k. s., žádné insolvenční řízení, žádná závislá činnost k 1. lednu a včas podané
  oznámení o vstupu (§ 2a odst. 1 písm. a, c a d). Totéž platí pro podmínky § 7a odst. 1 písm. c) a d), pro příjem z
  převodu nebo nájmu majetku dříve zařazeného v obchodním majetku, který patří mezi příjmy ze samostatné činnosti (§ 7a
  odst. 4), a pro vyloučení dvojího zdanění (§ 7a odst. 5).
- Rozhodné příjmy pásma závisí na skladbě příjmů ze samostatné činnosti (§ 2a odst. 5). První pásmo končí na 1 000 000
  Kč, na 1 500 000 Kč, tvoří-li aspoň 75 % příjmů příjmy s výdaji 80 % nebo 60 % (`remeslo` a `zivnost`), a na 2 000 000
  Kč, tvoří-li je příjmy s výdaji 80 %. Druhé pásmo končí na 1 500 000 Kč, při stejném podílu příjmů s výdaji 80 % nebo
  60 % na 2 000 000 Kč. Třetí pásmo končí na 2 000 000 Kč. Rozhodné příjmy tvoří příjmy § 7 varianty. Osvobozené a
  srážkově zdaněné příjmy se do nich nepočítají, stejně tak příjmy, které nejsou předmětem daně (§ 2a odst. 6). Úhrada
  faktur, které zvýšily základ už za rok před vstupem, do nich patří
  ([otázka 47](otazky.md#47-staré-faktury-zaplacené-v-paušálním-režimu--2a)). Úroky z účtu určeného k podnikání se
  přičtou k rozhodným příjmům, podíl příjmů s výdaji 60 % nebo 80 % tím může klesnout (§ 2a odst. 7 písm. b).
  Poplatník, který je účetní jednotkou, zadá příjmy, jaké by měl, kdyby jí nebyl (§ 2a odst. 7 písm. a)).
- [Rozhodování o dalším roce](vstup/pausalni-rezim.md#paušální-režim-na-další-rok) neposuzuje ostatní podmínky vstupu
  ani setrvání v režimu a zvýšení zálohy podle § 2b nepočítá. Úpravu základu za rok před vstupem (§ 23 odst. 8) jen
  připomene. Odstup hledá u každého pole zvlášť, nejvýše do změny o 2 000 000 Kč, a předpokládá v tomto rozsahu jedinou
  změnu nejlepší volby. Rok odhadu musí model obsahovat.
- Z letošních příjmů roční výpočet určí, podle kterých pásem může být daň rovna paušální dani. Příjmy předchozího roku,
  které rozhodují při vstupu nebo změně pásma (§ 2a odst. 1 písm. b) a odst. 4), v roční variantě nezná a splnění
  podmínky přebírá.
- Daň je rovna paušální dani, nemá-li poplatník příjmy ze zaměstnání zahrnované do základu daně a mají-li jeho
  zdanitelné příjmy podle § 8 až 10 před odpočtem výdajů celkem nejvýše 50 000 Kč (§ 7a odst. 1 písm. b). Úrok z
  podnikatelského účtu už patří do rozhodných příjmů pásma. Při běžném zdanění vstoupí do § 8 a nezvyšuje základ
  pojistného OSVČ. Při překročení příjmů zvoleného pásma je k paušální dani potřeba včasné oznámení přípustného vyššího
  pásma (§ 7a odst. 1 písm. a) bod 2). Například při příjmu ze živnosti 1 500 001 Kč zadá poplatník pro oznámené druhé
  pásmo `"pausalniRezim": {"pasmo": 1, "oznamenePasmo": 2}`. Bez oznámení vyjde běžná daň. Při splnění limitu nižšího
  pásma lze oznámit také snížení (§ 7a odst. 6). Přesáhne-li příjem i limit oznámeného pásma, posoudí se původní zvolené
  pásmo. Měsíční zálohy za daný rok vždy určuje původní volba. Nad 2 000 000 Kč žádné pásmo nezbývá.
  [FS – dotazy a odpovědi k paušální dani](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/dotazy-a-odpovedi/dotazy-a-odpovedi-k-pausalni-dani)
- Paušální daň je počet měsíců v režimu krát záloha na daň pásma: 100, 4 963 nebo 9 320 Kč (§ 7a odst. 6, § 38lk odst.
  7). Slevy na dani ani daňové zvýhodnění na dítě model v paušálním režimu nepočítá: daň se rovná paušální dani a k
  podanému daňovému přiznání se nepřihlíží (§ 38lh odst. 1).
- Důchodové pojistné se počítá z měsíčního vyměřovacího základu pásma krát počet měsíců v režimu (§ 5b odst. 3 a § 14
  odst. 3 zákona č. 589/1992 Sb.). V prvním pásmu je to nejnižší měsíční základ při hlavní činnosti zvýšený o 15 %, za
  rok 2026 tedy 19 710 Kč. Ve druhém pásmu je to 28 050 Kč a ve třetím 42 900 Kč. Snížení nejnižšího základu zákonem č.
  90/2026 Sb. platí pro zálohy i roční pojistné paušalistů po celý rok 2026 (čl. II body 4 a 5). Je-li daň rovna
  paušální dani, rozhodná částka vedlejší činnosti se nepoužije (§ 10 odst. 7 zákona č. 155/1995 Sb.). ČSSZ váže
  potvrzení doby pojištění také na úhradu předepsaného pojistného. Slevu podle § 14bb model nepočítá.
  [ČSSZ – OSVČ v paušálním režimu](https://www.cssz.gov.cz/web/cz/osvc-v-pausalnim-rezimu)
- Zdravotní pojistné se počítá ze základu pásma: v prvním pásmu z minimálního vyměřovacího základu 293 802 Kč, ve druhém
  z 319 200 Kč, ve třetím ze 470 400 Kč. Základ se krátí podle počtu měsíců v režimu (§ 3a odst. 5 až 7 zákona č.
  592/1992 Sb.). Záloha činí 13,5 % z dvanáctiny základu (§ 8a). Model ji zaokrouhluje nahoru jako pojistné (§ 2 odst.
  2), zálohy Finanční správy tomu odpovídají.
- Paušální záloha je součet zálohy na daň a záloh na obě pojistná zvoleného pásma (§ 38lk odst. 2). Zákon č. 90/2026 Sb.
  snížil od 1. 7. 2026 zálohu prvního pásma i za měsíce od ledna (čl. II bod 4). Kdo platil v původní výši, může o
  přeplatek snížit zálohu splatnou 20. 7. 2026 nebo pozdější (věta `first_band_reduction_2026`).
  [Výše záloh](vysledky.md#paušální-režim-za-roky-2021-až-2027) ·
  [FS – paušální daň v roce 2026](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok) ·
  [FS – změna záloh od 1. 7. 2026](https://app.fs.gov.cz/dotazy-verejnosti/dotaz/zmena-pausalnich-zaloh-pro-prvni-pasmo-od-1-7-2026-4578)
- Model sčítá paušální daň a obě pojistná vypočtená z ročních základů (§ 38la odst. 3 a § 38lj). Každé pojistné
  zaokrouhlí jednou a zálohu každý měsíc. Proč se součty liší a kdy nevzniká doplatek, vysvětluje [otázka 10](otazky.md#10-roční-pojistné-v-paušálním-režimu).
  Stav konkrétního účtu a samostatné předpisy obou ročních pojistných zůstávají mimo výpočet.
- `mesicu` je počet kalendářních měsíců roku v paušálním režimu. Úhrn záloh přiřadí model měsícům, za které se platí, i
  když je záloha za měsíc zahájení činnosti splatná až v dalším měsíci (§ 38lk odst. 5). Zahájení činnosti během roku (§
  2a odst. 2), její přerušení nebo ukončení (§ 2a odst. 3 a § 7a odst. 2) ani další důvody, pro které poplatník přestává
  být poplatníkem v paušálním režimu (§ 2a odst. 8), neposuzuje.
- Při nesplnění § 7a se do běžného přiznání i obou přehledů zahrne celý rok včetně měsíců v režimu. Při výpočtu
  zdravotního pojistného zůstane celoroční minimum i za jediný měsíc v režimu (§ 3a odst. 7 zákona č. 592/1992 Sb.).
  Podle postupu ČSSZ se u vedlejší činnosti oznámené v přehledu použije rozhodná částka podle § 10 odst. 2 a 3 zákona č.
  155/1995 Sb. Při změně druhu činnosti se důchodové pojistné vypočte a vypořádá za obě části roku stejně jako v běžném
  přehledu. Model posuzuje povinnou účast a zohledňuje případný nárok na snížené minimum při zahájení.
  [ČSSZ – OSVČ v paušálním režimu](https://www.cssz.gov.cz/osvc-v-pausalnim-rezimu), [ČSSZ – povinná účast](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast)
- Daňová část zaplacených paušálních záloh se započte jednou na daň. Částky převedené ze společného účtu na pojistné se
  započtou u jednotlivých pojištění (§ 38lm odst. 2 ZDP, § 13a odst. 10 zákona č. 589/1992 Sb., § 8 odst. 7 zákona č.
  592/1992 Sb.). [Zadání zaplacených záloh](vstup/pausalni-rezim.md#vypořádání-zaplacených-záloh)

Výkladová rozhodnutí modelu (např. „příjem podle § 6 nebo 7“ jako součet) jsou v
[`doc/otazky.md`](otazky.md).

## Obrat pro registraci k DPH

Vstupy · [Obrat pro registraci k DPH](plany.md#obrat-pro-registraci-k-dph)

Krátký vstup `plneni` počítá obrat dosavadního neplátce z tuzemských zdanitelných služeb včetně přechodu do roku 2025.
[Evidence dokladů](dph.md) sleduje tuzemskou osobu v letech 2020–2027 včetně přechodu mezi roky. Předchozí stav a rozhodnutí o
dobrovolné registraci přebíráme ze vstupu. [Zrušení registrace](#zrušení-registrace) má vlastní oddíl, návrat do plátcovství neřešíme. Z
přeshraničních plnění počítáme jen [služby](#služby-přes-hranice). Zahrnutí osvobozených plnění a mimořádného prodeje majetku řešíme pro
obrat. Plátcovství při nabytí obchodního závodu nebo přeměně (§ 6b) a po zemřelém plátci (§ 6e) neposuzujeme, stejně tak
osvobození malého podniku v jiném státě EU (§ 109bb až § 109bu). Obrat sledujeme u jediné osoby. Převáděla-li se činnost
mezi firmami tak, aby žádná limit nepřekročila, může jít o zneužití práva a daň se přičte tomu, kdo firmy ovládal
([6 Afs 193/2024-54](https://www.zakonyprolidi.cz/judikat/nsscr/6-afs-193-2024-54)).
[Finanční správa k plátcovství](https://financnisprava.gov.cz/cs/financni-sprava/novinky/novinky-2025/informace-ke-zmenam-v-platcovstvi-dph-2025)

Výjimka pro osobu, která má jen plnění bez nároku na odpočet, končí i plněním mimo obrat. Patří sem služba pro zákazníka
v cizině a mimořádný prodej zdanitelného majetku. Do roku 2024 rozhoduje posledních dvanáct měsíců. Od roku 2025 bereme
v úvahu jen takové plnění z téhož roku, nejpozději ze dne překročení limitu, protože pozdější rozhodné plnění musí podle
§ 6 odst. 3 do obratu patřit. Osvobozenou službu do ciziny považujeme za plnění bez nároku. Překročení limitu za rok
2024 se do roku 2025 nepřenáší, § 6 odst. 3 písm. b) bod 3 použijeme poprvé v roce 2026 za obrat roku 2025. Vychází to
ze stran 4 a 8 [informace GFŘ č. j. 11977/25](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/11977_25_Informace_ke_zmenam_v_platcovstv2025.pdf#page=4).

### Doklady, odpočet a platby

- Běžné tuzemské prodeje v Kč s doloženým zařazením do sazby a nákupy od jiného plátce. Další pravidla mají
  [služby přes hranice](#služby-přes-hranice) a [přenesení daňové povinnosti](#přenesení-daňové-povinnosti). Zda jde o dodání zboží podle § 13, nebo o službu, přebíráme z
  pole `druh`. Úplata je v penězích. Mimo model je použití pro soukromou potřebu a jiné plnění podle § 13 odst. 4 a 6 a
  § 14 odst. 3 a 4, nepeněžitá úplata, úplata ve virtuálním aktivu (základ podle § 36 odst. 6) a poukazy (§ 15 až § 15b)
  včetně opravy odpočtu podle § 74 odst. 3. Základ daně nenahrazujeme obvyklou cenou mezi spojenými osobami (§ 36a).
  Sazbu neodvozujeme z popisu zboží a osvobození volí uživatel v poli `rezim`. Patří sem i knihy, které jsou od roku
  2024 osvobozené s nárokem na odpočet (§ 71i). Zaokrouhlujeme daň jedné položky matematicky na haléře a každý součet
  řádku na koruny. Zaokrouhlení hotovosti patří k úhradě. Při různých sazbách zúčtujeme zálohy v původních sazbách a
  doplatek v sazbě při uskutečnění.
- Uplatnění plného nároku lze rozložit. Dřívější čerpání je nutné doložit. U přenosu nároku z let 2020 až 2024 rozhoduje
  tehdejší období. Bez údaje o podání předpokládáme podání po konci období do uplynutí lhůty. Nabídka přiznání pokrývá
  řádky 1 až 8, 10 až 13, 20 až 22, 25, 26, 33, 34, 40, 41, 43 až 46, 50 až 53, 60 a 62 až 65. Nezahrnuje řádek 47 s
  hodnotou pořízeného majetku.
- Nárok vzniklý od roku 2025 lze uplatnit do konce druhého následujícího roku (§ 73 odst. 3). Připadne-li 31. prosinec
  na víkend, lhůtu neposouváme. Poprvé to nastane u nároků z roku 2026, kde proto `posledniMesic` uvádí listopad 2028.
  Posun podle § 33 odst. 4 daňového řádu by přidal ještě prosinec ([otázka 40](otazky.md#40-konec-lhůty-pro-odpočet-dph-o-víkendu--73-a--74b)). Stejně počítáme zvýšení odpočtu podle
  dodavatele (§ 74b odst. 8). Tříletou lhůtu u nároků do konce roku 2024 na pracovní den posouváme.
- Doklad doručený až po lhůtě pro odpočet hlásíme jako opožděný. Nemohl-li plátce nárok uplatnit dřív, může mít podle
  Nejvyššího správního soudu přednost směrnice o DPH ([4 Afs 60/2024-45](https://www.zakonyprolidi.cz/judikat/nsscr/4-afs-60-2024-45), bod 27).
- Zálohu na nákup, který se neuskuteční a peníze se nevrátí (§ 74 odst. 2), lze opravit jako
  [storno](dph.md#opravy). U zálohy do konce roku 2024 počítáme lhůtu tří let od období dodavatele, ne od
  pozdějšího doručení dokladu, a opravu po ní výpočet odmítne. Pozdější zálohy se do lhůty v podporovaných
  letech vejdou vždy. Vliv ztracené zálohy na daň z příjmů neposuzujeme.
- Náležitosti dokladu nekontrolujeme. Neúplný doklad, u kterého nárok prokážete jinak (§ 73 odst. 5), zadejte jako
  doručený.
- Jinak oprava navazuje na uskutečněné plnění od roku 2020 s jednou sazbou. U nákupu se předpokládá
  celý odpočet v jediném období nebo žádný nárok. Oprava chybné sazby se týká celé položky.
  Předpokládáme povinnost vystavit opravný doklad, u zvýšení čerpání v nejčasnějším období. Lhůtu pro zvýšení odpočtu po
  pozdě doručeném opravném dokladu (§ 74 odst. 6) nekontrolujeme. Pro druhou stranu vycházíme ze stejného původního
  období a bez další volby z měsíčního režimu. Pro změnu ceny u plnění z let 2020 až 2024 kontrolujeme skutečnost do tří
  let od konce původního období dodavatele, lhůtu počítáme podle § 33 odst. 1 daňového řádu. Od roku 2025 počítáme sedm
  let od konce roku a poslední den, 31. prosinec, na pracovní den neposouváme. Pozdější začátek lhůty
  u dílčích plnění jednoho díla (§ 42 odst. 9) nepočítáme. Neřešíme stavení lhůty ani
  zvláštní režim leasingu. Oprava chybné daně předpokládá, že ji správce daně odběrateli nevrátil jako bezdůvodně
  zaplacenou (§ 43 odst. 7). U chybně nízké daně nekontrolujeme, zda ještě běží lhůta pro její stanovení (§ 141 odst. 1
  a § 148 daňového řádu). Odpočet z opraveného dokladu zvýšíme, jen dokud běží lhůta pro odpočet z původního nákupu (§
  74 odst. 7).
- Zvláštní den uskutečnění u energií, vody, telekomunikací a služeb k nájmu (§ 21 odst. 4 písm. b) a c)) neodvozujeme.
  Do `datum` zadejte den, který pro ně stanoví zákon.
- Plnění s českou daní delší než dvanáct měsíců se považuje za uskutečněné i ke konci kalendářních let (§ 21 odst. 8).
  Výpočet ho sám nerozdělí, rozepište ho na samostatné doklady. Roční části umí jen u [služeb přes hranice](#služby-přes-hranice).
- Ručení za daň, kterou dodavatel nezaplatil (§ 109), nesledujeme. Rizikem je nespolehlivý plátce nebo platba na
  nezveřejněný účet.
- [Srovnání forem](dph.md#porovnání-s-podnikáním) předpokládá stejné plátcovství obou forem,
  doložené inkaso včetně záloh a běžné daňově uznatelné provozní výdaje. U majetku oddělí
  pořizovací cenu, jeho odpisy se z nákupů samy nevytvoří. U nákupu lze
  zadat více plateb. U dílčích inkas rozdělujeme zbývající DPH poměrně. Přímé daně počítáme z ročních částek
  zaokrouhlených na koruny, skutečné platby zůstávají v haléřích. Výplata může vyžadovat
  financování z jiných peněz. [Otevřené otázky](otazky.md#15-zaokrouhlení-a-přechod-na-plátcovství-dph)

### Krácený a poměrný odpočet

Vstupy · [Krácený a poměrný odpočet](dph.md#krácený-a-poměrný-odpočet) · Roky 2020 až 2027

- Přiřazení nákupu k plněním a podíl použití přebíráme ze vstupu. Kvalifikovaný odhad (§ 75 odst. 4) neposuzujeme.
  Volbu odečíst mimo dlouhodobý majetek celou daň a soukromou část zdanit jako vlastní plnění (§ 75 odst. 2) nepočítáme.
- Jaká plnění jsou osvobozená, zda mají nárok na odpočet a zda jde o příležitostnou doplňkovou činnost nebo prodej
  dlouhodobého majetku, říká vstup. Příležitostný doplňkový prodej s daní do koeficientu započteme, vynecháme jen
  osvobozený.
- Jsou-li čitatel i jmenovatel koeficientu záporné, například v roce s pouhým dobropisem, § 76 odst. 5 výsledek neuvádí.
  Necháváme celý odpočet.
- Plnění před registrací (§ 79 odst. 7) do koeficientu nepočítáme. Zákon to výslovně neuvádí, vycházíme z
  [informace Finanční správy](https://financnisprava.gov.cz/cs/dane/dane/dan-z-pridane-hodnoty/informace-stanoviska-a-sdeleni/informace-ke-zmenam-v-oblasti-dph-od-01012025/povinnosti-nove-registrovanych-platcu-dph).
- Zálohový koeficient změněný během roku podle § 76 odst. 6 nepřijmeme, platí jeden pro celý rok. Vypořádání při zrušení
  registrace (§ 76 odst. 8) ani změny vypořádání z minulých let (§ 76 odst. 9) nepočítáme.
- Zvýšení odpočtu při skutečném použití vyšším o více než 10 procentních bodů je mimo dlouhodobý majetek právem plátce.
  Kdo `skutecnyPomer` zadá, tomu ho započteme.
- Lhůtu do konce roku použijeme na každý částečný odpočet. Vyjde-li vypořádací koeficient aspoň 95 %, odpočet se nekrátí
  a lze ho uplatnit i později. Takový nákup zapište s účelem `plny`.
- Změnu ceny kráceného nákupu počítáme jen v roce, za který jste odpočet uplatnili. Změnu ceny nákupu s poměrným
  odpočtem nepočítáme. Změnu ceny osvobozeného prodeje zapište přímo do něj, opravu v pozdějším období nevytvoříme.
- Neodečtenou daň počítáme do nákladů, výdajů nebo pořizovací ceny už ke dni nákupu podle vypořádacího koeficientu.
  Soukromou část ceny z nákladů nevylučujeme, daň z příjmů ji neuznává.
- Přechodná pravidla pro majetek vytvořený vlastní činností před rokem 2025 nepočítáme. Pozdější změny použití mají
  [vlastní oddíl](#změny-u-majetku).

### Nákupy před registrací

Vstupy · [Nákupy před registrací](dph.md#nákupy-před-registrací) · Roky 2020 až 2027

- Zda byl nákup nebo jeho část ke dni registrace v obchodním majetku, přebíráme ze vstupu. Stejně tak den, kdy majetek
  mohl začít sloužit.
- U majetku, který vznikal postupně, počítáme lhůtu od roku uvedení do užívání. U majetku dokončeného až po registraci
  odečteme celou daň.
- Počítáme jen nákupy, u kterých daň účtoval tuzemský dodavatel. Mimo model zůstává daň přiznaná identifikovanou osobou,
  zboží použité k vývozu (§ 79 odst. 3), daň, kterou by šlo získat vrácením (odst. 4 a 8), a přeměna právnické osoby
  (odst. 5).
- Doklad, který do konce prvního přiznání nedorazil, odpočet nezaloží. Doměření dodatečným přiznáním neposuzujeme.
- Vliv odpočtu na daň z příjmů počítáme jako snížení nákladů, výdajů nebo pořizovací ceny v roce registrace. Zákon to
  výslovně neupravuje. U majetku, který už odpisujete, proto postup ověřte.
- Opravu ceny nákupu, ze kterého jste odpočet uplatnili při registraci, nepočítáme.

### Automobil s limitem odpočtu

Vstupy · [Automobil s limitem odpočtu](dph.md#automobil-s-limitem-odpočtu) · Nákupy z let 2024 až 2026

- Zda jde o vybraný osobní automobil, přebíráme ze vstupu. Vstup rozhoduje i o výjimce pro zálohu z roku 2023 a pro
  sportovní vozidlo.
- U automobilu, který začne sloužit až v roce 2027, počítáme celý odpočet hned v původním období. Kdo podával přiznání
  ještě v roce 2026, uplatní nejdřív omezený odpočet a zbytek doplní dodatečným přiznáním. To nesestavujeme.
- Snížení odpočtu u automobilu, který jste koupili jako zboží a později zařadili do majetku (§ 77a), nepočítáme.
  Nepočítáme ani automobil, u kterého daň přiznává kupující.

### Změny u majetku

Vstupy · [Změny u majetku](dph.md#změny-u-majetku) · Roky 2020 až 2027, majetek pořízený od roku 2020

- Použití majetku, důvod vyřazení i to, zda je prodej osvobozený, přebíráme ze vstupu. Soulad s položkou v `prodeje`
  neověřujeme.
- Způsob, jak zohlednit změnu během roku (§ 78a odst. 5), zákon neurčuje. Počítáme celé měsíce stejně jako
  [příklad DAUČ](../validation/priklady/dauc-dph-uprava-odpoctu.json).
- Zvýšení odpočtu je právo plátce. Kdo změnu zadá, tomu ho započteme.
- Rok pořízení bereme podle dne nákupu nebo uvedení do užívání. Majetek z více dokladů (§ 78b) počítáme po jednotlivých
  dokladech, výsledek se může lišit o zaokrouhlení.
- Majetek, který jste pořídili jako neplátce a při registraci z něj neměli odpočet, neupravujeme. Mimo model je
  i majetek získaný s obchodním závodem, přeměnou, děděním nebo privatizací (§ 78c).
- Vliv na daň z příjmů počítáme jako změnu nákladů nebo výdajů roku, za který úprava patří. Pořizovací cenu ani odpisy
  neměníme.

### Zboží použité jinak

Vstupy · [Zboží použité jinak](dph.md#zboží-použité-jinak) · Roky 2020 až 2027

- Které části nákupu se změna týká, přebíráme ze vstupu. Metodu FIFO ani vážený průměr nepočítáme.
- Vyrovnáváme jen nákup s celým uplatněným odpočtem, u kterého daň účtoval dodavatel. Nákup s opravou ceny,
  s odpočtem při registraci a přijaté plnění, u kterého daň přiznává příjemce, odmítneme.
- Odpočet krácený v minulých letech vracíme ve výši po vypořádání. Zvýšení odpočtu je právo plátce (§ 77 odst. 4). Kdo
  změnu zadá, tomu ho započteme.

### Nezaplacené nákupy

Vstupy · [Nezaplacený nákup](dph.md#nezaplacený-nákup) · Lhůta v letech 2025 až 2027, oprava podle dodavatele od roku 2020

- Tříměsíční lhůtu použijeme u nároku vzniklého od roku 2027, u starších ponecháme šest měsíců.
  [Otázka 24](otazky.md#24-lhůta-pro-zaplacení-u-nákupů-před-rokem-2027--74b)
- Vrácený odpočet nezvyšuje náklady ani výdaje. [Otázka 25](otazky.md#25-vrácený-odpočet-z-nezaplacené-faktury-v-dani-z-příjmů)
- Platby kryjí nejdřív část ceny s nejstarší splatností. Odpočet uplatněný až po lhůtě se u nezaplacené části v témže
  přiznání zase vrátí.
- Zvýšení po zaplacení počítáme v nejbližším období, i když zákon dává čas do konce druhého roku.
- Opravu daně u dodavatele přebíráme ze vstupu včetně dne, kdy se o ní odběratel dozvěděl. Zda na ni dodavatel měl
  nárok a stihl svou lhůtu, neposuzujeme.
- Když odpočet snížila lhůta i oprava dodavatele, platba obnoví nejdřív část sníženou kvůli lhůtě.
  [Otázka 28](otazky.md#28-platba-po-snížení-odpočtu-z-obou-důvodů--74b)
- U odpočtu, na který vznikl nárok do konce roku 2024, používáme dál § 74a. Tříletou lhůtu pro zvýšení počítáme od konce
  měsíce, protože zdaňovací období dodavatele neznáme. U nároků do konce června 2021 běží už ode dne opravy.
  [Otázka 46](otazky.md#46-novela-dph-z-roku-2021-a-starší-nákupy-čl-ii-bod-1-zákona-č-3552021-sb)
- Slevu a vrácené zboží po opravě u dodavatele výpočet odmítne.
- Dluh spolu se změnou použití nákupu, s opravou chybné sazby nebo se zvýšením ceny výpočet odmítne.

### Nezaplacené prodeje

Vstupy · [Nezaplacený prodej](dph.md#nezaplacený-prodej) · Roky 2020 až 2027

- Průběh exekuce, insolvence a dědictví, obsah výzev i doručení dokladu přebíráme ze vstupu. Nekontrolujeme, zda u malé
  faktury nenastal jiný důvod, který má před výzvami přednost (§ 46 odst. 1 písm. i) bod 4).
- Překážky opravy neposuzujeme (§ 46 odst. 3 a 4). Jde hlavně o spojené a blízké osoby, neznámého nebo nespolehlivého
  odběratele a o prodej, u kterého jste nezaplacení čekali. Přílohu k přiznání (§ 46f) nesestavíme.
- Na prodeje do konce roku 2024 používáme pravidla platná před rokem 2025. Zákon pro ně zvláštní přechodné ustanovení
  nemá, vycházíme z obecného.
- Doby, které musí před opravou uplynout, počítáme v letech a měsících podle § 33 odst. 1 daňového řádu jako
  [informace GFŘ](../validation/priklady/gfr-dph-nedobytna-pohledavka.json). Nejde o lhůtu k úkonu, konec o víkendu proto neposouváme.
- Limit malé faktury porovnáváme s nezaplacenou částí ceny.
  [Otázka 27](otazky.md#27-limit-malé-pohledávky-po-částečné-úhradě--46)
- Tříletou lhůtu počítáme od konce období prodeje i u dílčích plnění na jednom díle. U prodejů do konce roku 2024 mohla
  běžet až od převzetí celého díla.
- Třicetidenní lhůtu pro první opravný doklad neukazujeme, protože závisí na dni, kdy jste důvod zjistili.
- Opravu ceny počítáme jen při jejím snížení. Pohledávku s chybnou sazbou, se zvýšením ceny, s víc sazbami, v přenesení
  daňové povinnosti nebo za hranice výpočet odmítne.
- Opravu po zrušení registrace (§ 46fa) nepočítáme.
- Výnosy, náklady ani příjmy se opravou nemění. Odpis nebo opravnou položku k pohledávce posuďte zvlášť.

### Zrušení registrace

Vstupy · [Zrušení registrace](dph.md#zrušení-registrace) · Roky 2020 až 2027, neuhrazené nákupy od října 2021

- Den konce plátcovství přebíráme ze vstupu. Podmínky zrušení (§ 106) neposuzujeme a evidence končí rokem, ve kterém
  registrace skončila.
- Nové plátcovství v témže roce nepočítáme. Když obrat přesáhne limit a po zrušení přibudou další plnění, výpočet
  skončí chybou.
- Opravy cen (§ 42a), vyúčtování zdaněných záloh a přeshraniční služby po zrušení registrace evidence neumí. Doplacení
  dluhu a opětovné zvýšení odpočtu (§ 79e odst. 4) také ne.
- Hranici 2 100 Kč u drobného majetku porovnáváme s odpočtem z té části dokladu, která vám zůstala.
- U dlouhodobého majetku vracíme zbývající roky i z malého odpočtu. Toleranci 10 procentních bodů z § 78a odst. 3
  nepoužijeme, protože § 79a odkazuje na úpravu jen přiměřeně.
- Dluh zadaný v `dluhKeZruseni` přebíráme ze vstupu i s tím, že je po splatnosti a že odpočet ještě nesnížila oprava
  podle § 74b. Odpočet z nezaplacených nákupů vracíme při zrušení registrace od 1. října 2021, kdy začal platit § 79e, i
  když je nákup starší. [Otázka 46](otazky.md#46-novela-dph-z-roku-2021-a-starší-nákupy-čl-ii-bod-1-zákona-č-3552021-sb)
- Zda jde o pokračování v činnosti podle § 79c, neověřujeme. Majetek z privatizace, závodu, přeměny a dědictví
  (§ 79a odst. 4) ani pozůstalost (§ 79b) nepočítáme. Daň, kterou na dokladu uvede neplátce (§ 101 odst. 1 písm. c)),
  také ne.

### Služby přes hranice

Vstupy · [Služby ze zahraničí](dph.md#služby-ze-zahraničí) · [Služby do zahraničí](dph.md#služby-do-zahraničí) · Roky 2020 až 2027

- Podnikatel má sídlo v tuzemsku a nemá provozovnu v jiném státě. Postavení protistrany, druh služby i místo plnění
  u výjimek podle § 10 až 10i přebíráme ze vstupu. Další výjimky (§ 9a a § 10ba) nepočítáme. Přeprava osob
  přes více států potřebuje samostatný doklad za každý úsek. Český úsek mezinárodní přepravy je osvobozený (§ 70).
- Osvobození služby i nárok na odpočet podle § 72 odst. 1 přebíráme ze vstupu. Službu osvobozenou ve státě odběratele
  zapište jako `osvobozenaSluzba`, do hlášení pak nepatří.
- Službu pro provozovnu zákazníka v jiném státě, než kde má sídlo, zadejte s `odberatel` podle státu provozovny (§ 9
  odst. 1). Užívá-li se najaté vozidlo mimo EU, nebo naopak v Česku po převzetí mimo EU, zadejte do `misto` stát užívání
  (§ 10d odst. 4).
- Identifikovanou osobou se neplátce stane i ke konci roku, ke kterému se přiznává část dlouhé služby ze zahraničí.
- Registraci identifikované osoby neumíme zrušit (§ 107a). Dřívější postavení doložte v `identifikovanaOd`.
- Stane-li se identifikovaná osoba během měsíce plátcem, vedeme její daň v samostatném přiznání.
  Výslovný úřední postup jsme nenašli. [Otázka 19](otazky.md#19-měsíc-ve-kterém-se-identifikovaná-osoba-stane-plátcem)
- Kurz ani jeho zdroj neověřujeme. Kontrolujeme jen, že jde o poslední kurz vyhlášený do dne povinnosti.
  Pevný kurz podle vnitřního předpisu a měsíční kurz ČNB u měny bez denního kurzu podle § 4 odst. 8 písm. b)
  přijmeme s výslovným `kurzPodlePredpisu`. Při opravě ceny neumíme použít kurz prvního pracovního dne roku (§ 42 odst.
  7 písm. a) bod 2).
- Úhrn plateb vyšší než cena nepočítáme, původní cenu upraví oprava. U služeb delších než dvanáct měsíců posuzujeme
  do konce roku 2024 každý 31. prosinec podle plateb přijatých do tohoto dne. Velikost ročních částí dokládá vstup.
  Pozdější platbu započteme nejdřív na už přiznanou roční část. Pořadí zákon výslovně neuvádí, jinak by se ale stejná
  část zdanila dvakrát.
- Opravu daně přiznané příjemcem počítáme stejně u plátce i identifikované osoby. Od roku 2025 ji § 42 pro
  identifikovanou osobu výslovně popisuje jen u zboží. Opravu odmítneme, když část daně vznikla identifikované osobě
  a část už plátci s odpočtem.
- Na řádek 26 dáváme všechny ostatní služby plátce s místem mimo tuzemsko. Od roku 2025 váže § 24a odst. 1 písm. a) tuto
  povinnost na související nákupy s nárokem na odpočet. Výše daně se tím nemění. U osvobozených služeb na řádku 50 váže
  povinnost na související nákupy písm. f), ani ty neposuzujeme.
- Počet plnění v souhrnném hlášení je počet záloh, vyúčtování a oprav v období. Následné
  souhrnné hlášení po opravě chyby model nesestavuje.
- V daňové evidenci započteme neodečtenou daň v haléřích do výdajů dnem prvního vypořádání přiznání. Zaplacená částka
  v celých korunách se může o haléře lišit. Kurzové rozdíly v účetnictví firmy neúčtujeme.

### Zboží přes hranice

Vstupy · [Zboží přes hranice](dph.md#zboží-přes-hranice) · Roky 2020 až 2027

- Evidence zná jen běžný nákup a prodej, u kterého zboží vezl prodávající nebo kupující. Mimo model je třístranný obchod
  (§ 17), sklad v jiném státě (§ 18), přemístění vlastního zboží (§ 13 odst. 6, § 16 odst. 3), dodání s montáží nebo
  sítěmi, nové dopravní prostředky (§ 19), vratné obaly (§ 16 odst. 5 písm. b)) a zboží s podmíněným osvobozením od
  spotřební daně (§ 41).
- Odkud a kam zboží putovalo, zda je přeprava doložená a kdy zboží opustilo EU, přebíráme ze vstupu.
  Doklady k přepravě podle čl. 45a prováděcího nařízení neposuzujeme.
- Do limitu 326 000 Kč počítáme všechno zboží z EU, které je v evidenci. Zboží se spotřební daní limit nemá a stejně tak
  některé osoby s pouze osvobozenými plněními a vyšším obratem (§ 2a odst. 2 a 5). Evidence je nepozná, takové
  pořízení zdaňte přes `porizeniZboziOd`.
- Zboží od dodavatele, který je ve svém státě v režimu pro malé podniky, se jako pořízení z EU nedaní (§ 16 odst. 2).
  Dodavatele zadejte jako `ostatniNeusazeny`. Kdo se tam měl registrovat nejpozději v den dodání, patří mezi
  registrované, i když DIČ ještě nemá. Jako od neregistrovaného zadejte i zboží prodané ve zvláštním režimu pro použité
  zboží a zboží, které by v Česku bylo osvobozené podle § 68 nebo by se z něj daň vracela podle § 80 (§ 2a odst. 1).
- Kdo se opozdil s vlastní registrací k DPH, nepřiznává do právní moci rozhodnutí o registraci daň ze zboží, které mu
  v Česku dodal neusazený dodavatel (§ 108 odst. 3 písm. b)). Evidence to nepozná.
- Odváží-li zboží do třetí země kupující sám, je vývoz osvobozený, jen když nemá v Česku sídlo, pobyt ani provozovnu a
  nejde o vybavení nebo zásoby soukromé lodi, letadla či jiného vozidla (§ 66 odst. 2 písm. b)). To přebíráme ze vstupu.
- Vývoz v osobním zavazadle cestujícího s vrácením daně (§ 66 a § 84) nepočítáme.
- U dovozu přebíráme celní hodnotu i clo z rozhodnutí. Osvobození pořízení z EU (§ 65) a dovozu (§ 71 až 71g), zvláštní
  režim pro zásilky nízké hodnoty ani opravu celní hodnoty nepočítáme. Den propuštění bereme i jako den zaplacení cla a
  daně vyměřené neplátci.
- Faktura vystavená ještě před dodáním rozhoduje o dni přiznání stejně jako pozdější. Neplátce přesto zdaní zboží
  nejdřív dnem pořízení. [Otázka 26](otazky.md#26-faktura-vystavená-před-dodáním-zboží-z-eu--22-a--25)
- Do souhrnného hlášení patří zboží za měsíc, ve kterém vznikla povinnost dodání přiznat. Od téhož dne počítáme i
  přechod ze čtvrtletního hlášení na měsíční. [Otázka 37](otazky.md#37-období-souhrnného-hlášení-a-den-dodání-zboží--102)

### Prodej spotřebitelům do EU

Vstupy · [Prodej spotřebitelům do EU](dph.md#prodej-spotřebitelům-do-eu) · Od 1. října 2021 do roku 2027

- Prodávající má sídlo i sklad jen v Česku. Při odesílání zboží z jiného státu limit 10 000 EUR neplatí a část prodejů
  se daní jinak. Z režimů jednoho správního místa (§ 110a) známe jen režim Evropské unie. Prodej přes tržiště (§ 13a) a
  dovoz v zásilkách do 150 EUR nepočítáme.
- Zboží s montáží, nové dopravní prostředky a použité zboží ve zvláštním režimu do limitu nepatří (§ 8 odst. 6).
  Evidence je nepozná, nezapisujte je jako prodej na dálku.
- Evropská pravidla platila už od 1. července 2021 a šlo je použít přímo ([informace GFŘ](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace_novela_ZDPH_2021_primy_ucinek.pdf)). Prodeje zboží do konce září
  2021 daníme v Česku, do hodnoty roku 2021 je ale počítáme. Digitální služby do EU z této doby výpočet odmítne.
  Předchozí limity jednotlivých států nesledujeme.
- Limit v korunách 256 530 Kč uvádí [Finanční správa](https://financnisprava.gov.cz/cs/mezinarodni-spoluprace/mezinarodni-spoluprace-a-dph/mini-one-stop-shop-moss/stanoveni-mista-plneni-pri-poskytnuti). Jiné měny přepočítáváme přes koruny kurzem dokladu.
- Pozdější sleva ani vrácení zboží hodnotu pro limit nesníží. Neplátce počítá do limitu celou cenu. Konec vlastní volby
  podle § 8 odst. 4 nehlídáme.
- Prodeje z téhož dne bereme v pořadí, v jakém jsou zapsané. Záleží na tom jen v den, kdy součet limit překročí.
- Zahraniční sazbu a stát přebíráme ze vstupu a neověřujeme je. Osvobození, zaokrouhlení a další pravidla cizího státu
  neznáme.
- Na řádek 24 dáváme i prodeje, ze kterých daň odvedete přímo v cizím státě. Od roku 2025 váže § 24a odst. 1 povinnost
  prodej uvést na související nákupy s nárokem na odpočet, výše daně se tím nemění.
- Zálohu na zboží prodané se zahraniční daní nepřiznáváme. [Otázka 29](otazky.md#29-záloha-na-zboží-prodané-do-jiného-státu-eu--24a)
- Přihlášku považujeme za úplnou a předpokládáme, že obsahuje den prvního prodeje. Kurz v `kurzyOss` neověřujeme, jen
  jeho den. Součet za stát a sazbu zaokrouhlujeme na centy.
- Sleva ze služby, jejíž záloha spadá do jiného čtvrtletí, sníží nejdřív poslední část ceny.
- Daň placenou přímo v cizím státě ukážeme v `mimoOss`, do peněz ji ale nezahrneme. Kurzový rozdíl mezi daní v ceně
  a skutečnou platbou v korunách neřešíme.
- Poslední den lhůty pro přihlášku do OSS z víkendu na pracovní den neposouváme
  ([otázka 33](otazky.md#33-konec-lhůty-pro-přihlášku-do-oss-o-víkendu--110p)).
- [Ukončení registrace a vyloučení z OSS](../backlog/backlog_dph_oss.md) (§ 110s a § 110t) nepočítáme. Nezahrnujeme ani [změny navržené od roku 2027](https://financnisprava.gov.cz/cs/mezinarodni-spoluprace/mezinarodni-spoluprace-a-dph/one-stop-shop-oss/zakladni-informace-oss/zmeny-ve-zvlastnim-rezimu-jednoho),
  novela k 18. prosinci 2026 schválená nebyla.

### Přenesení daňové povinnosti

Vstupy · [Přenesení daňové povinnosti](dph.md#přenesení-daňové-povinnosti) · Roky 2020 až 2027

- Zatřídění prací podle CZ-CPA a zboží podle celního sazebníku přebíráme ze vstupu, stejně jako plátcovství druhé strany
  a použití pro ekonomickou činnost. U nemovité věci a zlata předpokládáme, že plnění podléhá dani, u elektřiny, plynu
  a telekomunikací splněné podmínky nařízení. Shodnou-li se strany důvodně na použití režimu (§ 92a odst. 8), zadejte
  zatřídění, na kterém se shodly.
- Za jedno plnění vybraného zboží považujeme položky na jednom daňovém dokladu. Nařízení mluví o celkové částce
  veškerého dodávaného vybraného zboží. Je-li totéž dodání na více dokladech, přičtěte základ ostatních do
  `zdanenyZaklad`, i když do přenesení patří také.
- Limit musí základ překročit, přesně 100 000 Kč tedy zůstává v běžném režimu. Dokud ho nepřekročí, mohou se strany na
  přenesení písemně dohodnout, zadejte pak `dohodaPreneseni = ano`. Nařízení sice mluví o nižší částce (§ 2 odst. 5),
  [informace GFŘ, str. 7](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-GFR-k-aplikaci-RPDP-na-vybrana-plneni-v-letech-201.pdf#page=7), ale o částce, která limit nepřekročí.
- Do konce roku 2024 rozhodovala i včasná žádost o registraci. Kdo ji podal pozdě, toho zadejte jako neplátce.
- Zda strany v den zálohy čekaly přenesení, říká vstup. Bez údaje bereme výsledný režim.
- Zvýšení ceny, kterým vybrané zboží hranici přesáhne, patří do přenesení celé. Vycházíme z
  [informace GFŘ k letům 2015 a 2016](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-GFR-k-aplikaci-RPDP-na-vybrana-plneni-v-letech-201.pdf#page=11), zákon ani nařízení to výslovně neuvádí.
- Kódy předmětu plnění jsou z pokynů ke kontrolnímu hlášení. Zákon je neuvádí, proto nemají citaci.
- Daň, kterou dodavatel účtoval omylem, neopravujeme a její vrácení správcem daně (§ 81) nepočítáme. Evidence přijme až
  doklad ve správném režimu.
- Nařízení vlády č. 361/2014 Sb. nemá konec platnosti a používáme ho i pro rok 2027. Jeho část stojí na dočasné možnosti
  z čl. 199a směrnice o DPH, kterou [směrnice (EU) 2026/2653](https://eur-lex.europa.eu/eli/dir/2026/2653/oj/ces) prodloužila do konce roku 2030.

### Kontrolní hlášení

Vstupy · [Kontrolní hlášení](dph.md#kontrolní-hlášení) · Roky 2020 až 2027

- Hlášení neobsahuje část A.3 pro osvobozené investiční zlato. Evidence taková plnění nezná, doplňte je ručně.
- Hranici 10 000 Kč zákon neuvádí. Je v pokynech k tiskopisu 25 5564, které tvoří přílohu vyhlášky č. 457/2020 Sb.
  Otevřená data e-Sbírky text přílohy neobsahují, hranici proto dokládají
  [odpovědi Finanční správy](../validation/priklady/fs-kontrolni-hlaseni-dotazy.json), ne citace.
- Které položky jsou na jednom dokladu, určuje `cisloDokladu`. Položky z jednoho měsíce uvedeme jedním řádkem
  s posledním dnem jako u souhrnného dokladu (§ 31b). Dvě splátky kalendáře v jednom měsíci tak do dvou řádků
  nerozdělíme. Splátky, které v evidenci nejsou, se do hranice nezapočtou.
- Za období bez dokladů hlášení nežádáme, stejně jako novější rozsudek
  [7 Afs 317/2024-23](https://www.zakonyprolidi.cz/judikat/nsscr/7-afs-317-2024-23). Starší
  [9 Afs 67/2020-77](https://www.zakonyprolidi.cz/judikat/nsscr/9-afs-67-2020-77) mluvil o povinnosti
  podávat ho každý měsíc.
- U DIČ kontrolujeme tvar, ne kontrolní číslici ani registraci druhé strany. EPO chybnou číslici odmítne.
- Den, kdy se do lhůty počítá doručený opravný doklad, bereme podle metodické informace platné od roku 2024. Starší
  odpověď Finanční správy vycházela z konce období.
- Opravu chybné sazby u prodeje se zálohami na samostatných dokladech ani dvě opravy téhož dokladu mezi řádky
  nerozdělíme. Hlášení pak označíme jako neúplné.
- Zvláštní režimy cestovní služby a použitého zboží (§ 89 a § 90) evidence nepřijímá, jejich kód proto neurčujeme. Výzvy
  správce daně a pokuty (§ 101g až § 101k) nepočítáme. Podepsaný soubor pro EPO nevytváříme.

## Daň z nemovitých věcí

Vstupy · [Daň z nemovitých věcí](nemovitosti.md) · Roky 2025 až 2027

Rozhoduje stav k 1. lednu (§ 12c). Předpokládáme, že zadané nemovitosti dani podléhají a že daň platíte vy jako
vlastník. Vodní plochy, lesy ochranné a zvláštního určení a pozemky pod bytovým domem do evidence nepatří. Kdy je
poplatníkem nájemce nebo uživatel (§ 3 a § 8), neposuzujeme.

- **Podíl.** Zadaný podíl bereme jako samostatné přiznání jednoho spoluvlastníka (§ 13a odst. 5). Podá-li ho za všechny
  společný zástupce, zadejte celou nemovitost. Nejnižší daň 90 Kč za podíl se pak neuplatní. U pozemku evidovaného
  zjednodušeným způsobem samostatné přiznání za podíl podat nejde, to neověřujeme.
- **property.landPrice** · Průměrnou cenu zemědělské půdy podle vyhlášky č. 298/2014 Sb. zadáváte sami.
- **property.town** · Koeficient podle velikosti obce také. Kontrolujeme jen, zda jde o hodnotu, kterou zákon připouští.
- **property.local** · Přednost mezi místními koeficienty podle § 12 odst. 4 až 8 neřešíme. Použijeme koeficient zapsaný
  u nemovitosti a bez něj koeficient území.
- **property.inflation** · Inflační koeficient je do roku 2027 1,0. Zvýšil by se, až by ceny od května 2023 vzrostly
  aspoň o desetinu ([`inflation_unchanged`](../model/CzLaw/Dnv/Vypocet/Theorems.lean)). Pozdější roky evidence nepočítá.
- **property.storeys** · Počet dalších podlaží zadáváte už podle poměru k zastavěné ploše.
- **property.rounding** · Nárok na částečné osvobození a poměr ploch zaokrouhlujeme na dvě desetinná místa
  aritmeticky, jak uvádějí pokyny k přiznání. Zvýšení daně za podnikání (řádek 319) zaokrouhlujeme na celé koruny nahoru
  jako [EPO](../validation/formulare/dnedp6.json), zákon ho neupravuje.
- **property.landRelief** · Základ osvobozené části půdy a lesa zaokrouhlujeme na celé koruny nahoru jako EPO. Zákon ho
  neupravuje.
- **property.unitBusiness** · Zvýšení daně za část jednotky užívanou k podnikání počítáme jen u bytu, garáže a ostatní
  jednotky. U jednotky pro zemědělskou prvovýrobu tuto plochu nepřijmeme
  ([otázka 31](otazky.md#31-jiné-podnikání-v-části-zemědělské-jednotky--11a)).
- **property.plotRelief** · Osvobození zemědělských pozemků vyhláškou obce (písm. v) u stavebního pozemku nepřijmeme
  ([otázka 32](otazky.md#32-osvobození-zemědělského-pozemku-u-stavebního-pozemku--4)).
- **property.landZone**, **property.buildingZone** · Osvobození ve zvýhodněných průmyslových zónách (§ 4 odst. 1 písm.
  x, § 9 odst. 1 písm. w, § 12d) a při mimořádné události (§ 17a) nepočítáme.
- **property.instalments** · Zákon mluví o dvou stejných splátkách. Lichou daň dělíme na celé koruny a první splátka je
  o korunu vyšší.

Koeficienty obce přebíráme ze vstupu. Zda je obec stanovila platně a zda dopadají na vaši nemovitost, neposuzujeme.

O podání rozhodují změny, které označíte. S minulým rokem evidenci neporovnáváme. Nepočítáme prodloužení lhůty při úmrtí
(§ 13a odst. 3), oznámení jiných údajů do 30 dnů (§ 13a odst. 10), doměření (§ 16) ani pokuty. Přiznání po dražbě (§ 13a
odst. 12) zadejte jako později zapsaný vklad. Pokud se pozdější lhůta týká jen části nemovitostí u jednoho úřadu, rozpis
plateb nesestavíme. Podal-li přiznání společný zástupce nebo zmocněnec, pole `zapsano` vynechte (§ 13a odst. 11).

Podmínky osvobození přebíráme ze vstupu včetně zákazu podnikání a pronájmu (§ 4 odst. 3 a § 9 odst. 4). Jedna nemovitost
může mít jen jeden důvod. Částečné osvobození bydlení držitele průkazu ZTP u spoluvlastníka výpočet odmítne, protože má
v přiznání zvláštní postup.

## Lhůty a splatnost

Vstupy · [Platební kalendář](nastroje.md#platební-kalendář)

- Lhůtu, do které může úřad daň stanovit (§ 148 daňového řádu), nepočítáme. Ztráta ji prodlužuje pro všechna období,
  ve kterých ji šlo uplatnit (§ 38r odst. 2).
- Poslední den lhůty, který připadne na sobotu, neděli nebo svátek, posouvá model na nejbližší pracovní den (§ 33 odst.
  4 daňového řádu, § 23 odst. 3 zákona č. 589/1992 Sb.). Svátky bere ze zákona č. 245/2000 Sb. Velký pátek a Velikonoční
  pondělí zákon jen jmenuje, jejich den model počítá gregoriánským výpočtem Velikonoc (věta `easter_examples` pro roky
  2020 až 2028).
- Zákon č. 592/1992 Sb. posun splatnosti ani počítání lhůt neupravuje. Zdravotní zálohy, přehled a doplatek model
  posouvá podle § 607 občanského zákoníku a měsíční lhůtu přehledu počítá podle jeho § 605 odst. 2 ([otázka 13](otazky.md#13-posun-splatnosti-zdravotního-pojistného-na-pracovní-den)).
- Lhůty po skončení roku počítá model podle znění účinného v období výpočtu. Příkaz `terminy` pro fyzické osoby lhůtu
  přiznání kratšího zdaňovacího období (§ 136 odst. 4), měsíc zahájení činnosti se splatností zálohy až v dalším měsíci
  a oznámení při zahájení činnosti po desátém dni období (§ 38lc odst. 2 a 3) nepočítá. Lhůty za jednotlivá období [DPH](dph.md)
  vrací příkaz `dph`, přechodné období [firmy](dppo.md) řeší `dppo`.
- Doplatek pojistného je splatný do osmi dnů po dni podání přehledu. Bez zadaného dne podání počítá kalendář s posledním
  dnem lhůty přehledu. Po nesplnění podmínek paušální daně se i dřívější podání počítá k poslednímu dni lhůty přehledu,
  za rok 2021 k poslednímu dni lhůty přiznání. Při dani rovné paušální dani oba přehledy odpadnou. Jinak bez povinnosti
  podat přiznání platí pro zdravotní přehled 8. duben (§ 24 odst. 2 zákona č. 592/1992 Sb.) a pro důchodový přehled 31.
  červenec (§ 23a zákona č. 589/1992 Sb.). Když chybí údaje pro rozhodnutí podle § 38g, kalendář počítá s přiznáním a
  uvede předpoklad. U ČSSZ stačí podat zásilku poštou v poslední den lhůty (§ 23 odst. 4 zákona č. 589/1992 Sb.),
  kalendář uvádí jen tento den.
- U jiné výše paušální daně kalendář počítá lhůtu oznámení podle § 38ldb odst. 1. Včasné podání přebírá ze vstupu. Pro
  vyměření a splatnost použije základní tříměsíční lhůtu i při jiné volbě `--lhuta`, protože k podanému přiznání se
  nepřihlíží (§ 38lh až § 38lj, § 135 a § 136 daňového řádu). [Finanční správa](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok) váže doplatek na den vyměření. Přesnou
  výši vypořádání z rozdílu ročních částek a měsíčních záloh model kvůli zaokrouhlení a neznámému stavu účtu neodvozuje.
- Platební kalendář rozepisuje paušální zálohy jen u celoročního režimu. Roky se změnou výše zálohy po přehledu přebírá
  z rozpisů záloh varianty. Individuálně povolené posečkání, splátky a snížení záloh (§ 8 odst. 4 zákona
  č. 592/1992 Sb.) nezná.
- Oznámení o nesplnění podmínek a o ukončení paušálního režimu (§ 38lf až § 38lga) ani o přirážce (§ 38ldaa a § 38ldc)
  kalendář neuvádí. Nepočítáme ani penále z pozdě zaplaceného pojistného (§ 20 zákona č. 589/1992 Sb. a § 18 zákona
  č. 592/1992 Sb.) a úroky z prodlení.
- Termíny let 2025 až 2027 souhlasí s [daňovým kalendářem](https://financnisprava.gov.cz/cs/danovy-kalendar) a tiskovými zprávami Finanční správy a s termíny zdravotních
  pojišťoven. Lhůty přehledu ČSSZ máme porovnané jen za rok 2025, pro rok 2026 zatím úřední zdroj nemáme. Chybí i pro
  splatnost záloh na pojistné v roce 2027. [Vnější případy](overeni.md#vnější-případy), ověřeno 23. 12. 2026.

## Rok 2027

Vstupy · [Paušální režim](vstup/pausalni-rezim.md#paušální-režim) · [Zaměstnání a dohody](vstup/prijmy.md#zaměstnání-a-dohody) · [Rok bez vyhlášených parametrů](vstup/roky.md#rok-bez-vyhlášených-parametrů)

- Parametry roku: průměrná mzda 51 663 Kč (nařízení vlády č. 177/2026 Sb.), minimální mzda 24 900 Kč (sdělení
  č. 171/2026 Sb.). Zvýšení odpočtu darů na 30 % podle zákona č. 128/2022 Sb. rokem 2026 končí, platí 15 % z § 15
  odst. 1.
- U zákonů č. 592/1992 Sb. a 48/1997 Sb. vycházíme ze znění účinných od 1. 11. 2026. Druhý z nich se k 1. 1. 2027
  nemění, v prvním se mění jen pojistné hrazené státem (§ 3c), které nepočítáme. Znění s touto změnou e-Sbírka
  [ještě nevydala](../sources/README.md#novely-které-ve-zněních-ještě-nejsou).
- Částku rozhodnou pro účast z dohody o provedení práce pro rok 2027, 12 500 Kč, vyhlásilo sdělení č. 184/2026 Sb. podle
  § 7a odst. 1 zákona č. 187/2006 Sb.
- Příjem podle § 6 odst. 4 je od roku 2027 samostatným základem pro zálohu sazbou podle § 38h, ne základem srážkové
  daně. Úhrn pod rozhodnou částkou nedosáhne hranice vyšší měsíční sazby, model proto počítá 15 % a zaokrouhluje nahoru
  podle § 6 odst. 18 (`agreements.rate`). Zahrnutí do přiznání se řídí § 38h odst. 10 místo § 36 odst. 6, podmínkou
  zůstává zahrnutí všech takových příjmů.
- Přiznání podává, kdo má příjmy nad 100 000 Kč, a zaměstnanec s jinými příjmy nad 40 000 Kč (§ 38g odst. 1 a 2), do
  roku 2026 to bylo 50 000 a 20 000 Kč. Příjmy podle § 6 odst. 4 nezahrnuté do přiznání model do limitu nepočítá ani od
  roku 2027, kdy už nejsou zdaněny srážkou (`annual.filing-separate`, [otázka 14](otazky.md#14-příjmy-podle--6-odst-4-a-povinnost-podat-přiznání-od-roku-2027--38g)).
- Přirážku podle § 2b přebírá model ze vstupu jako přihlášení po všechny měsíce režimu. Podmínky přihlášení (příjmy
  předchozího roku do 1 000 000 Kč, včasné oznámení), přihlášení během roku ani odhlášení (§ 38lda) neposuzuje
  (`flat-surcharge.registration`). Roční varianta vyžaduje zvolené první pásmo. Při nesplnění § 7a zvýší přirážka běžně
  vypočtenou daň a nejdřív sníží daňový bonus (§ 16ab odst. 4 až 6). Meze podle § 38b posuzujeme až u zvýšené daně.
- Slevu na studenta (§ 35bc) počítá roční výpočet i měsíční záloha (§ 35d odst. 1 a 2), slevu za umístění dítěte
  (§ 35bd) jen roční výpočet. Studium, věk, uznané zařízení, společnou domácnost ani to, že výdaj zároveň nesnížil
  základ daně, neposuzujeme (`personal.entitlement`, `preschool.eligibility`).
- Žije-li dítě ve více domácnostech, dělíme strop zadaným počtem, nebo použijeme částku z písemné dohody
  (§ 35bd odst. 2). Zda částky všech rodičů dají dohromady minimální mzdu, neověřujeme (`preschool.agreement`).
- U slevy na evidenci tržeb (§ 35be) přebíráme ze vstupu, že poplatník v tomto roce poprvé zaevidoval tržbu, kterou
  evidovat musel (`sales-registration.first`). Slevu zaokrouhlujeme na celé koruny dolů. Zákon zaokrouhlení neurčuje,
  daň ale vyjde stejně, jako kdyby se přesná sleva odečetla a zaokrouhlila až výsledná daň
  ([`sales_registration_rounding`](../model/CzLaw/Zdp/Dpfo/CreditTheorems.lean), `sales-registration.rounding`).

## Rok bez vyhlášených parametrů

Vstupy · [Rok bez vyhlášených parametrů](vstup/roky.md#rok-bez-vyhlášených-parametrů)

- Odhad je výpočet podle pravidel zavedeného období s jinou průměrnou a minimální mzdou. Částky uvedené přímo v zákoně
  (slevy, limity, stropy paušálních výdajů) zůstávají v nominální výši a změny zákonů přijaté pro odhadovaný rok model
  nezná.
- Předpoklad není právní pravidlo a jeho hodnoty nenesou citaci. Obecné věty platí i pro odhad, ale popisují jen
  výpočet podle převzatých pravidel. O zákoně platném v odhadovaném roce nic neříkají. V dokladu předpoklad označují
  výklady `estimate.assumption`, `estimate.growth`, `estimate.minimum`, `estimate.agreement`, `estimate.decisive`
  a `estimate.scope`.
- Rozhodnou částku vedlejší činnosti (§ 10 odst. 2 zákona č. 155/1995 Sb.) počítá odhad z předpokládané průměrné mzdy.
  Zákon vychází ze součinu, který se na koruny nezaokrouhluje (§ 17 odst. 2 a 4), odhad proto může vyjít až o 3 Kč
  vyšší. Při stejné mzdě jako ve výchozím roce zůstává částka beze změny.
- Přechodné ustanovení vázané na kalendářní rok se v odhadu nepoužije: odhad podle období 2026 počítá minimální zálohy
  na důchodové pojistné po celý rok podle znění účinného od července 2026. Pravidla, kterými se období liší od
  následujícího roku trvale, odhad přebírá.
- Odhad přijímá roční výpočet DPFO, víceletý výpočet, příkaz `terminy` a zpětná zkouška odhadu. Zpráva, rezervy,
  citlivost, hledání cíle, profil příjmů a kalendář odhad parametrů odmítnou i pro rok, který už má vyhlášené hodnoty.
  Příkazy `sro`, `dppo`, `dph` a `pausalni-zaloha` a nástroje, které rok volají samy, počítají jen vyhlášená období.
- Růst je nezáporný, nejvýše 100 % ročně a nejvýše deset let od roku pravidel. Zpětná zkouška posuzuje změněná
  ustanovení po variantách podle citací pravidel, která varianta použila, ne po jednotlivých řádcích.

## Identifikátory výkladů v dokladu

U procentních výdajů popisují přesnost mezivýsledků výklady `flat-expenses.precision` a `flat-rent.precision`. Daňovou
uznatelnost skutečných výdajů označuje `actual-expenses.eligible`. Roční zaokrouhlení pojistného v paušálním režimu
označuje `flat-tax.rounding` a vypořádání řádně uhrazených záloh stejného pásma `flat-paid.balance`. Stejné
identifikátory jsou u příslušných komentářů v Leanu. [Formát dokladu](vystup.md#doklad-v-json)

## Daň z příjmů právnických osob

[Samostatný výpočet](dppo.md) předpokládá běžnou českou rezidentní s.r.o. účtující v Kč, která podává přiznání i při ztrátě.
Začíná celým měsícem v letech 2020–2027, končí po nejvýše dvanácti měsících. Kratší období předpokládá změnu roku podle
§ 38ma odst. 1 písm. c). Bez přeměn, likvidace, nestandardních sazeb, zápočtu zahraniční daně a dalších odpočtů včetně
darů (§ 20 odst. 8) či slev. Firma odpovídá za klasifikaci výnosů a nákladů, jejich částky, časové rozlišení, podmínky
osvobození a nárok na zápočet srážky. Sama do nich promítne i omezení výpůjčních výdajů (§ 23e a 23f), úroky od
spojených osob nad limitem § 25 odst. 1 písm. w), vyloučené kurzové rozdíly (§ 23i) a příjmy ovládané zahraniční
společnosti (§ 38fa). Při dalším podání předpokládáme celý rok, nezměněný režim a stejný způsob podání, pokud není
zadaný jiný. Prodloužení lhůty pro přiznání na žádost (§ 36 daňového řádu)
nepočítáme. Zálohy vycházejí z řádného přiznání, jejich změnu po dodatečném přiznání (§ 38a odst. 1) nepočítáme.
Nepočítáme ani podíl na základu nebo ztrátě v. o. s. a k. s. (§ 34 odst. 1).

Pojistné za zaměstnance uznáme jen při zaplacení do konce měsíce po skončení období (§ 24 odst. 2 písm. f)). Den
neposouváme, i když připadne na víkend ([otázka 35](otazky.md#35-pojistné-zaměstnavatele-a-konec-lhůty-o-víkendu--24-odst-2-písm-f)). Delší dobu až do termínu přiznání podávaného v průběhu období
nepočítáme ([otázka 39](otazky.md#39-pojistné-zaměstnavatele-při-přechodu-na-hospodářský-rok--24-odst-2-písm-f)). Totéž platí
pro pojistné sražené zaměstnancům (§ 23 odst. 3 písm. a) bod 5).

U ztrát vycházíme z pořadí celých zdaňovacích období, připouštíme jeden krátký přechod mezi nimi. I v něm ztrátu
odečteme, ale do pěti období ho nepočítáme. Zákon (§ 34 odst. 1) mluví jen o zdaňovacích obdobích, obojí dovozuje
odborná literatura ([přechod na hospodářský rok](https://www.dauc.cz/clanky/5951/prechod-na-hospodarsky-rok-v-oblasti-ucetnictvi-a-dani-z-prijmu), [uplatnění ztráty](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dan-z-prijmu/pri-uplatneni-danove-ztraty-nestaci-jen-hlidat-pet-let/)). Změnu vlastnictví a nejnižší podíl stejných tržeb
potvrzuje uživatel za všechna rozhodná období. Zpětný přepočet předpokládá běžnou sazbu v celém předchozím roce od roku
2020 a nepočítá úroky. Při současném podání vyčká na doložení pravomocného stanovení. Model nesleduje pozdější změny
stanovené daně mezi soubory.

[Odpisy](dppo.md#majetek) pokrývají koupi pro plně zdanitelné podnikání při doloženém zatřídění a způsobilosti k užívání, standardní
sazby bez zvýšení prvního odpisu, prodej či likvidaci celé věci. Neřeší spoluvlastnictví (§ 30c), leasing (§ 21d) ani
výjimky M1. Vlastní pravidla mají také sluneční elektrárny (§ 30b), nemovité kulturní památky (§ 30d), dříve pořízený
nehmotný majetek (§ 32a) a pacht závodu (§ 32b), ani ta nepočítáme. U M1 od roku 2024 předpokládáme nepřerušené
odpisování po minimální dobu. U mimořádných odpisů se zhodnocení zadává zvlášť. Podporujeme jediné zhodnocení takového
vozidla. Po dalším se poměr pro vozidlo i zhodnocení počítá znovu (§ 30e odst. 5 věta druhá), což model neumí.

Vstupní cenu zadejte už sníženou o dotace a účelové dary na pořízení (§ 29 odst. 1). Nižší sazby podle rozhodnutí
poplatníka (§ 31 odst. 7) nepočítáme. Nepočítáme ani majetek odpisovaný podle doby trvání nebo použitelnosti, například
dočasné stavby a formy (§ 30 odst. 4 a 5). Mimořádné odpisy u něj do roku 2023 zákon vylučoval.

Neodpisovanou věc do 80 000 Kč, kterou technické zhodnocení posune nad tuto hranici, model odmítne. Odpisuje se
z ocenění věci zvýšeného o zhodnocení, nejvýš do této částky snížené o dřívější účetní odpisy
([§ 29 odst. 1 písm. f)](../sources/esbirka/sb-1992-586/2026-08-01.md#-29)). Takový strop karta neumí.

Zda majetek jde odpisovat a kdo ho odpisuje (§ 27 a 28), určuje uživatel. Vyřadíte-li věc kvůli škodě,
zákon uzná zůstatkovou cenu jen do výše náhrad (§ 24 odst. 2 písm. c)). Karta škodu nerozlišuje
a uplatnila by celou zůstatkovou cenu, takové vyřazení proto nepočítáme.

Změní-li se hlavní užívání stavby a s ním odpisová skupina, zadejte novou skupinu. Zvláštní pravidlo § 32 odst. 4
pro zkrácenou dobu odpisování nepočítáme. Projeví se jen u zrychlených odpisů v kratším zdaňovacím období, pokud už
stavbu odpisujete alespoň tolik let, kolik činí nová doba. Model pak odepíše celou zůstatkovou cenu místo poloviny.
Karta funguje nezávisle na účtování firmy, do výdajů OSVČ se výsledek nepřenáší automaticky.

## Propojené roční plány

[Scénáře s ID](propojene-scenare.md) a [výplaty](fond-a-holding.md) pokrývají kalendářní roky 2020 až 2027
a [odhady](vstup/roky.md#rok-bez-vyhlášených-parametrů) s výslovným rokem pravidel a parametry.
Počítají českou daň a předpokládají doložené oprávnění k jednotlivým volbám.
Zahraniční podíl osoby vstupuje v roce 2020 do obecného základu, od roku 2021 do samostatného.

- V [řadě let](vstup/roky.md#přenosy-podle-id) navazují jen stejné subjekty v sousedních obdobích.
  Účetní stavy vyžadují potvrzení. Do zisku k rozdělení automaticky nepřidáváme roční výsledek.
  U firmy a fondu se použije pouze stanovená ztráta, podmínky dalšího uplatnění se předpokládají stejné.
  Změnu vlastnictví s dopadem na ztrátu doložte vlastním zadáním. DPH vyžaduje podporovaný rok.
- Členství je měsíční. Roční součet domácnosti se měnícím se členstvím poplatníků nevyčíslujeme.
  Oprávnění rodičů, pořadí dětí, příjem manžela a splnění podmínek slevy dokládá uživatel.
  Úroky při více smlouvách omezujeme společně. Pořadí čerpání volí uživatel, zbytek při dělení
  na celé Kč neuplatníme. Při stěhování nelze v obou domácnostech zároveň rozdělit úroky téže osobě.
- **salary.employer** · Bez údaje `narocnaPrace` platí běžná sazba zaměstnavatele.
  Odměnu jednatele plán nepočítá. Firma pojistné uhradí včas, její základ tak sníží celý náklad mezd.
  Sociální pojistné se počítá z úhrnu základů zaměstnanců uvedených v plánu za měsíc a firmu.
  U dalších zaměstnanců v účetnictví může samostatné zaokrouhlení změnit náklad.
  Mzda v části měsíce je zadaná skutečná částka. Přeplatek pojistného se automaticky nevrací.
  Pro souběh se živností je třeba doplnit další příjmy, platby a pojistné. Samotná roční mzda k určení, kolik zbude,
  nestačí.
- [Měsíční odvody firmy](propojene-scenare.md#měsíční-odvody-firmy) zahrnují jen zaměstnance uvedené v plánu.
  - **remittance.payroll-office** · Firma má jednu mzdovou účtárnu. Více účtáren odvádí sociální pojistné každá za sebe
    (§ 10 zákona č. 589/1992 Sb.), součet by se pak mohl lišit zaokrouhlením.
  - **remittance.settlement** · Mzdu firma zúčtuje a vyplatí v měsíci po jejím odpracování. Do roku 2026 je při výplatě
    ještě v témže měsíci odvod daně ze mzdy splatný o měsíc dřív.
  - **remittance.bonus** · O chybějící částku bonusu firma finanční úřad nežádá a snižuje jím další odvody téhož roku.
    Od roku 2027 bonus snižuje i zálohy podle § 6 odst. 4 ([otázka 21](otazky.md#21-bonus-a-samostatná-záloha-od-roku-2027--35d-odst-5)). Vratky a doplatky z ročního zúčtování, které by
    odvod také snížily (§ 35d odst. 9), nezapočítáváme.
  - **remittance.insurer** · Pojišťovnu dokládá uživatel. Podmínky a termíny její změny nekontrolujeme.
  - **remittance.health-shift** · Posun splatnosti zdravotního pojistného z víkendu a svátku zákon č. 592/1992 Sb.
    neuvádí, vycházíme z § 607 občanského zákoníku stejně jako u záloh OSVČ.
  - **remittance.shares** · Zákon zaokrouhluje jen pojistné. Rozdělení na složky je informativní.
  - **remittance.waiver** · V roce 2020 nepočítáme prominutí pojistného zaměstnavatele za červen až srpen podle zákona
    č. 300/2020 Sb. Náklad i odvody jsou v plné výši.
  - Uhrazené částky se porovnávají za celé měsíce bez dne připsání. Penále, úrok z prodlení, vrácení přeplatku ani
    odvody z dohod nepočítáme.
- [Úrazové pojištění](propojene-scenare.md#úrazové-pojištění-zaměstnanců) se počítá jen firmě, která ho zadá, a pouze ze
  mzdových základů v plánu a v `dalsiZamestnanci`. Bez zadání v nákladu firmy chybí.
  - **accident.code** · Sazbu vybírá nejpodrobnější skupina přílohy, do které kód OKEČ patří. Protektorování pneumatik
    uvádí příloha pod kódem 24.12, v klasifikaci má 25.12. Model používá 25.12.
  - **accident.hazardous** · Sazbu 10,5 ‰ pro práci s výbušninami, jedy nebo ve výškách z kódu neodvodíme. Pojišťovna ji
    některým kódům přiřazuje paušálně, příloha je však nejmenuje. Zadejte ji přímo.
  - **accident.cap** · Základ nesnižuje roční strop podle § 15a zákona č. 589/1992 Sb. Vyhláška přebírá jen
    postup, kterým se základ určuje. Stejně to uvádějí obě pojišťovny
    ([otázka 45](otazky.md#45-roční-maximum-a-úrazové-pojištění--12-vyhlášky-č-1251993-sb)).
  - **accident.rounding** · Zaokrouhlení vyhláška neupravuje. Pojistné zaokrouhlujeme na celé koruny nahoru.
  - **accident.due** · Splatnost připadající na víkend nebo svátek neposouváme ([otázka 22](otazky.md#22-splatnost-úrazového-pojištění-o-víkendu)).
  - Pojištění se řídí měsíci. Čtvrtletí, ve kterém firma zaměstnávala jen část doby, se počítá celé.
  - Zvýšení o 10 % za každý započatý měsíc prodlení nepočítáme. Odměna za samotný výkon funkce do základu nepatří
    a plán ji nepočítá. Organizační složky státu pojištěné nejsou. Zaplacení a správnost výpočtu musí na žádost
    pojišťovny prokázat zaměstnavatel (§ 12 odst. 7 vyhlášky), to model neřeší.
- Firma je běžná česká s.r.o. s přímými účastmi bez cenného papíru. Přípustnost rozdělení zisku
  a způsob vypořádání zlomků dokládá uživatel. U neuvedených příjemců známe jen společnou hrubou částku.
  Účetní konsolidaci a kruhové účasti nepokrýváme.
- **holding.domestic** · Příjemce dokládá právní formu, daňový režim, skutečné vlastnictví příjmu
  a další podmínky § 19 ZDP včetně počátku nepřetržité držby. Kontrolujeme výši účasti a výročí.
  Při zaúčtování více výnosů zadejte stejný způsob zahrnutí všech výnosů. Přímé náklady a případnou
  nižší režii k osvobozeným podílům doložte v úhrnu. Do dalších úprav už převody nezadávejte.
- **holding.gross** · U nesplněné držby rozlišujeme dodatečně sraženou daň a daň nesenou plátcem.
  Pro § 38s počítáme jednu původně nezdaněnou částku v celých Kč. Splatnost předpokládá běžný rok
  bez přiznání během období. Sankce a případnou náhradu od příjemce nepočítáme. Odmítne-li jednatel podíl vyplatit
  nebo je podíl podřízený, daň se srazí až při výplatě (§ 38d odst. 2). Tyto případy model nezná a počítá s koncem
  třetího měsíce.
- **trust.origin** · Příjemce, původ, hodnotu v Kč a čerpání ze zdrojů dokládá správce.
  Dokládá také statut, podmínky plnění a společné jednání při souběhu rolí. Vedle vazby rodič a dítě
  přijímáme potvrzení vztahů podle § 10 odst. 3 písm. c) bodů 1 a 2 a pořízení pro případ smrti
  podle § 4a písm. b). U ostatního původu zůstává daň otevřená. Vlastní daň českého fondu vychází
  z doložených výnosů, nákladů a zadaných úprav. Disponibilní zisk se dokládá samostatně.
- **holding.foreign** · Zahraniční článek je v evidenci bez výpočtu jeho místních daní.
  Uživatel dokládá klasifikaci fondu, rezidenci, skutečného příjemce, rozhodný kurz, smluvní režim,
  srážku a výsledek posouzení osvobození. Obsah smluv a místní právo států neověřujeme.
  U zdanitelných podílů bez souvisejících výdajů předpokládáme prostý zápočet v samostatném základu,
  pro každý stát jedinou sazbu. Používáme potvrzené částky v celých Kč a platbu i zúčtování v témže roce.
  Srážku v zahraničí vykazujeme zvlášť od zbývající české daně. Čistý výsledek po všech zahraničních daních
  a činnost zahraniční stálé provozovny vyžadují další posouzení.

<a name="mzda-a-dividenda-jednočlenné-sro"></a>

## Mzda a dividenda v jednočlenné společnosti

Srážka se týká jedné výplaty podílu, který není představován cenným papírem. Podle § 36 odst. 2 písm. b) a odst. 3 model
zaokrouhlí základ a poté daň na celé koruny dolů. Výjimku pro cenné papíry ani souběh více podílů neřeší.
Zálohu na podíl a doplatek zákon zdaňuje každý zvlášť (§ 38d odst. 1), zálohy na podíl model nepočítá. Nepočítá ani
úroky a rozdíly cen, které zákon za podíl na zisku považuje (§ 22 odst. 1 písm. g) bod 3).
[Příklad portálu POHODA](../validation/priklady/pohoda-srazka-podil.json) pro společníka A ponechává základ v haléřích, srážka přesto vyjde shodně.

Srovnává se stejný zisk před mzdou společníka. V dividendové variantě firma zdaní zisk po zaokrouhlení na tisíce a
vyplatí zvolenou část zisku českému rezidentovi. Ve mzdové variantě odečte od původního zisku hrubé mzdy a včas
zaplacené pojistné zaměstnavatele, zdaní zbytek a ze zisku po dani vyplatí nejvýše zvolenou část jako dividendu. Čistá
částka společníka zahrnuje obě výplaty po příslušných daních a pojistném. [Finanční správa k DPPO](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pravnicke-osoby/obecne-informace)

Model předpokládá účetnictví v Kč se zadanými úpravami základu, bez stropu celý zisk po dani rozdělitelný, jednu výplatu
podílu, jediného zaměstnavatele v běžné sazbě a bez údaje ve vstupu zdravotní pojištění pokryté i bez mzdy. Bez jiného
pokrytí přičte za měsíce bez mzdy pojistné osoby bez zdanitelných příjmů (§ 3b zákona č. 592/1992 Sb.), tedy 3 024 Kč
měsíčně v roce 2026. Hrubá mzda za plný měsíc dosahuje alespoň měsíčního minima. Pojistné se zaokrouhluje každý měsíc. U
sociálního pojištění se vyčerpává společný roční strop u tohoto zaměstnavatele, u zdravotního hradí zaměstnanec třetinu
nahoru a zaměstnavatel zbytek. Poplatník uplatňuje měsíčně jen základní slevu a rodinné údaje vypořádá v roční dani.
Jiné příjmy, mimořádné slevy na pojistném, náklady správy firmy a čas mezi tvorbou a výplatou zisku se nezadávají.

Při [kroku hledání](plany.md#hledání-mzdy) větším než 1 Kč platí výsledek `sro` jen pro vyzkoušené mzdy. Také při
automatické volbě kroku ve srovnání s OSVČ zkontrolujte `krokMzdy`. Kvůli zaokrouhlení základu daně firmy na tisíce dolů
a měsíčního pojistného může optimum ležet několik korun nad minimální mzdou, při zisku 1 000 000 Kč na
22 422 Kč. Zvýhodnění na děti se vyplatí jako bonus už při minimální mzdě, vyšší mzda ho jen spotřebuje na daň.

Srovnání s OSVČ (`tools/legal_form.py`) bez evidence DPH bere stejné příjmy a výdaje v obou formách. [S evidencí DPH](dph.md#porovnání-s-podnikáním)
rozlišuje platby a výnosy. OSVČ počítá jako hlavní činnost po celý rok se zdravotním minimem ve všech měsících, u s.r.o.
odečte od zisku zadané roční náklady na vedení společnosti a rozdělí zisk po dani do zadaných mezí v témže roce.
[Důkaz pořadí obou forem](plany.md#při-kterém-zisku-má-nižší-odvody-osvč) (`company.form`) náklady na vedení společnosti,
mzdu a jiné příjmy společníka vynechává. Ručení,
pozdější výplata podílu a rozdílné důchodové nároky zůstávají mimo srovnání. [ČSSZ – sazby](https://www.cssz.gov.cz/web/cz/vyse-a-sazba) ·
[VZP – výpočet a rozdělení pojistného](https://www.vzp.cz/platci/informace/zamestnavatel/vymerovaci-zaklad-a-vypocet-pojistneho/vypocet-pojistneho)
