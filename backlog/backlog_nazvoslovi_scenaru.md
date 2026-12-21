# [backlog_nazvoslovi_scenaru] České názvy ve vstupním JSON a gramatice Markdownu

[Backlog](../BACKLOG.md#český-zápis-scénářů) · [Slovník](#slovník) · [Postup](#postup-implementace) ·
[Přejímací zkoušky](#přejímací-zkoušky) · [Otázky k revizi](#otázky-k-revizi)

**Návrh k posouzení.** Výchozí stav `96a4175` z 21. 12. 2026. Ukázky nového zápisu níže popisují cílové chování.
Platný zápis zatím určují [gramatika](../doc/gramatika/v1.md) a [vstupy JSON](../doc/vstup.md).

## Co má uživatel zvládnout

Člověk s výpisem investic dnes v českém scénáři píše `broker.kontrakty`, v tabulce vybírá `call` a pro výpočet
podle plnění musí znát ID `derivatives.contracts.mechanism`. Chceme, aby všechny tři údaje našel v českém
katalogu a mohl je zadat stejně v Markdownu i přímo v JSON. Pokud se vrátí ke staršímu plánu, smí změnit
jedinou položku česky a zbytek souboru ponechat beze změny.

### Stejný údaj ve dvou zápisech

Následující syntetický příklad má jednu dividendu. Slovo `call` tu zvolil uživatel jako ID řádku.
Zůstane stejné i po překladu. Význam kupní opce má jen v poli `nastroj` u kontraktu.

```berne
verze 1
rok 2026
varianta Duben
  zamestnani = 600 000 Kč
  investicniVypis:
    metodaKurzu = jednotny
    zaklad = obecny
    udalosti.call:
      druh = dividenda
      den = 15. 4. 2026
      statZdroje = A
      mena = EUR
      castka = 2 000
      srazka = 300
      kurz = 25
      jednotek = 1
      sazbaSmlouvy = 15 %
      prostyZapocet = ano
```

Tento JSON má přijmout také přímo `berne-model` ze souboru i ze standardního vstupu.

```json
{"rok": 2026, "varianty": [{
  "nazev": "Duben",
  "zamestnani": 600000,
  "investicniVypis": {
    "metodaKurzu": "jednotny",
    "zaklad": "obecny",
    "udalosti": {"call": {
      "druh": "dividenda", "den": "2026-04-15", "statZdroje": "A", "mena": "EUR",
      "castka": 2000, "srazka": 300, "kurz": 25, "jednotek": 1,
      "sazbaSmlouvy": 15, "prostyZapocet": true
    }}
  }
}]}
```

Ve výpisu s kontrakty bude možné zadat `investicniVypis.kontrakty = csv kontrakty.csv` a
`volbaVykladu.kontrakty = podlePlneni`. Ve sloupci `nastroj` se objeví třeba `kupniOpce`.
Uživatel může ponechat volbu otevřenou a příkazem `vyklady` porovnat možnosti jako dnes.

## Rozsah a pravidla zápisu

V [katalogu](../doc/gramatika/katalog-v1.json) je ve výchozí revizi 12 kontextů, 100 skupin a 648 definic
polí se 431 různými názvy. Změna klíčů se týká tří definic ve dvou kontextech. Zkontrolovat je třeba také
hodnoty, 14 druhů CSV, cesty k polím, text nápovědy a [samostatná zadání JSON](../doc/plany.md).
Vedle slov, která se píší ve scénáři, má [EBNF](../doc/gramatika/v1.ebnf) 73 pojmenovaných pravidel.

- Nová jména polí i pojmenované volby budou česky, bez diakritiky, ve stávajícím `camelCase`.
  Popisky, zprávy a návody budou česky s diakritikou. Zachováme zkratky jako `osvc`, `dph`, `dpp`, `id` a `csv`.
- Stávající názvy zůstanou platné bez časového omezení. Nové pole dostane české jméno. Zavedení dalšího
  anglického názvu nebude povinné. Jazyk [příkazu](../doc/rozhodnuti/0032-2026-12-21-berne.md) nic nepřepíná.
- Zůstává `verze 1` včetně souborů bez hlavičky. Nový zápis rozšiřuje přijaté tvary, všechny dosavadní platné
  scénáře musí mít stejný význam, výchozí hodnoty i výsledek. Pro celý strom `pouzij` a `prevezmi` dál platí
  [rozhodnutí 0017](../doc/rozhodnuti/0017-2026-12-15-verze-scenaru.md). Čtení nic nepřepisuje.
- V Markdownu a CSV doporučovat `ano` a `ne`, včetně seznamu `[ne, ne]`. Oba tvary už fungují.
  V přímém JSON i vložených objektech JSON zachovat `true` a `false`. Řetězec `"ano"` zůstane řetězcem.
  Pro `null` zachovat [dosavadní pravidla](../doc/vstup.md#částky-a-kontrola-vstupu) včetně `sjednano`.
- Mimo rozsah jsou nové daňové výpočty, přejmenování funkcí v Pythonu a Leanu, formáty dodavatelů, názvy
  souborů uživatele, kódy měn, formulářů a výměnných formátů. Samostatnou revizi si zaslouží výstupní
  JSON, například `corporateTax`. Tady se nemění schémata dokladů, stálá ID pravidel, výkladů ani jejich revize.

## Slovník

### Vstupní pole a hodnoty

| Kde | Doporučený zápis | Dosavadní zápis | Co vyjadřuje |
| --- | --- | --- | --- |
| Roční varianta, osoba, samostatná kontrola kontraktů | `investicniVypis` | `broker` | Celý výpis včetně hotovosti, dividend, prodejů a kontraktů. |
| Pouze propojená osoba | `tokZVypisu` | `tokBrokera` | Potvrzení `podleVypisu` nebo dvojice skutečných částek `prijato` a `zaplaceno`. |
| `investicniVypis.kontrakty.<id>.nastroj` | `kupniOpce` | `call` | Druh opce. Koupi či vypsání odlišuje `role`. |
| Totéž pole | `prodejniOpce` | `put` | Druh opce bez změny role. |
| Totéž pole | `burzovniTerminovyKontrakt` | `future` | Pouze dosud podporované futures. Rozsah ostatních termínových obchodů se nemění. |
| Samostatný vstup `sro`, pole `krokMzdy` | `automaticky` | `auto` | Automatický výběr kroku při `hledatMzdu`. Zůstává i kladné číslo. |

U `tokZVypisu` zůstává význam [výslovného potvrzení](../doc/rozhodnuti/0024-2026-12-20-tok-brokera.md).
Hodnota `podleVypisu` dál vyžaduje příslušné podklady. Chybějící tok se nedoplní z daně.
Volba `auto` v argumentech příkazové řádky je mimo tuto změnu.

### Volba výkladu

Název pole už určuje otázku. V něm stačí krátká hodnota. Po převodu musí výpočet i doklad odkazovat
na totožnou větev [seskupení](../model/CzViews/Zdp/Dpfo/Derivatives.lean) nebo
[kontraktů](../model/CzViews/Zdp/Dpfo/Contracts.lean).

| Pole pod `volbaVykladu` | Nová hodnota | Stálé ID přijímané i nadále |
| --- | --- | --- |
| `seskupeni` | `spolecne` | `derivatives.grouping.joint` |
| `seskupeni` | `oddelene` | `derivatives.grouping.separate` |
| `kontrakty` | `podlePlneni` | `derivatives.contracts.mechanism` |
| `kontrakty` | `spolecnyDruh` | `derivatives.contracts.portfolio` |
| `kontrakty` | `vcetnePropadlePremie` | `derivatives.contracts.expiry` |
| `kontrakty` | `odkupKRokuPremie` | `derivatives.contracts.premium-year` |
| `kontrakty` | `vRoceUzavreni` | `derivatives.contracts.closure` |
| `kontrakty` | `premieUAkcii` | `derivatives.contracts.price` |
| `kontrakty` | `spolecneSPropadlouPremii` | `derivatives.contracts.all-costs` |

V nápovědě vysvětlit rozdíl mezi připočtením propadlé prémie při třídění podle plnění
a jejím připočtením ve společném druhu. U žádné z devíti možností nezavádět výchozí volbu.
Neznámé ID musí dál skončit chybou. Zachovat omezení jednotlivých větví a exportu do EPO.
ID `foreignCredit.rounding.*` vznikají při porovnání zápočtu. Uživatel je do těchto polí nezadává.

## Co se změní na rozhraní

| Rozhraní | Navržené chování |
| --- | --- |
| Bloky `berne`, CSV a přímý JSON | Přijímat obě podoby na stejných místech včetně uvozovek kolem textových voleb. |
| `katalog` | Obě cesty najdou tutéž definici. V textu ukázat nejdřív českou cestu a volby, dosavadní tvar označit jako další platný zápis. |
| `katalog --json` | Zachovat `cz-tax.pole/1` a stávající položky. Doplnit slovník a u dotazu doporučenou cestu a odpovídající dvojice názvů. |
| `preloz` | Navrhuji vracet vstupní JSON s českými názvy. Pro dosavadní tvar přidat `--puvodni-nazvy` a `--legacy-names`. |
| Text příkazů `ukaz`, `otazky`, `over`, `porovnej` a nápověda | Nové zadání a návrhy oprav ukazovat česky. Při chybě v existujícím souboru ukázat i skutečně zadanou cestu. |
| Strojové výsledky, `ukaz --json`, `--data`, `rozbal`, doklady a snímky | Zachovat dnešní klíče, hodnoty a odkazy mezi vstupem, cestami původu a výsledkem. |

**Dopad na skripty.** Starý vstup bude fungovat. Skript, který přímo vybírá `.varianty[0].broker` z výstupu
`preloz`, by však při změně výchozího výstupu musel přidat `--puvodni-nazvy`. Proto nejdřív dodat a otestovat
obě čtečky a teprve poté změnit export. Stejnou volbu potřebuje uživatel se starším sestavením modelu.
Pokud je nezměněný výstup stávajících skriptů podmínkou, ponechat výchozí export a nabídnout český tvar
volbou `--ceske-nazvy` a `--czech-names`. Vybrat jednu dvojici před implementací. Jazyk exportu neodvozovat
od jazyka příkazu, přítomnosti jediného starého pole ani pořadí společných souborů.

### Jeden slovník pro Python a Lean

Do [katalogu v1](../doc/gramatika/katalog-v1.json) přidat oddíl `nazvoslovi`.
[Python](../tools/scenario_catalog.py) už čte tento soubor, [Lean](../model/CzTax/Variants.lean) ho vkládá
přes `include_str`.
Je součástí [otisku sestavení](../tools/build_model.py). Čtení katalogu musí dál fungovat bez sestaveného modelu.

1. V `pole` uvést dvojici jmen a povolené kontexty. Například `broker` má doporučený název
   `investicniVypis` v kontextech `varianta` a `osoba`. Samostatná kontrola kontraktů použije tutéž dvojici.
2. V `hodnoty` vázat převod na skupinu a pole, například `plneniKontraktu.nastroj`. Pro samostatný
   `sro.krokMzdy` použít oddíl `samostatne` mimo kontexty scénáře. Hodnota `auto` se jinde nemění.
3. V `typy` uvést pro textový katalog názvy `investicniVypis`, `castkaZVypisu`, `udalostVypisu`,
   `nakladVypisu` a `potvrzeniVypisu` pro dnešní `broker`, `castkaBrokera`, `udalostBrokera`,
   `nakladBrokera` a `potvrzeniBrokera`. Typ v katalogu sám o sobě nezavádí nové vstupní pole.
4. Dosavadní `skupiny`, `typy`, `hodnoty`, `vyzaduje`, `vylucuje`, `povinneKdyz` a `neprenasiSe` dál
   popisují vnitřní zápis. Českou podobu odvodit ze slovníku včetně vazeb mezi poli. U plného
   `katalog --json` zachovat rovnost s publikovaným souborem, u výřezu připojit jen potřebné dvojice.
   Opravit i zmínky o příkazu `pending` v popisech. Pro uživatele je to `otazky`.

V Pythonu navrhuji modul `tools/scenario_names.py`, v Leanu `model/CzTax/InputNames.lean`.
Oba si z týchž dat jednou připraví hledání podle kontextu. V Pythonu oddělit samotné načtení slovníku
od příkazu `katalog`, který už závisí na čtečce CSV. V Leanu sdílet načtený katalog s diagnostikou neznámých
klíčů. Chybná vazba nebo nejednoznačná dvojice musí selhat při kontrole projektu.

Uvnitř výpočtu ponechat jediný dosavadní tvar. Převod na něj se smí bezpečně zopakovat bez další změny.
Český export po opětovném načtení musí dát tentýž vnitřní objekt včetně změn proti základu, pořadí seznamů
a přesnosti částek. Neznámá pole předat běžné kontrole. Slovník nebude rozhodovat o přípustnosti obchodu,
výkladu nebo daňové volby.

### Kdy název převést

| Vstup | Okamžik a rozsah převodu |
| --- | --- |
| Markdown | Po rozvinutí skupin a rozpoznání subjektu, před kontrolou CSV, vložením do `Fields.put` a evidencí původu. Stejně pro `odeber`, vnořený objekt JSON a seznamy v povolených polích. |
| CSV | Po rozpoznání tabulky a sloupce. U kontraktů převést hodnotu `nastroj` na řádku, zachovat ID i vazby na poplatky. Čtení příznaků už sdílí `FLAGS`. |
| Přímý roční JSON | Každou položku `varianty` převést samostatně před `expandBase`. Propojené údaje vyhledat přes `subjekty` a `udaje.<id>`. |
| Průzkum | Převést cesty v `volby[].pole` i v `seskupitPodle`, nabídnuté hodnoty podle cílového pole. Teprve pak kontrolovat překryvy, duplicity, shodu investic a zákazy změn. |
| Řada let | Převést vlastní `varianta` i `zmeny` před děděním v Pythonu. V propojeném roce vycházet z jeho vlastních subjektů. Před porovnáním voleb už musí být v obou letech stejné stálé ID. |
| Snímek | Nejdřív ověřit schéma a oba otisky původních dat, teprve potom pracovat s kopií vstupu. Nikdy nezměnit uložený obsah ani nenačítat soubory jmenované uvnitř snímku. |

**Přednost ID.** Subjekt, klíč mapy, název varianty, zdroj, doklad, cesta k souboru i volný text zůstávají
doslovné. Například v `broker.investicniVypis.udalosti.call.castka` je první slovo ID osoby a `call` ID události.
Převést lze jen druhou část. Pod hlavičkou osoby se její ID doplní před převodem. Při zkráceném zápisu
ve variantě jediné osoby má výslovné ID přednost jako dnes. Při shodě jmen lze použít plnou cestu
`investicniVypis.investicniVypis.metodaKurzu`. Žádné z nových slov se nestane globálně vyhrazeným ID.

**Kolize.** V témže objektu JSON odmítnout současné klíče `broker` a `investicniVypis` i při shodě hodnot,
rozdílném obsahu nebo hodnotě `null`. V Markdownu porovnávat úplné cesty v jedné vrstvě. Dva různé listy,
třeba `broker.zaklad` a `investicniVypis.metodaKurzu`, lze kombinovat. Stejný list, rodič s potomkem či
opakované ID v téže vrstvě musí vyvolat dosavadní chybu i přes `pouzij` a CSV. Uvést obě místa, pokud jsou
známá. Dvě tabulky s různými ID smějí dál doplňovat tutéž evidenci.

**Dědění.** Potomek smí změnit i odstranit staré pole novým názvem a naopak. Když základ nastaví
`broker.vsechnyProdeje` a potomek použije `odeber investicniVypis.vsechnyProdeje`, zůstane jediný výpis
bez tohoto příznaku. Při převodu až po sloučení by `null` smazal klíč v jiném objektu a původní příznak
by přežil. Samotné sloučení variant zůstává v Leanu, přenosy mezi roky v [years.py](../tools/years.py).

## Postup implementace

Etapy řadit tak, aby byly staré soubory použitelné po každém commitu. B a C navazují na A. D vyžaduje obě
čtečky, E uzavírá změnu v příkladech a návodech. Ke změně chování přidat její testy v témže commitu.

### A. Zachytit dnešní chování a schválit slovník

1. Projít [otázky k revizi](#otázky-k-revizi). Po přijetí zapsat pravidla kompatibility a volbu výstupu
   do [dalšího číslovaného rozhodnutí](../doc/rozhodnuti/README.md#formát), při výchozí revizi 0036.
   Doplnit [pravidla projektu](../AGENTS.md) o český název pro každé budoucí vstupní pole a pojmenovanou volbu.
2. Do [testů](../tests/README.md) vložit krátké nezávislé vstupy ve starém zápisu, včetně původních řádků CSV.
   Nedopočítávat očekávaný výsledek překladačem, který se právě testuje. Zachovat referenční částky níže.
3. Přidat slovník a [kontroly katalogu](../tests/test_grammar.py). V každém kontextu ověřit jedinečnost
   v obou směrech, existenci cíle, všechny možnosti, jednotky a vazby včetně zděděných polí. Ověřit,
   že omylem vynechaná česká hodnota nebo záměna `call` a `put` test skutečně rozbije.

**Hotovo**, když režimy bez modelu umějí načíst katalog a dosavadní vstupy i jejich chyby projdou beze změny.

### B. Přijmout český JSON přímo v modelu

1. V [ročních variantách](../model/CzTax/Variants.lean) sdílet převod před sloučením v `parseAnnual`
   a `expandedValues`. Druhou cestu používají i `rozbal` a vnitřní kontrola otevřených součtů `brokerPending`.
   Samotný `rozbal` nemá registr osob. V něm rozpoznat jen pole přímo pod variantou a pod
   `udaje.<id>`, zachovat vlastní ID a vynechat věcnou validaci rozpracovaných variant.
2. V [propojeném plánu](../model/CzTax/Linked.lean) použít registr uvnitř `prepareRun` před voláním
   `expandBase`. V [průzkumech](../model/CzTax/Linked/Survey.lean) musí porovnání soukromých investic dostat
   sjednocené objekty i při odlišných názvech u základu a kandidáta.
3. Ošetřit také první čtení `vstup` v [porovnání výkladů](../model/CzTax/Views.lean), vstup
   [kontroly kontraktů](../model/CzTax/Broker.lean) přímo pod kořenem a jednotlivý objekt i dávku
   [příkazu sro](../model/CzTax/Commands.lean). Model musí odmítnout český název v nesprávném kontextu
   stejně jako anglický. Ověřit cestu v chybě i při více neznámých klíčích.
4. Pokrýt [vstupy příkazové řádky](../model/Main.lean) včetně přímých volání bez Pythonu.
   Ponechat stejné výpočetní funkce v `CzLaw`, `CzViews` a `CzFixes`. Uloženou volbu převést na stálé ID
   před hledáním výkladu, porovnáním i záznamem do dokladu.

**Hotovo**, když starý a český přímý JSON dají stejný rozbalený vstup, výsledky a záznam o výkladu.

### C. Sjednotit Markdown, CSV a vstupy nástrojů

1. V [překladači](../tools/scenarios.py) pracovat s úplnou cestou po `scoped_path`, také ve větvi průzkumu.
   Zpracovat jednotlivé příkazy, skupiny, vložené objekty a `odeber`. Pozice pro chyby dál odvozovat
   z původního řádku, ne z délky přeloženého klíče. Původní podobu cesty uchovat odděleně od vnitřní cesty
   pro `Fields.sources`, `Document.model_issue` a výběr přes `--varianta` či `--pripravene`.
2. V [importu](../tools/scenario_csv.py) zachovat prázdnou buňku, `?`, odhad, čísla řádků a sloupců,
   poplatky načtené před rodičem a ochranu před dvojím použitím ID. Roční výpis umožní všech osm tabulek,
   řada let stále jen šest. Sloupce a ID v evidenci DPH zůstanou beze změny.
3. Vstupy z [JSON pro nástroje](../tools/model_cli.py) a [snímky](../tools/snapshots.py) procházejí různými
   čtečkami. Sjednotit dotčené cesty před prvním čtením názvu v Pythonu. Zachovat přesné čtení čísel
   a odmítnout opakované klíče před sestavením slovníku. Prověřit i vnořené varianty nástrojů
   [domácnost](../tools/household.py) a [prodej akcií](../tools/share_lots.py) a vstup pro [odhad](../tools/estimate.py).
4. Ověřit [přenosy](../tools/years.py), [propojené roky](../tools/linked_years.py),
   [spojování pozic](../tools/contracts.py) a [porovnání větví](../tools/contract_years.py).
   Výpis ani volbu nedědit přes hranici roku. Přenášet jen údaje původním postupem podle ID.
   Sjednotit cesty zadané do [citlivosti](../tools/sensitivity.py) a nástrojů, které s nimi dál pracují.
5. Ve snímku dál ukládat vnitřní vstup a vnitřní cesty k podkladům. Při čtení starého snímku nesledovat
   žádné cesty na disk. Při `prevezmi` zachovat původ, potvrzení a omezení typů snímků jako dnes.

**Hotovo**, když lze v potomkovi opravit částku z CSV starého základu českou cestou a chyba i doklad
vedou ke správné buňce nebo opravnému řádku.

### D. Zpřístupnit české názvy uživateli

1. V [katalogu](../tools/scenario_catalog.py) rozlišit pole, ID mapy, index, odkaz na typ a zvláštní
   import podřízené tabulky. Při překlepu nabízet doporučený název. Zachovat hledání oběma názvy.
2. V [příkazech](../tools/scenario_cli.py) oddělit export `preloz` od dat předávaných výpočtu.
   Převádět pouze cílové části kopie vstupu včetně cest v průzkumech. Zachovat `zaklad`, `null`, přesné
   desetinné částky i vynechaná pole. Ověřit výběr odvozené varianty bez rodiče.
3. Volbu výstupu přidat do [slovníku CLI](../tools/cli_names.py) na tentýž parser pro obě jazykové podoby.
   Doplnit [testy shody](../tests/test_aliases.py), nápovědu, doplňování a `just cli-reference`.
   Českou cestu zobrazit v prostém textu i v [terminálu](../tools/scenario_views.py).
4. V [dokladu](../tools/model_cli.py), [propojených výsledcích](../tools/linked.py) a
   [snímcích](../tools/snapshots.py) ověřit vazbu cest na vstup. Změnu popisku ve výpisu pro člověka
   nepromítat do stálých ID nebo do klíče, podle kterého se dohledává původ hodnoty.

**Hotovo**, když lze přes katalog najít český název, vložit jej do scénáře, přeložit a výsledek znovu načíst.

### E. Vydat českou gramatiku a ukázky

1. Přeložit názvy pravidel podle [převodní tabulky](#názvy-pravidel-ebnf). Upravit odkazy mezi pravidly,
   [výklad EBNF](../doc/gramatika/v1.md) a [testy](../tests/test_grammar.py) včetně kořene `document`.
   U doslovných cest pro CSV v řadě popsat oba názvy výpisu. Zkontrolovat šest povolených tabulek
   proti překladači. Změna názvů pravidel sama o sobě nesmí změnit množinu přijímaných příkazů.
2. Sjednotit [návod](../doc/scenare.md), [přímý JSON](../doc/vstup.md), [kontrakty](../doc/kontrakty.md),
   [propojené plány](../doc/propojene-scenare.md), [výklady](../doc/vstup/ostatni.md),
   [samostatné plány](../doc/plany.md), [návod pro agenta](../skills/cz-taxes/SKILL.md) a jeho
   [převod výpisů](../skills/cz-taxes/references/vypisy.md). Popsat rozdíl mezi zadáním a klíči v dokladu.
   Do [přehledu změn](../CHANGELOG.md) napsat postup pro staré skripty včetně přesného příkazu pro export.
3. V [příkladech](../examples/README.md) a šablonách používat české názvy. Ve výchozí revizi je v blocích
   `berne` pod `examples/` 24 přímých přiřazení `true` nebo `false` v 11 souborech. U delších objektů JSON
   zvážit přepis na odsazené skupiny. V CSV je 16 hodnot nástrojů, šest `call`, sedm `put` a tři `future`.
   Zachovat názvy skutečných cest, například `broker/dividendy.csv`, i ID událostí.
4. Přidat test vzorových vstupů před převodem. Rozpoznat staré názvy na příslušných místech zápisu,
   vynechat data uživatele a standardní JSON. Ponechat cílené zkoušky kompatibility, texty historických
   rozhodnutí a [archiv zkoušek](../tests/e2e/README.md). U nových jmen kontrolovat soulad s katalogem.
   Vhodnost českého výrazu musí stále posoudit člověk.

**Hotovo**, když lze podle aktuálních návodů napsat i složitější plán bez znalosti anglických ID a projdou
níže uvedené zkoušky. Po dokončení přenést platná pravidla do dokumentace a rozhodnutí a tuto položku
odstranit podle [pravidel backlogu](../BACKLOG.md#správa-položek).

## Přejímací zkoušky

### Referenční výsledky

Částky níže jsou v Kč. Jde o výsledky místního modelu nad syntetickými vstupy v revizi `96a4175`.
U každé ukázky porovnat původní, český i smíšený zápis. Vedle částek porovnat obsah rozbaleného vstupu,
pořadí a počet variant, výklady, korekce, přenosy a vazby na podklady.

| Případ | Ověřit |
| --- | --- |
| [Duben](#stejný-údaj-ve-dvou-zápisech) | Po dosazení dnešního `broker` se překlad rovná uvedenému JSON se stejnou záměnou. Příjem 50 000, srážka 7 500, daň po bonusu 59 163. ID zůstane `call`. |
| [Ručně](../examples/scenare/broker.md) a [z CSV](../examples/scenare/broker-csv.md) | Totožné zadání a postupně daně 61 164, 61 160, 68 516 a 68 510. Zachovat odkaz na správný řádek a sloupec v každém zdroji. |
| [Investor](../examples/scenare/investor.md) | Tok z výpisu 170 000, 170 000 a 172 500. Oprava říjnové srážky patří pouze třetí variantě. |
| [Hotovost](../examples/scenare/hotovost.md) | Kontrola `souhlasi`, celkem 60 000, daň 72 510, volba `podlePlneni` vede na stejné ID i revizi. |
| [Seskupení](../examples/scenare/vyklady.md) | Společně a odděleně s korekcemi 66 512 a 72 516, bez nich 66 510 a 72 510. |
| [Kontrakty](../examples/scenare/kontrakty.md) | Bez výběru se samostatný překlad zastaví. Porovnání přes `vyklady --ucel dan` vrátí 72 510 a 66 510. |
| [Přiřazení](../examples/scenare/prirazeni.md) | U prodejní opce dostaneme 65 160 podle plnění a 66 660 u obou dalších dostupných větví. |
| [Přelom let](../examples/scenare/premie.md) | Při obou režimech korekcí 16 výsledků. Zvolená větev v letech 2025 a 2026 vykáže 71 160 a 59 160, toky +80 000 a −30 000. |

### Odolnost proti chybám

| Zkouška | Očekávaný výsledek |
| --- | --- |
| `katalog osoba investicniVypis.kontrakty.call.nastroj` a dotaz přes `broker` | Stejný typ, nabídka a zdroj. Zachovat ID `call`. `tokZVypisu` najde pouze `osoba`. |
| Doslovná hodnota, uvozovky, CSV, vložený objekt, zkrácená a plná cesta | Převod závisí na poli. `"put"` v popisku, `zdroj "broker"`, ID `investicniVypis`, jméno kandidáta `spolecne` a původní název souboru zůstanou beze změny. |
| `pouzij`, dvě varianty, `prevezmi` z Markdownu i ze snímku | Přechod mezi jmény oběma směry, změna, vymazání celé skupiny i listu, převzetí bez přístupu k původním CSV. |
| Dvojí název v jednom objektu, dva zápisy jedné hodnoty, rodič s potomkem či opakované ID z CSV | Chyba v obou pořadích i při shodě hodnot. Ověřit cestu a původ. Potomek smí zděděné pole změnit. |
| Chybný název, výklad ve špatném poli, chybějící či nepoužitelná volba | Zachovat chybu a správné místo. Výběr dokončeného potomka funguje i při `?` v nevybraném základu. |
| Příznaky, seznamy a přesnost | Zachovat `?`, `~`, `zdroj`, `potvrzeno`, nulovou částku, vynechaný klíč, `null` a rozdíl 0,00000000000000000001 v měně výpisu. |
| [Výběr výplaty](../examples/scenare/vyplata.md) a průzkum s cestami | Pouhé přejmenování nezmění shodu investic ani vítěze. Skutečná změna zůstane nepřípustná. Dvojici různě psaných stejných cest odmítnout. |
| Volba napříč roky | Stálé ID v prvním a české jméno téhož výkladu ve druhém roce se shodují. Skutečně rozdílné volby u téhož kontraktu běžný výpočet odmítne. |
| Nový a starý snímek, přepočet i poškozený obsah | Při změně pouhého názvu stejný `otiskVstupu`. Otisk zdrojového souboru či místa v dokladu se změnit mohou. Poškozený snímek se odmítne před převodem. |
| Jedno i více zadání `sro` s hledáním mzdy | `automaticky` a `auto` vrátí shodný krok a výsledek. Zkusit i kladné číslo, nulu a neznámou volbu. |
| Nedotčené případy | Shoda běžné OSVČ, mezd, DPPO, DPH včetně CSV, dětí, průzkumu, roku 2020 a odhadu. Ověřit beze změn podklady EPO i dosavadní zákazy exportu. |

Použít [gramatiku](../tests/test_grammar.py), [scénáře](../tests/test_scenarios.py),
[výpisy](../tests/test_broker.py), [výklady](../tests/test_views.py), [propojené plány](../tests/test_linked.py)
a [CLI](../tests/test_cli.py). Společné syntetické podklady dát do `tests/fixtures/`.
Ověřit `just check-docs` a `just check` včetně přehrání starých scénářů. Projít rozdíly v ukázkách
a v generovaném přehledu příkazů. Ověřit také `./berne diagnostika --json` s novým sestavením.

## Otázky k revizi

1. **Srozumitelnost.** Rozliší uživatel podle názvu nástroj, roli a volbu výkladu? Jsou názvy pro obě
   varianty propadlé prémie dostatečně přesné? Které kratší české názvy by zachovaly stejný rozdíl?
2. **Kompatibilita.** Má být český výstup `preloz` výchozí i pro starší soubory? Které existující nástroje
   by vyžadovaly úpravu? Postačí doplnění slovníku v `cz-tax.pole/1` jeho dnešním čtenářům?
3. **Úplnost.** Je některá cesta ke sloučení, výpočtu nebo přenosu, při které se názvy mohou smíchat bez
   převodu? Kde by převod změnil platné ID, zdroj, chybu, uložený doklad nebo výběr varianty?
4. **Náklady.** Lze některou část obou čteček sdílet jednodušeji při zachování samostatného modelu
   a katalogu bez sestavení? Která malá zkouška by odhalila případný rozdíl?

## Názvy pravidel EBNF

Tabulka uvádí jména pravidel v [původním pořadí](../doc/gramatika/v1.ebnf) shora dolů po sloupcích.
Jde o názvy v publikované specifikaci. Uvozovky dál vyznačují to, co se skutečně píše do scénáře.
Zkratku `csv` ponechat. Dvojici odlišných významů slova pole vyjádřit jako cestu k údaji a pole JSON.

| Dokument a příkazy | Pole a hodnoty | Čísla, text a odsazení |
| --- | --- | --- |
| `document` → `dokument` | `csv` → `csv` | `leading` → `prvniSkupina` |
| `version` → `verze` | `field` → `pole` | `triple` → `trojice` |
| `annual` → `rocniScenar` | `key` → `klic` | `percent` → `procenta` |
| `series` → `radaLet` | `assignment` → `prirazeni` | `unsigned` → `nezaporneCeleCislo` |
| `corrections` → `korekce` | `scalar` → `jednaHodnota` | `digit` → `cislice` |
| `fragment` → `podklad` | `inlineList` → `seznamNaRadku` | `letter` → `pismeno` |
| `declaration` → `deklarace` | `missing` → `chybejici` | `bare` → `volnyText` |
| `subject` → `subjekt` | `estimate` → `odhad` | `label` → `popisek` |
| `variant` → `varianta` | `known` → `znamaHodnota` | `word` → `slovo` |
| `survey` → `pruzkum` | `source` → `zdroj` | `title` → `nazev` |
| `period` → `rokRady` | `confirmed` → `potvrzeni` | `path` → `cesta` |
| `yearInput` → `udajRoku` | `value` → `hodnota` | `space` → `mezera` |
| `contractCsv` → `tabulkaVypisu` | `simple` → `jednoduchaHodnota` | `thousandsSpace` → `oddelovacTisicu` |
| `yearGroup` → `skupinaRoku` | `boolean` → `priznak` | `jsonObject` → `objektJson` |
| `timing` → `lhutaNeboMesic` | `list` → `seznam` | `pair` → `dvojice` |
| `take` → `prevzeti` | `items` → `polozky` | `jsonValue` → `hodnotaJson` |
| `statement` → `prikaz` | `item` → `polozka` | `jsonArray` → `poleJson` |
| `include` → `vlozeni` | `months` → `rozsahMesicu` | `jsonBoolean` → `priznakJson` |
| `remove` → `odebrani` | `repeated` → `opakovani` | `jsonNumber` → `cisloJson` |
| `setting` → `nastaveni` | `date` → `datum` | `quoted` → `retezec` |
| `group` → `skupina` | `dayMonth` → `denNeboMesic` | `eol` → `konecRadku` |
| `records` → `seznamZaznamu` | `year` → `rok` | `indent` → `odsazeni` |
| `record` → `zaznam` | `amount` → `castka` | `dedent` → `konecOdsazeni` |
| `member` → `clen` | `spaced` → `cisloSMezerami` |   |
| `memberGroup` → `skupinaClenu` | `underscored` → `cisloSPodtrzitky` |   |
