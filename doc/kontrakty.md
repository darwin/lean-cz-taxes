# Kontrola opčních a futures kontraktů

[Dokumentace](README.md) · [Výpis brokera](vstup/prijmy.md#výpis-brokera) ·
[Jak číst porovnání výkladů](vystup.md#jak-číst-porovnání-výkladů)

Výpisem zde rozumíme tabulky projektu. Máte-li export brokera, začněte
[návodem pro místní převod](../skills/alenka-dane/references/vypisy.md).
Na [syntetickém výpisu](../examples/scenare/kontrakty.md) zkontrolujte, které pozice se podařilo
spojit, podle čeho a jaký byl jejich skutečný tok. K této kontrole nepotřebujete vybrat daňový výklad.

<!-- overit -->
```bash
./alenka kontrakty examples/scenare/kontrakty.md --json
./alenka kontrakty examples/scenare/kontrakty.md --striktni
```

V JSON vyberte položku z `varianty` podle roku, názvu a subjektu. V `pozice` najdete ID otevření a uzavření.
`prepocet` ukáže částky v Kč po událostech a poplatcích, `puvod` zdroj včetně řádku a sloupce CSV.
V příkladu přidala opce 100 000 Kč a futures ubral 40 000 Kč. V `celkem` tak najdete 60 000 Kč před daní.

U vynechané pozice hledejte ID a důvod ve `vynechane`. Zbytek má `dilciTok`, úplné `celkem` je `null`. Totéž uvidíte,
když nesouhlasí hotovost nebo chybí posouzení některého pohybu.
Přepínač `--striktni` odmítne vynechanou pozici i nesoulad se zadanými zůstatky.
V [propojeném plánu](propojene-scenare.md) lze vybrat osobu přes `--subjekt ID`.

## Kontrola hotovosti

Zkontrolujte [přepis s nezávislou rekapitulací účtu](../examples/scenare/hotovost.md).
Samotné spárování kontraktů nezachytí vynechanou celou pozici ani chybějící denní vyrovnání futures.

<!-- overit -->
```bash
./alenka kontrakty examples/scenare/hotovost.md --striktni --json
```

V `investicniVypis.zustatky` zadejte [jeden řádek](../examples/scenare/kontrakty/zustatky.csv) za účet a měnu.
Samotné zůstatky a další pohyby lze ověřit i bez obchodů. Uveďte také roční `investicniVypis.metodaKurzu`.
Uveďte i měny bez pohybů. Povinné jsou `id`, `mena`, `pocatek` a `konec`. Zůstatky mohou být záporné.
Pro více účtů přidejte k zůstatkům a platbám `ucet` s místním ID. Výchozí ID je `hlavni`.
U přiřazeného nákupu a poplatku se přebírá účet nadřazené události.

Model přičte k počátku všechny příjmy roku a odečte výdaje podle `den` v původní měně.
Pohyby, zůstatky i hrubé obraty mohou mít až 20 desetinných míst. Model je porovnává přesně.
I rozdíl `0,00000000000000000001` znamená nesoulad. Přesnější údaj model odmítne bez zaokrouhlení.
V příkladu k 1 000 EUR přičte 4 800 EUR, odečte 796 EUR a 4 EUR a porovná výsledek s 5 000 EUR.
Volitelná pole `prijmy`, `vydaje` a `pocet` porovnají hrubé obraty a počet nenulových pohybů.
Dividenda a nenulová srážka jsou dva pohyby. Dvě vynechané platby +100 a −100 ve stejné měně
se v zůstatku ztratí, v obratech a počtu je uvidíte.

Při [rozdělení jednoho nákupu mezi více prodejů](../skills/alenka-dane/references/vypisy.md#jeden-nákup-a-několik-prodejů)
musí součet dílů přesně odpovídat původní platbě. Model počítá každý nenulový díl jako samostatný pohyb.
Pole `pocet` vyplňte jen tehdy, když výpis počítá pohyby stejně.

Další platby uveďte v `investicniVypis.pohyby` s poli `id`, `den`, `mena`, kladná `castka`, `smer` (`prijem`
nebo `vydaj`), `druh` a označení zdroje `doklad`. U vkladu použijte `vklad`, u výběru `vyber`.
Obě strany směny mají druh `smena`, společné ID `par`, různé měny a opačný směr.
Samostatný `poplatekSmeny` může mít totéž `par` i ve třetí měně. Každou platbu zapište právě jednou.
Další pohyby samy do daně nevstupují.
V propojeném plánu s dalšími pohyby zadejte skutečné `tokZVypisu.prijato` a `tokZVypisu.zaplaceno`.

V JSON je výsledek v `hotovost`, v ročním dokladu v `broker.hotovost`. Při dalším zpracování čtěte čísla
přesně, v Pythonu například pomocí `json.loads(text, parse_float=Decimal)` s typem `Decimal` z modulu `decimal`.
Při nesouladu uvidíte rozdíl vypočteného stavu proti výpisu. Opravte podklad před výpočtem daně.
Bez zůstatků hlásí kontrola `neovereno` i s `--striktni`. Příznak `investicniVypis.overitHotovost = ano` jejich zadání
vyžaduje. Zadané zůstatky se kontrolují vždy.

### Posouzení dalších pohybů

Uveďte, kde a jak jste pohyb daňově vyřešili. Pro všechny úroky dané osoby v jednom výpisu stačí
například `investicniVypis.posouzeni.urok = "Zahrnuto v ručním soupisu U"`. Toto posouzení platí i přes více
účtů a měn. Případnou výjimku zapište do sloupce `posouzeni` nebo přímo u položky, třeba
`investicniVypis.pohyby.u2.posouzeni = "Oprava položky U2 v soupisu U"`. Údaj řádku má přednost.
V JSON u pohybu najdete použité posouzení a cestu `zdrojPosouzeni`.

Společně lze posoudit druhy `urok`, `nahradaDividendy`, `srazkaNahrady`, `srazkaUroku`, `srazka`, `poplatek`,
`dphPoplatku`, `poplatekSmeny`, `nakupAkcie`, `kratkyProdej`, `vraceniKapitalu` a `rabat`.
U `ostatni` doložte každý řádek zvlášť. U `vklad`, `vyber` a `smena` posouzení vynechte.
Bez potřebného posouzení lze zkontrolovat zůstatky. V `hotovost.kPosouzeni` uvidíte chybějící údaje.
Roční výpočet i `kontrakty --striktni` počkají na doplnění. Posouzení nemění částky ani daňové zařazení.

### Kontrola mezisoučtů

Ve [smyšlené rekapitulaci](../examples/scenare/rekapitulace.md) lze ověřit 14 mezisoučtů z 21 plateb. Při převodu dodržte [den platby a párování řádků](../skills/alenka-dane/references/vypisy.md#podle-kterého-dne-vést-hotovost).

Z rekapitulace opište dostupné mezisoučty se znaménkem v původní měně. Například u výpisu s
[jedním řádkem pro všechny srážky](../examples/scenare/srazky.md) ponechte dividendy a náhrady dividend zvlášť. Pro srážky z dividend, náhrad a úroků
zadejte do `investicniVypis.mezisoucty` jeden společný údaj. Stejně lze zkontrolovat
[dividendy včetně vrácení kapitálu](../skills/alenka-dane/references/vypisy.md#dividendy-včetně-vrácení-kapitálu).

V [tabulce CSV](../examples/scenare/srazky/mezisoucty.csv) vyplňte na každém řádku buď `druh`, nebo
`druhy` se seznamem odděleným mezerami. Sloupec `ucet` lze vynechat pro účet `hlavni`.

```csv
id;mena;druh;druhy;castka
dividendy;EUR;dividenda;;100
nahrady;EUR;nahradaDividendy;;10
dan;EUR;;srazka srazkaNahrady srazkaUroku;-16,80
```

Tabulku připojte přes `investicniVypis.mezisoucty = csv mezisoucty.csv`. Při ručním zápisu použijte u částky
`investicniVypis.mezisoucty.dan.castka = -16,80` měnu `investicniVypis.mezisoucty.dan.mena = EUR` a seznam
`investicniVypis.mezisoucty.dan.druhy: srazka srazkaNahrady srazkaUroku`. V JSON je `druhy` pole názvů.

Každý druh uveďte za daný účet a měnu nejvýše jednou, včetně společných součtů. Seznam musí mít
aspoň jednu položku. Druh bez pohybů přispěje nulou. Výslovná `castka = 0` vyžaduje nulový součet.

K dalším pohybům se pro tuto kontrolu přiřadí i platby z obchodů. Hrubá dividenda má druh `dividenda`,
její srážka `srazka`, tržba `prodejAkcie`, nákup `nakupAkcie`, platba kontraktu `kontrakt`
a přiřazené poplatky `poplatek`. Do `investicniVypis.pohyby` je znovu nepřidávejte.
V `hotovost.mezisoucty` porovnejte `vypocteno` a `castka`. U společného řádku najdete seznam `druhy`
a celkový `pocet` pohybů včetně storen. Příjmy se přičtou, výdaje se odečtou. Rozdíl v kterémkoli
mezisoučtu zastaví roční výpočet i při shodě zůstatků. Shoda společného součtu neověřuje rozdělení mezi druhy.

## Průběžný výpis

Končí-li výpis před 31. prosincem, uveďte poslední zahrnutý den, například `investicniVypis.vypisDo = 2026-11-30`.
Začátkem období zůstává 1. leden. K uvedenému dni doložte zůstatky, případné mezisoučty i počty
otevřených kusů v `investicniVypis.konecnePozice`. Pozice se řídí dnem obchodu, hotovost dnem platby.
Platby po konci výpisu do těchto podkladů nezařazujte.

Příkaz `kontrakty --striktni` zkontroluje předložené období. V JSON najdete `prubezny = true`,
`vypisDo`, u pozic `zbyvaKVypisu` a za kontrakty jen `dilciTok`. Roční `celkem` zůstane `null`.
Příkaz `vyklady` bez přepínače `--striktni` umí uložit dílčí přehled bez daně i do snímku přes
`snimek vytvor --vyklady`. Roční výpočet a přísné porovnání vyžadují doplnění zbytku roku.

Bez `vypisDo` se předpokládá celý rok. Stejný význam má datum 31. prosince. Před změnou data
doplňte chybějící pohyby a nahraďte průběžnou rekapitulaci i stav otevřených pozic ročními podklady.

## Co připravit z výpisu

Uveďte `investicniVypis.metodaKurzu` a doložte všechny počáteční pozice pomocí `investicniVypis.uplnyPocatek = ano`.
Použijte zkrácený místní CSV bez osobních údajů. V `investicniVypis.kontrakty` může mít každý řádek
[vlastní ID](../examples/scenare/kontrakty/udalosti.csv). Při ručním zápisu odpovídá např.
`investicniVypis.kontrakty.koupe.castka` buňce `castka` v řádku `koupe`. Tak lze opravit i jedinou platbu ve variantě.

| Pole | Co doložit |
| --- | --- |
| `id`, `kontrakt` | Jedinečné ID události a společné ID jedné celé pozice. |
| `nastroj`, `role`, `mnozstvi` | `prodejniOpce`, `kupniOpce` nebo `futures`, `dlouha` nebo `kratka`, kladný počet kontraktů. |
| `obchod`, `narok`, `den`, `vyporadani` | Den obchodu, vzniku nároku, platby a vypořádání ve formátu RRRR-MM-DD. |
| `castka`, `mena`, `kurz`, `jednotek` | Hrubá nezáporná platba za celé množství. Pro Kč použijte CZK, 1, 1. |
| `smer`, `definitivni`, `pravidla` | `prijem`, `vydaj` nebo při nule `zadny`, potvrzení konečnosti pohybu a označení dokladu o mechanismu. |
| `bezPoplatku` | Při `ne` připojte [poplatky](../examples/scenare/kontrakty/poplatky.csv), každý se samostatným ID a odkazem `udalost`. |

`plneni` odvodíte z pravidel konkrétního trhu. Po `otevreni` rozlište skutečný `prevod` koupeného práva,
protisměrné `uzavreni`, doloženou `expirace` s nulou, `uplatneni` držitelem či `prirazeni` vypisovateli.
U posledních dvou uveďte `akcie` a `pocetAkcii`, stejná pole patří k návaznému `prodejAkcii` či původnímu
`nakupAkcii`. U futures odlište `denni` a poslední `konecne` vyrovnání. Nepřičítejte znovu `souhrn`.
`zajisteni`, průběžné přecenění a více částí pod ID `strategie` vyžadují samostatné posouzení.

Poplatky ze samostatného `investicniVypis.nakladyKontraktu` se připojí k řádku jako `nakladyKontraktu.ID`.
Pro každou platbu platí [kontroly kurzu](vstup/prijmy.md#výpis-brokera).
Přehled ukazuje pohyby z těchto kontraktů před českou daní. U osoby ještě potvrďte skutečné pohyby
podle [pravidel toku](rozhodnuti/0024-2026-12-20-tok-brokera.md). Odstraňte odpovídající ruční částky z `dalsiTok`.

## Otevřené pozice a dílčí uzávěrky

V [ukázce otevřených opcí](../examples/scenare/otevrene.md) dokládá samostatná rekapitulace dvě dosud
otevřené kupní opce. V `investicniVypis.konecnePozice` je `id` shodné s hodnotou `kontrakt`. Zadejte
`mnozstvi` k 31. prosinci nebo ke konci [průběžného výpisu](#průběžný-výpis) a označení zdroje `doklad`.
Při ručním zápisu použijte například
`investicniVypis.konecnePozice.rijen.mnozstvi = 2` a `investicniVypis.konecnePozice.rijen.doklad = "Roční stav"`.

<!-- overit -->
```bash
./alenka kontrakty examples/scenare/otevrene.md --striktni
```

Údaj o počtu převezměte z výpisu. Pokud chybí uzávěrka i doložený zůstatek, zůstane kontrakt stranou.
Podle plnění i ve společném druhu se definitivní prémie za vypsané opce započítá už při přijetí.
Ukázka má celkový tok 72 000 Kč a při těchto předpokladech daň 69 960 Kč. Pokus podle roku uzavření
otevřenou část odloží, daň činí 59 160 Kč. U koupeného práva zatím žádná větev neuplatní cenu.
Odloženou platbu najdete ve `vstupy` s důvodem. V další řadě doplňte skutečné vypořádání pod stejným ID.

Z 30 shodných kusů lze například odkoupit 24 a doložit 6 otevřených. Při doloženém poměrném rozdělení
uveďte na otevření `rozdeleni = pomerne`. Každá uzávěrka má svoje ID, skutečné množství, celou platbu
za tuto část a vlastní poplatky. K původní prémii 9 000 EUR při kurzu 25 tak dostanete části
180 000 a 45 000 Kč. Pokud broker přiřazuje jiné ceny, doložte jednotlivé dávky zvlášť.

Pohyby se řadí podle dne obchodu, v jednom dni nejdřív denní platba a pak uzávěrky podle ID.
U futures musí denní platba odpovídat celému množství otevřenému před těmito uzávěrkami.
Při každé uzávěrce se ze zbývající částky oddělí podíl za uzavírané kusy, zaokrouhlený dolů na haléře.
Zbytek zůstává u dalších kusů. To platí i pro každý poplatek při otevření a dřívější denní platby.
Při jiném pořadí nebo při částečném vypořádání akciemi posuďte dávky samostatně.

V JSON uvádí `prubeh` zůstatek po jednotlivých událostech a `zbyvaNaKonciRoku` stav podle obchodů
v daném roce. V `casti` najdete rozdělenou prémii a poplatky. V dokladu označuje `@` za ID platby
příslušnou uzávěrku. Samotné `@` na konci označuje otevřený zbytek. Pole `udalost` zachovává původní ID.

## Porovnání dopadu na daň

<!-- overit -->
```bash
./alenka vyklady examples/scenare/kontrakty.md --ucel dan --obe-korekce --striktni
```

K výpisu doložte ještě `investicniVypis.dalsiZbytkove.prijmy` a `investicniVypis.dalsiZbytkove.vydaje` za ostatní plnění
téhož zbytkového druhu v daném roce. I nulové úhrny potvrďte výslovně. Uveďte i případná
[kryptoaktiva](vstup/ostatni.md). Vynechte `ostatni.derivaty` a `ostatni.skupinyDerivatu`.
Pro výpočet jedné větve slouží např. `volbaVykladu.kontrakty = podlePlneni`.
Uložená volba v porovnání jen označí větev. Na ní závislé hodnoty nelze převzít do EPO.

V terminálu uvidíte výsledky, rozdíly, předpoklady a varování. Přidejte `--detail` pro rozpis událostí,
zdrojů a původu jednotlivých polí. Podrobný doklad zůstává i v JSON, zprávě a snímku.

Do samostatného ročního scénáře můžete přidat i [variantu bez opce](../examples/scenare/prevod-opce.md).
Pokud je právě jedna varianta bez derivátů, výstup ukáže rozdíl každé srovnatelné větve proti ní
ve stejném režimu korekcí. Rozdíl zahrnuje i všechny další změny mezi variantami.
Pro samostatný pohled na obchod vyberte `--varianta Prodej`.

Ve scénáři zapište název z tabulky. [Stálé ID výkladu](gramatika/v1.md#názvy-polí-a-voleb) najdete v dokladu
a můžete ho použít i při zadání. Žádná volba není výchozí. Jde o pracovní
hypotézy k [otevřené otázce 17](otazky/otazka_dpfo_zdaneni_derivatu.md) pro soukromé obchody mimo zaměstnání.
[Rešerše](derivaty.md) rozlišuje oporu jednotlivých kroků, období i výhrady.

V úvodní ukázce uvidíte jen `podlePlneni` a `spolecnyDruh`. Další výklady porovnání nabídne, když pro ně výpis obsahuje
potřebná plnění.

- `podlePlneniSPropadlouPremii` vyžaduje koupenou opci, která vypršela bez uplatnění. `spolecneSPropadlouPremii` k ní
  potřebuje i skutečný převod jiné opce.
- `odkupKRokuPremie` vyžaduje odkup vypsané opce s platbami ve více letech.
- `vRoceUzavreni` vyžaduje pozici bez vypořádání akciemi, která přešla přes konec roku nebo zůstala otevřená.
- `premieUAkcii` platí jen pro [vypořádání akciemi](#vypořádání-akciemi).

| Název | Předpoklad a jeho dopad v syntetickém příkladu |
| --- | --- |
| `podlePlneni` | Převod práva sdílí bod 3 se zdanitelnými převody kryptoaktiv. Ztráta z futures zůstane zvlášť. Základ z těchto obchodů je 100 000 Kč a celková daň 72 510 Kč. |
| `spolecnyDruh` | Kontrolní pokus společně omezí výdaje všech derivátů bez osvobození. Příspěvek je 60 000 Kč a daň 66 510 Kč. |
| `podlePlneniSPropadlouPremii` | V roce expirace koupené opce navíc zkusí výdaj i bez přímého příjmu ve zbytkovém druhu. V prvních dvou větvích je takový výdaj vyřazen před omezením ztráty. |
| `spolecneSPropadlouPremii` | Vedle skutečného převodu jiné opce ukáže dopad společného zdanitelného druhu i se započtením propadlé prémie v roce expirace. Jde o kontrolní pokus. |

U `podlePlneni` a `podlePlneniSPropadlouPremii` patří vznik závazku, protisměrný obchod bez převodu práva a konečná
peněžní plnění do zbytkového druhu. V letech 2020 až 2023 jde o jiný příjem bez zvláštního osvobození. Tento druh má v
letech 2024 a 2025 písmeno q), od roku 2026 r). Uvažované osvobození se kontroluje před odečtením výdajů. Při prémii
40 000 Kč a dalších 10 000 Kč je celý úhrn osvobozený. Při dalších 15 000 Kč se posuzuje všech 55 000 Kč. U bodu 3
naopak nevstupuje převod práva do limitu kryptoaktiv. Ke zdanitelným převodům se přidá až po jejich vlastních testech.

V `pouziteVyklady` dohledáte přiřazení událostí a poplatků do druhů, osvobození, odmítnuté výdaje a oporu.
Řádky `bod 3` zahrnují i přidané převody práv. Řádky `derivaty` uvádějí samostatně počítané druhy po osvobození.
Při neúplném výpisu použijte `kontrakty` pro výčet vynechaných pozic. Daň a doporučení pro celé portfolio
nelze v takové situaci spolehlivě určit.

## Přelom let

Při [převodu koupeného práva](derivaty.md#převod-koupeného-práva) se ve všech větvích cena a přiřazené
poplatky uplatní v roce příjmu z převodu. Nákup za 100 000 Kč v roce 2025 a prodej za 150 000 Kč
v roce 2026 tak přidají k základu druhého roku 50 000 Kč. Platby i jejich kurzy zůstanou v původních letech.

Zapíšete-li stejný obchod jako protisměrné `uzavreni` bez převodu práva, zůstane cena v roce nákupu a k základu druhého
roku přibude celých 150 000 Kč. K roku uzavření ji přiřadí jen `vRoceUzavreni`. Dokud je pozice otevřená, cena koupeného
práva čeká na vypořádání. Po doplnění uzavření proto přepočítejte i rok nákupu. Propadlou prémii uplatní
`podlePlneniSPropadlouPremii` a `spolecneSPropadlouPremii` v roce expirace.

V [řadě let](../examples/scenare/premie.md) zadejte každou událost právě jednou. U jednoho kontraktu
zachovejte ID, u propojené osoby také její ID. V jejím případě převezměte roční plány příkazem `prevezmi`. V každém roce
potvrďte úplnost, metodu kurzu i další zbytkové příjmy. Konkrétní volbu pro `roky` zadejte v každém dotčeném roce znovu
a shodně. Pro porovnání ji můžete vynechat. Výklad, který potřebné plnění najde jen v některém roce, platí pro celou
řadu. V ostatních letech dá stejný výsledek jako `podlePlneni`, u `spolecneSPropadlouPremii` jako `spolecnyDruh`. V
ukázce je uložená volba `podlePlneni`, takže ji porovnání označí v obou letech. Kontrakt vypořádaný v penězích musí mít
všechny platby v letech 2020–2027. Starší platbu ukáže příkaz `kontrakty`, roční výpočet ji odmítne.

Znáte-li původní posouzení prémie, uveďte u otevření opce `puvodniZdaneni` podle skutečného přiznání.
Rozlište `nepodano`, `zdaneno`, `osvobozeno` a `nezahrnuto`. Poslední možnost vyjadřuje doložené nezahrnutí.
Pokud máte jen výpis, pole vynechte. Při přelomu let doklad zachová v `drivejsiPosouzeni` hodnotu `null`
a upozorní na kontrolu dřívějšího přiznání. Samotné částky pro jeden rok i celou řadu závisejí na zvolené
hypotéze. Z výsledku nelze určit, co už bylo přiznáno ani zda je potřeba podat dodatečné přiznání.

<!-- overit -->
```bash
./alenka kontrakty examples/scenare/premie.md --striktni
./alenka roky examples/scenare/premie.md --ucel dan
./alenka porovnej examples/scenare/premie.md --vyklady --ucel dan --obe-korekce --striktni
./alenka zprava examples/scenare/premie.md --vyklady --ucel dan --html
```

Příkaz `vyklady` dává stejné porovnání jako `porovnej --vyklady`. Každý výklad počítá samostatnou řadu
včetně obvyklých ročních přenosů. `historie` ukazuje zdrojové roky jednotlivých událostí.
Roční úhrny, volba a nevyužité výdaje derivátů se nepřenášejí. Jeden výpis nelze zadat podruhé.
Při pozdějším doplnění uzavření vytvořte [nový snímek](podklady.md#snímek-porovnání-výkladů).
Pro porovnání je třeba jeden investor s navazujícími doklady ve všech počítaných letech.

| Předpoklad u vypsané opce | Daň 2025 | Daň 2026 | Celkem |
| --- | ---: | ---: | ---: |
| `podlePlneni` a kontrolní `spolecnyDruh` podle plateb | 71 160 | 59 160 | 130 320 |
| `odkupKRokuPremie` přiřadí odkup k původní prémii | 66 660 | 59 160 | 125 820 |
| `vRoceUzavreni` přiřadí všechna plnění k uzavření | 59 160 | 66 660 | 125 820 |

Tok zůstává +80 000 Kč v roce 2025 a −30 000 Kč v roce 2026. Poslední dvě možnosti jsou modelové pokusy.
V prvním z nich by při již zdaněné celé prémii bylo třeba řešit změnu roku 2025 o 4 500 Kč, ve druhém
o 12 000 Kč a současně vykázání výsledku v roce 2026. Doklad označí potřebu ověřit původní přiznání.
Nerozhoduje o přípustnosti ani lhůtě opravy. U futures porovnejte definitivní denní platby s pokusem
`vRoceUzavreni`. Blokované prostředky do této volby nevstupují.

## Vypořádání akciemi

<!-- overit -->
```bash
./alenka vyklady examples/scenare/prirazeni.md --ucel dan --striktni
```

Při [přiřazení vypsané prodejní opce](../examples/scenare/prirazeni.md) bylo za akcie zaplaceno 200 000 Kč.
Přijatá prémie je 10 000 Kč. Při pozdějším prodeji za 240 000 Kč dává `podlePlneni` cenu 200 000 Kč
a při splnění předpokladů samostatnou osvobozenou prémii. `premieUAkcii` zkusí cenu 190 000 Kč. Daň pak činí
66 660 Kč místo 65 160 Kč. Také `spolecnyDruh` dává 66 660 Kč, ale prémii daní samostatně a cenu akcií
ponechává na 200 000 Kč. Ve všech třech případech přibylo na účtu před daní 50 000 Kč.

| Pozice a plnění | Protipohyb stejné dávky | Modelový pokus `premieUAkcii` |
| --- | --- | --- |
| Koupená kupní opce, `uplatneni` | Volitelný pozdější `prodejAkcii` | Zaplacená prémie zvyšuje cenu pořízení. |
| Vypsaná prodejní opce, `prirazeni` | Volitelný pozdější `prodejAkcii` | Přijatá prémie snižuje cenu pořízení. |
| Koupená prodejní opce, `uplatneni` | Povinný původní `nakupAkcii` | Zaplacená prémie patří do výdajů při prodeji. Hrubá tržba zůstává stejná. |
| Vypsaná kupní opce, `prirazeni` | Povinný původní `nakupAkcii` | Přijatá prémie zvyšuje tržbu ještě před hodnotovým testem. |

V ostatních větvích ponecháme prémii samostatně. U nakoupené opce vypořádané akciemi pak chybí přímý
peněžní příjem z opce, takže samostatný výdaj neuplatníme. U `premieUAkcii` nesmí stejná prémie ani její poplatek
vstoupit znovu do skupiny derivátů. Výdaje za nabytí a převod akcií zůstávají u dané dávky.

Uveďte `akcie` a `pocetAkcii` na obou řádcích dávky. U každého prodeje doložte všechny ostatní prodeje
a potvrďte `investicniVypis.vsechnyProdeje = ano` v roce převodu. Neopakujte prodej mezi `investicniVypis.udalosti` nebo
`ostatni.akcie`. Rozhodné datum nabytí zaknihovaných akcií je den připsání v poli `vyporadani`.
Prodej převzatý z kontraktu prochází [stejnými testy](vstup/ostatni.md#akcie-podle-data-nabytí) spolu
s dalšími akciemi. Dřívější nákup může sloužit k doložení ceny a doby držby i před rokem 2020.

U převodu dříve držených akcií po časovém testu doložte, zda se uplatní výluka pro budoucí převod.
`budouciPrevod = ne` vyžaduje předchozí posouzení. Kladný výsledek nebo chybějící posouzení brání použití
tohoto postupu. Ověřte také vztah k dříve přiznané prémii. Změnu již podaného přiznání řešte samostatně.
Prodej po částech, změny počtu akcií, převod a úhrada kupujícím v různých letech ani náhradní ocenění
k 31. prosinci 2024 nejsou u této vazby pokryté.
