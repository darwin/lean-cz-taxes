# Zaměstnání, podnikání, nájem a kapitál

[Reference JSON](../vstup.md) · [Scénáře](../scenare.md) · [Výsledky](../vystup.md) · [Dokumentace](../README.md)

[Příklad živnosti](../../examples/scenare/osvc.md) ·
[Šablona vedlejší činnosti](../../examples/sablony/vedlejsi.md) · [Kapitál](prijmy.md#kapitálové-příjmy) ·
[Zahraniční příjmy](prijmy.md#zahraniční-příjmy-a-zápočet)

[Zaměstnání a dohody](#zaměstnání-a-dohody) · [Samostatná činnost](#samostatná-činnost)

## Zaměstnání a dohody

Pro roční daň ze mzdy zadejte `zamestnani` v celých Kč. Pro pojistné a měsíční zálohy zvolte měsíční rozpis.
Stejnou mzdu zadejte jen jednou.

V roce 2020 je `zamestnani` hrubý příjem. K němu uveďte `povinnePojistne` z potvrzení zaměstnavatele.
Bez něj model odhadne pojistné z roční částky za jeden pojištěný pracovní poměr. Odchylku může způsobit
zaokrouhlení jednotlivých měsíců, více plátců nebo mzda bez účasti na pojištění. Při měsíčním rozpisu
částku počítá model. Pro pozdější roky pole vynechte.

### Měsíční rozpis mzdy

Běžnou mzdu u jednoho zaměstnavatele za měsíc lze zadat polem `mzdyPoMesicich` místo ročního `zamestnani`.
Každá položka má jedinečný `mesic` (1 až 12), `hrubaMzda`, volitelné měsíční `osobni` a `prohlaseni`
(výchozí `true`). Když ho vynecháte, výpočet mezi předpoklady připomene, že s podpisem počítá. Roční základ zahrne
součet mezd podléhajících běžné záloze. Roční nároky se zadávají u varianty.

Tabulka ukáže měsíční zálohy před slevami i po nich, bonusy a oba součty. Skutečné platby z potvrzení patří
do `platbyDane`. Dvanáct mezd po 30 001 Kč dává při základní slevě zálohy 23 340 Kč a roční daň 23 160 Kč.

V roce 2020 je při nepodepsaném prohlášení hranicí pro srážku mzda 3 000 Kč a DPP 10 000 Kč včetně.
U pojištěné DPČ s odměnou přesně 3 000 Kč vstoupí do základu srážky i pojistné zaměstnavatele.
V letech 2021 a 2022 je bez prohlášení hranicí pro srážku mzda 3 500 Kč a DPP 10 000 Kč včetně.
Bez prohlášení se v letech 2023 a 2024 daní srážkou mzda do 4 000 Kč včetně a DPP do 10 000 Kč včetně.
U DPČ za 4 000 Kč se už odvádí pojistné. U DPP vzniká účast až při překročení hranice.
V letech 2025 a 2026 se mzda do 4 499 Kč bez prohlášení daní srážkou. Od roku 2027 se mzda do 4 999 Kč daní
samostatnou zálohou. Řádky `mzda 1: druh dane` a `mzda 1: srazka` ukazují druh a částku za leden. Hranice
mzdy a DPP se posuzují odděleně i u stejného plátce.

U mzdy 2 000 Kč a DPP 10 000 Kč bez prohlášení za leden 2026 vychází srážka celkem 1 800 Kč. Částka ze mzdy
mimo roční přiznání je v `castky.danMzdyMimoPriznani`.

Z měsíčních mezd tabulka počítá také pojistné zaměstnance a zaměstnavatele, čistou mzdu a náklad
zaměstnavatele. Pojistné zaměstnavatele uvádí v součtu za rok zvlášť na sociálním a na zdravotním pojištění.
Pojistné zaměstnance vstupuje do součtu odvodů a snižuje částku, která zbude. Do `tok.prijato` proto
patří hrubá mzda.

Dvanáct mezd po 50 000 Kč za rok 2026 dává 42 600 Kč sociálního a 27 000 Kč zdravotního pojistného, po dani
59 160 Kč zbude 471 240 Kč a náklad zaměstnavatele činí 802 800 Kč. Roční údaj `zamestnani` měsíce nezná a
pojistné z něj tabulka nepočítá.

### Více vztahů a DPČ

Pro souběhy, DPČ nebo část měsíce použijte místo všech tří polí `zamestnani`, `mzdyPoMesicich` a `dpp`
[rozpis jedné osoby](../../examples/scenare/prace.md). V příkladu dostane zaměstnanec v lednu 2026
navíc dvě odměny po 6 000 Kč na DPP bez prohlášení. Zdravotní minimum už pokrývá mzda.

| Dvě dohody | Pojistné zaměstnance | Čistá odměna v lednu | Náklady plátců dohod |
| --- | ---: | ---: | ---: |
| U stejného plátce | 1 392 Kč | 8 808 Kč | 16 056 Kč |
| U dvou plátců | 0 Kč | 10 200 Kč | 12 000 Kč |

Za celý rok to vychází obráceně. U stejného plátce pokryje daň sleva na poplatníka. U dvou plátců zůstávají
srážky 1 800 Kč mimo přiznání a zaměstnanci zbude o 408 Kč méně. Volba
[zahrnout srážku](#zahrnutí-srážky-do-přiznání) mění daň, pojistné je v obou volbách stejné.

Následující příklad s DPČ bez sjednané částky uložte jako [přímý JSON](../vstup.md#částky-a-kontrola-vstupu). Spustíte ho třeba příkazem
`model/.lake/build/bin/alenka-model ~/moje-dane/prace.json`. Blok `alenka` v Markdownu hodnotu `"sjednano": null`
nepřijímá.

<!-- overit -->
```json
{
  "rok": 2026,
  "varianty": [{
    "prace": {
      "osoba": 1,
      "vztahy": [
        {"platce": 1, "vztah": 1, "mesic": 2, "do": 14, "druh": "pomer", "sjednano": 30000,
         "prohlaseni": true, "slevy": true, "castka": 15000},
        {"platce": 2, "vztah": 1, "mesic": 2, "od": 15, "druh": "dpc", "sjednano": null,
         "prohlaseni": true, "castka": 5000}
      ],
      "zdravotni": [{"mesic": 2, "presPlatce": 2, "doby": [{"od": 15, "do": 16, "duvod": "nemoc"}]}]
    }
  }]
}
```

- Čísla osoby, plátce a vztahu jsou místní identifikátory. Každý vztah u plátce má jeden záznam
  za měsíc zúčtování, i při nulové odměně. `od` a `do` jsou čísla dnů včetně, výchozí je celý měsíc.
  Při dodatečném příjmu uveďte místo dnů `poSkonceni` s číslem dřívějšího měsíce,
  ve kterém tentýž vztah skončil. U `pomer` a `dpc` je `sjednano` měsíční částka, případně
  `null` pro nesjednaný příjem. U `dpp` pole `sjednano` vynechte.
- U `prace` jsou povinné číselné ID `osoba` a neprázdný seznam `vztahy`. Každý řádek obsahuje
  buď `castka`, nebo neprázdný seznam `slozky`.
- U každého vztahu je `prohlaseni` povinné. U stejného plátce musí mít za daný měsíc stejnou hodnotu.
  U navazujících zaměstnání mohou být prohlášení dvě. Měsíční slevy se ve výchozím stavu neuplatní.
  Pro jejich uplatnění zadejte `slevy = true` a případné `osobni` u jediného vztahu s prohlášením za měsíc.
- Místo hrubé `castka` můžete vypsat `slozky` se členy `druh` a `castka` v celých Kč. Kromě `mzda` a `odmena` vyžadují
  text `doklad` o nároku a ocenění. Vybírejte ze zákonného `odstupne`, náhrady `nemoc` (doplňte zákonný `narok` v Kč),
  zdanitelného `nepenezni`, osvobozených benefitů `zdravi` a `rekreace` a příspěvku `sporeni`. Zadejte celý rok od
  ledna. Benefit pro rodinného příslušníka zadejte u zaměstnance, čerpá jeho limit. V letech 2024 až 2026 platí společný
  limit i pro příspěvek na sport, kulturu a knihy, vzdělávací zařízení a školku, zadejte je proto také jako `rekreace`
  (§ 6 odst. 9 písm. d)). Do `sporeni` patří od roku 2024 i příspěvek na pojištění dlouhodobé péče, limit 50 000 Kč je
  společný (§ 6 odst. 9 písm. m)).
- V `prace.zdravotni` uveďte `mesic` a při doplatku u více plátců vyberte jednoho přes `presPlatce`.
  Pro překážku na jeho straně slouží `prekazkaZamestnavatele`, pro souběh s minimálními zálohami OSVČ celý měsíc
  `osvcMinimum`. Do `doby` patří `nemoc`, `osobniPrekazka`, `stat`, `vyjimka` podle § 3 odst. 8
  nebo `neplaceneVolno`. Poslední důvod počet dnů minima nesnižuje.
- K ověření lze přidat `prace.potvrzeni`, seznam dvojic `platce` a `zaklad` za rok.
  Ruční `pojistne.zakladyZeZamestnani` se musí s úplným rozpisem shodovat.
  Tabulka ukáže rozhodný příjem pro DPP i DPČ v daném roce.
  V JSON obsahuje `prace.vyplaty` měsíční rozpis po plátcích, vztazích a složkách ve vstupním pořadí
  daného měsíce. Do `tok.prijato` zahrňte peněžní plnění před odvody. Skutečně přijatý přeplatek
  sociálního pojištění uveďte jen v `prace.vraceno`. Samotný nárok nezmění, kolik zbude.

### Zdravotní minimum a souběh s OSVČ

U každé položky `mzdyPoMesicich` lze zadat `doplatekZdravotniho`. Je-li potřeba dodržet celé měsíční minimum, zadejte
`"zamestnanec"`, při překážkách na straně zaměstnavatele `"zamestnavatel"`. Při výjimce z minima zadejte
`"zadny"`. **Bez tohoto pole se u `mzdyPoMesicich` doplatek nepočítá.** V rozpisu `prace` jej model
určí ze společného základu, pojištěných dnů a výjimek.

Například `{"mesic":1,"hrubaMzda":15000,"doplatekZdravotniho":"zamestnanec"}` za rok 2025 dá na řádku
`mzda 1: zdravotni zaklad` částku 20 800 Kč. Řádek `mzda 1: doplatek zdravotniho` ukáže 783 Kč. Doplatek je
už zahrnutý v pojistném zaměstnance 1 458 Kč. Zaměstnavatel hradí 1 350 Kč.

Při souběhu s OSVČ model z mezd a dohod odvodí dvě hodnoty.

- `pojistne.zakladyZeZamestnani` je součet sociálních základů po uplatnění stropu u plátců.
  U zkráceného zadání má ruční údaj přednost. U `prace` musí odpovídat rozpisu.
- `pojistne.zdravotniZalohy.zamestnaniSMinimem` zahrne měsíce, kdy pojištěná zaměstnání dohromady
  pokryla všechny dny a součet zdravotních základů včetně doplatku dosáhl minimální mzdy.
  Výslovný seznam měsíců má přednost i u `prace`.

[Předpoklady](../hranice-modelu.md#pojistné-zaměstnance)

### Slevy na sociálním pojistném

Nárok na slevu zadejte do seznamu `prace.slevyPojistneho`. Model posoudí každý měsíc zvlášť. Slevu zaměstnavatele odečte
z jeho nákladu, slevu zaměstnance ze srážky ze mzdy.

| `druh` | Komu a kolik | Platí od | Co doplnit |
| --- | --- | --- | --- |
| `zaZamestnance` | Zaměstnavateli 5 % základu | 1. 2. 2023 | `vztah`, `duvod`, `oznameno` |
| `starobniDuchodce` | Zaměstnanci 6,5 % základu | 1. 1. 2025 | `zadost` |
| `ovoceZelenina` | Zaměstnanci na sezónní DPP 7,1 % základu | 1. 1. 2026 | `vztah` |

Ke každému nároku patří `platce` a datum `od`, případně `do`. Vymezují dobu, po kterou platily podmínky, které model sám
nepozná: věk, péče, studium, výplata důchodu v plné výši nebo podmínky sezónní dohody. U 55. narozenin 10. února tedy
zadejte `od` 10. února, u 21. narozenin 31. prosince naopak `do` 30. prosince. Přerušený nárok rozdělte na dvě položky.
Pobíral-li důchodce důchod až do smrti, zadejte do `do` poslední den toho měsíce, sleva za něj náleží (§ 7d odst. 1).

- `duvod` slevy zaměstnavatele je `vek55`, `diteDo10`, `zavislaOsoba`, `studium`, `rekvalifikace`, `zdravotniPostizeni`
  nebo `vekDo21`.
- `oznameno` je den, kdy ČSSZ dostala oznámení záměru slevu uplatňovat. Slevu za měsíc lze uplatnit jen do splatnosti
  pojistného, obvykle do 20. dne dalšího měsíce. Oznámit ji lze nejdřív měsíc předem a ne dřív,
  než podáte oznámení o nástupu zaměstnance. To model nekontroluje.
- `zadost` je den, kdy důchodce požádal zaměstnavatele a doložil důchod. Sleva náleží nejdřív za měsíc žádosti.
  Po přestávce mezi zaměstnáními u téhož zaměstnavatele je potřeba nová žádost (§ 23g odst. 1), zadejte ji jako další
  nárok.

Pro slevu zaměstnavatele doplňte u všech pracovních poměrů u téhož plátce `hodiny`, například
`{"tydne":20,"odpracovano":84,"vykonPrace":92}`. `odpracovano` zahrnuje i dovolenou a další hodiny s náhradou mzdy, od
roku 2024 také volno, které zaměstnavatel proplatil nad rámec zákona ve výši mzdy nebo průměrného výdělku. Počítá se z
nich hodinový výdělek. `vykonPrace` je doba pro měsíční limit 138 hodin. Patří do ní i všechny doby, které se za výkon
práce považují: dovolená, svátky, nemoc, ošetřování a další překážky v práci. Když ho vynecháte, použije se
`odpracovano`. Změní-li se úvazek během měsíce, zadejte ten, který podmínku 8 až 30 hodin nesplňuje.

> [!IMPORTANT]
> **Hodinový limit slevy zaměstnavatele v roce 2027.** [ČSSZ](https://www.cssz.gov.cz/slevy-na-pojistnem)
> uváděla k 1. lednu 594 Kč. Alenka používá **595 Kč**, protože 1,15 % z průměrné mzdy 51 663 Kč
> zaokrouhluje podle [§ 7a odst. 3 písm. b)](../../sources/esbirka/sb-1992-589/2027-01-01.md#-7a)
> na celé koruny nahoru. Při hodinovém výdělku nad 594 Kč až do 595 Kč včetně může rozdíl rozhodnout
> o slevě za celý měsíc. [Příklad s odlišným výsledkem](../../validation/priklady/cssz-slevy-na-pojistnem.json)

[Důchodce na částečný úvazek](../../examples/scenare/slevy.md) od října do prosince 2026 ukazuje obě slevy:

| Varianta | Sleva zaměstnance | Čistá mzda | Sleva zaměstnavatele | Náklad zaměstnavatele |
| --- | ---: | ---: | ---: | ---: |
| Bez slev | 0 Kč | 60 558 Kč | 0 Kč | 96 336 Kč |
| Sleva zaměstnavatele | 0 Kč | 60 558 Kč | 3 600 Kč | 92 736 Kč |
| Obě slevy | 4 680 Kč | 65 238 Kč | 3 600 Kč | 92 736 Kč |
| Pozdní oznámení | 4 680 Kč | 65 238 Kč | 2 400 Kč | 93 936 Kč |

Sleva zaměstnavatele čistou mzdu nemění. Měsíce, za které sleva nenáleží, vypíše řádek
`slevy na pojistnem: mesice bez slevy` i s důvody. V JSON je najdete v `prace.slevyPojistneho`, pojistné před slevou a
po ní v `prace.vyplaty`.

V [propojeném plánu](../propojene-scenare.md) zadejte `slevyPojistneho` u osoby. `platce` je ID firmy a `vztah` se vynechá. `hodiny` patří do
měsíční mzdy zadané objektem.

[Předpoklady](../hranice-modelu.md#pojistné-zaměstnance) · [Přehled slev na webu ČSSZ](https://www.cssz.gov.cz/slevy-na-pojistnem)

### Riziková práce a příspěvek na spoření

Za některou náročnou práci platí zaměstnavatel víc. Čistá mzda se změní, jen když příspěvky na spoření přesáhnou
osvobozený limit. Jde o dvě oddělená pravidla:

| Práce | Co zaměstnavatel platí | Platí od | Kam zadat |
| --- | --- | --- | --- |
| Zdravotnický záchranář, podnikový hasič | Vyšší sazbu sociálního pojistného, od roku 2026 o 5 procentních bodů | 2023 | `narocnaPrace` |
| Čtvrtá kategorie | Vyšší sazbu sociálního pojistného, v roce 2026 o 3 body, v roce 2027 o 4 body | 2025 | `narocnaPrace` |
| Třetí kategorie kvůli vibracím, chladu, teplu nebo celkové fyzické zátěži | Příspěvek 4 % vyměřovacího základu na penzijní spoření zaměstnance | 2026 | `rizikoveSmeny` a `prispevekNaSporeni` |

Kategorii práce určuje hygienická stanice nebo zaměstnavatel, model ji přebírá. Za měsíc, ve kterém vznikne povinnost
platit příspěvek, se vyšší sazba neplatí (§ 5a odst. 3 zákona č. 589/1992 Sb.).

**Vyšší sazba.** K měsíci v `prace.vztahy` doplňte `narocnaPrace`, například
`{"druh":"kategorie4","hodiny":64,"odpracovano":160}`. `druh` je `kategorie4`, `zachranar` nebo `podnikovyHasic`. Základ
se rozdělí podle podílu `hodiny` na všech odpracovaných hodinách. Dělal-li zaměstnanec celý měsíc jen tuto práci,
hodiny vynechte. V měsíci bez odpracované hodiny, třeba při nemoci, zadejte u obou polí nulu. Použije se poměr
z nejbližšího předchozího měsíce s prací.

**Příspěvek na spoření.** Zaměstnanec musí o příspěvek požádat a v měsíci odpracovat aspoň tři rizikové směny.

- `prace.prispevekNaSporeni` je seznam s `platce`, dnem oznámení `uplatneno` a `produkt`, tedy
  `doplnkovePenzijniSporeni` nebo `penzijniPripojisteni`. Příspěvek náleží nejdřív za měsíc následující po oznámení.
- `rizikoveSmeny` u každého měsíce uvádí `delka` směny v hodinách, případně `rizikove` hodiny a `pocet` stejných směn:
  `[{"pocet":2,"delka":12,"rizikove":7},{"delka":8}]`. Bez `rizikove` byla riziková celá směna.
- Směna se počítá, když riziková práce zabrala víc než polovinu. Každá započatá hodina její délky je osmina směny.
  Desetihodinová směna tedy platí za 1,25 směny.

Peníze dostane penzijní společnost do konce následujícího měsíce, do čisté mzdy proto nepatří. Spolu s dobrovolnými
příspěvky jsou osvobozené do 50 000 Kč ročně, zbytek se zdaní jako mzda v měsíci platby. Dobrovolný příspěvek na stejný
produkt povinnost plní, do složky `sporeni` proto zadejte jen částku nad povinný příspěvek. Přesáhne-li limit příspěvek
zaplacený po skončení práce, doplňte měsíc platby s `poSkonceni` a `castka` 0.

[Práce ve slévárně](../../examples/scenare/rizikova-prace.md) od dubna do června 2026 porovnává obojí. O příspěvek zaměstnanec požádal v dubnu:

| Varianta | Vyšší sazba navíc | Příspěvek na spoření | Náklad zaměstnavatele |
| --- | ---: | ---: | ---: |
| Běžná práce | 0 Kč | 0 Kč | 180 630 Kč |
| Část ve 4. kategorii | 1 601 Kč | 0 Kč | 182 231 Kč |
| S příspěvkem | 540 Kč | 3 600 Kč | 184 770 Kč |
| Dvě směny v květnu | 1 109 Kč | 1 800 Kč | 183 539 Kč |

Rozdělení základu, započtené směny, splatnost a důvody, proč příspěvek nenáleží, uvádí JSON v `prace.vyplaty` jako
`zakladyFirmy` a `prispevekNaSporeni`. Příspěvek za prosinec se platí v lednu a čerpá limit nového roku. V [řadě let](roky.md) se
do `zaProsinec` přenese sám, v samostatném roce ho zadejte.

V [propojeném plánu](../propojene-scenare.md) patří `prispevekNaSporeni` k osobě, `platce` je ID firmy. `narocnaPrace` a `rizikoveSmeny` zadejte
do měsíční mzdy zapsané objektem.

[Předpoklady](../hranice-modelu.md#pojistné-zaměstnance) · [Sazby na webu ČSSZ](https://www.cssz.gov.cz/web/cz/vyse-a-sazba) · [Příspěvek na webu MPSV](https://mpsv.gov.cz/povinne-sporeni-pro-vybrane-rizikove-profese)

### Dohody o provedení práce

Pro zkrácené zadání tuzemských DPP slouží seznam `dpp`. Pro každého plátce a měsíc uveďte jediný záznam, např.
`{"platce":1,"mesic":1,"odmeny":[6000,6000],"prohlaseni":false}`. Číselné označení plátce je syntetické.
U samostatné DPP má `prohlaseni` výchozí hodnotu `false`. Pro podepsané prohlášení lze zadat
měsíční `osobni`. Tabulka ukáže účast na nemocenském pojištění, srážku,
zálohu, bonus, pojistné, čistou odměnu a náklad. Zkrácené zadání `dpp` samo neurčí doplatek do zdravotního minima.
U pojištěné DPP na to upozorní kontrola pro účely `odvody` a `tok`. Pro výpočet minima použijte `prace`.

Příjem bez prohlášení pod rozhodnou částkou se do roku 2026 daní srážkou 15 % zaokrouhlenou dolů, od roku
2027 je samostatným základem pro zálohu zaokrouhlenou nahoru (§ 6 odst. 4 a 18) a řádek `druh dane` uvádí
`samostatna zaloha`. Odměna 10 001 Kč tak dá 1 500 Kč za rok 2026 a 1 501 Kč za rok 2027.

Při souběhu s běžnou měsíční mzdou u téhož plátce zadejte stejné číslo `platce` také u mzdy. DPP od ní
převezme prohlášení. Pokud oba příjmy podléhají běžné záloze, společnou zálohu i případný bonus
najdete v řádku mzdy. Samostatně zdaněné příjmy mají vlastní řádky. Měsíční slevy zadejte u mzdy jen jednou.
Bez čísla u mzdy se předpokládá zaměstnavatel odlišný od plátců DPP. Do roční mzdy zapsané dohody
znovu nezahrnujte.

### Zahrnutí srážky do přiznání

Volba `zahrnoutSrazkuDpp` v běžném přiznání zahrne všechny příjmy podle § 6 odst. 4 z předaných DPP i
měsíčních mezd a započte související daň. Předpokladem volby je úplný seznam všech takových příjmů
rezidenta. Srážku z DPP ani z nízké mzdy již nepřičítejte k zálohám z potvrzení.

Daň z dohod mimo roční přiznání najdete v řádku `DPP: dan mimo rocni DPFO` a ve výstupu
`castky.danDppMimoPriznani`. Je součástí odvodů a snižuje částku, která zbude. Například z hrubé odměny 10 000 Kč při
konečné srážce 1 500 Kč zbude 8 500 Kč. Při zahrnutí dohody do přiznání se daň vypořádá v ročním výpočtu a
mimo něj už nic neodečítáme.
[Finanční správa k souběhu mzdy a dohody u jednoho zaměstnavatele](https://app.fs.gov.cz/dotazy-verejnosti/dotaz/prijem-z-hlavniho-pracovniho-pomeru-a-dpp-u-jednoho-zamestnavatele-3282)

## Samostatná činnost

Do `osvc` rozdělte roční příjmy podle druhu činnosti. Pole `remeslo`, `zivnost`, `najemObchodni` a `jine`
mají při vynechání hodnotu 0 Kč. Přepínač `vydaje` platí pro celou skupinu.

### Výdaje

`skutecneVydaje` určuje daňové výdaje při volbě `skutecne`. Bez něj CLI tuto volbu odmítne, aby opomenutá
částka neznamenala nulové výdaje. Při volbě `pausal` se pole nepoužije a může zůstat pro porovnání variant.
Způsob, který uplatníte v přiznání, už zpětně změnit nejde (§ 7 odst. 7, § 9 odst. 4).

Například `"osvc":{"zivnost":1500000,"vydaje":"skutecne","skutecneVydaje":1000000}` zadává skutečné výdaje.
Příjmy z nájmu podle § 9 mají vlastní skupinu `najem` s poli `prijmy`, `vydaje` a `skutecneVydaje`. U obou
skupin se bez volby používá `"pausal"`. Platby za provoz patří také do
[peněžního toku](platby.md#přiznání-platby-a-peněžní-tok), pokud porovnáváte, kolik zbude.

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
Úhradu těchto pohledávek už do příjmů dalšího roku nezahrnujte. Jen v paušálním režimu ji zadejte, protože
[se počítá do pásma](../otazky/otazka_pausal_stare_faktury.md). Z prodeje zásob, které základ
zvýšily, zahrňte jen částku nad jejich tehdejší cenu (§ 23 odst. 8 písm. b) bod 2).

Přiznání za rok před změnou už bývá podané, úprava pak patří do dodatečného. Podáte-li ho a daň doplatíte nejpozději v
den, kdy máte podat přiznání za rok změny, v prodlení nejste (§ 23 odst. 8). Tuto lhůtu model nehlídá.
[Předpoklady](../hranice-modelu.md#poplatník-a-příjmy)

### Sleva na evidenci tržeb

Příznakem `"osvc":{"zivnost":800000,"prvniEvidenceTrzeb":true}` potvrdíte, že jste v daném roce poprvé zaevidovali
tržbu, kterou musíte evidovat podle zákona č. 180/2026 Sb. Na tržby evidované do roku 2022 podle zákona č. 112/2016 Sb.
se nehledí. Slevu lze uplatnit jen jednou, nejdřív za rok 2027 (§ 35be odst. 2), proto se příznak do dalšího roku
nepřenáší.

Výši počítá model: o kolik 15 % dílčího základu § 7 převyšuje základní slevu na poplatníka, nejvýše však 5 000 Kč.
Kdo má daň z podnikání celou pokrytou základní slevou, nezíská nic, ani když má vedle toho mzdu.

### Spolupráce manželů

Spolupracuje-li výhradně manžel, lze zadat původní činnost do `osvc` a připojit např.
`"spoluprace":{"podilProcent":45,"mesicu":6,"manzel":{}}`. Výstup uvádí každou osobu zvlášť. Plán prodeje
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

Za rok 2020 zadejte zahraniční dividendu do `kapital.ostatni` a pro zápočet použijte `zaklad = "obecny"`.
Od roku 2021 má volba samostatného základu v roční variantě podobu `"samostatnyZaklad":{"zahranicniDividendy":100000}`.
Stejné příjmy se do `kapital` znovu nezadávají. Tuzemskou dividendu s konečnou srážkou vypočítá příkaz
`sro`.

Daň sraženou v zahraničí započte seznam `zapocetZahranicniDane`. Každá položka má `stat`, `zaklad` (`obecny`, výchozí,
nebo `samostatny`), `prijem` po souvisejících výdajích, zaplacenou `dan` a `sazbaSmlouvy`, tedy nejvyšší sazbu v
procentech, kterou smlouva o zamezení dvojímu zdanění státu zdroje dovoluje. Sazbu potvrzuje uživatel, texty smluv model
nenese. Nejde-li u některých výdajů prokázat, zda souvisejí se zahraničním příjmem, odečtěte od něj jejich poměrnou
část. Určí ji podíl zahraničních příjmů na celosvětových, oba údaje před odečtením výdajů (§ 38f odst. 3).

Smlouvy obvykle omezují daň procentem z hrubé částky. Odečítáte-li od zahraničního příjmu výdaje, doplňte proto
v obecném základu `hrubyPrijem`, tedy příjem před nimi. Bez něj se strop počítá z `prijem`. U příjmů podle § 10 k tomu
patří `hrubyPrijem10`.

Součet příjmů za všechny státy v obecném základu smí dosáhnout nejvýše zdanitelných příjmů podle § 7 až 10
před výdaji po rozdělení spolupráce. U samostatného základu platí mez zadaných zahraničních dividend. Příjem
musí být zároveň zahrnut v příslušném základu, například v `kapital.ostatni` nebo v
`samostatnyZaklad.zahranicniDividendy`.

Model počítá prostý zápočet za každý stát zvlášť se stropem podle § 38f odst. 2 a tabulka přidá řádky
`zapocet § 38f` včetně nezapočtené části.

U dividendy 100 000 Kč v samostatném základu vychází česká daň 15 000 Kč. Při smluvní sazbě 15 %
se ze srážky 15 000 Kč započte celá částka a česká daň z dividendy klesne na nulu. Ze srážky
30 000 Kč se započte stejných 15 000 Kč a dalších 15 000 Kč zůstane nezapočteno.
[Doplatek za celý rok](platby.md#zaplacené-zálohy) závisí i na ostatních příjmech a zálohách.
Obě volby základu lze položit vedle sebe jako dvě varianty.
[Předpoklady](../hranice-modelu.md#poplatník-a-příjmy)

### Výpis brokera

Výpisem zde rozumíme přepis do tabulek projektu. Původní XML ani PDF přímo nenačítáme.
Vyzkoušejte si [místní převod na smyšleném XML](../../skills/alenka-dane/references/vypisy.md#zkušební-převod-xml).
[Zkontrolujte zůstatky po měnách](../kontrakty.md#kontrola-hotovosti) ještě před výpočtem daně.

Pro opce a futures použijte [kontrolu kontraktů](../kontrakty.md).

[Ruční zápis](../../examples/scenare/broker.md) a [stejné dividendy z CSV](../../examples/scenare/broker-csv.md)
ukazují roční výpočet jednoho českého rezidenta bez spolupráce za roky 2020–2027.
V [propojeném plánu](../propojene-scenare.md#jak-připojit-soukromý-výpis) stejná pole patří ke konkrétní
osobě. U dividend z výpisu vynechte zkratku `zahranicniDividenda` i příchozí zahraniční převod se zápočtem.
Připravte místní tabulku ve [společném formátu](../../examples/scenare/broker/dividendy.csv).
Nepředávejte celý původní výpis s čísly účtů. Příklady mají smyšlené kurzy i smlouvy.

<!-- overit -->
```bash
./alenka ukaz examples/scenare/broker-csv.md
./alenka spocitej examples/scenare/broker-csv.md --ucel dan --striktni --json
./alenka katalog varianta investicniVypis.udalosti.duben.srazka --json
```

Zvolte `investicniVypis.metodaKurzu` pro celé období (`denni` nebo `jednotny`). Podle [pravidel přepočtu](#částky-po-přepočtu-měny) doložte kurz u
každé platby. Model ověří shodu kurzu téže měny za den nebo rok, sazby nevyhledává. V poli `investicniVypis.udalosti` má
každý řádek stálé ID začínající písmenem. V CSV je to sloupec `id`. Přiřazení
`investicniVypis.udalosti = csv broker/dividendy.csv` používá [stejné cesty jako doklady DPH](../dph.md#doklady-z-csv). V odvozené variantě lze
opravit jen `investicniVypis.udalosti.rijen.srazka = 200`.

Částky v původní měně včetně nákupů, poplatků a srážek zadejte s přesností až na 20 desetinných míst.
Totéž platí pro [zůstatky a hrubé obraty](../kontrakty.md#kontrola-hotovosti). Kurz má nejvýše šest
desetinných míst. Doložené přepočty v Kč uvádějte na haléře.

**Dividendy.** Každou výplatu zadejte jako `druh = dividenda` s těmito údaji.

| Pole | Co doložit |
| --- | --- |
| `den`, `statZdroje` | Den výplaty v daném roce a zahraniční stát velkými písmeny. Sídlo brokera k určení státu nestačí. |
| `mena`, `castka`, `srazka` | Třípísmenný kód, kladnou hrubou dividendu a skutečnou srážku v téže měně, i nulovou. Samotná čistá výplata nestačí. |
| `kurz`, `jednotek` | Kolik Kč stojí daný počet jednotek měny. Pro CZK zadejte obě pole 1. |
| `castkaKc`, `srazkaKc` | Doložený přepočet na haléře. U přesného výsledku jej lze vynechat. Při zlomku haléře potvrďte jeden ze sousedních haléřů. |
| `prostyZapocet`, `sazbaSmlouvy` | Potvrzení `ano` u dividend bez výdajů a smluvní limit v procentech. Odlišné sazby v jednom státě vyžadují zvláštní posouzení. |

Pro všechny způsobilé příjmy podle [§ 8 odst. 8](../../sources/esbirka/sb-1992-586/2026-08-01.md#-8) zvolte společný
`investicniVypis.zaklad`. Výpis předpokládá, že tyto příjmy tvoří jen doložené dividendy. Volba `obecny` vytvoří
`kapital.ostatni`, volba `samostatny` vytvoří `samostatnyZaklad.zahranicniDividendy`. Zápočet se přesune
spolu s dividendami. Za rok 2020 lze zvolit jen `obecny`. Žádné z obou polí ani `zapocetZahranicniDane` současně
nezadávejte, ani v základu varianty.

Sčítají se haléře za stát. Například dvě výplaty po 1 000,60 Kč mají součet 2 001,20 Kč. Příkaz `otazky` ukáže pro
`investicniVypis.potvrzeni.A.prijem` možnosti 2 001 a 2 002 Kč. Obdobně řešte `investicniVypis.potvrzeni.A.dan`.
Potvrzení doplňte se [zdrojem](../podklady.md), třeba `investicniVypis.potvrzeni.A.prijem = 2001 zdroj "Potvrzení A"`. Při změně výplaty
zkontrolujte i zděděné potvrzení. Dokud se rozhodujete, pole potvrzení vynechte a [porovnejte výklady](#částky-po-přepočtu-měny). Každá větev
dosadí stejný příjem do zápočtu i do `kapital.ostatni` nebo `samostatnyZaklad.zahranicniDividendy`. Skutečný tok z
výpisu se tím nemění.

V `ukaz --json` a dokladu z `spocitej --json` najdete u varianty `broker.soucty` s ID plateb,
`broker.prepocet` v Kč a `broker.vstup` pro roční výpočet. Uvedená ID vyhledejte v `puvod` u varianty v `ukaz`
nebo přímo v `broker.puvod` v dokladu. Snímek uchovává hodnoty i otisky souborů.

### Spárované prodeje akcií

Ve [třetí a čtvrté variantě](../../examples/scenare/broker.md) se k dividendám přidávají soukromé akcie.
Při samotném prodeji vynechte `investicniVypis.zaklad` i `investicniVypis.potvrzeni`. Prodej sám nezakládá zápočet.
Vyžaduje přiřazení prodané části ke konkrétnímu nákupu. O pořadí prodaných kusů rozhodujete vy.

1. Zahrňte všechny potřebné prodeje za rok včetně obchodů u jiných brokerů a potvrďte
   `investicniVypis.vsechnyProdeje = ano`. Dejte každému prodeji vlastní ID v `investicniVypis.udalosti`.
   [Tabulka prodejů](../../examples/scenare/broker/prodeje.csv) může být v samostatném CSV.
2. Uveďte `druh = prodejAkcie` a v `prodanaCast` označte nákup i prodané množství.
   Potvrďte `primeNabyti = ano` u přímo nabytých soukromých akcií bez přeměn, dědictví a vazby na opce.
   `prirazeno = ano` potvrzuje párování včetně všech výdajů. Nepřiřazené náklady vyžadují doplnění.
3. Pro převod zadejte `den`, `castka` (tržba před výdaji), `mena`, `kurz`, `jednotek` a `srazka = 0`.
   U zaknihovaných akcií jsou `den` i `nakup.den` dny vypořádání, kdy se akcie odepsaly nebo připsaly na účet. Podle
   nich běží [časový test](ostatni.md#akcie-podle-data-nabytí). Při zahraniční srážce z prodeje tento postup nepoužijte. Nákup má vlastní `nakup.den`,
   `nakup.castka` (cena prodané části), `nakup.mena`, `nakup.kurz` a `nakup.jednotek`.
4. V `poplatky` má každý poplatek své ID a stejné údaje jako nákup. Při načtení přes
   `investicniVypis.poplatky = csv broker/poplatky.csv` odkazuje sloupec `prodej` na ID události
   ([příklad](../../examples/scenare/broker/poplatky.csv)). Bez dalších výdajů potvrďte `bezPoplatku = ano`.
   Poplatek započítejte jen jednou, v ceně nebo samostatně.
5. [Přepočet](#výpis-brokera) proběhne u nákupu, prodeje i každého poplatku zvlášť. Případné potvrzení
   `castkaKc` patří vždy k dané platbě. Pokud jste v dřívějším roce použili jinou metodu, uveďte ji
   v `metodaKurzu` u každé platby tohoto roku. Bez ní se použije metoda roku prodeje.

V dokladu najdete pod `broker.prodeje` ID ve stejném pořadí jako položky
`broker.vstup.ostatni.akcie`. Výpočet použije [pravidla pro akcie](ostatni.md#akcie-podle-data-nabytí)
včetně společného stropu za rok 2025. Pro volbu ocenění dlouhodobých akcií k 31. prosinci 2024 zadejte
`trzniHodnota2024` v Kč. Jinak zůstane pořizovací cena. S výpisem prodejů nekombinujte ruční
`ostatni.akcie` ani souhrny `cp…` včetně zděděných.

### Částky po přepočtu měny

1. Připravte příjmy, související výdaje a zaplacenou daň v Kč. U běžné soukromé investice mimo účetnictví
   zvolte podle [§ 38 odst. 1 a 7 ZDP](../../sources/esbirka/sb-1992-586/2026-08-01.md#-38) kurz pro den vzniku
   položky nebo jednotný kurz. Obě metody v období nekombinujte. V podkladech zachovejte kurz a výsledek přepočtu
   na dvě desetinná místa podle [§ 146 odst. 3 daňového řádu](../../sources/esbirka/sb-2009-280/2026-01-01.md#-146).
2. Za každý stát a každý základ připravte jednu roční položku. Do `prijem` patří příjem po souvisejících výdajích
   (v obecném základu rozdíl řádků 321 a 322 přílohy č. 3). Do `dan` zadejte skutečně zaplacenou daň. Na řádku 323
   se už uplatní smluvní omezení, které model počítá sám podle `sazbaSmlouvy`.
3. Pro jeden výpočet zapište do `prijem`, `dan` i případných `prijem10` a `dan10` potvrzené celé Kč.
   Směr převodu zůstává [otevřený](../otazky/otazka_dpfo_zapocet_koruny.md). Neznámou částku
   označte `?`. Pokud přesný přepočet znáte, můžete už teď zjistit, jak výsledek závisí na zaokrouhlení.

#### Porovnání celých korun

U [výpisu](#výpis-brokera) vynechte nepotvrzené položky `investicniVypis.potvrzeni`. U ručního seznamu
`zapocetZahranicniDane` zadejte pro každou částku buď celé Kč, nebo přesný úhrn v Kč na nejvýše dvě
desetinná místa. Můžete tedy kombinovat `prijem` s `danPresne`. Potvrzené hodnoty zachová každá větev.

| Pole pro porovnání | Co zapsat |
| --- | --- |
| `prijemPresne` místo `prijem` | Roční příjem po výdajích. Uvádíte-li i `vydajePresne`, zadejte příjem **před** jejich odečtením. |
| `vydajePresne` | Související výdaje k `prijemPresne` v obecném základu, nejvýše do výše tohoto příjmu. Smluvní strop se pak počítá z příjmu před nimi, `hrubyPrijem` vynechte. |
| `danPresne` místo `dan` | Skutečně zaplacenou zahraniční daň před smluvním omezením. |

U ručního seznamu zůstává příjem v dílčím základu samostatným vstupem. Zkontrolujte jeho výši pro všechny
větve. `prijem10` a `dan10` zůstávají v celých Kč. Výpis a ruční seznam ke stejným dividendám nespojujte.

Příkaz `vyklady` porovná zaokrouhlení dolů, nahoru a na nejbližší korunu s polovinou nahoru.
Stejný směr použije pro všechny státy a varianty. U výdajů porovná i zaokrouhlení obou úhrnů před odečtením.
Například 5 000,60 Kč po odečtení 50,40 Kč dává 4 950,20 Kč. Matematicky zaokrouhlený rozdíl je
4 950 Kč, zatímco samostatně zaokrouhlené úhrny dají 5 001 − 50 = 4 951 Kč.

V [ukázce](../../examples/scenare/zapocet.md) je příjem 10 000 Kč, daň 1 000,40 Kč a limit 12,25 %.
Zápočet se liší o korunu. Bez mzdy rozdíl v konečné dani pohltí sleva. Postup porovnání a uložení
výsledků popisují [scénáře](../scenare.md#porovnání-výkladů). Pro `spocitej` a EPO nahraďte přesné úhrny
potvrzenými celými částkami a zachovejte zdroj.

### Část příjmu podle § 10

Při souběhu se zahraničním příjmem podle § 10 rozdělte položku obecného základu v rámci daného státu.
Například `{"stat":"A","prijem":500000,"dan":100000,"sazbaSmlouvy":20,"prijem10":100000,"dan10":20000}`
zahrne do ročního zápočtu celou položku.

Pro zálohy zůstane příjem 400 000 Kč a zahraniční daň 80 000 Kč. Obě pole s koncovkou `10` zadejte společně,
i při nulové dani. Bez nich se celý příjem přiřadí do § 7 až 9. CLI zvlášť kontroluje krytí obou částí
příjmy před výdaji. Samostatný základ se pro zálohy vynechá celý.
