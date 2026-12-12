# Vstupní JSON

Příkaz `lake exe dpfo <soubor.json>` vypíše tabulku výpočtu pro několik variant vedle sebe. Tento dokument popisuje formát souboru. Co model z těchto údajů počítá, co předpokládá a co vynechává, uvádí [Hranice modelu](hranice-modelu.md). [Příklad vstupu](../examples/varianty.json) · [Očekávaný výstup](../examples/varianty.txt)

Soubor se skutečnými částkami držte mimo repozitář. JSON lze vytvořit také
[překladem scénáře z Markdownu](scenare.md) pomocí `./cz-tax compile`.

## Korekce podle formulářů

Pole `korekce` v kořeni platí pro všechny varianty i obě osoby při spolupráci. Výchozí `"formulare"` používá
postup pozorovaný v elektronickém přiznání EPO za roky 2025 a 2026. Hodnota `"zadne"` spustí čistý model.
Jiné hodnoty příkaz odmítne.

```json
{"rok":2025,"korekce":"formulare","varianty":[
  {"osvc":{"zivnost":279339},"pojistne":{"duchodoveVedlejsiMesicu":12}}
]}
```

Výdaje 167 603,40 Kč se zaokrouhlí na 167 603 Kč. Základ 111 736 Kč zakládá účast na důchodovém pojištění
a pojistné je 17 948 Kč. Při `"zadne"` zůstane základ 111 735,60 Kč a pojistné je nulové. Záhlaví tabulky uvádí
režim. Před tabulkou najdete podle čísla sloupce provedené korekce i změněné řádky včetně dopadů na pojistné.
Šipka vede od původní hodnoty k nové. Pro rok 2027 i každý odhad platí stejné korekce s upozorněním,
že pro dané období nejsou ověřené. [Rozsah a omezení](hranice-modelu.md#korekce-podle-formulářů)

Volba platí i při přepočtech ve zprávě, citlivosti, rezervách, profilu příjmů, zpětném výpočtu a platebním
kalendáři. Plány domácnosti, prodeje akcií, právní formy a paušálního režimu přijímají stejné kořenové pole
pro své roční výpočty DPFO. V posloupnosti let ho zadejte jednou vedle `roky`. Zpětná zkouška odhadu ho
použije pro obě porovnávané varianty parametrů. Nástroj `find_boundary.py` ověřuje větu čistého modelu
a korekce vždy vypíná.

## Příklad

Například `{"rok":2025,"varianty":[{"zamestnani":600000}]}` spočítá mzdu za rok 2025. Následující příklad používá výchozí rok 2026.

```json
{"varianty": [
  {"nazev": "OSVČ paušál",
   "zamestnani": 0,
   "osvc": {"remeslo": 0, "zivnost": 1500000, "najemObchodni": 0, "jine": 0,
            "vydaje": "pausal", "skutecneVydaje": 1000000},
   "najem": {"prijmy": 0, "vydaje": "pausal", "skutecneVydaje": 0},
   "ostatni": {"cpPrijmy": 0, "cpNaklady": 0, "kryptoPrijmy": 0, "kryptoNaklady": 0,
               "prilezitostne": 0, "prilezitostneNaklady": 0},
   "odpocty": {"dary": 0, "uroky": 0, "urokyMesicu": 12, "sporeni": 0},
   "osobni": {"manzelSDitetemDo3": false, "prijemManzela": 0, "manzelZtpp": false,
              "invalidita": "zadna", "ztpp": false,
              "deti": [false, {"poradi": 3, "ztpp": false}]},
   "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}}
]}
```

## Výchozí hodnoty

Kořenový objekt musí mít neprázdný seznam `varianty`. Pole `rok` vybere období pro všechny varianty. Přijímá 2025, 2026 a 2027, při vynechání se počítá rok 2026. Volitelný text `popis` slouží jako poznámka. V každé variantě
lze vynechat celé skupiny údajů. Pro vynechaná pole platí tyto výchozí hodnoty.

| Pole | Výchozí hodnota |
| --- | --- |
| `nazev` | `varianta 1`, `varianta 2` atd. Zadaný název musí být neprázdný jednořádkový text. |
| Částky a příznaky | 0 Kč a `false`, včetně `vybranoSrazkou`. |
| `osvc.vydaje`, `najem.vydaje` | `pausal`. Při volbě `skutecne` je pole `skutecneVydaje` povinné. |
| `kapital.ostatni`, `kapital.urokyPodnikatelskehoUctu` | 0 Kč. První pole zahrnuje ostatní zdanitelné výnosy podle § 8 bez výdajů, druhé jen úrok z účtu určeného bankou k podnikání. |
| `kapital.zapujcky`, `kapital.splaceni`, `kapital.zahranicniPlneni` | Prázdné seznamy. Každá položka uvádí obě částky včetně případné nuly. Zápůjčka nebo úvěr má pole `uroky` a `zaplaceneUroky`, splacený dluhopis nebo vkladní list `vyplaceno` a `nabyvaciCena`, zahraniční penzijní nebo pojistné plnění `vyplaceno` a `snizeni`. |
| `urokyMesicu`, `urokyStareMesicu` | 12 měsíců při kladných úrocích v příslušném režimu, jinak 0. Při kladných úrocích lze zadat 1 až 12 měsíců. |
| `urokyDomacnostMesicu` | Delší z obou období. Při souběhu obou režimů jen po část roku je pole povinné. |
| `cpUhrn`, `kryptoUhrn` | Příjmy zadané v `cpPrijmy`, resp. `kryptoPrijmy`. |
| `urokyPodilPoLimitu` | Celý uznatelný odpočet domácnosti připadá tomuto poplatníkovi. |
| `osobni.invalidita`, `osobni.deti` | `zadna` a prázdný seznam. Další možnosti invalidity jsou `1-2` a `3`. |
| `tok` | Peněžní tok se neurčuje. Při zadání objektu jsou povinná obě pole `prijato` a `zaplaceno`. |
| `pojistne.zdravotniMinimumMesicu` | Zdravotní pojistné OSVČ se nepočítá. Zadává se počet měsíců 0 až 12. |
| `pojistne.duchodoveHlavniMesicu`, `pojistne.duchodoveVedlejsiMesicu` | Počet měsíců příslušného druhu započtených pro vyměřovací základ podle § 5b. Při změně během roku zadejte obě pole. Bez obou údajů se v běžné variantě důchodové pojistné nepočítá. |
| `pojistne.duchodoveRozhodneMesicu`, `pojistne.duchodoveHlavniRozhodneMesicu` | Výchozí je počet měsíců příslušného druhu pro § 5b. První pole udává vedlejší měsíce pro rozhodnou částku. Při změně druhu činnosti obě pole určují také poměr pro výpočet příjmu z vedlejší činnosti podle § 10 odst. 2. |
| `pojistne.duchodoveHlavniVykonMesicu`, `pojistne.duchodoveVedlejsiVykonMesicu` | Skutečný počet měsíců výkonu před vyloučením. Pro každý druh použije CLI jako výchozí vyšší z počtů pro § 5b a § 10. Pokud skutečný počet tuto hodnotu převyšuje, zadejte jej zde. Tak lze uvést i druh činnosti, u kterého byly všechny měsíce vyloučeny z obou výpočtů. Součet měsíců výkonu smí být nejvýše 12. |
| `pausalniRezim.zaplaceneZalohy` | Bez objektu se při nesplnění § 7a spočítají roční povinnosti a u vypořádání se zobrazí pomlčka. Při zadání uveďte všechny tři skutečně započtené částky za období (`dan`, `duchodove`, `zdravotni`), i kdyby byly nulové. |
| `pausalniRezim` | Varianta se daní běžně. Objekt `{"pasmo": 1, "mesicu": 12}` uvede zvolené pásmo 1 až 3 a počet měsíců v paušálním režimu 1 až 12, výchozí je 12. Volitelné `oznamenePasmo` (1 až 3) je pásmo z včasného oznámení o jiné výši daně za tento rok. Vynechání znamená, že takové oznámení podáno nebylo. Při nesplnění § 7a se v téže variantě použijí údaje pro běžné přehledy. |

## Varianta ze základu

Varianta může uvést `zaklad` se jménem dřívější varianty a jen pole, která se liší. Objekty se slučují do hloubky, seznam nahradí původní seznam celý a hodnota `null` pole ze základu odstraní. Název se nedědí. Varianta bez vlastního pole `nazev` dostane výchozí název podle pořadí.

```json
{"varianty": [
  {"nazev": "OSVC pausal",
   "osvc": {"zivnost": 1500000, "vydaje": "pausal", "skutecneVydaje": 1000000},
   "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12},
   "tok": {"prijato": 1500000, "zaplaceno": 1000000}},
  {"nazev": "OSVC skutecne", "zaklad": "OSVC pausal", "osvc": {"vydaje": "skutecne"}}
]}
```

Tabulka pak přidá řádky `zaklad varianty`, `rozdil odvodu proti zakladu` a `rozdil toku proti zakladu`. V příkladu vychází rozdíl odvodů −31 896 Kč a toku 31 896 Kč. Rozdíl toku se vypíše, jen když tok zadávají obě varianty. Výstup `--data` uvádí u varianty `zaklad` a `rozdilProtiZakladu` a v kořenovém klíči `vstup` celý vstup po rozbalení. Odkaz na neznámou nebo pozdější variantu a název, který má víc dřívějších variant, skončí chybou s cestou k poli.

## Částky a kontrola vstupu

Neznámý klíč, chybný typ nebo výslovné `null` ukončí výpočet chybou s cestou k poli. Výjimkou je `null` ve variantě se základem, které pole odstraní.

Částky se zadávají jako nezáporná čísla v Kč. U cenných papírů, převodů v `kryptoCasovyTest` a úplat pro obrat DPH lze zadat i haléře, například `100000.01`. Ostatní částky se zadávají v celých Kč, například jako `1000`, `1000.0` nebo `1e3`. Úvodní značku BOM CLI přeskočí.

## Výdaje a děti

`skutecneVydaje` určuje daňové výdaje při volbě `skutecne`. Bez něj CLI tuto volbu odmítne, aby opomenutá částka neznamenala nulové výdaje. Při volbě `pausal` se pole nepoužije a může zůstat pro porovnání variant. `deti` je seznam: prostý `true`/`false` (průkaz ZTP/P) bere
děti v pořadí 1, 2, 3…; objekt `{"poradi": n, "ztpp": b}` určí pořadí dítěte v domácnosti, které rozhoduje
o částce i tehdy, když si rodiče děti rozdělí (§ 35c odst. 1).
Pořadí musí být kladné a v každém měsíci jedinečné. Samotné druhé či třetí dítě lze zadat objektem.

## Zaokrouhlení a předepsání daně

Čistý model zachová přesné zlomky koruny. Výchozí režim zaokrouhluje procentní výdaje § 7 po sazbách a § 9
na celé koruny, od poloviny nahoru. Strop darů zůstává přesný v obou režimech. Snížený základ se zaokrouhlí
na stovky dolů (§ 16 odst. 2). Rozdíl jedné stovky znamená na dani podle § 16 rozdíl 15 Kč, v horním pásmu 23 Kč ([otázka 9](otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).

Daň podle § 16ab je roční vypočtená daň. Při dani do 200 Kč včetně nebo celkových zdanitelných příjmech do 50 000 Kč včetně se podle § 38b daň nepředepíše. Pole `vybranoSrazkou: true` označuje výjimku, kdy byla z těchto příjmů skutečně vybrána daň nebo záloha srážkou.

Hrubé příjmy, výdaje a odpočty se zadávají nezáporně, počet měsíců je 0 až 12. Ztráta může vzniknout až rozdílem příjmů a uznatelných výdajů. Vratky vyžadující záporný vstup jsou mimo rozsah výpočtu.

## Zaměstnání a dohody

Běžnou mzdu u jednoho zaměstnavatele za měsíc lze zadat polem `mzdyPoMesicich` místo ročního `zamestnani`. Každá položka má jedinečný `mesic` (1 až 12), `hrubaMzda`, volitelné měsíční `osobni` a `prohlaseni` (výchozí `true`). Roční základ zahrne součet mezd podléhajících běžné záloze. Roční nároky se zadávají u varianty. Tabulka ukáže měsíční zálohy před slevami i po nich, bonusy a oba součty. Skutečné platby z potvrzení patří do `platbyDane`. Dvanáct mezd po 30 001 Kč dává při základní slevě zálohy 23 340 Kč a roční daň 23 160 Kč.

Bez prohlášení se mzda do 4 499 Kč v letech 2025 a 2026 daní srážkou. Od roku 2027 se mzda do 4 999 Kč daní samostatnou zálohou. Řádky `mzda 1: druh dane` a `mzda 1: srazka` ukazují druh a částku za leden. Hranice mzdy a DPP se posuzují odděleně i u stejného plátce. U mzdy 2 000 Kč a DPP 10 000 Kč bez prohlášení za leden 2026 vychází srážka celkem 1 800 Kč. Částka ze mzdy mimo roční přiznání je v `castky.danMzdyMimoPriznani`.

Z měsíčních mezd tabulka počítá také pojistné zaměstnance a zaměstnavatele, čistou mzdu a náklad zaměstnavatele. Pojistné zaměstnavatele uvádí v součtu za rok zvlášť na sociálním a na zdravotním pojištění. Pojistné zaměstnance vstupuje do součtu odvodů a do peněžního toku po pojistném, do `tok.prijato` proto patří hrubá mzda. Dvanáct mezd po 50 000 Kč za rok 2026 dává 42 600 Kč sociálního a 27 000 Kč zdravotního pojistného, po dani 59 160 Kč zbude 471 240 Kč a náklad zaměstnavatele činí 802 800 Kč. Roční údaj `zamestnani` měsíce nezná a pojistné z něj tabulka nepočítá.

U každé mzdy lze zadat `doplatekZdravotniho`. Je-li potřeba dodržet celé měsíční minimum, zadejte `"zamestnanec"`, při překážkách na straně zaměstnavatele `"zamestnavatel"`. Při výjimce z minima zadejte `"zadny"`. **Bez tohoto pole model doplatek nepočítá.** Poměrné minimum za část měsíce ani rozdělení mezi více zaměstnavatelů nepodporuje.

Například `{"mesic":1,"hrubaMzda":15000,"doplatekZdravotniho":"zamestnanec"}` za rok 2025 dá na řádku `mzda 1: zdravotni zaklad` částku 20 800 Kč. Řádek `mzda 1: doplatek zdravotniho` ukáže 783 Kč. Doplatek je už zahrnutý v pojistném zaměstnance 1 458 Kč. Zaměstnavatel hradí 1 350 Kč.

Při souběhu s OSVČ model z mezd odvodí výchozí `pojistne.zakladyZeZamestnani` a v rozpisu `zdravotniZalohy` výchozí měsíce `zamestnaniSMinimem`, tedy měsíce, ve kterých zdravotní vyměřovací základ dosáhl minimální mzdy i s případným doplatkem. Zadaná hodnota má přednost. [Předpoklady](hranice-modelu.md#pojistné-zaměstnance)

Tuzemské DPP se zadávají do seznamu `dpp`. Pro každého plátce a měsíc uveďte jediný záznam, např. `{"platce":1,"mesic":1,"odmeny":[6000,6000],"prohlaseni":false}`. Číselné označení plátce je syntetické. Pro podepsané prohlášení lze zadat měsíční `osobni`. Tabulka ukáže účast na nemocenském pojištění, srážku, zálohu a bonus. Příjem bez prohlášení pod rozhodnou částkou se do roku 2026 daní srážkou 15 % zaokrouhlenou dolů, od roku 2027 je samostatným základem pro zálohu zaokrouhlenou nahoru (§ 6 odst. 4 a 18) a řádek `druh dane` uvádí `samostatna zaloha`. Odměna 10 001 Kč tak dá 1 500 Kč za rok 2026 a 1 501 Kč za rok 2027. Při souběhu s běžnou měsíční mzdou u téhož plátce zadejte stejné číslo `platce` také u mzdy. DPP od ní převezme prohlášení. Společnou zálohu i případný bonus pak najdete v řádku mzdy, měsíční slevy se zadávají u mzdy jen jednou. Bez čísla u mzdy se předpokládá zaměstnavatel odlišný od plátců DPP. Do roční mzdy zapsané dohody znovu nezahrnujte. Volba `zahrnoutSrazkuDpp` v běžném přiznání zahrne všechny příjmy podle § 6 odst. 4 z předaných DPP i měsíčních mezd a započte související daň. Předpokladem volby je úplný seznam všech takových příjmů rezidenta. Srážku z DPP ani z nízké mzdy již nepřičítejte k zálohám z potvrzení. Daň z dohod mimo roční přiznání najdete v řádku `DPP: dan mimo rocni DPFO` a ve výstupu `castky.danDppMimoPriznani`. Je součástí odvodů i peněžního toku. Například z hrubé odměny 10 000 Kč při konečné srážce 1 500 Kč zbude 8 500 Kč. Při zahrnutí dohody do přiznání se daň vypořádá v ročním výpočtu a mimo něj už nic neodečítáme. [Finanční správa k souběhu mzdy a dohody u jednoho zaměstnavatele](https://app.fs.gov.cz/dotazy-verejnosti/dotaz/prijem-z-hlavniho-pracovniho-pomeru-a-dpp-u-jednoho-zamestnavatele-3282)

## Samostatná činnost

Do `drivejsiZtraty` lze zadat již pravomocně stanovené ztráty v pořadí požadovaného uplatnění. Položka obsahuje `rok`, dostupný `zustatek`, částku `uplatnit` a volitelně `vzdani` práva na budoucí odpočet. Model ukáže skutečný odpočet proti § 7 až 10 a částku převoditelnou do dalšího roku. Zpětný odpočet nepokrývá.

Změní-li poplatník od dalšího roku způsob uplatňování výdajů, patří do roku před změnou `osvc.prechod`, například `{"pohledavky":200000,"dluhy":50000,"zasoby":0}`. Jde o přechod ze skutečných výdajů na výdaje procentem z příjmů a o přechod do roku s daní rovnou paušální dani. Při skutečných výdajích zvýší dílčí základ § 7 pohledávky a nespotřebované zásoby a sníží ho dluhy, při výdajích procentem z příjmů ho zvýší jen pohledávky (§ 23 odst. 8 písm. b) bod 2 a 3). Tabulka přidá řádek `uprava zakladu § 23/8` a úprava se promítne do daně i do obou pojistných. Dopad ukáže varianta odvozená [ze základu](#varianta-ze-základu): živnost s příjmy 1 000 000 Kč a výdaji 600 000 Kč za rok 2025 zaplatí při pohledávkách 200 000 Kč a dluzích 50 000 Kč o 46 590 Kč více. Úhradu těchto pohledávek už do příjmů dalšího roku nezahrnujte. [Předpoklady](hranice-modelu.md#poplatník-a-příjmy)

Spolupracuje-li výhradně manžel, lze zadat původní činnost do `osvc` a připojit např. `"spoluprace":{"podilProcent":45,"mesicu":6,"manzel":{}}`. Výstup má sloupec pro každou osobu. Plán prodeje akcií, víceletý výpočet, platební kalendář, výběr paušálního režimu, hledání cíle a profil příjmu vyžadují jedinou osobu v každé zpracovávané variantě. Variantu se spoluprací odmítnou. Objekt `manzel` může obsahovat její vlastní běžné vstupy, `umrti` označuje úmrtí některého z obou. Pro zlomková procenta lze uvést celočíselný čitatel v `podilProcent` a `jmenovatelPodilu`. Model rozdělí každou kategorii příjmů i výdaje přesně, včetně případného zlomku koruny. Výdaje paušálem vycházejí z původní činnosti před rozdělením. U ostatních spolupracujících osob zadejte již přidělené částky. U společných příjmů ověřte § 12. Při nerovném dělení, pro které tento paragraf vyžaduje prokázanou výši, zvolte skutečné výdaje. Pole `jine` nezahrnuje autorské příspěvky samostatně zdaněné srážkou podle § 7 odst. 6. Příjem z nájmu ze společného jmění uveďte celý jen u jednoho z manželů (§ 9 odst. 2).

## Ostatní příjmy

Podíl v obchodní korporaci bez cenného papíru zadejte do seznamu `ostatni.podily`. Například `{"nabyti":"1993-01-01","prevod":"2024-09-09","cena":120000000,"prijato":58000000,"nabyvaciCena":100000,"trzniHodnotaPriPrevodu":100000000}` znamená splátku 58 mil. Kč v roce přiznání. Bez `prijato` se počítá celá kladná `cena`. Převod musí být nejpozději v roce příjmu. Splátku lze zadat po překročení pěti let držby. Pro příjem roku 2025 po tomto testu lze místo nabývací ceny zvolit tržní hodnotu celého podílu podle § 10 odst. 9. Při převodu před 31. prosincem 2024 použijte `trzniHodnotaPriPrevodu`, jinak `trzniHodnota2024`. Částky lze zadat na haléře.

Tabulka uvádí za každý druh převodů osvobozenou část, zdanitelné příjmy a uznané výdaje po časovém testu a stejné dvě částky pro ostatní převody. Ztrátu lze započíst jen v rámci druhu.

Přímo nabyté soukromé akcie lze zadat jako `ostatni.akcie`. Každý prodej obsahuje `nabyti`, `prevod` ve tvaru RRRR-MM-DD, `trzba`, `porizovaciCena` a volitelně další související `vydaje`. Model sečte všechny tržby za rok a poté vyloučí prodeje po třetím výročí nabytí. V den výročí ještě doba tří let překročena není. Seznam nahrazuje souhrnná pole `cp…`. Pokrývá běžné akcie držené výhradně v soukromém majetku, bez dědictví, přeměn a zaměstnaneckých opcí.

Prodej nemovité věci ze soukromého majetku patří do seznamu `ostatni.nemovitosti`. Každý prodej obsahuje `nabyti` a `prodej` ve tvaru RRRR-MM-DD, `cena`, `nabyvaciCena` a volitelně další `vydaje` na technické zhodnocení, opravy a prodej. Pole `bydlisteOd` uvádí den, od kterého měl prodávající v rodinném domě nebo jednotce bydliště bez přerušení až do prodeje. Pole `bytovaPotreba` potvrzuje, že získané prostředky použije na vlastní bytovou potřebu za podmínek § 4b odst. 2. Model posoudí osvobození podle § 4 odst. 1 písm. a) a b) a zdanitelný rozdíl zahrne do § 10. Tabulka přidá příjem z prodeje, jeho osvobozenou část, základ a u každé nemovitosti první den, od kterého je prodej osvobozen i bez použití prostředků na bytovou potřebu. Byt nabytý 1. 6. 2021 bez bydliště prodávajícího je osvobozen od 2. 6. 2031 a při prodeji v roce 2026 za 6 000 000 Kč s nabývací cenou 4 000 000 Kč vstoupí do § 10 základ 2 000 000 Kč. Věc nabytá před rokem 2021 se řídí dřívější dobou 5 let. `python3 tools/sensitivity.py vstup.json --pole 'ostatni.nemovitosti[0].prodej'` porovná poslední zdanitelný den s prvním osvobozeným. [Předpoklady](hranice-modelu.md#ostatní-příjmy-a-osvobození)

Soukromé peněžní dary obdarovaného rezidenta patří do `ostatni.prijateDary`. Každý obsahuje syntetické číselné označení `darce`, `castka`, příznak `prilezitostny` a případně `osvobozeni` podle § 10 odst. 3 písm. c) bodu 1 (`pribuzny`) nebo 2 (`domacnost`). Vstup potvrzuje všechny podmínky daného bodu. U ostatních příležitostných darů se limit 50 000 Kč posuzuje za každého dárce zvlášť. Zdanitelná část vstoupí do § 10 a do testu ostatních příjmů paušální daně.

V roce 2025 lze zadat `ostatni.kryptoPrevody` s položkami `prevod` (datum), `prijmy`, `naklady` a `casovyTest` (potvrzené splnění podmínek držby). Příjem do 14. února včetně vstupuje do § 10. Teprve od 15. února se převody započítávají pro hodnotové a časové osvobození. U souhrnného vstupu patří starší převody do `kryptoBezTestu` a `kryptoNakladyBezTestu`. Do `kryptoUhrn` uveďte jen převody od účinnosti a všechny dlouhodobé z nich rozepište v `kryptoCasovyTest`. [Stanovisko GFŘ k roku 2025](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/Zapis_KV_KDP_04_26.pdf#page=41)

`cpUhrn` a `kryptoUhrn` jsou samostatné roční úhrny pro hodnotový test, včetně převodů osvobozených dobou držby. Do `cpPrijmy` či `kryptoPrijmy` patří zbývající převody a do nákladů jen výdaje k nim. Při vynechání úhrnu jej tvoří samotné zadané příjmy. Při souhrnném vstupu splnění časového testu potvrzuje uživatel. Do `ostatni.kryptoCasovyTest` lze zadat seznam kvalifikovaných převodů s poli `prijmy` a `naklady`. Z převodů za 50 mil. Kč s náklady 10 mil. Kč model po uplatnění stropu zahrne do § 10 příjem 10 mil. Kč a výdaje 2 mil. Kč. Při současném zadání `kryptoUhrn` do něj zahrňte i tyto kvalifikované převody, jinak jej model sestaví ze zadaných částek. Každý převod patří pouze do jedné skupiny.

Od roku 2026 lze rozpis dlouhodobých převodů vynechat, pokud rozdíl `kryptoUhrn − kryptoPrijmy` nepřesáhne 40 milionů Kč. Nad touto hranicí musí `kryptoCasovyTest` pokrýt celý rozdíl a u každé položky musí být uvedeny i náklady, třeba nulové. Za rok 2025 je úplný rozpis nutný i pod hranicí kvůli společnému stropu s cennými papíry a podíly.

U souhrnného vstupu představuje rozdíl `cpUhrn − cpPrijmy` příjem z dlouhodobých převodů. Jejich doložené výdaje patří do `cpNakladyCasovyTest`. U jednotlivé dlouhodobé akcie lze za rok 2025 zvolit `trzniHodnota2024` podle § 10 odst. 9 k 31. prosinci 2024.

`cpBezTestu`, `kryptoBezTestu` a příslušné `cpNakladyBezTestu`, `kryptoNakladyBezTestu` patří zdanitelným převodům v § 10 bez nároku na hodnotové osvobození. Příkladem je krátkodobý převod elektronického peněžního tokenu. Token do `kryptoUhrn` nepatří. U obchodního majetku posuďte zařazení do § 7 a zákonné výluky po ukončení činnosti (§ 4 odst. 1 písm. t, u, zj a zk). Při souběhu vyplňte roční úhrn podle příslušného písmene. Každý zdanitelný převod zadejte jen jednou. Pro časový test kmenového listu platí pět let, u papírů nabytých uplatněním kvalifikované zaměstnanecké opce podle § 6a se osvobození podle písm. u) neuplatní.

## Odpočty

`uroky` a `urokyMesicu` jsou úroky a měsíce placení pro bytové potřeby obstarané od 1. 1. 2021 (150 000 Kč ročně). U dříve obstarané bytové potřeby a jejího kvalifikovaného refinancování zadejte `urokyStare` a `urokyStareMesicu` (300 000 Kč ročně). Každý limit se krátí na dvanáctiny. Při souběhu lze celkem uplatnit až 300 000 Kč za domácnost. [Metodika Finanční správy, příklady souběhu](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-ke-zmene-vyse-limitu-uhrnne-castky-uroku.pdf)

Před zadáním úroků ověřte financovanou bytovou potřebu, vlastnictví či členství a trvalé bydlení osob podle § 15 odst. 3 až 5. Při smíšeném užití zadejte poměrnou část připadající na bydlení. U úvěru bytového družstva patří do úhrnu částka zaplacená členem připadající na jeho podíl. Při spoluvlastnictví podílu nebo společném jmění uplatňuje odpočet jedna osoba nebo všechny stejným dílem.

Úroky zadávejte v uznatelné výši za celou domácnost. Při jediném uplatňujícím se použije celý přípustný odpočet. Při dělení zadejte také `urokyPodilPoLimitu`, svůj podíl po omezení za domácnost. U jedné smlouvy uplatňuje odpočet jediný zletilý účastník nebo všichni rovným dílem. Při 200 000 Kč úroků z nového úvěru a dvou účastnících s rovným dílem uvede každý `{"uroky":200000,"urokyPodilPoLimitu":75000}`.

Do `sporeni` patří daňově způsobilá část příspěvků z potvrzení poskytovatelů. U dotčených penzijních produktů se posuzuje každý měsíc a část nad hranicí pro nejvyšší státní příspěvek (§ 15 odst. 7). Například potvrzených 18 000 Kč na spoření a 9 000 Kč na podporované pojištění dlouhodobé péče zadejte jako 27 000 Kč. Limit 48 000 Kč platí společně.

## Manžel a děti

U manžela zadejte vedle potvrzení ostatních podmínek `osobni.mesiceManzela`. U dítěte lze zadat např. `{"poradi":1,"mesice":[7,8,9,10,11,12]}`. Měsíce se číslují od ledna jako 1. Vynechaný seznam znamená celý rok, prázdný žádný měsíc. Stejné pořadí lze použít v různých měsících. Příjem manžela se testuje za celý rok. Při narození 15. července náleží za červenec až prosinec na první dítě 7 602 Kč a na manžela od srpna 10 350 Kč. Při narození 1. července lze za splnění ostatních podmínek uplatnit i červenec na manžela, tedy 12 420 Kč. Slevu na manžela uvádí tabulka v řádku `sleva na manzela § 35bb`, je-li u některé varianty potvrzeno `manzelSDitetemDo3`.

`manzelSDitetemDo3` potvrzuje v uplatněných měsících soužití s manželem (včetně partnera podle § 21e odst. 3) a vyživovaným dítětem poplatníka do tří let. U vnuka vyžaduje § 35bb odst. 3 péči nahrazující péči rodičů. `prijemManzela` je zákonný vlastní příjem za rok po výlukách v § 35bb odst. 4, například po vyloučení rodičovského příspěvku. Peněžitá pomoc v mateřství se započítává. Příznaky ZTP/P potvrzují zákonný nárok na průkaz příslušné osoby.

`deti` zahrnuje jen vyživované děti podle § 35c odst. 6 v jedné domácnosti v EU/EHP. Totéž dítě může za stejný měsíc uplatnit jen jeden poplatník. U vnuka musí jeho rodičům chybět dostatečný příjem k uplatnění nároku. Zletilé dítě do 26 let musí splnit podmínky přípravy na povolání či zdravotních překážek a nesmí mu být přiznán invalidní důchod třetího stupně. `invalidita` potvrzuje přiznaný invalidní důchod nebo příslušnou zákonnou alternativu, včetně souběhu se starobním důchodem (§ 35ba odst. 1 písm. c a d).

## Přiznání, platby a peněžní tok

Řádek `podat priznani § 38g` uvede výsledek i důvod. V objektu `priznani` lze potvrdit `soubezniPlatci` a `prohlaseniUVsech` pro zaměstnání podléhající záloze. Pokud jsou zaměstnání zadaná po měsících a plátci se v žádném měsíci nepřekrývají, CLI rozpozná postupná zaměstnání. Při chybějících údajích tabulka pojmenuje potřebný údaj.

Pro řádek 91 běžného přiznání zadejte `platbyDane` s částkou `srazeneZalohy` před vrácením přeplatku, případně `vracenyPreplatek`, `ostatniDanoveZalohy` a `vyplaceneBonusy`. Vynechané volitelné částky činí nula. Při mzdě 600 000 Kč a zálohách 60 000 Kč vychází přeplatek 840 Kč. Výslovná nula znamená známou nulovou platbu, vynechaný objekt ponechá řádek neurčený. Při nesplnění paušální daně patří stejné údaje do `pausalniRezim.zaplaceneZalohy`.

Řádky `zalohy § 38a` uvádějí poslední známou daňovou povinnost z tohoto výpočtu, počet záloh za obvyklé dvanáctiměsíční zálohové období a výši jedné zálohy. Při změně lhůty přiznání určí skutečný počet a data plateb [platební kalendář](#platební-kalendář). Tabulka je vypíše, jakmile aspoň jedné variantě zálohy vzniknou nebo některá uplatní zápočet v obecném základu. Doklad JSON uvádí u každé varianty s vypočtenou poslední známou povinností i nulový počet záloh. V takovém případě je výše jedné zálohy `null`. V takovém případě může být počet záloh i nulový. Při dani 59 160 Kč bez příjmů ze zaměstnání a stejné tříměsíční lhůtě v obou letech jde o dvě zálohy po 23 700 Kč se splatností 15. června a 15. prosince. Výstup `--data` a doklad je uvádějí v `platby.posledniZnamaDan` a `platby.zalohyDalsiObdobi` s měsícem splatnosti. Varianta s daní rovnou paušální dani má pomlčky. [Předpoklady výpočtu záloh](hranice-modelu.md#roční-daň-a-peněžní-tok)

Volitelný objekt `tok` obsahuje obě částky `prijato` a `zaplaceno` za rok v Kč, před DPFO. U DPP zadejte hrubou odměnu. U mzdy vyjděte z peněžní částky před sraženou DPFO, u mezd zadaných v `mzdyPoMesicich` z hrubé mzdy. Do plateb zahrňte i peněžní dary, zaplacené úroky a letošní nákupy. Směna či dřívější pořizovací cena do letošních plateb nevstupují. Tabulka odečte od tohoto toku roční daň po zohlednění nároku na bonus. Při mzdě 600 000 Kč a peněžním daru 10 000 Kč dá `{"prijato":600000,"zaplaceno":10000}` po roční DPFO 532 340 Kč. Výsledek časově přiřazuje daň k roku výpočtu. Bez objektu `tok` částku nelze určit.

## Zdravotní pojistné OSVČ

`zdravotniMinimumMesicu` je počet kalendářních měsíců roku, ve kterých pro OSVČ platil minimální vyměřovací základ (řádek 6 přehledu pro zdravotní pojišťovnu). Měsíc se nezapočte, pokud po celý kalendářní měsíc poplatník nebyl OSVČ, měl jako OSVČ nárok na nemocenské či peněžitou pomoc v mateřství (v roce 2026 také na dlouhodobé ošetřovné), anebo pro něj platila výjimka z minima. Výjimku má zaměstnanec, který ze zaměstnání odvádí pojistné aspoň z minimálního vyměřovacího základu zaměstnance, osoba, za kterou platí pojistné stát, držitel průkazu ZTP nebo ZTP/P a osoba v důchodovém věku bez nároku na důchod (§ 3a odst. 3 a 4 zákona č. 592/1992 Sb.). Hodnota 12 tedy znamená činnost po celý rok bez výjimky, hodnota 0 výjimku po celý rok. V roce 2025 lze do `jinaVyjimka` zahrnout i osobní celodenní péči splňující tehdejší § 3 odst. 8 písm. c). U varianty, která byla aspoň část roku v paušálním režimu a nesplnila § 7a, použije CLI vždy 12 měsíců (§ 3a odst. 7 věta druhá). Tabulka pak přidá roční pojistné a při zadaném objektu `tok` také peněžní tok po dani i pojistném.

Pro měsíční rozpis u jedné pojišťovny slouží `pojistne.zdravotniZalohy`. Seznam `cinnost` obsahuje měsíce výkonu (výchozí celý rok). Do `stat`, `zamestnaniSMinimem` a `jinaVyjimka` patří celé měsíce splňující odpovídající výjimku podle § 3a. Z nich model odvodí také počet měsíců s ročním minimem. Při `zahajeni:true` činí povinná měsíční záloha s minimem 3 143 Kč za rok 2025 a 3 306 Kč za rok 2026. U pokračující činnosti platí `dosavadniZaloha` alespoň v nové minimální výši do měsíce, za který již platí nový `prehled` s poli `mesic`, `vymerovaciZaklad` a `mesicuVykonu`. Do `mesic` patří měsíc podání nebo zákonné lhůty podle § 8 odst. 2. Případná individuálně povolená snížení záloh se neposuzují. Volitelné `zaplaceno` je skutečně započtená platba za rok. [VZP k výjimkám od roku 2026](https://www.vzp.cz/o-nas/tiskove-centrum/otazky-tydne/ktere-osvc-nemusi-hradit-zalohy-v-roce-2026)

V roce 2025 u pokračující činnosti může mít státní pojištěnec nulové roční minimum a současně platit zálohu z předchozího přehledu. V prvním roce činnosti státní pojištěnec zálohy neplatí. Do `zamestnaniHlavniZdroj` zadejte měsíce souběhu se zaměstnáním, kdy SVČ nebyla hlavním zdrojem příjmů (§ 8 odst. 3 v roce 2025). Pole `zamestnaniSMinimem` určuje roční minimum samostatně. Do `neschopnost` patří celé měsíce pracovní neschopnosti nebo karantény pro zproštění zálohy podle § 7 odst. 2. Nárok na dávku rozhodný pro krácení ročního minima se zadává v `jinaVyjimka`. V roce 2026 se zálohy neplatí ani v dalších měsících bez minima podle § 3a.

## Důchodové pojistné OSVČ

Pro šest měsíců hlavní a šest měsíců vedlejší činnosti bez vyloučení stačí zadat `"pojistne": {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6}`. Každý měsíc výkonu patří k jednomu druhu. Pokud důvod pro vedlejší činnost trval alespoň po část doby výkonu v daném měsíci, počítá se měsíc jako vedlejší (§ 9 odst. 7 zákona č. 155/1995 Sb.). Měsíc se do minima nezapočte, pokud měla jako OSVČ po celou dobu výkonu činnosti v daném měsíci nárok na výplatu nemocenského, peněžité pomoci v mateřství nebo dlouhodobého ošetřovného (§ 5b odst. 2 zákona č. 589/1992 Sb.). Vedlejší je činnost například při zaměstnání, při nároku na výplatu invalidního důchodu, po přiznání starobního důchodu, při osobní péči o dítě do 4 let a u nezaopatřeného dítěte (§ 9 odst. 6 zákona č. 155/1995 Sb.). Tabulka pak přidá účast na pojištění, vyměřovací základ a roční pojistné, u vedlejší činnosti také rozhodnou částku. Peněžní tok po dani a pojistném odečte ta pojistná, o která varianta žádá.

Další pole objektu `pojistne` popisuje [Důchodové pojistné OSVČ](hranice-modelu.md#důchodové-pojistné-osvč): `zahajeniOsvc` pro snížené minimum po zahájení činnosti, `zakladyZeZamestnani` pro souběh se zaměstnáním a `starobniDuchodMesicu` pro slevu při výplatě starobního důchodu.

Dobrovolné volby zadejte jako `pojistne.duchodovaPrihlaska` (přihláška k účasti při vedlejší činnosti pod rozhodnou částkou) a `pojistne.duchodovyUrcenyZaklad` (roční vyměřovací základ určený nad povinnou výši). Tabulka přidá řádek `duchodove: navic proti povinnemu`. Celoroční vedlejší činnost se základem 110 000 Kč zaplatí s přihláškou 18 877 Kč místo nuly. Hlavní činnost se základem 600 000 Kč a určeným základem 400 000 Kč zaplatí 116 800 Kč místo 96 360 Kč. Určený základ pod povinným základem, nad ročním maximem nebo bez účasti skončí chybou. Volby vyžadují jediný druh činnosti a běžný režim.

Měsíční rozpis záloh přidá `pojistne.duchodoveZalohy`. Objekt `prehled` uvádí `mesic` podání přehledu v běžném roce, `danovyZaklad` předchozího roku a `mesicuVykonu`. Od následujícího měsíce platí záloha z 55 % průměrného měsíčního základu, do té doby `dosavadniZaloha`, vždy aspoň ve výši minimální zálohy daného měsíce. Při základu 600 000 Kč za dvanáct měsíců vychází 8 030 Kč. Seznam `mesice` omezí rozpis na měsíce, za které se záloha platí (výchozí celý rok). Volitelné `zaplaceno` doplní řádek doplatku nebo přeplatku proti ročnímu pojistnému. Rozpis vyžaduje jediný druh činnosti a běžný režim. [Předpoklady rozpisu](hranice-modelu.md#důchodové-pojistné-osvč)

## Zdravotní pojistné OBZP

Objekt `obzp` obsahuje příznak `trvalyPobyt` v ČR a tři seznamy měsíců `zamestnani`, `osvc` a `stat`. Uveďte i prázdné seznamy. Do seznamu patří měsíc s alespoň jedním dnem zaměstnání zakládajícího účast, samostatné činnosti nebo platby státem.

## Paušální režim

`pausalniRezim` přidá rozhodné příjmy, přípustná pásma, měsíční paušální zálohu zvoleného pásma a úhrn záloh za měsíce v režimu. Je-li daň rovna paušální dani, přidá také pásmo, které určuje její výši, paušální daň, obě pojistná, jejich součet a rozdíl proti předepsaným zálohám zvoleného pásma. Záporné číslo říká, o kolik tyto zálohy převyšují roční částku modelu. Řádek `saldo pri radne uhrade stejneho pasma` vyjadřuje výsledek podle pokynu Finanční správy za předpokladu plné úhrady předepsaných záloh. Pro tento případ CLI se zadaným `tok` vypíše také částku, která poplatníkovi po těchto platbách zbude. Řádky běžné DPFO pak mají pomlčku a peněžní tok odečte paušální daň a pojistná. Není-li daň rovna paušální dani, tabulka uvede všechna nesplněná písmena § 7a odst. 1 a jejich důvody. Varianta se zdaní běžně. Stejná varianta vypočte i roční zdravotní a důchodové pojistné. Pro důchodové pojištění se bez dalších údajů předpokládá hlavní činnost po dobu uvedenou v `mesicu`. Pokud se počet měsíců pro minimum liší nebo OSVČ v přehledu dokládá vedlejší činnost, zadejte odpovídající pole v `pojistne`. [Hranice paušálního režimu](hranice-modelu.md#paušální-režim)

Při nesplnění § 7a můžete do `pausalniRezim` doplnit například `"zaplaceneZalohy": {"dan": 1200, "duchodove": 69072, "zdravotni": 39672}`. Pole `dan` je skutečně zaplacená daňová část paušálních záloh pro řádek 86 přiznání. Obě pojistné částky převezměte z evidence příslušného příjemce. Volitelná pole `srazeneZalohy`, `ostatniDanoveZalohy` a `vyplaceneBonusy` odpovídají řádkům 84, 85 a 89. Kladné `srazeneZalohy` současně aktivují výjimku podle § 38b. Do `ostatniDuchodoveZalohy` a `ostatniZdravotniZalohy` patří ostatní zálohy započitatelné za stejný rok po případných vratkách. Všech pět volitelných polí má výchozí hodnotu 0 Kč. Kladný výsledek je doplatek, záporný je přeplatek nebo částka k výplatě po započtení bonusu. Peněžní tok odečte celou roční povinnost jednou. [Pokyny k přiznání za rok 2026, 7. oddíl](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf)

Od roku 2027 přidá `"prirazka": true` přirážku zprošťující evidence tržeb (§ 2b): 1 400 Kč za každý měsíc v režimu k záloze, k paušální dani i k dani při nesplnění § 7a (§ 16ab odst. 4 až 6). Pole vyžaduje zvolené první pásmo, splnění podmínek přihlášení přebírá ze vstupu. Tabulka roku 2027 nese řádek `pausalni: prirazka za rok § 2b a § 16ab/4`. První pásmo s přirážkou za celý rok 2027 stojí 132 718 Kč místo 115 918 Kč.

## Měsíční paušální záloha

Měsíční zálohu spočítá `lake exe dpfo pausalni-zaloha 2027 1`. Příkaz vypíše daň, obě pojistná i součet. Platné přihlášení k EET OFF zadáte například volbou `--eet-off 1000000`, jejímž argumentem jsou rozhodné příjmy z předchozího roku. V prvním pásmu se záloha zvýší z 9 661 na 11 061 Kč. Druhé a třetí pásmo činí 16 745 a 27 139 Kč. Za rok 2026 lze stejným příkazem spočítat zálohu po novele. Roční varianta za rok 2027 s `pausalniRezim` vypíše stejné měsíční zálohy. Roční přiznání v JSON má volitelný kořenový klíč `rok` s výchozí hodnotou 2026. [Finanční správa k zálohám na rok 2027](https://financnisprava.gov.cz/cs/financni-sprava/media-a-verejnost/tiskove-zpravy-gfr/tiskove-zpravy-2026/pausalni-dan-2027-nove-zalohy-a-moznost-eet-off)

## Obrat pro registraci k DPH

Příkaz `lake exe dpfo dph <soubor.json>` vypíše roční obrat a den vzniku plátcovství podle § 4a a § 6 zákona č. 235/2004 Sb. Vstup může mít podobu `{"rok":2026,"drivejsiPlatcovstvi":false,"plneni":[{"datum":"2026-09-10","uplata":2536501}]}`. Úplata je částka bez daně za uskutečněnou službu. Dnem plátcovství v příkladu je 11. září 2026. Při přesných 2 536 500 Kč a bez dalšího plnění vznikne plátcovství 1. ledna 2027. Volba `drivejsiPlatcovstvi` potvrzuje včas podanou přihlášku s volbou podle § 6 odst. 2 písm. a).

## Další příkazy

- `python3 tools/proposals.py <soubor.json>` porovná zadané profily s místními verzemi sněmovních tisků. [Výběr tisku a čtení avíza](aviza.md)
- `lake exe dpfo radky` vypíše jako seznam JSON všechny řádky, které tabulka umí zobrazit, s jedním zástupcem za měsíc, plátce, rok ztráty a nemovitou věc. Z něj se počítá, které řádky porovnává některý [vnější případ](overeni.md#přehled-a-pokrytí).

## Doklad v JSON

Příkaz `lake exe dpfo --json examples/varianty.json` vrátí použitý rok a pro každou variantu částky, řádky, jména použitých deklarací a stálé identifikátory výkladů. Společný slovník `pravidla` obsahuje pro každou uvedenou deklaraci druh, ustanovení, znění, ELI uzlu a doslovný text. Slovník `vyklady` uvádí text komentáře a jeho umístění v kódu. U stejného uzlu použitého v obou letech odkazuje doklad na znění účinné pro daný rok. Přechodná ustanovení si ponechávají vlastní znění.

Kořenové `korekce` uvádí zvolený režim. U každé varianty je `korekce` seznam skutečných změn, při shodě prázdný.
Každá položka má `id`, `radek`, hodnoty `presne` a `podleFormulare`, `duvod`, cestu k záznamu `doklad`,
seznam roků `overenoProObdobi` a příznak `overeno` pro aktuální výpočet. Necelé hodnoty mají tvar
`{"citatel":838017,"jmenovatel":5}`. Částky jsou v Kč, koeficient řádku 324 v procentech. U něj `stat`
a `polozka` odkazují na prvek `zapocetZahranicniDane` s indexem od nuly. Hodnoty popisují vždy jeden krok
po předchozích úpravách. Celý výpočet bez všech úprav získáte volbou `"zadne"`. Pole `omezeniKorekci` zůstává pro kompatibilitu prázdné. Příkaz `lake exe dpfo korekce` vypíše seznam pravidel, záznamů a ověřených období.

Při změně pásma během vypořádání najdete v dokladu částky obou použitých pásem. Například u živnostníka s tržbami 1,6 milionu Kč, který platil zálohy prvního pásma a oznámil druhé pásmo, doklad propojí měsíční zálohy s částkami prvního pásma a roční povinnost s částkami druhého pásma.

V `castky` je daň po bonusu, obě pojistná OSVČ, OBZP, pojistné zaměstnance z měsíčních mezd, součet odvodů a čistý tok při zadaném objektu `tok`. Neuplatněné pole má hodnotu `null`. Paušální režim používá roční částky vypočtené z jeho základů. Objekt `platby` obsahuje měsíční platby a zúčtování podle vyplněných vstupů. V `radky` jsou celé částky čísla, zlomky mají celočíselný `citatel` a `jmenovatel`. Doklad se vypíše na standardní výstup a vzniká lokálně nad zdrojovými soubory repozitáře.

## Citlivost varianty

`python3 tools/sensitivity.py examples/varianty.json --varianta 7 --pole ostatni.cpPrijmy --krok 1` přepočte příjem o korunu níže a výše. U celokorunového hodnotového testu uvede obě sousední částky, změnu odvodů, změnu toku a deklaraci v dokladu. U akcií zadejte například `--pole 'ostatni.akcie[0].prevod'` pro porovnání posledního dne před splněním časového testu s prvním dnem po něm. Pro příjmy OSVČ s vedlejší účastí hledá nástroj hranici přímo voláním modelu. Přehled všech hranic varianty najednou dává `tools/reserves.py`. Celoroční zisk 117 520 a 117 521 Kč v ukázce odpovídá tržbám 217 520 a 217 521 Kč při výdajích 100 000 Kč.

Přesun klasifikace umožňuje např. `--presun najem.prijmy osvc.zivnost` nebo `--presun kapital.ostatni ostatni.prilezitostne`. Volitelná `--castka-presunu` omezí přesun na část příjmu. `--podminka 'ostatni.kryptoPrevody[0].casovyTest'` obrátí potvrzení doby držby. Při změně tržby se stejně změní přijaté peníze v zadaném toku, při změně skutečných výdajů platby. Jinou vazbu lze určit volbou `--tok prijato|zaplaceno|beze-zmeny`. Přesun mezi paragrafy a změna podmínky zachovávají hotovost. Výstup označuje nejbližší z nalezených hranic pro každé posuzované pole samostatně.

U cenných papírů hledá přepínač `--krok 0.01` sousední příjmy po haléřích. Je-li zadán i `cpUhrn`, zůstává při posunu příjmu zachován rozdíl mezi úhrnem všech převodů a zadanými krátkodobými příjmy. Například při dalších převodech za 0,50 Kč stačí posun krátkodobého příjmu z 99 999,50 na 99 999,51 Kč. Přehled přičte změnu hotovosti k čistému toku s haléřovou přesností.

## Rezervy do zákonných hranic

`python3 tools/reserves.py examples/varianty.json --varianta 7` vypíše všechny hranice, které model u varianty měří: rozhodné příjmy pásem a úhrn ostatních příjmů v paušálním režimu, hranici vyšší sazby, 200 Kč podle § 38b, minimum a strop darů, spoření na stáří, úroky z úvěru na bydlení, hodnotové testy cenných papírů, kryptoaktiv a příležitostných příjmů, příjem manžela, příjem pro daňový bonus, rozhodnou částku vedlejší činnosti, maximální vyměřovací základ a obrat pro DPH. Hodnoty mezí pocházejí z konstant modelu a výstup `--data` je uvádí u každé varianty v seznamu `hranice`.

- `druh` rozlišuje strop (nad ním se částka dál nezapočte), mez (překročením se mění režim) a práh (výhoda vznikne až jeho dosažením).
- `rezerva` je vzdálenost veličiny od hranice na straně, na které podmínka platí. Záporná rezerva znamená, že je veličina na druhé straně.
- `zmenaPole` říká, o kolik korun se musí změnit první pole vstupu, které veličinu ovlivňuje, aby hranice změnila stav. Sloupce za hranicí porovnávají sousední hodnoty. U cenných papírů s haléřovou částí v `cpPrijmy` nebo `cpUhrn` je krok jeden haléř, jinak jedna koruna. O stejnou částku se posouvá i zadaný úhrn.
- Když změně brání pevný `duchodovyUrcenyZaklad`, u hranice se zobrazí `omezeni`. Zpráva uvede všechny takové hranice zvlášť.

Varianta `CP 100 000` má u cenných papírů rezervu 0 Kč a další koruna sníží čistý tok o 7 499 Kč. Obrat pro DPH nástroj odhaduje příjmy ze samostatné činnosti a dopad registrace nepočítá. Limity spolupráce podle § 13 hlídá už kontrola vstupu. Přepínač `--json` vrátí stejné údaje strojově.

## Zpětný výpočet

`python3 tools/goal_seek.py vstup.json --pole osvc.zivnost --cil 600000 --do 1500000` najde hodnoty pole, při kterých sledovaná částka dosáhne cíle. Výchozí částkou je `tokPoOdvodech`, volba `--castka` nabízí i `odvody`, `danPoBonusu`, `zdravotni` a `duchodove`. Přepínač `--nejvyse` hledá hodnoty, při kterých částka cíl nepřekročí, a `--proti 2` sleduje rozdíl proti jiné variantě téhož souboru.

Výstup uvádí souvislé intervaly s částkou na obou krajích a se sousední hodnotou za každým krajem. Čistý tok není všude rostoucí. Cíl proto může splnit víc oddělených intervalů. Položka `pruchod` uvádí `uplny`, pokud nástroj vyhodnotil každou korunu rozsahu, jinak `priblizny`. Jen při úplném průchodu prázdný seznam vylučuje řešení. Úplný průchod vynutí `--krok 1`. Celoroční hlavní živnost s 60% paušálem a s tokem rovným tržbám dosáhne za rok 2026 čistých 600 000 Kč poprvé při tržbách 711 570 Kč.

## Průběh odvodů přes rozsah příjmu

`python3 tools/income_profile.py vstup.json --pole osvc.zivnost --do 1500000` projde pole po kroku `--krok` (výchozí 1 000 Kč) a vrátí pro každou variantu:

- `useky` se stálou sazbou změny odvodů v procentech pole, s odvody a čistým tokem na obou krajích,
- `skoky` mezi sousedními korunami s hranicí modelu, která při nich změnila stav,
- `poklesyToku`, tedy skoky, při kterých čistý tok klesne.

Kořenový seznam `pruseciky` uvádí hodnoty, od kterých se pořadí dvou variant podle odvodů obrátí. Přepínač `--csv` vypíše úseky jako tabulku.

Průchod nejdřív rozdělí rozsah tam, kde podíl příjmů změní mez paušálního pásma. Pak dohledá změny stavu mezi vzorky na korunu. Skoky a změny sazby hledá také podle odchylky od přímky mezi body kroku. Krátký úsek mezi vzorky může uniknout. Položky `pruchod` a `krok` mají stejný význam jako u zpětného výpočtu. U CSV se upozornění na přibližný průchod vypíše na chybový výstup. Odchylku do 40 Kč neodliší od schodů, které do odvodů vnáší zaokrouhlení základu daně na stovky. Bod, ve kterém se mění jen sazba, proto zúží jen na okolí zlomu a mezi dva sousední úseky může vložit krátký přechodový úsek.

## Zpráva o variantách

`python3 tools/report.py vstup.json` sestaví z dokladu srovnání variant v Markdownu, s přepínačem `--html` jako samostatnou stránku. Zpráva uvádí:

- pořadí variant podle čistého toku a varianty bez toku podle odvodů,
- složení odvodů a rozdíly proti základu, které spočítal model,
- pravidla, která nepoužily všechny varianty, s citací a zněním,
- podmínky převzaté ze vstupu a použité výklady,
- tři nejbližší hranice každé varianty se změnou odvodů a toku za hranicí.

Text je šablona nad daty. Každé číslo zprávy stojí v dokladu nebo v přepočtu hranic z `tools/reserves.py` a dva běhy nad stejným vstupem dají stejný soubor. Zpráva nad skutečnými částkami patří mimo repozitář.

## Paušální režim na další rok

`python3 tools/flat_regime.py rezim.json` porovná pro odhad roku výdaje paušálem, skutečné výdaje a každé přípustné pásmo paušálního režimu. Vstup má podobu `{"rok":2026,"predchoziRok":{"osvc":{"zivnost":950000}},"odhad":{"osvc":{"zivnost":1000000},"osobni":{"deti":[false,false]},"pojistne":{"duchodoveHlavniMesicu":12,"zdravotniMinimumMesicu":12}},"skutecneVydaje":553656}`. Objekt `predchoziRok.osvc` nese příjmy končícího roku ve stejném členění jako roční výpočet, `odhad` je varianta odhadovaného roku bez `pausalniRezim` a volitelné `skutecneVydaje` odhad skutečných výdajů.

Do `predchoziRok` patří povinné `osvc` a volitelně `nazev` a `kapital`. Úroky z podnikatelského účtu zadejte do `kapital.urokyPodnikatelskehoUctu`. Přičítají se k příjmům pro výběr pásma, běžné výnosy z `kapital.ostatni` nikoli. V `odhad.pojistne` zadejte `zdravotniMinimumMesicu` a měsíce hlavní či vedlejší činnosti pro důchodové pojistné. Bez vyčíslení obou pojistných nástroj režim nedoporučí. Vypočtenou nulu do porovnání zahrne.

Z příjmů předchozího roku nástroj určí pásma, která lze zvolit (§ 2a odst. 1 písm. b) a odst. 4). Živnost s příjmy 1 500 001 Kč první pásmo v nabídce nemá. Každou volbu spočítá roční model a seřadí je podle odvodů. Pásmo, u kterého by odhad nesplnil § 7a, se zdaní běžně, výstup to uvede s důvodem a volbou není. V ukázce vychází se skutečnými výdaji 553 657 Kč stejných 109 928 Kč jako první pásmo, s výdaji o korunu nižšími je pásmo o korunu levnější a nejnižší odvody 95 540 Kč mají výdaje paušálem.

Řádky `Odstup` říkají, o kolik Kč se smí každé pole odhadu pohnout dolů a nahoru, než se nejlepší volba změní, a která volba ji vystřídá. Poslední řádek uvádí lhůtu oznámení o vstupu do paušálního režimu nebo o změně pásma, tedy desátý den roku posunutý na pracovní den. Pro rok 2026 je to pondělí 12. ledna. Volba `--json` vypíše stejné údaje strojově. [Předpoklady](hranice-modelu.md#paušální-režim)

## Platební kalendář

`python3 tools/payment_calendar.py vstup.json --varianta 1 --lhuta 4` sestaví chronologický seznam plateb a podání jedné varianty. Volba `--lhuta` je lhůta přiznání v měsících podle § 136 daňového řádu: 3 (výchozí), 4 při pozdějším elektronickém podání nebo 6 při podání poradcem. Každý řádek uvádí den, událost, částku, příjemce a ustanovení. Den, který připadl na sobotu, neděli nebo svátek, je posunut na nejbližší pracovní den a řádek vypíše i původní den.

Do kalendáře patří zálohy na důchodové pojistné splatné do konce měsíce a zdravotní zálohy splatné do osmého dne následujícího měsíce, obojí podle rozpisů `pojistne.duchodoveZalohy` a `pojistne.zdravotniZalohy`, dále paušální zálohy do dvacátého dne měsíce, přiznání s doplatkem daně, při povinném přiznání oba přehledy do měsíce po jeho lhůtě, doplatky pojistného do osmi dnů po podání přehledu a zálohy na daň v dalším zálohovém období. Doplatek daně vyžaduje `platbyDane` a doplatky pojistného pole `zaplaceno` v rozpisu záloh. Bez nich řádek uvede celou roční částku a řekne to. Volby `--podani-prehledu-duchodove` a `--podani-prehledu-zdravotni` zadají den skutečného podání přehledu, jinak se počítá s posledním dnem lhůty. Pod seznamem stojí lhůta oznámení o vstupu do paušálního režimu nebo o změně pásma pro následující rok.

Pokud se paušální daň určí podle jiného pásma, kalendář odliší oznámení za skončený rok (§ 38ldb) od změny pásma na další rok. Při zvýšení pásma uvádí splatnost doplatku, při snížení den vyměření. U obou nese událost `zaRok`, `zvolenePasmo` a `vyslednePasmo`. Hodnota `castka: null` u vypořádání znamená, že skutečnou částku je třeba ověřit u správce daně.

Zálohy podle § 38a se řídí dvěma lhůtami. Období začne po posledním dni lhůty za počítaný rok (`--lhuta`) a skončí posledním dnem lhůty za následující rok (`--dalsi-lhuta`, výchozí stejná). Příkaz `terminy` jim říká `lhutaPriznani` a `dalsiLhutaPriznani`. Při šestiměsíční lhůtě za rok 2025 může být červnová záloha 2026 splatná ještě podle daně za rok 2024. Samostatný kalendář za rok 2025 její výši nezná a neuvádí ji.

Bez povinnosti podat přiznání je lhůta přehledu pro zdravotní pojišťovnu 8. dubna a pro ČSSZ 31. července následujícího roku bez ohledu na `--lhuta`. Při dani rovné paušální dani oba přehledy odpadají. Byl-li poplatník v paušálním režimu třeba jen část roku a podmínky paušální daně nesplnil, pro doplatek se i dřívější podání počítá k poslednímu dni lhůty. U platby uvádí JSON den podání `podaniPrehledu` a den pro výpočet splatnosti `rozhodnePodani`. Samostatný příkaz `terminy` přijímá pro tyto výjimky přepínače `bezPriznani` a `nesplneniPausalu`.

Živnost s elektronickým přiznáním za rok 2026 podává přiznání a platí doplatek daně do pondělí 3. května 2027, protože 1. květen je sobota. Oba přehledy podává do 3. června 2027 a doplatky pojistného platí do 11. června 2027. Součet záloh a doplatku se rovná roční částce varianty. Samotné lhůty bez částek vypíše `lake exe dpfo terminy soubor.json` se vstupem `{"rok":2026,"lhutaPriznani":4}`. [Předpoklady](hranice-modelu.md#lhůty-a-splatnost)

## Výpočet přes více let

`python3 tools/years.py roky.json` spočítá po sobě jdoucí roky a hodnoty, které jeden rok předává dalšímu, zapíše do vstupu následujícího roku. Vstup má podobu `{"roky":[{"rok":2025,"varianta":{…}},{"rok":2026,"mesicPrehledu":5,"zmeny":{"osvc":{"zivnost":530000}}}]}`. První rok nese celou variantu ve tvaru ročního výpočtu. Další rok ji uvede znovu, nebo zapíše jen `zmeny` proti předchozímu roku: objekty se spojují a hodnota `null` pole odebere. Znovu zadejte údaje vázané na jediný rok, pokud je chcete použít i v dalším roce. Nedědí se `osvc.prechod`, `pausalniRezim.oznamenePasmo`, `pausalniRezim.zaplaceneZalohy`, `drivejsiZtraty`, `platbyDane` ani oba rozpisy záloh v `pojistne`. Údaj `pojistne.zahajeniOsvc` se dědí, a snížené minimum po zahájení činnosti proto platí jen v letech, kterým náleží.

Mezi roky nástroj přenáší:

- nevyužitou ztrátu a zůstatky dřívějších ztrát do `drivejsiZtraty` v celých Kč (§ 34 odst. 1), pětiletá lhůta běží i v roce s daní rovnou paušální dani, kdy se ze ztráty nic nečerpá,
- zálohy na daň podle § 38a do `platbyDane.ostatniDanoveZalohy` roku splatnosti podle stejného kalendáře. U každého záznamu v `roky` lze zadat `lhutaPriznani` za daný rok v měsících (3, 4 nebo 6, výchozí 3). Zálohy z daně před začátkem řady nástroj nezná, ručně zadaná částka za rok má přednost,
- dílčí základ § 7 a zdravotní vyměřovací základ do `prehled` obou rozpisů záloh spolu s prosincovou zálohou jako `dosavadniZaloha`, je-li u roku uveden `mesicPrehledu`.

Počet měsíců výkonu pro důchodové zálohy přebírá nástroj z `platby.duchodoveMesicuVykonu` v ročním výpočtu. Sčítá se hlavní i vedlejší činnost včetně měsíců vyloučených pro roční minimum. V roce s paušálním režimem se běžné zálohy podle § 38a do plateb automaticky nepřidají. Při nesplnění podmínek uveďte skutečné úhrady včetně případných `ostatniDanoveZalohy` v `pausalniRezim.zaplaceneZalohy`.

Hodnotu zadanou ve vstupu roku nástroj nepřepíše a uvede to. U zaměstnání bez objektu `platbyDane` zálohy na daň nepřenese, protože nezná sražené zálohy. Výstup obsahuje tabulku po letech se součtem za období, u každé přenesené hodnoty rok původu a zdrojový řádek a v `--json` také úplný vstup každého roku. Ten lze spočítat samostatně a výsledek se shodne. Při mzdě 600 000 Kč a ztrátě ze samostatné činnosti 80 000 Kč v roce 2025 se v roce 2026 se základem § 7 ve výši 50 000 Kč uplatní 50 000 Kč a 30 000 Kč zbude.

Volba `--presun osvc.zivnost 100000 --z-roku 2025` přesune částku pole z uvedeného roku do následujícího a vypíše změnu odvodů v obou letech i celkem. Bez `--z-roku` přesouvá z prvního roku. [Předpoklady](hranice-modelu.md#roční-daň-a-peněžní-tok)

## Rok bez vyhlášených parametrů

Rok, pro který ještě nevyšlo nařízení vlády o průměrné mzdě ani sdělení o minimální mzdě, spočítá roční výpočet s polem `odhad`: `{"rok":2028,"odhad":{"rustPrumerneMzdy":5,"rustMinimalniMzdy":10},"varianty":[…]}`. Použije pravidla posledního zavedeného období (2027), jiné období určí `pravidlaRoku`. Každou mzdu zadejte právě jedním způsobem: ročním růstem v procentech (`rustPrumerneMzdy`, `rustMinimalniMzdy`), nebo přímo částkou (`prumernaMzda`, `minimalniMzda`). Růst se skládá po letech od vyhlášené hodnoty a výsledek se zaokrouhlí na celé Kč nahoru, takže 48 967 Kč období 2026 při 5 % dá za dva roky 53 987 Kč. Rozhodný příjem dohody o provedení práce se odvodí jako čtvrtina průměrné mzdy zaokrouhlená na pětisetkoruny dolů, jinou hodnotu zadá `rozhodnyPrijemDohody`.

Tabulka začíná řádkem `ODHAD` s použitým předpokladem. Výstup `--data` i doklad `--json` nesou objekt `odhad` s rokem pravidel a všemi třemi částkami. Doklad cituje pravidla zvoleného období, vynechá citace vyhlášených hodnot, které předpoklad nahradil, a vyjmenuje je v `odhad.nahrazeneDeklarace`. Odhad s nulovým růstem má stejné parametry jako poslední vyhlášený rok. Víceletý výpočet přijme `odhad` u kteréhokoli roku a sloupec označí.

`python3 tools/estimate.py vstup.json` provede zpětnou zkoušku na roce, který už vyhlášené parametry má. Vstup `{"rok":2026,"odhad":{"pravidlaRoku":2025,"prumernaMzda":48967,"minimalniMzda":22400},"varianty":[…]}` spočítá rok 2026 podle pravidel období 2025 se skutečnými mzdami i podle vyhlášených pravidel. U každé varianty vypíše řádky, které se liší, a ustanovení, jejichž citace se mezi oběma obdobími změnila. Rozdíl bez změněného ustanovení ukončí nástroj chybou. Živnost s minimálními zálohami vyjde v obou výpočtech na 142 708 Kč, s rozpisem záloh se liší zálohy do června 2026 podle přechodného ustanovení zákona č. 90/2026 Sb. [Předpoklady](hranice-modelu.md#rok-bez-vyhlášených-parametrů)

## Prodej akcií po jednotlivých nákupech

`python3 tools/share_lots.py akcie.json` vyhodnotí držené nákupy akcií ke zvolenému dni prodeje. Vstup má podobu `{"rok":2026,"denProdeje":"2026-12-15","trzba":80000,"varianta":{"zamestnani":600000},"nakupy":[{"nazev":"A","nabyti":"2025-06-01","porizovaciCena":50000,"trzniCena":80000}]}`. Pole `varianta` nese ostatní příjmy roku ve stejném tvaru jako varianta ročního výpočtu, včetně už proběhlých prodejů v `ostatni.akcie`. Každý nákup má `nabyti`, `porizovaciCena`, odhad `trzniCena` a volitelné `vydaje` a `nazev`. Nástroj přijme nejvýše deset nákupů, protože zkouší každou jejich kombinaci.

U každého nákupu výstup uvede první den osvobození po třech letech držby (§ 4 odst. 1 písm. u)) a změnu ročních odvodů při jeho samostatném prodeji. Nákup z 15. 3. 2024 je osvobozen od 16. 3. 2027, v den výročí ještě ne. Nad seznamem stojí rezerva ročního úhrnu 100 000 Kč (písm. t)) před plánovaným prodejem. Pro požadovanou `trzba` nástroj vybere kombinaci nákupů s nejnižší daní a při shodě tu s nižší tržbou. Dva krátce držené nákupy s tržbou po 80 000 Kč stojí při prodeji v jednom roce 10 500 Kč, protože úhrn 160 000 Kč limit přesahuje.

Řádek o rozdělení přes konec roku zkouší prodat část nákupů ke dni `denDalsihoRoku` (výchozí 2. leden) a sčítá daň obou let. Druhý rok počítá se stejnou variantou bez letošních prodejů. Stejné dva nákupy prodané v prosinci 2025 a v lednu 2026 jsou oba osvobozeny. Rozdělení vyžaduje podporu obou roků. U prodeje v roce 2026 lze část přesunout do roku 2027. U prodeje v roce 2027 nástroj vyhodnotí letošní možnosti a u rozdělení ohlásí chybějící rok 2028. Každou navrženou kombinaci lze ověřit ročním výpočtem nad `ostatni.akcie`, nástroj sám jiný výpočet neprovádí. Volba `--json` vypíše stejné údaje strojově. [Předpoklady](hranice-modelu.md#ostatní-příjmy-a-osvobození)

## Rozdělení v domácnosti

`python3 tools/household.py domacnost.json` projde rozdělení společných položek mezi dva manžele a seřadí je podle odvodů domácnosti. Vstup má podobu `{"rok":2026,"osoby":[{"nazev":"A","zamestnani":600000},{"nazev":"B","najem":{"prijmy":300000}}],"deti":[{},{}],"uroky":{"uroky":150000}}`. Položky `osoby` jsou běžné varianty bez dětí, úroků a spolupráce. Seznam `deti` uvádí děti domácnosti v pořadí pro § 35c, každé s volitelným `ztpp` a `mesice`. Objekt `uroky` obsahuje pole úroků z oddílu [Odpočty](#odpočty) za celou domácnost. Volitelná `spoluprace` má podobu `{"vlastnik":1,"mesicu":12,"podily":[0,10,20,30,40,50]}` a zkouší uvedená procenta podílu spolupracujícího manžela.

Nástroj zkouší každé dítě u jednoho z rodičů (§ 35c odst. 9), úroky u jednoho z manželů nebo rovným dílem (§ 15 odst. 4) a každý zadaný podíl spolupráce. Pořadí dítěte platí za domácnost bez ohledu na to, kdo ho uplatní. Všechny částky počítá roční model ze stejných variant, jaké lze zadat ručně. Výstup uvádí odvody domácnosti, odstup od nejlepšího rozdělení, rozdělení odmítnutá modelem s jeho zprávou (například překročený limit § 13 odst. 3) a podmínky, které nejlepší rozdělení přebírá ze vstupu. U zaměstnance se mzdou 600 000 Kč a manžela s nájmem 300 000 Kč dají dvě děti u zaměstnance odvody 22 296 Kč, u manžela 59 160 Kč. Úroky 150 000 Kč dají u zaměstnance 37 320 Kč, rovným dílem 47 910 Kč a u manžela 59 160 Kč. Přepínač `--json` vrátí výsledek strojově, `--nejvyse` zkrátí textový výpis. [Předpoklady](hranice-modelu.md#slevy-a-zvýhodnění-na-děti)

## Výplata ze s.r.o. a samostatný základ DPFO

`lake exe dpfo sro <soubor.json>` přijme například `{"rok":2026,"zisk":1000000,"mesicu":12}`. Příkaz najde nejvyšší rovnoměrnou měsíční mzdu, na kterou firma má včetně svých odvodů. Volitelná `mesicniMzda` určí částku přímo. Výstup uvádí u každé varianty hrubé mzdy, obě části pojistného, daň firmy, hrubou dividendu, srážku, roční osobní daň po bonusu a čistou částku. Kladné `rozdilCisteho` znamená, že mzda s dividendou ze zbytku zisku vynese více. Objekt `osobni` má stejný formát jako v ročním přiznání. [Předpoklady srovnání](hranice-modelu.md#mzda-a-dividenda-jednočlenné-sro)

Obě varianty vypisují v `corporateBase` základ zaokrouhlený na tisíce dolů (řádek 270) a v `corporateTax` daň (řádek 290). Pro kontrolu samotné srážky z jedné výplaty přijímá stejný příkaz i `{"rok":2025,"vyplacenyPodil":34732.70}`. Vrátí `zakladSrazky` 34 732 Kč a `srazka` 5 209 Kč. Tento vstup nelze kombinovat se ziskem nebo mzdou.

Volba `"zdravotniPojisteniJinak":false` přičte za měsíce bez mzdy pojistné osoby bez zdanitelných příjmů. Výstup pak uvádí `obzp` a `cistePoObzp` pro obě varianty a `rozdilCisteho` z částek po tomto pojistném. Při zisku 1 000 000 Kč za rok 2026 klesne samá dividenda z 671 500 Kč na 635 212 Kč a minimální mzda 22 400 Kč s 658 178 Kč vychází o 22 966 Kč lépe.

Volba `"hledatMzdu":true` projde všechny měsíční mzdy od minimální mzdy po nejvyšší mzdu z rozpočtu a v objektu `hledani` vypíše mzdu s nejvyšší čistou částkou, částku ze samé dividendy a který z obou konců je výhodnější (`nejlepsi`). Seznam `body` uvádí čistou částku v bodech, kde se mění sklon: minimální mzda, mzda, od které roční daň převýší slevy a zvýhodnění, první mzda s ročním základem po zaokrouhlení na stovky nad hranicí vyšší sazby, maximální vyměřovací základ a nejvyšší mzda z rozpočtu. Volitelný `krokMzdy` (výchozí 1 Kč) průchod zkrátí. Při více než 500 000 krocích skončí výpočet chybou. Hodnota `"krokMzdy":"auto"` zvolí nejmenší celý krok, který se do tohoto limitu vejde. Výslovná `"mesicniMzda":0` znamená samou dividendu i ve mzdové variantě. Seznam zadání místo jednoho objektu vrátí seznam výsledků z jediného volání.

Volba samostatného základu v roční variantě má podobu `"samostatnyZaklad":{"zahranicniDividendy":100000}`. Stejné příjmy se do `kapital` znovu nezadávají. Tuzemskou dividendu s konečnou srážkou vypočítá příkaz `sro`.

Při souběhu se zahraničním příjmem podle § 10 rozdělte položku obecného základu v rámci daného státu. Například `{"stat":"A","prijem":500000,"dan":100000,"sazbaSmlouvy":20,"prijem10":100000,"dan10":20000}` zahrne do ročního zápočtu celou položku. Pro zálohy zůstane příjem 400 000 Kč a zahraniční daň 80 000 Kč. Obě pole s koncovkou `10` zadejte společně, i při nulové dani. Bez nich se celý příjem přiřadí do § 7 až 9. CLI zvlášť kontroluje krytí obou částí příjmy před výdaji. Samostatný základ se pro zálohy vynechá celý.

Daň sraženou v zahraničí započte seznam `zapocetZahranicniDane`. Každá položka má `stat`, `zaklad` (`obecny`, výchozí, nebo `samostatny`), `prijem` po souvisejících výdajích, zaplacenou `dan` a `sazbaSmlouvy`, tedy nejvyšší sazbu v procentech, kterou smlouva o zamezení dvojímu zdanění státu zdroje dovoluje. Sazbu potvrzuje uživatel, texty smluv model nenese. Součet příjmů za všechny státy v obecném základu smí dosáhnout nejvýše zdanitelných příjmů podle § 7 až 10 před výdaji po rozdělení spolupráce. U samostatného základu platí mez zadaných zahraničních dividend. Příjem musí být zároveň zahrnut v příslušném základu, například v `kapital.ostatni` nebo v `samostatnyZaklad.zahranicniDividendy`. Model počítá prostý zápočet za každý stát zvlášť se stropem podle § 38f odst. 2 a tabulka přidá řádky `zapocet § 38f` včetně nezapočtené části. Dividenda 100 000 Kč se sraženou daní 15 000 Kč v samostatném základu má českou daň 15 000 Kč a po zápočtu nulový doplatek. Ze sražených 30 000 Kč se při smluvní sazbě 15 % započte 15 000 Kč a 15 000 Kč zůstane nezapočteno. Obě volby základu lze položit vedle sebe jako dvě varianty. [Předpoklady](hranice-modelu.md#poplatník-a-příjmy)

## OSVČ, nebo s.r.o.

`python3 tools/legal_form.py podnikani.json` položí vedle sebe čistou částku ze stejného podnikání ve všech formách. Vstup má podobu `{"rok":2026,"prijmy":1500000,"vydaje":1000000,"cinnost":"zivnost"}`. Pole `cinnost` je `zivnost`, `remeslo`, `jine` nebo `najemObchodni`. Volitelný objekt `osobni` má stejný formát jako v ročním přiznání, `nakladySro` jsou roční náklady na vedení společnosti a `zdravotniPojisteniJinak:false` přičte společníkovi bez mzdy pojistné osoby bez zdanitelných příjmů. Výstup uvádí výdajový paušál, skutečné výdaje, každé pásmo paušálního režimu, ve kterém je daň rovna paušální dani, a s.r.o. se samou dividendou, s minimální mzdou a s nejvýhodnější mzdou. Řádky OSVČ počítá roční model, řádky s.r.o. příkaz `sro`.

Ukázková živnost vychází 390 072 Kč v prvním pásmu paušálního režimu, 335 876 Kč se skutečnými výdaji, 303 980 Kč s výdajovým paušálem a 335 750 Kč jako s.r.o. se samou dividendou. Volba `--hranice-do 8000000` projde příjmy od zadaných po uvedené při stejných výdajích (síť `--krok`, výchozí 50 000 Kč) a vypíše sousední příjmy, mezi kterými se mění výhodnější forma. U ukázky začíná s.r.o. vyhrávat u příjmů 3 032 500 Kč, tedy při zisku kolem 2 030 000 Kč. Základ daně společnosti se zaokrouhluje na tisíce dolů, těsně u hranice se proto výhodnější forma může po stovkách korun střídat a nástroj hlásí nejvýše jednu změnu v každém úseku sítě. Kandidáty hledá na řidší síti mezd, takže může změnu minout. Před vypsáním porovná vítěze na obou stranách s krokem mzdy `auto`, stejně jako u výchozího příjmu. Při větším kroku než 1 Kč platí výsledek jen pro vyzkoušené mzdy. Shodu mezi OSVČ a s.r.o. označí jako `shoda`. Přepínač `--json` vrátí stejné údaje strojově včetně seznamu předpokladů. [Předpoklady srovnání](hranice-modelu.md#mzda-a-dividenda-jednočlenné-sro)
