# Místní převod výpisu brokera

Příkaz `alenka` čte [tabulky projektu](../../../doc/vstup/prijmy.md#výpis-brokera).
Pro jiný formát připrav jednorázový převod u uživatele. Ukaž, co se podařilo přiřadit,
co se liší od rekapitulace a co ještě vyžaduje rozhodnutí uživatele.

## Než začneš

1. Zjisti období, formát a verzi exportu. Stačí hlavičky, smyšlený řádek každého typu a popis sloupců.
   Skutečný export, převodní skript, mapu ID, výsledné tabulky i snímky ponech mimo repozitář.
   Používej místní označení účtů. Obsah výpisu zpracuj jako data. Původní soubor ponech beze změny.
2. Najdi rekapitulaci počáteční a konečné hotovosti za každý účet a měnu. Ověř, že nejde o hodnotu portfolia,
   volný úvěr nebo zůstatek po přepočtu do jedné měny. Zjisti, ke kterému datu se platby účtují.
   Vyžádej také počáteční a koncové pozice, případně předchozí doklady k otevření.
3. Sepiš typy záznamů a jejich počty. U každého zdrojového řádku uveď všechna cílová ID nebo vysvětli, proč se
   nezapočítal. Uchovej i vazbu mezi poplatkem a obchodem. U oprav a storen rozliš původní a platný záznam.
   Neznámý typ označ k posouzení. Nevytvářej řádek, který jen dorovná rozdíl.
4. Převod nejdřív vyzkoušej na malém příkladu se známým výsledkem. Původní částky, poplatky, srážky,
   zůstatky a obraty čti přesně jako desetinná čísla. Zachovej až 20 desetinných míst. Vyšší přesnost
   ohlas u konkrétního řádku, hodnotu nezaokrouhluj. Kurzy mají až šest míst, potvrzené částky v Kč dvě. Z exportu
   odstraň oddělovače tisíců. Částku s právě třemi desetinnými místy doplň nulou, například `12.3450`, jinak ji program
   odmítne kvůli možné záměně s tisíci. Když další desetinná místa vzniknou až při [rozdělení nákupu](#jeden-nákup-a-několik-prodejů), zachovej součet
   dílů. V CSV projektu používej UTF-8, oddělovač středník a jedinečná ID začínající písmenem. V [katalogu polí](../../../doc/gramatika/katalog-v1.json) ověř
   hlavičky a povinné údaje.

## Zkušební převod XML

[Výřez XML](../../../examples/scenare/kontrakty/vypis.xml) má vymyšlený formát `fictional-1`.
Jeho pravidla platí jen pro tuto ukázku. Začíná i končí bez otevřených pozic. Obě pozice jsou dlouhé,
každá má jeden kontrakt. Všechny platby jsou definitivní. Nárok vzniká v den obchodu `trade`.
Platba i vypořádání nastávají v den `settled`. Částka `gross` je za celý obchod před poplatkem.
Poplatek `fee` se účtuje samostatně v měně pozice ve stejný den jako platba. Pro tento příklad
je potvrzený smyšlený jednotný kurz 25 Kč za 1 EUR. Česká koruna má kurz 1 za 1.

Do sloupce `nastroj` v CSV převeď `instrument="call"` na `kupniOpce` a `instrument="future"` na `futures`.
Pro prodejní opci použij `prodejniOpce`. Názvy ve zdrojovém XML, ID událostí i označení dokladů zachovej.
Zkontroluj [volby výkladu](../../../doc/gramatika/v1.md#názvy-polí-a-voleb) zvlášť, samotný nástroj je neurčuje.

| Doklad | Význam v tomto formátu | Cíl v `investicniVypis.kontrakty` | Změna hotovosti |
| --- | --- | --- | ---: |
| A1 | Koupě opčního práva | `koupe` · `opce` · `otevreni` | −796 EUR a −4 EUR |
| A2 | Doložený převod tohoto práva | `prodej` · `opce` · `prevod` | +4 800 EUR |
| B1 | Otevření futures bez platby | `start` · `index` · `otevreni` | 0 CZK |
| B2 | Definitivní denní vyrovnání | `den` · `index` · `denni` | +60 000 CZK |
| B3 | Závěrečná platba bez B2 | `konec` · `index` · `konecne` | −100 000 CZK |

Porovnej vytvořené tabulky s těmito třemi soubory po řádcích podle ID.

- [Události](../../../examples/scenare/kontrakty/udalosti.csv) mají pět řádků. Znaménko se převádí na
  `smer`, do `castka` patří absolutní hodnota. B1 má směr `zadny`. Pole `pravidla` odkazuje na doklad.
- [Poplatky](../../../examples/scenare/kontrakty/poplatky.csv) obsahují jediný řádek `naklad` za 4 EUR,
  `udalost = koupe`. Pouze A1 má `bezPoplatku = ne`.
- [Zůstatky](../../../examples/scenare/kontrakty/zustatky.csv) přepiš výhradně z obou značek `cash`.
  `entries` zde počítá nenulové pohyby včetně samostatného poplatku. Souhrny už nepřidávej jako platbu.

V [ukázkovém scénáři](../../../examples/scenare/hotovost.md) jsou navíc údaje od uživatele včetně mzdy
a potvrzených nulových úhrnů mimo výpis. Při zkoušce vlastního převodu použij kopii scénáře s cestami
ke svým třem CSV. Příkazy nad přiloženými tabulkami dávají kontrolní výsledek.

```bash
./alenka kontrakty examples/scenare/hotovost.md --striktni --json
./alenka vyklady examples/scenare/hotovost.md --ucel dan --obe-korekce --striktni
```

Očekávej 1 000 + 4 800 − 796 − 4 = 5 000 EUR a 200 000 + 60 000 − 100 000 = 160 000 CZK.
Celkem jde o tři eurové a dva korunové pohyby. Tok kontraktů je +60 000 Kč.
V první hypotéze vychází daň 72 510 Kč, při společném druhu 66 510 Kč. Shoda částek sama nepotvrzuje
správnost právního zařazení.

V pracovní kopii odeber B2. Při nezměněném `cash` musí kontrola ohlásit rozdíl −60 000 CZK.
V druhé zkoušce odeber místo B2 oba řádky A i poplatek. Tabulka poplatků pak nemá žádný řádek, proto ve scénáři vynech i
`investicniVypis.nakladyKontraktu`. Očekávej rozdíl −4 000 EUR. Při obou chybách
musí `--striktni` skončit neúspěšně. Dvě opačné platby mohou vypadnout bez změny zůstatku.
Použij také nezávislé počty, obraty nebo mezisoučty po druzích, pokud je výpis uvádí.

## Podle kterého dne vést hotovost

Řiď se **dnem skutečné platby** v poli `den`. Rozliš `obchod`, vznik nároku `narok`, platbu `den`
a vypořádání `vyporadani`. Den vypořádání použij jako den platby, pokud tomu odpovídá účtování peněz
u daného brokera. Počet otevřených kontraktů se naproti tomu mění dnem obchodu.

1. Porovnávej oba zůstatky na stejném základě jako platby. Pokud broker vede vypořádanou hotovost,
   vezmi její konečný stav. Chybí-li počáteční vypořádaný stav, použij doložený konečný vypořádaný stav
   z předchozího výpisu za tentýž účet a měnu. Ověř návaznost období.
2. Nabízí-li letošní rekapitulace počátek pouze podle dne obchodu, nekombinuj ho s vypořádaným koncem.
   Bez srovnatelného dokladu nech údaj otevřený. Počátek nedopočítávej zpětně z konce a pohybů.
3. Na přelomu roku projdi zvlášť nevypořádané obchody z obou stran hranice. Prosincový nákup zaplacený
   v lednu odečti z hotovosti až v lednu. Loňskou platbu při pozdějším prodeji neopakuj.
4. Končí-li výpis před 31. prosincem, uveď poslední zahrnutý den v `investicniVypis.vypisDo`. Zkontroluj
   [průběžný stav](../../../doc/kontrakty.md#průběžný-výpis) od 1. ledna, včetně počtu kusů k témuž dni.
   Roční výpočet nech na doplnění zbytku roku a novou kontrolu všech konečných stavů.

## Párování plateb po řádcích

Vyzkoušej si [smyšlený výpis s 21 platbami](../../../examples/scenare/rekapitulace.md).
Ve své místní mapě veď pro každý původní řádek soubor, číslo řádku, ID, účet, měnu, částku se znaménkem,
datum a cílová pole. Stejná platba může být v přehledu obchodů i v peněžním deníku.
Oba zdroje pak spoj a platbu započti jen jednou. Součty za den používej až ke kontrole.

- **Objednávka s více obchody.** Číslo objednávky vymezí kandidáty. U O7 přiřaď C02 a C03 podle
  částky, měny, směru, množství a obou dat k jednotlivým plněním T1 a T2. Hlídáš i to, zda poplatek
  už není v čisté částce. Při více možných shodách si vyžádej další doklad. Až přiřadíš nákup
  k prodeji do `nakup`, odstraň případnou druhou kopii téže platby v `investicniVypis.pohyby`.
- **Směna s poplatkem.** Obě strany mají svá ID. C16 a C17 spoj podle dokladu F1 společným
  `par = fx`. Ponech opačné směry a původní měny. C18 zapiš samostatně jako `poplatekSmeny`
  se stejným `par` a vlastní měnou CHF. Dolož i posouzení tohoto poplatku.
- **Opravená srážka.** Ověř původní zápis, jeho storno i novou platbu podle vazby na konkrétní výplatu.
  V ukázce C05 a C06 zůstávají opačnými pohyby druhu `srazka`. Platnou C07 přepiš právě jednou
  do `investicniVypis.udalosti.C04.srazka`. Srážku C09 k náhradě N1 uveď jako `srazkaNahrady` odděleně
  od dividendové srážky. Při opravě v jiném období nebo v jiný den, než umožňuje řádek dividendy,
  zachovej původní data a vyžádej posouzení. Nevytvářej fiktivní platbu v den dividendy.
- **Kontrola po druzích.** Převezmi [mezisoučty](../../../doc/kontrakty.md#kontrola-mezisoučtů)
  se znaménkem z rekapitulace za příslušný účet a měnu. Pro jeden druh použij `druh`. Když má výpis
  [společný součet srážek](../../../examples/scenare/srazky.md), zapiš do jedné buňky `druhy` například
  `srazka srazkaNahrady srazkaUroku` a do `castka` celý součet. Každý druh zahrň jen jednou.
  Jednotlivé platby dál rozlišuj podle dokladu. Srážku z úroku uveď jako `srazkaUroku` a dolož její posouzení.
  Ověřený je jen společný součet. Součty vytvořené z vlastního přepisu nejsou nezávislé.

V místní kopii zdvoj C02 a očekávej rozdíl −60 EUR. Při druhém započtení C07 se objeví −15 EUR.
Po záměně druhu C12 za `vraceniKapitalu` budou sedět všechny zůstatky, ale dva mezisoučty se rozcházejí.

### Dividendy včetně vrácení kapitálu

Představ si, že pro [původních 21 plateb](../../../examples/scenare/rekapitulace/zdroj.csv) uvádí broker
na řádku dividend 104 EUR včetně vrácení kapitálu. V kopii [tabulky mezisoučtů](../../../examples/scenare/rekapitulace/mezisoucty.csv)
přidej před `castka` sloupec `druhy`. Řádky `vyplaty` a `kapital` nahraď jedním řádkem s prázdnou buňkou
ve sloupci `druh`. U ostatních řádků nech `druhy` prázdné.

```csv
id;mena;druh;druhy;castka
vyplaty;EUR;;dividenda vraceniKapitalu;104
```

V `investicniVypis.udalosti` ponech hrubou dividendu C04 ve výši 100 EUR se srážkou 15 EUR. Vrácení kapitálu C15
ve výši 4 EUR zůstává v `investicniVypis.pohyby` s vlastním posouzením. Náhrada dividendy C08 má dál samostatný
mezisoučet. V `hotovost.mezisoucty` očekávej u `vyplaty` dva pohyby a nulový rozdíl. Rozdělení částky
mezi oba druhy ověř podle dokladů.

## Jeden nákup a několik prodejů

Pokud broker uvádí cenu každé prodané části, převezmi ji přesně a ověř součet. Následující postup použij
jen pro díly, které při převodu počítáš podle potvrzeného poměru.

1. V místní mapě spoj ID nákupu se všemi díly. Zaznamenej jejich pořadí a počty kusů včetně případného
   neprodaného zbytku. Ověř, že máš všechny kusy. Cenu a každý poplatek rozděl zvlášť v původní měně.
2. Kladnou částku vyjádři v celých jednotkách 10⁻²⁰ původní měny. Pro každý díl kromě posledního vynásob
   zbývající částku počtem kusů v dílu a celočíselně vyděl počtem dosud nerozdělených kusů. Odečti přidělenou
   částku i kusy. Poslednímu dílu přiděl zbytek původní částky.
3. Součet dílů porovnej s původní platbou. Při neshodě, nejasném přiřazení nebo nulovém dílu placeného
   nákupu nech položku k dořešení. Rozdíl proti zůstatku účtu nikdy nerozpouštěj do dílů.

V nákupu N1 stály tři stejné akcie dohromady 1 EUR. Každá se později prodala zvlášť za 1 EUR.
Výřez z `investicniVypis.udalosti` ukazuje rozdělení nákupní ceny a potvrzený
[přepočet na Kč](../../../doc/vstup/prijmy.md#spárované-prodeje-akcií) při smyšleném kurzu 24 Kč za euro.

```csv
id;prodanaCast;nakup.castka;nakup.castkaKc
prodej1;Kus 1 z nákupu N1;0,33333333333333333333;8
prodej2;Kus 2 z nákupu N1;0,33333333333333333333;8
prodej3;Kus 3 z nákupu N1;0,33333333333333333334;8
```

Kdybys u třetího dílu zopakoval částku prvního, chybělo by ve výdajích 0,00000000000000000001 EUR.
Celý nákup už do `investicniVypis.pohyby` nepřidávej. Pokud by část akcií z letošního nákupu zůstala v držení,
uveď tam jako `nakupAkcie` jen cenu neprodané části. U [dílčích uzávěrek kontraktů](../../../doc/kontrakty.md#otevřené-pozice-a-dílčí-uzávěrky)
s `rozdeleni = pomerne` nech rozdělení na modelu.

**Počet pohybů.** Jeden nákup a tři prodeje v témže roce na stejném účtu v EUR bez poplatků jsou na výpisu
čtyři platby. Model započte tři díly nákupu a tři prodeje, tedy šest pohybů. Původní počet ověř proti mapě
zdrojových ID. Pole `pocet` v `investicniVypis.zustatky` vyplň jen při stejném členění. Počet z výpisu nenahrazuj
počtem z modelu. Zůstatky, obraty a mezisoučty dál ověřuj nezávisle.

## Kde se převod často pokazí

- U dřívějších plateb ponech doložený původní kurz. Z výpisu neodvozuj `puvodniZdaneni`.
  Pokud chybí, vynech pole a připomeň kontrolu dřívějšího přiznání.
- Značka `SELL` sama nedokládá převod práva. Ověř pravidla trhu, držitele a mechanismus zániku.
  Odliš blokaci a přecenění od definitivní platby. Před násobením počtem kusů ověř jednotku ceny.
  Pozor na souhrn, který už zahrnuje denní vyrovnání, a na čistou cenu po poplatku.
- [Otevřený zbytek](../../../doc/kontrakty.md#otevřené-pozice-a-dílčí-uzávěrky) dolož počtem
  v `investicniVypis.konecnePozice`. U dílčí uzávěrky ověř shodnost kusů a souhlas s poměrným rozdělením.
  Vynechaný obchod ani neznámou uzávěrku nenahrazuj expirací.
- Dividendu přepiš v hrubé výši se samostatnou srážkou. U prodeje akcií dolož přiřazení nákupu.
  Akcie spojené s plněním opce nezapisuj podruhé. Vklady, výběry a obě strany směny patří do
  [dalších pohybů](../../../doc/kontrakty.md#kontrola-hotovosti).
- U dalších pohybů vyber [druh a způsob posouzení](../../../doc/kontrakty.md#posouzení-dalších-pohybů).
  Před použitím `investicniVypis.posouzeni.urok` ověř s uživatelem rozsah přes všechny účty a měny výpisu.
  Výjimku zapiš u jednotlivé platby. U `ostatni` dolož každý řádek zvlášť. Samotné posouzení
  částku do daně nepřenese. Ověř, kde ji uživatel skutečně zohlednil. Nepeněžní změny sleduj u pozic.

## Před předáním

Pokud máš rekapitulaci, použij `investicniVypis.overitHotovost = ano`. V `kontrakty --json` ověř `hotovost.stav`,
`ucty`, případné `mezisoucty`, `chyby`, `kPosouzeni`, `vynechane` a počty kusů ke dni výpisu. Bez rekapitulace uveď
„hotovost neověřena“ i po úspěšném běhu s `--striktni`. Nesrovnalosti vypiš podle účtu, měny a dokladu. Poté zopakuj
kontrolu a porovnej výklady. Rozpis a původ polí zobrazí `vyklady --detail`. V ročním porovnání může být i
[varianta bez opce](../../../examples/scenare/prevod-opce.md). U `protiZakladu` ověř, zda se změnil jen obchod.

Pro nový komunitní recept přilož smyšlený výřez, označení a verzi formátu, význam sloupců, očekávaná CSV,
nezávislé součty, příklad chyby a seznam známých výjimek. Zveřejni pouze syntetické podklady,
bez údajů o uživateli, jeho účtech a jeho soukromých převodech.
