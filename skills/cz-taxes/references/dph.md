# Evidence DPH a služby přes hranice

Pravidla a pole popisuje [návod k DPH](../../../doc/dph.md).

## Výpočet

Ověř otazníky příkazem `./alenka otazky CESTA.md --json`. Evidenci zpracuj přímo přes `./alenka dph CESTA.md --json`.
Pro porovnání OSVČ a s.r.o. přidej `--formy`. Při dodatečných polích jako `nakladySro` použij rovnou `dph --formy`.
Příkazy `over`, `ukaz`, `preloz` a `snimek vytvor` přijímají jen samotnou evidenci. Rozlišuj přiznanou daň a skutečné
platby.

## Zápis dokladů

Pro ruční zápis používej [pojmenované doklady](../../../examples/scenare/dph.md) a v odvozené variantě měň jen dotčená pole. Pro [místní CSV](../../../doc/dph.md#doklady-z-csv) ověř ID
dokladů a vazby plateb a odpočtů. Prázdná buňka pole vynechá. Původ zkontroluj přes `./alenka ukaz CESTA.md --json`.

## Služba od zahraniční firmy

Zjisti, zda má dodavatel DIČ z EU, den poskytnutí a den platby, a doplň pole pro [službu ze zahraničí](../../../doc/dph.md#služby-ze-zahraničí). Uživateli
řekni o přihlášce identifikované osoby, přiznání a dani bez odpočtu.

## Prodej zákazníkovi v zahraničí

U prodeje zahraničnímu zákazníkovi zjisti, zda podniká, zda má DIČ jiného státu EU a co přesně kupuje. Podle
[služeb do zahraničí](../../../doc/dph.md#služby-do-zahraničí) doplň `odberatel`, `plneni` a `dic`. U nemovitosti, vstupenky, stravování, přepravy osob a nájmu
vozidla rozhoduje [místo plnění](../../../doc/dph.md#místo-plnění), ne sídlo zákazníka. Přečti `souhrnnaHlaseni` a uživateli řekni lhůtu. U cizí měny se
ptej na kurz a jeho den, sám ho neodhaduj.

## Osvobozená plnění a soukromé užití

Má-li plátce i osvobozené prodeje, například nájem bytů nebo ordinací, zeptej se u každého nákupu, kterým plněním
slouží, a zvol `ucel` podle [návodu](../../../doc/dph.md#krácený-a-poměrný-odpočet). U věcí užívaných i soukromě zjisti podíl a z čeho vychází. Zeptej se na loňský
vypořádací koeficient, sám ho neodhaduj. Uživateli řekni, že prosincové přiznání odpočet srovná.

## Zboží ze zahraničí a do zahraničí

Zjisti, odkud a kam zboží skutečně putovalo a kdo ho vezl, sídlo partnera nestačí. U zboží z EU se zeptej na den
faktury, u dovozu na celní rozhodnutí, u prodeje na DIČ odběratele a doklad o přepravě nebo o výstupu z EU. Bez dokladu
neuváděj `prepravaDolozena` ani `vyvezeno`. Neplátce se zeptej na všechno zboží z EU za letošek a loňsko kvůli limitu.
Zápis popisuje [návod](../../../doc/dph.md#zboží-přes-hranice). `predpoklad` u dokladu uživateli přečti a potvrď.

## Prodej spotřebitelům do EU

Prodává-li uživatel zboží na dálku nebo digitální služby spotřebitelům v EU, zjisti všechny takové prodeje za letošek
i loňsko, stát každého zákazníka a zda už je registrovaný v OSS. Sazbu cizího státu si nech potvrdit, sám ji neodhaduj.
Zápis popisuje [návod](../../../doc/dph.md#prodej-spotřebitelům-do-eu). Přečti `prodejDoEu` a uživateli řekni, kdy limit překročil a do kdy podat přihlášku. Na částky
v `mimoOss` ho upozorni, ty musí vyřídit přímo v cizím státě. Kurz z `chybiKurz` si vyžádej.

## Nákupy před registrací

Kdo se stává plátcem, může odečíst i daň ze zásob a majetku, které už má. Zeptej se na nákupy za posledních dvanáct
měsíců, co z nich ke dni registrace zbývá, a u majetku, kdy začal sloužit. Doplň pole podle
[návodu](../../../doc/dph.md#nákupy-před-registrací). Uživateli řekni, že odpočet uplatní jen v prvním přiznání, a pokud
den registrace volí, porovnej víc možností.

## Osobní automobil

U automobilu v dlouhodobém majetku se zeptej na den nákupu a den, kdy začal sloužit. Limit odpočtu i výjimky popisuje
[návod](../../../doc/dph.md#automobil-s-limitem-odpočtu). U technického zhodnocení zjisti i daň z pořízení.

## Prodej a změna použití majetku

Než uživatel majetek prodá, daruje nebo začne používat pro osvobozená plnění či soukromě, zjisti rok pořízení, odečtenou
daň a dosavadní použití. Porovnej varianty podle [návodu](../../../doc/dph.md#změny-u-majetku), protože prodej bez daně
může vrátit odpočet za několik let najednou. Zda je prodej osvobozený, výpočet neurčí.

U zboží, zásob a drobného majetku, které posloužily jinému účelu nebo chybějí, zjisti cenu bez daně dotčené části.
Zapiš ji podle [návodu](../../../doc/dph.md#zboží-použité-jinak) a čti `vyrovnani` u nákupu a řádek 45.

## Nezaplacené faktury

U každé faktury s odpočtem se zeptej na splatnost a dny úhrad, i částečných. Bez nich výpočet předpokládá včasné
zaplacení a nákup uvede v `bezSplatnosti`. Tento seznam projdi s uživatelem, protože po [lhůtě](../../../doc/dph.md#nezaplacený-nákup) se odpočet vrací. Řekni
mu den ze `zaplatitDo` a kolik daně by jinak vrátil.

Je-li uživatel v insolvenci, exekuci nebo mu dodavatel poslal opravný doklad kvůli nezaplacené faktuře, zapiš opravu k
nákupu podle [návodu](../../../doc/dph.md#když-dodavatel-opraví-svou-daň). Odpočet se snižuje už dnem, kdy se o důvodu
dozvěděl. Částku z `cekaNaDoklad` smí uplatnit až po doručení dalšího opravného dokladu.

U vystavených faktur po splatnosti se zeptej na výzvy, exekuci, insolvenci a na DIČ odběratele. Bez opravy čti
`moznaOprava` u prodeje. Důvod, dny a opravný doklad zapiš podle [návodu](../../../doc/dph.md#nezaplacený-prodej). Vždy
ověř, že nejde o spojenou osobu ani nespolehlivého plátce, protože tyto překážky výpočet nezná.

## Zrušení registrace

Zjisti poslední den plátcovství, zásoby a drobný majetek s cenou bez daně, dlouhodobý majetek z posledních pěti let
a nemovitosti z deseti let a faktury po splatnosti. Zapiš je podle [návodu](../../../doc/dph.md#zrušení-registrace).
Seznam `neuvedeno` projdi s uživatelem, protože tyto nákupy výpočet bere jako spotřebované. Podmínky pro zrušení ani
nové plátcovství v témže roce výpočet neposuzuje.

## Stavební práce a přenesení daňové povinnosti

U stavebních prací, odpadu, kovů, plodin, telefonů, počítačů a prodeje nemovité věci mezi plátci se zeptej, zda je
faktura bez daně s textem „daň odvede zákazník“. Zjisti druh plnění, plátcovství druhé strany v registru a zda ho
odběratel použije pro podnikání, a doplň [podklady](../../../doc/dph.md#přenesení-daňové-povinnosti). O režimu sám nerozhoduj, přečti `preneseni.duvod`. Odběrateli bez
odpočtu řekni, kolik daně a do kdy zaplatí, protože na faktuře není.

## Kontrolní hlášení

U plátce přečti v `dph --json` také `kontrolniHlaseni`. Zjisti, zda je právnická osoba, a doplň `pravnickaOsoba`. Firma
hlásí každý měsíc i při čtvrtletním přiznání. Podle `chybi` se zeptej na `cisloDokladu` a `dic`. Pole `bezDic` zadej,
jen když uživatel potvrdí, že odběratel DIČ nemá nebo ho nesdělil. Uživateli řekni lhůtu hlášení i dny `podatDo` u
každého záznamu v `nasledna`. Pravidla a opravy popisuje [návod](../../../doc/dph.md#kontrolní-hlášení).
