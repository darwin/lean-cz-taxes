# [backlog_nazvoslovi_scenaru] České názvy ve vstupním JSON a gramatice Markdownu

[Backlog](../BACKLOG.md#český-zápis-scénářů) · [Slovník](#slovník) · [Postup](#postup-implementace) ·
[Přejímací zkoušky](#přejímací-zkoušky) · [Závěry revize](#závěry-revize)

**Schváleno 22. 12. 2026.** [Rozhodnutí 0036](../doc/rozhodnuti/0036-2026-12-22-nazvy-scenaru.md).
Výchozí stav `96a4175` z 21. 12. 2026. Ukázky nového zápisu níže popisují cílové chování.
Platný zápis zatím určují [gramatika](../doc/gramatika/v1.md) a [vstupy JSON](../doc/vstup.md).

Návrh `e77048a` posoudil 22. 12. 2026 Claude Code 2.1.354 (Opus 5.6, `claude-opus-5-6`, úsilí `xhigh`).
Po ověření připomínek doporučuji nejdřív upravit čtečky v Pythonu a zachovat dnešní výstup příkazu
`preloz` pro skripty. V návodech ukazovat český export přes `preloz --ceske-nazvy`.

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

Po přidání navrhované volby `--ceske-nazvy` má příkaz `preloz` vydat následující JSON.
Pro čitelnost je zde odsazený. Stejný JSON má přijmout přímo `berne-model` ze souboru i ze standardního vstupu.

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

- Pro pole a volby používat názvy zavedené v češtině včetně odborných výrazů jako `futures`.
  Psát je bez diakritiky ve stávajícím `camelCase`. Zachovat zkratky jako `osvc`, `dph`, `dpp`, `id` a `csv`.
  Popisky, zprávy a návody budou česky s diakritikou.
- Stávající názvy zůstanou platné bez časového omezení. Nové pole dostane české jméno. Zavedení dalšího
  anglického názvu nebude povinné. Jazyk [příkazu](../doc/rozhodnuti/0032-2026-12-21-berne.md) nic nepřepíná.
- Zůstává `verze 1` včetně souborů bez hlavičky. Všechny scénáře platné podle dnešního popisu musí mít
  stejný význam, výchozí hodnoty i výsledek. Pro celý strom `pouzij` a `prevezmi` dál platí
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
| Totéž pole | `futures` | `future` | Tvar `futures` platí i pro jeden kontrakt. V nápovědě odkázat na [podmínky výpisu](../doc/kontrakty.md). |
| Samostatný vstup `sro`, pole `krokMzdy` | `automaticky` | `auto` | Automatický výběr kroku při `hledatMzdu`. Krok lze dál zadat i jako kladnou částku v celých Kč. |

U `tokZVypisu` zůstává význam [výslovného potvrzení](../doc/rozhodnuti/0024-2026-12-20-tok-brokera.md).
Hodnota `podleVypisu` dál vyžaduje příslušné podklady. Chybějící tok se nedoplní z daně.
Volba `auto` v argumentech příkazové řádky je mimo tuto změnu.

### Volba výkladu

Název pole už určuje otázku. Stačí tak pojmenovat vybranou možnost. Výpočet i doklad musí odkazovat
na totožnou větev [seskupení](../model/CzViews/Zdp/Dpfo/Derivatives.lean) nebo
[kontraktů](../model/CzViews/Zdp/Dpfo/Contracts.lean).

| Pole pod `volbaVykladu` | Nová hodnota | Stálé ID přijímané i nadále |
| --- | --- | --- |
| `seskupeni` | `spolecne` | `derivatives.grouping.joint` |
| `seskupeni` | `oddelene` | `derivatives.grouping.separate` |
| `kontrakty` | `podlePlneni` | `derivatives.contracts.mechanism` |
| `kontrakty` | `spolecnyDruh` | `derivatives.contracts.portfolio` |
| `kontrakty` | `podlePlneniSPropadlouPremii` | `derivatives.contracts.expiry` |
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
| `katalog --json` | Zachovat `cz-tax.pole/1` a stávající položky. `cesta` opakuje dotaz, `doporucenaCesta` uvádí český zápis. Doplnit příslušné dvojice názvů. |
| `preloz` | Bez volby zachovat dosavadní JSON. Pro český export přidat `--ceske-nazvy` a rovnocenné `--czech-names`. |
| Text příkazů `ukaz`, `otazky`, `over`, `porovnej` a nápověda | Nové zadání a návrhy oprav ukazovat česky. Při chybě v existujícím souboru ukázat i skutečně zadanou cestu. |
| Strojové výsledky, `ukaz --json`, `--data`, `rozbal`, doklady a snímky | Zachovat klíče, kódy, ID, částky a vazby mezi vstupem, cestami původu a výsledkem. |

**Dopad na skripty.** Výraz `jq '.varianty[0].broker.udalosti | length'` po přejmenování klíče vrátí nulu
i u plného výpisu. Zachovat proto [výchozí překlad](../doc/vystup.md#co-předat-dalšímu-programu) i pro
nově napsaný scénář. Výstup bez nové volby bude čitelný i starším sestavením modelu. Jazyk příkazu, první
zadané pole ani pořadí podkladů neovlivní export.

**Chyby a upozornění.** Cesty začínající `$` ve zprávách modelu, `chyby[].pole` a klíče původu zůstanou
ve vnitřním tvaru. Překlep se zachová doslova. V textu chyby uvést i zadanou podobu cesty, pokud se liší.
V návrzích oprav preferovat český zápis. Texty pro člověka včetně `zprava`, `upozorneni` a `duvod` se mohou
změnit. To platí i pro pokyny k potvrzení toku a pro chyby ze samostatné kontroly kontraktů.

### Jeden slovník scénářů pro Python a Lean

Do [katalogu v1](../doc/gramatika/katalog-v1.json) přidat oddíl `nazvoslovi`.
[Python](../tools/scenario_catalog.py) už čte tento soubor, [Lean](../model/CzTax/Variants.lean) ho vkládá
přes `include_str`.
Je součástí [otisku sestavení](../tools/build_model.py). Čtení katalogu musí dál fungovat bez sestaveného modelu.

1. V `pole` uvést dvojici jmen a povolené kontexty. Například `broker` má doporučený název
   `investicniVypis` v kontextech `varianta` a `osoba`. Samostatná kontrola kontraktů použije tutéž dvojici.
2. V `hodnoty` uvést kontexty a tři vzory vnitřních cest `broker.kontrakty.*.nastroj`,
   `volbaVykladu.seskupeni` a `volbaVykladu.kontrakty`. Hvězdička spotřebuje přesně jedno ID v mapě.
   Nejprve sjednotit klíč, potom hodnotu. Při exportu vyhledat obě dvojice podle původní vnitřní cesty.
   Samostatné `sro.krokMzdy` čte pouze [příkaz v Leanu](../model/CzTax/Commands.lean). Přijmout
   `automaticky` přímo tam. `auto` v jiném kontextu se nemění.
3. Pro textový katalog pojmenovat skupiny `broker`, `udalostBrokera`, `nakladBrokera` a `potvrzeniBrokera`
   postupně `investicniVypis`, `udalostVypisu`, `nakladVypisu` a `potvrzeniVypisu`. V `typy` má
   `castkaBrokera` popisek `castkaZVypisu`. Popisky skupin a typů nezavádějí nová vstupní pole.
4. Dosavadní `skupiny`, `typy`, `hodnoty`, `vyzaduje`, `vylucuje`, `povinneKdyz` a `neprenasiSe` dál
   popisují vnitřní zápis. Českou podobu odvodit ze slovníku včetně vazeb mezi poli. U plného
   `katalog --json` zachovat rovnost s publikovaným souborem, u výřezu připojit jen potřebné dvojice.
   Opravit i zmínky o příkazu `pending` v popisech. Pro uživatele je to `otazky`.

V Pythonu navrhuji modul `tools/scenario_names.py`, v Leanu `model/CzTax/InputNames.lean`.
Oba si z týchž dat jednou připraví hledání podle kontextu. V Pythonu oddělit samotné načtení slovníku
od příkazu `katalog`, který už závisí na čtečce CSV. V Leanu sdílet načtený katalog s diagnostikou neznámých
klíčů. Pro převod stačí projít uvedené cesty. Úplnost a správnost vzorů vůči skupinám, mapám a zděděným
polím ověří [testy katalogu](../tests/test_grammar.py).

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
| Průzkum | Převést cesty v `volby[].pole` i v `seskupitPodle` před kontrolou překryvů, shody investic a zákazů změn. Výklad ani nástroj kontraktu nelze měnit v průzkumu. Nabídnuté hodnoty zůstanou doslovné. |
| Řada let | Převést vlastní `varianta` i `zmeny` před děděním v Pythonu. V propojeném roce vycházet z jeho vlastních subjektů. Před porovnáním voleb už musí být v obou letech stejné stálé ID. |
| Vytvoření snímku | Převést nové zadání před výpočtem a uložením `vstup`. Z něj odvodit `otiskVstupu`. Otisk zdrojového souboru dál počítat z původních bajtů. |
| Čtení snímku | Ověřit schéma a oba otisky původních dat. Uložený vstup už je ve vnitřním tvaru. Pro přepočet pracovat s kopií, žádné původní soubory znovu nenačítat. |

**Přednost ID.** Subjekt, klíč mapy, název varianty, zdroj, doklad, cesta k souboru i volný text zůstávají
doslovné. Například v `broker.investicniVypis.udalosti.call.castka` je první slovo ID osoby a `call` ID události.
Převést lze jen druhou část. Pod hlavičkou osoby se její ID doplní před převodem. Při zkráceném zápisu
ve variantě jediné osoby má výslovné ID přednost jako dnes. Při shodě jmen lze použít plnou cestu
`investicniVypis.investicniVypis.metodaKurzu`. Žádné z nových slov se nestane globálně vyhrazeným ID.

**Kolize.** Pokud dva klíče v objektu JSON označují totéž pole, odmítnout jejich souběh i při shodě
hodnot nebo hodnotě `null`. Platí to pro obě dvojice názvů. Uvnitř mapy ID mohou být všechna čtyři
jména vedle sebe. V Markdownu porovnávat úplné cesty v jedné vrstvě. Dva různé listy,
třeba `broker.zaklad` a `investicniVypis.metodaKurzu`, lze kombinovat. Stejný list, rodič s potomkem či
opakované ID v téže vrstvě musí vyvolat dosavadní chybu i přes `pouzij` a CSV. Uvést obě místa, pokud jsou
známá. Dvě tabulky s různými ID smějí dál doplňovat tutéž evidenci.

**Opakování téhož klíče.** Dvojí zápis `zamestnani` v jednom objektu dnes přímý Lean, snímky a vložený
JSON odmítnou. [Roční čtečka Pythonu](../tools/model_cli.py) převezme poslední hodnotu. Tuto odlišnost
zachytit testem a případné sjednocení rozhodnout zvlášť. Pro zjištění souběhu dvou různých jmen stačí
zpracovat klíče už načteného objektu.

**Dědění.** Potomek smí upravit zděděné pole druhým názvem. Když základ nastaví
`broker.vsechnyProdeje` a potomek použije `odeber investicniVypis.vsechnyProdeje`, zůstane jediný výpis
bez tohoto příznaku. Při převodu až po sloučení by `null` smazal klíč v jiném objektu a původní příznak
by přežil. Samotné sloučení variant zůstává v Leanu, přenosy mezi roky v [years.py](../tools/years.py).

### Kdy by nové jméno smazalo stará data

V [odvozené variantě JSON](../doc/vstup.md#varianta-ze-základu) dnes `mergePatch` tiše zahodí
neznámý klíč s hodnotou `null` ještě před kontrolou klíčů. Pokud Duben obsahuje `broker`, potomek
`{"nazev":"Květen","zaklad":"Duben","investicniVypis":null}` má dnes také daň 59 163 Kč. Prostým
převodem názvu by celý výpis zmizel a daň by klesla na 59 160 Kč. Totéž hrozí u `tokZVypisu`.

- V přímém JSON před přejmenováním ověřit smazání celé skupiny českým klíčem. Jestliže danou skupinu
  u téhož subjektu předci nastavili pouze starým jménem, přerušit načtení s cestou a návodem.
  Pro zachování dat vynechat položku, pro výslovné smazání uvést `"broker": null` nebo
  `"tokBrokera": null`. Změna názvu u jiné osoby nebo v sourozenecké variantě nesmí rozhodnutí ovlivnit.
- U českého základu funguje odebrání oběma názvy. V Markdownu už `Fields.sources` ověřuje existenci
  odebíraného pole. Příkaz `odeber` může použít obě jména i u starého základu. Při českém exportu
  musí nést český název také příslušný základ.
- Při přepočtu ověřeného snímku a při `prevezmi` zachovat původní význam. Z pracovní kopie změn
  v odvozených variantách odstranit jen tyto dříve ignorované dvojice nového klíče a `null` na daných
  dvou pozicích. Otisk i porovnání původního vstupu dál vycházejí z uložených dat. Nové snímky na
  těchto pozicích ukládají výhradně vnitřní názvy.

## Postup implementace

Pořadí je **A → B → C → D → E**. Python musí znát české názvy před Leanem. Jinak řada let může
zdědit celý výpis, přeskočit kontrolu návaznosti kontraktů a předat modelu stejný příjem dvakrát.
V každém commitu zachovat použitelnost starých souborů a přidat testy nového chování. Český export
a ukázky zpřístupnit až s oběma čtečkami.

### A. Zachytit dnešní chování a schválit slovník

1. Projít [závěry revize](#závěry-revize). Po přijetí zapsat pravidla kompatibility a volbu výstupu
   do [dalšího číslovaného rozhodnutí](../doc/rozhodnuti/README.md#formát), při výchozí revizi 0036.
   Doplnit [pravidla projektu](../AGENTS.md) o český název pro každé budoucí vstupní pole a pojmenovanou volbu.
2. Do [testů](../tests/README.md) vložit krátké nezávislé vstupy ve starém zápisu, včetně původních řádků CSV.
   Nedopočítávat očekávaný výsledek překladačem, který se právě testuje. Zachovat referenční částky níže.
   Do `tests/fixtures/` připravit ručně psané dvojice vstupů a očekávaných vnitřních objektů pro obě
   čtečky. Zahrnout také ID `broker`, `call` a `investicniVypis`, kolize a odvozenou variantu s `null`.
3. Přidat slovník a [kontroly katalogu](../tests/test_grammar.py). V každém kontextu ověřit jedinečnost
   v obou směrech, existenci cíle, všechny možnosti, jednotky a vazby včetně zděděných polí. Ověřit,
   že omylem vynechaná česká hodnota nebo záměna `call` a `put` test skutečně rozbije.

**Hotovo**, když lze katalog načíst bez modelu a testy zachycují dosavadní výsledky i chyby každé čtečky.

### B. Sjednotit Markdown, CSV a vstupy nástrojů

1. V [překladači](../tools/scenarios.py) pracovat s úplnou cestou po `scoped_path`, také ve větvi průzkumu.
   Zpracovat jednotlivé příkazy, skupiny, vložené objekty a `odeber`. Pozice pro chyby dál odvozovat
   z původního řádku. Původní podobu cesty uchovat odděleně od vnitřní cesty
   pro `Fields.sources`, `Document.model_issue` a výběr přes `--varianta` či `--pripravene`.
2. V [importu](../tools/scenario_csv.py) zachovat prázdnou buňku, `?`, odhad, čísla řádků a sloupců,
   poplatky načtené před rodičem a ochranu před dvojím použitím ID. Roční výpis umožní všech osm tabulek,
   řada let stále jen šest. Upravit i doslovné cesty v `contractCsv` v [EBNF](../doc/gramatika/v1.ebnf)
   a výklad v [gramatice](../doc/gramatika/v1.md). Sloupce a ID v evidenci DPH zůstanou beze změny.
3. Vstupy z [JSON pro nástroje](../tools/model_cli.py) a [snímky](../tools/snapshots.py) procházejí různými
   čtečkami. Před prvním použitím názvu sjednotit data a ošetřit [odebrání celé skupiny](#kdy-by-nové-jméno-smazalo-stará-data).
   Zachovat přesnost částek i způsob čtení opakovaných klíčů. Prověřit také `osoby[]` pro
   [domácnost](../tools/household.py), `varianta` pro [prodej akcií](../tools/share_lots.py)
   a `varianty[]` pro [odhad](../tools/estimate.py).
4. Ověřit [přenosy](../tools/years.py), [propojené roky](../tools/linked_years.py),
   [spojování pozic](../tools/contracts.py) a [porovnání větví](../tools/contract_years.py).
   Převod musí předcházet `inherited`, `merge` i `reconcile`. Výpis ani volbu nedědit přes hranici roku.
   Přenášet jen údaje původním postupem podle ID.
5. Sjednotit cesty `--pole`, `--podminka` a oba konce `--presun` v [citlivosti](../tools/sensitivity.py)
   ještě před porovnáním zdroje a cíle. Pokrýt také `--presun` mezi roky a volbu `--pole` v nástrojích
   [hledání cíle](../tools/goal_seek.py) a [profil příjmů](../tools/income_profile.py)
   před založením [řady hodnot](../tools/scan.py).
6. Ve snímku dál ukládat vnitřní vstup a vnitřní cesty k podkladům. Přezkoušet vytvoření ze souboru JSON
   i z Markdownu. Při `prevezmi` zachovat původ, potvrzení a omezení typů snímků jako dnes.

**Hotovo**, když Python předá dosavadnímu modelu tentýž vstup oběma zápisy, v potomkovi lze opravit částku
z CSV českou cestou, chyba i doklad vedou ke správnému místu a rok se změnami nepřevezme výpis.

### C. Přijmout český JSON přímo v modelu

1. V [ročních variantách](../model/CzTax/Variants.lean) převést vstup v `parseWithViews` před sloučením.
   Předat týž objekt do `parseAnnual` i `annualKeyErrors`, aby platný český název nezkreslil další chyby.
   Stejný převod potřebují `expandedValues`, `rozbal` a vnitřní kontrola otevřených součtů `brokerPending`.
   Samotný `rozbal` nemá registr osob. V něm rozpoznat jen pole přímo pod variantou a pod
   `udaje.<id>`, zachovat vlastní ID a vynechat věcnou validaci rozpracovaných variant.
2. V [propojeném plánu](../model/CzTax/Linked.lean) po sestavení registru v `prepareRun` převést celý kořen
   před `expandBase`. Uložit jej také do `Prepared.root`. V [průzkumech](../model/CzTax/Linked/Survey.lean)
   musí porovnání investic dostat sjednocený základ i kandidáty. Z vráceného `pruzkumy[].seskupitPodle`
   musí jít přímo číst klíče `varianty[].volby` v [seskupení výsledků](../tools/linked.py).
3. Ošetřit také první čtení `vstup` v [porovnání výkladů](../model/CzTax/Views.lean), vstup
   [kontroly kontraktů](../model/CzTax/Broker.lean) přímo pod kořenem a jednotlivý objekt i dávku
   [příkazu sro](../model/CzTax/Commands.lean). Model musí odmítnout český název v nesprávném kontextu
   stejně jako anglický. Ověřit cestu v chybě i při více neznámých klíčích.
4. Pokrýt [vstupy příkazové řádky](../model/Main.lean) včetně přímých volání bez Pythonu.
   Ponechat stejné výpočetní funkce v `CzLaw`, `CzViews` a `CzFixes`. Uloženou volbu převést na stálé ID
   před hledáním výkladu, porovnáním i záznamem do dokladu.

**Hotovo**, když Python a `berne-model rozbal` shodně zpracují společnou tabulku ročních variant
a přímý JSON v obou zápisech dá stejný výstup včetně průzkumů a záznamu o výkladu.

### D. Zpřístupnit české názvy uživateli

1. V [katalogu](../tools/scenario_catalog.py) rozlišit pole, ID mapy, index, odkaz na typ a zvláštní
   import podřízené tabulky. Při překlepu nabízet doporučený název. Zachovat hledání oběma názvy.
   V textu uvádět `ano` a `ne` i ve výchozích hodnotách a podmínkách povinnosti. V JSON zachovat datové typy.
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
   [výklad EBNF](../doc/gramatika/v1.md) a [testy](../tests/test_grammar.py) včetně kořene `dokument`
   a kontroly přípustných hodnot v pravidlech `priznak` a `jsonPriznak`.
   Přeložit zvláštní popisy jako `ASCII A-Z or a-z`, opravit odkazy v popisech a komentář u
   `broker.mezisoucty`. Zkontrolovat šest povolených tabulek proti překladači. Samotné přejmenování
   pravidel musí zachovat strukturu gramatiky i všechna slova v uvozovkách. Pro nástroje, které používají
   jména pravidel, uchovat převodní tabulku v dokumentaci i po odstranění tohoto plánu.
2. Sjednotit [návod](../doc/scenare.md), [přímý JSON](../doc/vstup.md), [kontrakty](../doc/kontrakty.md),
   [propojené plány](../doc/propojene-scenare.md), [výklady](../doc/vstup/ostatni.md),
   [samostatné plány](../doc/plany.md), [návod pro agenta](../skills/cz-taxes/SKILL.md) a jeho
   [převod výpisů](../skills/cz-taxes/references/vypisy.md). Popsat rozdíl mezi zadáním a klíči v dokladu.
   V [přehledu změn](../CHANGELOG.md) doložit použití `preloz --ceske-nazvy` i zachování starých skriptů.
3. V [příkladech](../examples/README.md) a šablonách používat české názvy. Ve výchozí revizi je v blocích
   `berne` pod `examples/` 24 přímých přiřazení `true` nebo `false` v 11 souborech. U delších objektů JSON
   zvážit přepis na odsazené skupiny. V CSV je 16 hodnot nástrojů, šest `call`, sedm `put` a tři `future`.
   Ve sloupci `nastroj` je nahradit hodnotami `kupniOpce`, `prodejniOpce` a `futures`.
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
| Propadlá prémie vedle převodu, [`test_expiry_against_transfer`](../tests/test_views.py) | `podlePlneniSPropadlouPremii` dá 72 510 a `expiry` v revizi 4. `spolecneSPropadlouPremii` dá 72 360 a `all-costs` v revizi 3. |
| [Přelom let](../examples/scenare/premie.md) | Při obou režimech korekcí 16 výsledků. Zvolená větev v letech 2025 a 2026 vykáže 71 160 a 59 160, toky +80 000 a −30 000. |

### Čtyři případy ověřené při revizi

1. **Rok se změnami.** V JSON podle [přelomu let](../examples/scenare/premie.md) nastavit v obou letech
   jednotnou metodu a jen v roce 2025 dát do `dalsiZbytkove.prijmy` 55 000. Výsledky jsou 79 410
   a 59 160 Kč. Potom přesunout řádek lednového odkupu do prvního výpisu a pro rok 2026 ponechat
   v `zmeny` pouze volbu výkladu. Správně se vyžádá chybějící druhý výpis. Při pokusném převodu jména
   až po dědění se 55 000 objevilo v obou letech a místo chyby vyšla za rok 2026 daň 62 910 Kč.
2. **Průzkum.** Vložit Duben pod osobu s ID `broker`. Pro `broker.investicniVypis.zaklad` nabídnout
   `obecny` a `samostatny` a seskupit podle téhož pole. Srovnat celý výstup `berne-model propojene`.
   V obou zápisech odpovídají skupinám daně 59 163 a 59 160 Kč, vnitřní cesta je `broker.broker.zaklad`.
3. **Starý snímek.** Použít [potomka s neznámým klíčem](#kdy-by-nové-jméno-smazalo-stará-data)
   a obdobně první variantu [investora](../examples/scenare/investor.md) s potomkem obsahujícím
   `udaje.eva.tokZVypisu` nastavené na `null`. Při přepočtu původních snímků zůstane u potomka
   v prvním případě 59 163 Kč, ve druhém tok z výpisu 170 000 Kč a tok po odvodech 631 884 Kč.
   Při novém zadání nejednoznačného JSON očekávat chybu.
4. **Automatický krok.** Pro `sro` v roce 2026 při `zisk` 9 000 000 a `hledatMzdu` nastaveném na
   `true` musí obě jména vést na krok 2 a měsíční mzdu 22 422 Kč. Vynechání kroku skončí na limitu
   500 000 mezd. Tento pomalejší případ ověřit před vydáním, v běžných testech použít i malý rozpočet.

### Odolnost proti chybám

| Zkouška | Očekávaný výsledek |
| --- | --- |
| `katalog osoba investicniVypis.kontrakty.call.nastroj` a dotaz přes `broker` | Stejný typ, nabídka a zdroj. Zachovat ID `call`. `tokZVypisu` najde pouze `osoba`. |
| `nastroj` v Markdownu, JSON a CSV | `futures` a `future` dají stejný výsledek. Český export použije `futures`, výchozí zachová `future`. ID kontraktu `future` zůstane v obou exportech stejné. |
| Dosavadní výřez `katalog --json` | Po odebrání přidaných položek zachovat strukturu, názvy, typy, výchozí hodnoty a vazby. Ověřit i `investicniVypis.poplatky`, které slouží jen pro CSV. |
| `preloz` a `compile` | Bez volby na starých vzorech shoda po bajtech. Obě jména volby pro český export dají stejný výstup. Přímý model z něj načte stejný vstup včetně `zaklad`. |
| Doslovná hodnota, uvozovky, CSV, vložený objekt, zkrácená a plná cesta | Převod závisí na poli. `"put"` v popisku, `zdroj "broker"`, ID `investicniVypis`, jméno kandidáta `spolecne` a původní název souboru zůstanou beze změny. |
| Čtyři osoby s ID `broker`, `investicniVypis`, `tokBrokera`, `tokZVypisu` | V `subjekty`, `udaje` i výsledku zůstanou čtyři odlišné osoby. Otestovat i stejně pojmenované události jediného výpisu. |
| `pouzij`, dvě varianty, `prevezmi` z Markdownu i ze snímku | Přechod mezi jmény oběma směry, změna, vymazání celé skupiny i listu, převzetí bez přístupu k původním CSV. |
| Dvojí název v jednom objektu, dva zápisy jedné hodnoty, rodič s potomkem či opakované ID z CSV | Chyba v obou pořadích i při shodě hodnot. Ověřit cestu a původ. Potomek smí zděděné pole změnit. |
| `"zamestnani": 1` a `"zamestnani": 600000` v jednom objektu | Přímý model a vytvoření snímku z JSON hlásí opakovaný klíč. `model_cli.read_with_document` v načteném JSON zachová 600 000. |
| Platný český výpis vedle `osvc.zivnsot` a `osobni.detii` | Ohlásit právě oba překlepy, navrhnout `zivnost` a `deti`. Ověřit přímý model a zprávu `over` se správným místem v Markdownu. |
| Cesty v `--pole`, `--podminka` a `--presun` | Obě jména výpisu dávají stejný výsledek. Přesun z `broker.udalosti.call.castka` na `investicniVypis.udalosti.call.castka` odmítnout jako přesun do téhož pole. |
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

## Závěry revize

Opus doporučil přijmout návrh po úpravách. Návrh nyní zahrnuje obě podstatné opravy i doplnění z revize.

- **Pořadí a kompatibilita.** Čtečky Pythonu předcházejí změně modelu. Souběh dvou jmen je chyba.
  Sjednocení dnešního různého zacházení s opakováním téhož klíče zůstává samostatnou otázkou.
  Nad rámec revize jsme při zkoušce starého JSON zjistili riziko tichého odebrání celé skupiny.
- **Rozhraní.** Uživatel dostane český slovník v katalogu, návodech a exportu s `--ceske-nazvy`.
  Skripty využívající výchozí `preloz` zůstanou funkční. Plán zahrnuje zkoušky cest v nástrojích,
  průzkumu i diagnostice a společné vzory pro porovnání obou čteček.
- **Názvy.** Obě větve s propadlou prémií výslovně jmenují způsob seskupení. Podle doporučení Opusu
  jsme zvolili zavedený výraz `futures`. Dosavadní `future` zůstane platné.
- **Rozsah.** Sdílet slovník a ověřovací příklady. Převody se omezí na uvedené cesty. Samostatnou
  volbu kroku mzdy lze obsloužit přímo v příkazu `sro`.

## Názvy pravidel EBNF

Tabulka uvádí jména pravidel v [původním pořadí](../doc/gramatika/v1.ebnf) shora dolů po sloupcích.
Jde o názvy v publikované specifikaci. Uvozovky dál vyznačují to, co se skutečně píše do scénáře.
Zkratku `csv` ponechat. U pravidel začínajících na `json` zachovat předponu a přeložit druhou část názvu.
Pravidlo `pole` popisuje cestu k údaji a `jsonPole` popisuje pole hodnot v JSON.
Pravidlo `jsonPriznak` připouští pouze `true` a `false`. Pravidlo `priznak` připouští navíc `ano` a `ne`.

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
| `yearGroup` → `skupinaRoku` | `boolean` → `priznak` | `jsonObject` → `jsonObjekt` |
| `timing` → `lhutaNeboMesic` | `list` → `seznam` | `pair` → `dvojice` |
| `take` → `prevzeti` | `items` → `polozky` | `jsonValue` → `jsonHodnota` |
| `statement` → `prikaz` | `item` → `polozka` | `jsonArray` → `jsonPole` |
| `include` → `vlozeni` | `months` → `rozsahMesicu` | `jsonBoolean` → `jsonPriznak` |
| `remove` → `odebrani` | `repeated` → `opakovani` | `jsonNumber` → `jsonCislo` |
| `setting` → `nastaveni` | `date` → `datum` | `quoted` → `retezec` |
| `group` → `skupina` | `dayMonth` → `denNeboMesic` | `eol` → `konecRadku` |
| `records` → `seznamZaznamu` | `year` → `rok` | `indent` → `odsazeni` |
| `record` → `zaznam` | `amount` → `castka` | `dedent` → `konecOdsazeni` |
| `member` → `clen` | `spaced` → `cisloSMezerami` |   |
| `memberGroup` → `skupinaClenu` | `underscored` → `cisloSPodtrzitky` |   |
