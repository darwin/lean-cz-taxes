# Kdo dostane peníze z fondu a z holdingu?

[Propojené scénáře](propojene-scenare.md) sledují také převody mezi českými firmami,
svěřenským fondem a lidmi. Ve všech třech příbězích porovnáváme výplaty smyšlených českých rezidentů
v roce 2026. Příkazy spusťte po `./berne sestav`. [Rozsah a předpoklady](hranice-modelu.md#propojené-roční-plány)

[Svěřenský fond](#kdo-dostane-první-plnění) · [Holding](#kolik-z-holdingu-dostane-hana) ·
[Od dcer k matce](#kolik-může-most-znovu-investovat) ·
[Obojí dohromady](#když-je-podíl-v-holdingu-v-majetku-fondu)

## Kdo dostane první plnění

> Hana založila svěřenský fond. Ona i její dospělý syn Filip mají letos každý dostat 100 000 Kč hrubého.
> Záleží na tom, komu správkyně pošle peníze v září a komu v listopadu?

Hana tu vystupuje dvakrát. Jako zakladatelka vyčlenila do fondu peníze. Jako jedna z obmyšlených má
za podmínek statutu právo na plnění. Proto potřebujeme **jednu Hanu se dvěma rolemi**. Správkyně Petra
jedná na účet fondu. Z této role jí žádná z obou plateb neplyne.

Majetek ve fondu sledujeme odděleně od všech tří osob. Fond je samostatným poplatníkem daně z příjmů
právnických osob. Vycházíme z [§ 1448 občanského zákoníku](../sources/esbirka/sb-2012-89/2026-01-01.md#-1448)
a [§ 17 odst. 1 písm. f) ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-17).
Pro ukázku předpokládáme doložené určení obou obmyšlených, splnění podmínek a obě pořadí přípustná podle
[statutu a pravidel pro obmyšlené](../sources/esbirka/sb-2012-89/2026-01-01.md#-1457).

V [plánu fondu Studium](../examples/scenare/fond.md) má každé plnění vlastní ID. Prohoďte pouze
`studium.plneni.zari.prijemce` a `studium.plneni.listopad.prijemce`. Přepínač `--detail` ukáže zdroje obou plateb.

<!-- overit -->
```bash
./berne porovnej examples/scenare/fond.md --subjekt hana --ucel vyplaty --detail
```

Mezi oběma výplatami se kromě prvního plnění nic dalšího nezmění. Pro daňové účely se nejdřív
čerpá zisk a teprve poté ostatní majetek. Rozhoduje skutečné pořadí samostatných plnění.
[Pravidlo § 21c ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-21c) shrnuje také
[Finanční správa](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pravnicke-osoby/sverensky-fond).

| Plnění | Ze zisku | Z ostatního majetku | Srážka ze zisku | Příjemci po srážce |
| --- | ---: | ---: | ---: | ---: |
| Září | 100 000 Kč | 0 Kč | 15 000 Kč | 85 000 Kč |
| Listopad | 20 000 Kč | 80 000 Kč | 3 000 Kč | 97 000 Kč |
| Celkem | 120 000 Kč | 80 000 Kč | 18 000 Kč | 182 000 Kč |

Ze zisku počítáme u obou příjemců s 15% srážkou podle
[§ 8 odst. 1 písm. i)](../sources/esbirka/sb-1992-586/2026-08-01.md#-8) a
[§ 36 odst. 2 písm. a) ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-36).
U zbývajících 80 000 Kč předpokládáme osvobození bezúplatného příjmu. Peníze prokazatelně vyčlenila
Hana za života. Pro Hanu jde o její vlastní původní majetek, pro Filipa o majetek vyčleněný matkou.
Obě situace řeší [§ 10 odst. 3 písm. c) bod 3 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-10).

**Když dostane první plnění Filip, Hana si polepší o 12 000 Kč.** Dostane 97 000 Kč a Filip 85 000 Kč.
Při opačném pořadí jsou částky obráceně. V obou variantách zbude ve fondu 420 000 Kč z vyčleněných peněz
a žádný z uvedeného zisku. Kdybychom sledovali pouze součet za oba příjemce, změnu bychom přehlédli.

**Co když peníze přidal někdo další?** Zkuste vynechat `studium.majetek.vklad.vyclenil`. Pokud chybí doklad
o tom, z čího majetku pochází posledních 80 000 Kč, stále umíme ukázat srážku ze zisku.
Posouzení zbývající části a konečný příjem po všech daních zůstanou otevřené. Samotné příbuzenství
se zakladatelkou nestačí k určení původu peněz.

## Kolik z holdingu dostane Hana

> Dvě dceřiné společnosti rozdělí celkem 800 000 Kč. Hana je jedinou společnicí mateřské společnosti
> Most a má také přímý podíl v Ateliéru. Co dostane, když Most letos nic nevyplatí?

Tento příklad začíná samostatně. Všechny tři firmy jsou české s.r.o. V Ateliéru má Hana 20 % kapitálu,
ale podle společenské smlouvy jí patří 30 % rozdělovaného zisku. Rozlišujeme proto dvě procenta.
[Rozdělení zisku mezi společníky upravuje § 161 ZOK](https://www.zakonyprolidi.cz/cs/2012-90#p161).

V [plánu holdingu](../examples/scenare/holding.md) se podívejte na `ucast.most.podilNaKapitalu`
a `ucast.most.podilNaZisku` v Ateliéru. Nejprve porovnejte Hanu, potom vyberte celou skupinu firem.

<!-- overit -->
```bash
./berne porovnej examples/scenare/holding.md --subjekt hana --ucel vyplaty
./berne spocitej examples/scenare/holding.md --subjekt most --subjekt atelier --subjekt dilna --ucel vyplaty
```

U každé společnosti předpokládáme dostatek peněz, doložené zdroje a splnění podmínek
[rozdělení zisku](https://www.zakonyprolidi.cz/cs/2012-90#p34) a
[výplaty](https://www.zakonyprolidi.cz/cs/2012-90#p40). Sledujeme jen tyto výplaty.

| Kdo platí | Komu | Hrubá částka | Kdy se započítá |
| --- | --- | ---: | --- |
| Ateliér | Mostu | 350 000 Kč | V obou variantách |
| Ateliér | Haně | 150 000 Kč | V obou variantách |
| Dílna | Mostu | 300 000 Kč | V obou variantách |
| Most | Haně | 200 000 Kč | Jen ve druhé variantě |

**Hana dostane 127 500 Kč, i když Most nic nevyplatí.** Peníze jí přijdou přímo z Ateliéru.
Když Most samostatně rozdělí 200 000 Kč ze svého staršího zisku, získá dalších 170 000 Kč.

| Varianta | Haně hrubého | Srážky z jejích podílů | Haně čistého | Zbývající starší zisk Mostu |
| --- | ---: | ---: | ---: | ---: |
| Vyplácejí jen dcery | 150 000 Kč | 22 500 Kč | 127 500 Kč | 400 000 Kč |
| Vyplácí také Most | 350 000 Kč | 52 500 Kč | 297 500 Kč | 200 000 Kč |

Mezi třemi společnostmi se v obou případech přesune 650 000 Kč hrubého. V přehledu za všechny tři
firmy tyto platby označíme jako vnitřní. V přehledu za samotný Most půjde o přijaté podíly.
Nová inkasa sama nezvýší jeho zadaný starší zisk dostupný k rozdělení.

<details>
<summary>Jak samostatně ověřit obě srážky z Haniných podílů</summary>

Uložte následující JSON jako `podily.json` a spusťte `model/.lake/build/bin/berne-model sro podily.json`.
Pro běžné podíly české fyzické osoby v české s.r.o. bez cenného papíru vyjdou srážky
22 500 Kč a 30 000 Kč. [Rozsah výpočtu](hranice-modelu.md#mzda-a-dividenda-jednočlenné-sro)

<!-- overit: sro -->
```json
[
  {"rok": 2026, "vyplacenyPodil": 150000},
  {"rok": 2026, "vyplacenyPodil": 200000}
]
```

</details>

## Kolik může Most znovu investovat

> Ateliér a Dílna už ze svého zisku zaplatily daň. Dostane Most celých 650 000 Kč?

**Ano, pokud obě výplaty splní podmínky osvobození.** Každou dceru posoudíme zvlášť.
V souboru `holding.md` znamená `ucast.most.podminkyOsvobozeni = ano` potvrzení všech ostatních podmínek.
Velikost účasti a dobu jejího trvání ověří model. Zkuste řádek s potvrzením odstranit jen u Dílny.
Čisté inkaso Mostu pak zůstane neurčené, Hanin přímý podíl z Ateliéru bude dál známý.
Vyplacený podíl dceři nesníží základ daně podle
[§ 25 odst. 1 písm. e) ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-25).
Při osvobození dcera při výplatě nic nesrazí a Most vyjme příslušný výnos ze svého základu daně.

| Dcera | Podíl Mostu na kapitálu | Podíl Mostu na zisku | Výplata všem | Most obdrží při osvobození |
| --- | ---: | ---: | ---: | ---: |
| Ateliér | 80 % | 70 % | 500 000 Kč | 350 000 Kč |
| Dílna | 100 % | 100 % | 300 000 Kč | 300 000 Kč |

Most může tyto peníze použít na vlastní investici. Pokud by později ze svého rozdělitelného zisku
vyplatil Haně stejných 650 000 Kč, při 15% sazbě by srazil 97 500 Kč a Hana by obdržela 552 500 Kč.
Jde o samostatné rozhodnutí za předpokladu dostatečných zdrojů. V původní ukázce má Most k rozdělení
jen 400 000 Kč staršího zisku. [Srážka podle § 36 odst. 2 písm. b) ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-36)

### Co musí Most doložit

Podle [§ 19 odst. 1 písm. ze) bodu 1, odst. 2 až 4, 6, 9 a 11 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-19)
je u těchto českých s.r.o. rozhodující účast alespoň **10 % na základním kapitálu po 12 nepřetržitých měsíců**.
Most oba podíly drží od ledna 2024. Předpokládáme běžný režim zdanění všech tří firem, dcery mimo
likvidaci a Most jako skutečného vlastníka příjmů, který je přijímá ve svůj prospěch.
Pokud některý předpoklad nelze ověřit, u dotčené výplaty zůstane jistá jen hrubá částka.

Vyzkoušejte dvě změny oproti tomuto zadání.

- **Podíl je dostatečný, chybí čas.** Kdyby Most získal celou Dílnu až 1. ledna 2026, srpnovou výplatu
  by při splnění ostatních podmínek šlo osvobodit už před uplynutím 12 měsíců. Držbu je nutné následně
  dokončit. Pro tuto možnost nastavte `ucast.most.uplatnitPredem = ano`. Pokud Most podmínku nesplní,
  podle § 19 odst. 4 písm. b) nese následky Dílna jako plátce daně. Když daň nesrazí ani dodatečně,
  použije se [§ 38s ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-38s).
- **Podíl je příliš malý.** Kdyby měl Most při rozhodnutí 11. srpna jen 9 % kapitálu Dílny
  a na 10 % se dostal 15. srpna, na výplatu 21. srpna by se toto osvobození nevztahovalo. Podle
  [pokynu GFŘ D-59, s. 18, body 1 a 3](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf#page=18)
  se posuzuje den rozhodnutí o výplatě, případně rozhodný den pro určení oprávněných osob.

Pouhé vložení společnosti mezi provozní firmu a člověka nezaručuje osvobození.
Při posouzení [zneužití práva](../sources/esbirka/sb-2009-280/2026-01-01.md#-8) záleží i na účelu uspořádání.
[Rozsudek NSS 1 Afs 171/2025](https://vyhledavac.nssoud.cz/DokumentOriginal/Index/747510) popisuje případ,
kdy holding přeposílal podíly na zisku původnímu vlastníkovi jako splátky kupní ceny.

### Co se projeví v daňovém přiznání Mostu

Náklady mateřské společnosti související s držbou podílů jsou daňově neuznatelné.
Přímé náklady se řeší zvlášť. U nepřímých se použije 5 % přijatých podílů na zisku, pokud Most
neprokáže nižší skutečnou režii. Těchto 5 % určuje **úpravu základu daně**. Mostu přijdou peníze
v plné výši. Viz [§ 25 odst. 1 písm. zk) ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-25)
a [rozsudek NSS 1 Afs 271/2021, body 31 až 33](https://www.zakonyprolidi.cz/judikat/nsscr/1-afs-271-2021-90).

Předpokládejme, že účetní výsledek Mostu před daní 850 000 Kč už obsahuje oba výnosy i režii.
Přímé náklady nemá, nižší režii nedokládá a žádné další úpravy ani odpočty neuplatňuje.
Po odečtení osvobozených 650 000 Kč a přičtení 32 500 Kč režie zbude základ 232 500 Kč.
Po [zaokrouhlení a zdanění 21 %](../sources/esbirka/sb-1992-586/2026-08-01.md#-21) vyjde
**48 720 Kč za celý Most**. V poslední variantě ověřte, že má Most oba výnosy už v účetnictví
(`vynosyZahrnuty = ano`). Zkuste přidat `most.prokazanaRezie = 15 000 Kč`.

<!-- overit -->
```bash
./berne spocitej examples/scenare/holding.md --varianta "Včetně účetnictví Mostu" --subjekt most --ucel dppo --striktni
```

<details>
<summary>Jak samostatně ověřit daň Mostu</summary>

Uložte JSON jako `most.json` a spusťte `model/.lake/build/bin/berne-model dppo most.json`.
[Výpočet DPPO](dppo.md#úpravy-účtovaného-výsledku) přebírá osvobození i částky režie jako vstupy.
Ověřte `zaklad` 232 500 Kč, `zaokrouhleno` 232 000 Kč a `dan` 48 720 Kč.

<!-- overit: dppo -->
```json
{
  "druh": "sro", "rezident": true, "od": "2026-01-01", "do": "2026-12-31",
  "vysledek": 850000,
  "polozky": [
    {"id": "atelier", "duvod": "osvobozeno", "castka": 350000},
    {"id": "dilna", "duvod": "osvobozeno", "castka": 300000},
    {"id": "rezieA", "duvod": "souvisejici", "vynos": "atelier", "castka": 17500},
    {"id": "rezieD", "duvod": "souvisejici", "vynos": "dilna", "castka": 15000}
  ]
}
```

</details>

## Když je podíl v holdingu v majetku fondu

Představme si jinou výchozí situaci. Přímý podíl Hany v Ateliéru se nemění. Celý podíl v Mostu
je už od roku 2024 součástí majetku fondu Studium. Práva vykonává Petra na účet fondu.
Ke společnému zadání bychom převzali osoby a fond z prvního příkladu bez obou plnění. Hanu stačí
uvést jednou. U Mostu změníme příjemce podílu, zadání Ateliéru a Dílny zůstane stejné.

[Podíl v majetku fondu](../examples/scenare/fond-a-holding.md) má u Mostu jako příjemce `studium`.
Zkuste si vybrat fond a Hanu současně.

<!-- overit -->
```bash
./berne spocitej examples/scenare/fond-a-holding.md --subjekt studium --subjekt hana --ucel vyplaty
```

Když Most rozdělí 200 000 Kč, přehled je přiřadí fondu v hrubé výši. I svěřenský fond může splnit
daňovou definici mateřské společnosti podle
[§ 19 odst. 3 písm. b) ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-19).
Případné osvobození tohoto příjmu se posuzuje odděleně od budoucích plnění obmyšleným.

**Pokud fond letos nic nevyplatí**, Hana dostane pouze 127 500 Kč z Ateliéru. Filip ani Petra
z uvedených plateb nedostanou nic. Pro výplatu z fondu by bylo potřeba zadat další plnění
a doložit stav zisku fondu k jeho datu. Částku přijatou od Mostu nelze rovnou přičíst k zisku
z minulých let v první ukázce.

V poslední variantě `Před inkasem a po něm` dostane Filip ze dvou plnění čistých 112 000 Kč.
Fond samostatně vykáže daň 23 100 Kč. Uveďte `ceskyFond = ano`, `vynosy`, `naklady` a pro každý
takový souběh `plneni.<id>.ziskPred`. Bez doloženého mezistavu zůstane hrubá částka známá, rozpis
a zůstatky od tohoto plnění budou neznámé. Přijetí podílu, jeho zaúčtování a změnu disponibilního zisku
můžete ověřit odděleně v `prevody`, `fondy` a `zmenaZisku`.

## Dva vkladatelé

V [příkladu vkladů](../examples/scenare/vklady.md) určuje `poradi` první platbu v témže dni.
Příjemce a správce lze omezit přes `platnost.obmysleni.filip.od` nebo `platnost.spravci.spravce.do`
včetně uvedeného dne. U více zdrojů vyplňte u každého `nabytoDne`, `vyclenil`, `zustatek` a
`zpusob` jako `zaZivota`, `proPripadSmrti` nebo `neznamy`. U jediného původního vkladu bez údajů
o nabytí předpokládáme počáteční stav za života.

Částky `cerpani.<id>` rozepisují jen část plnění po spotřebování zisku. Ověřte v `rozpis`
50 000 Kč z prvního zdroje, 30 000 Kč z druhého a 50 000 Kč zbývajícího majetku.
K doloženému vkladateli lze přidat `vztah.<obmyšlený>` s hodnotou `pribuzny` pro podmínky
[§ 10 odst. 3 písm. c) bodu 1](../sources/esbirka/sb-1992-586/2026-08-01.md#-10)
nebo `domacnost` při splnění všech podmínek bodu 2. U pořízení pro případ smrti ověřte
[§ 4a písm. b)](../sources/esbirka/sb-1992-586/2026-08-01.md#-4a).

## Více rozhodnutí a plateb

V [příkladu se změnou účasti](../examples/scenare/ucasti.md) přiřadí `ucast.most` rozhodnému dni
právě platnou účast. V seznamu období jsou obě meze `platnostOd` a `platnostDo` včetně.
`drzbaOd` je doložený počátek nepřetržité držby potřebné účasti. Uveďte procenta s nejvýše dvěma
desetinnými místy nebo zlomek celku `{"citatel":1,"jmenovatel":3}`. Výchozí režim vyžaduje celé Kč
na osobu. Při doloženém `zaokrouhleni = "dolu"` zaokrouhlí plán podíly i souhrn ostatních dolů,
zbytek vykáže u platby a ponechá ho ve firmě.

Pod `rozhodnuti.<id>` zadejte `zaverkaDne`, `rozhodnutoDne`, volitelně `rozhodnyDen`, `zauctovanoDne`
a vlastní úplnou `ucast`. Obě volitelná data jinak odpovídají dni rozhodnutí.
Každá položka `platby.<id>` má `den` a `castka`. U příjemce použijte `vynosyZahrnuty = ne`, pokud mají
být přijaté podíly teprve připočteny k výsledku. Zadejte `ano`, pokud už v něm jsou. Do `dppo.polozky`,
`dppo.majetek` a `dppo.ztraty` patří [ostatní úpravy](dppo.md). Používají je firmy i české fondy.

U tuzemské srážky zkontrolujte `srazkaDne` a `odvodDo` podle
[§ 38d ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-38d). Při `drzbaSplnena = ne` může být
`dodatecneSrazeno` pravda, nepravda nebo chybět. Při nepravdě u už vyplacených 300 000 Kč vychází
`zaklad38s` 352 941 Kč a `danPlatce` 52 941 Kč. Chybějící potvrzení nechá postup otevřený.

### Kontrola v dalším roce

V [tříleté ukázce](../examples/scenare/roky-holdingu.md) vznikne v prosinci 2025 závazek 500 000 Kč.
Most zaúčtuje svůj podíl 400 000 Kč už v prosinci. V lednu 2026 přijme těchto 400 000 Kč
a Hana dostane 85 000 Kč po srážce. Ve [třetím roce](../examples/scenare/holding/2027.md) Dílna
doloží splnění podmínky. Další příjem Mostu tím nevznikne.

`kontrolyDrzby.<platba>.<prijemce>` nese původní `rozhodnyDen`, `drzbaOd`, `podilNaKapitalu` a `hrube`.
Pro jednoduchou výplatu použijte ID `podil` s rokem, například `podil2026`. Řada doplní původní hodnoty
z otevřené kontroly a ověří jejich shodu. Pro samostatný rok je vypište všechny. Výsledek se řídí
`drzbaSplnena` a při porušení také `dodatecneSrazeno`. Bez odpovědi kontrola zůstane otevřená.

## Zahraniční převody

V [ukázce tří zemí](../examples/scenare/zahranici.md) má `zahranicniSubjekt` povinnou `rezidence`, `forma`
a `role`. Role `matka` přijímá samostatně zadanou platbu české firmy, `dcera` a `fond` platí české
protistraně. Pro zahraniční fond vyžadujeme posouzení `klasifikace = "podilNaZisku"`.
Pokud chybí, zůstane vidět samostatný tuzemský převod a známá srážka, neúplná volba se nezařadí do pořadí.

Každá `platby.<id>` určuje českou `protistrana`, `skutecnyPrijemce`, `den`, `statZdroje`, `mena`, `kurz`
v Kč za jednotku a v této měně `castka` i `srazka`. Při zlomku koruny potvrďte `castkaKc` či `srazkaKc`.
Doložte `smlouva` a `sazbaSmlouvy`, pro firmy též `osvobozeno`. Údaje z ukázky jsou smyšlené. Není-li platba zahraniční
matce osvobozená, porovnáme srážku se zákonem i smlouvou. Částku nižší než podle obou sazeb nebo vyšší než podle smlouvy
necháme k ověření. Most dostane 80 000 Kč po zahraniční srážce. Z hrubých 100 000 Kč určí českou daň v samostatném
základu, po zápočtu 10 000 Kč zbývá 5 000 Kč. Viz [§ 20b](../sources/esbirka/sb-1992-586/2026-08-01.md#-20b) a [§ 38f](../sources/esbirka/sb-1992-586/2026-08-01.md#-38f). U Hany se stejnou cestou jako
[u samostatné DPFO](vstup/prijmy.md#zahraniční-příjmy-a-zápočet) ověří zápočet 2 500 Kč.
