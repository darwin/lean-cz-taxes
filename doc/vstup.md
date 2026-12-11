# Vstupní JSON

Příkaz `lake exe dpfo <soubor.json>` vypíše tabulku výpočtu pro několik variant vedle sebe. Tento dokument popisuje formát souboru. Další vstupní pole, například `dpp`, `ostatni.akcie`, `spoluprace`, `obzp` nebo `pojistne.zdravotniZalohy`, popisují u příslušného tématu [Hranice modelu](hranice-modelu.md). [Příklad vstupu](../examples/varianty.json) · [Očekávaný výstup](../examples/varianty.txt)

Soubor se skutečnými částkami držte mimo repozitář.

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

Kořenový objekt musí mít neprázdný seznam `varianty`. Pole `rok` vybere období pro všechny varianty. Přijímá 2025 a 2026, při vynechání se počítá rok 2026. Volitelný text `popis` slouží jako poznámka. V každé variantě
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

## Částky a kontrola vstupu

Neznámý klíč, chybný typ nebo výslovné `null` ukončí výpočet chybou s cestou k poli.

Částky se zadávají jako nezáporná čísla v Kč. U cenných papírů, převodů v `kryptoCasovyTest` a úplat pro obrat DPH lze zadat i haléře, například `100000.01`. Ostatní částky se zadávají v celých Kč, například jako `1000`, `1000.0` nebo `1e3`. Úvodní značku BOM CLI přeskočí.

## Výdaje a děti

`skutecneVydaje` určuje daňové výdaje při volbě `skutecne`. Bez něj CLI tuto volbu odmítne, aby opomenutá částka neznamenala nulové výdaje. Při volbě `pausal` se pole nepoužije a může zůstat pro porovnání variant. `deti` je seznam: prostý `true`/`false` (průkaz ZTP/P) bere
děti v pořadí 1, 2, 3…; objekt `{"poradi": n, "ztpp": b}` určí pořadí dítěte v domácnosti, které rozhoduje
o částce i tehdy, když si rodiče děti rozdělí (§ 35c odst. 1).
Pořadí musí být kladné a v každém měsíci jedinečné. Samotné druhé či třetí dítě lze zadat objektem.

## Zaokrouhlení a předepsání daně

Paušály i další mezivýsledky jsou přesné zlomky koruny. Celý snížený základ se zaokrouhlí na stovky dolů (§ 16 odst. 2).
Přiznání uvádí každý řádek v celých Kč. Základ se proto může od formuláře lišit o jednu stovku a daň podle § 16 o 15 Kč, v horním pásmu o 23 Kč ([otázka 9](otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).

Daň podle § 16ab je roční vypočtená daň. Při dani do 200 Kč včetně nebo celkových zdanitelných příjmech do 50 000 Kč včetně se podle § 38b daň nepředepíše. Pole `vybranoSrazkou: true` označuje výjimku, kdy byla z těchto příjmů skutečně vybrána daň nebo záloha srážkou.

Hrubé příjmy, výdaje a odpočty se zadávají nezáporně, počet měsíců je 0 až 12. Ztráta může vzniknout až rozdílem příjmů a uznatelných výdajů. Vratky vyžadující záporný vstup jsou mimo rozsah výpočtu.

## Zdravotní pojistné OSVČ

`zdravotniMinimumMesicu` je počet kalendářních měsíců roku, ve kterých pro OSVČ platil minimální vyměřovací základ (řádek 6 přehledu pro zdravotní pojišťovnu). Měsíc se nezapočte, pokud po celý kalendářní měsíc poplatník nebyl OSVČ, měl jako OSVČ nárok na nemocenské či peněžitou pomoc v mateřství (v roce 2026 také na dlouhodobé ošetřovné), anebo pro něj platila výjimka z minima. Výjimku má zaměstnanec, který ze zaměstnání odvádí pojistné aspoň z minimálního vyměřovacího základu zaměstnance, osoba, za kterou platí pojistné stát, držitel průkazu ZTP nebo ZTP/P a osoba v důchodovém věku bez nároku na důchod (§ 3a odst. 3 a 4 zákona č. 592/1992 Sb.). Hodnota 12 tedy znamená činnost po celý rok bez výjimky, hodnota 0 výjimku po celý rok. V roce 2025 lze do `jinaVyjimka` zahrnout i osobní celodenní péči splňující tehdejší § 3 odst. 8 písm. c). U varianty, která byla aspoň část roku v paušálním režimu a nesplnila § 7a, použije CLI vždy 12 měsíců (§ 3a odst. 7 věta druhá). Tabulka pak přidá roční pojistné a při zadaném objektu `tok` také peněžní tok po dani i pojistném.

## Důchodové pojistné OSVČ

Pro šest měsíců hlavní a šest měsíců vedlejší činnosti bez vyloučení stačí zadat `"pojistne": {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6}`. Každý měsíc výkonu patří k jednomu druhu. Pokud důvod pro vedlejší činnost trval alespoň po část doby výkonu v daném měsíci, počítá se měsíc jako vedlejší (§ 9 odst. 7 zákona č. 155/1995 Sb.). Měsíc se do minima nezapočte, pokud měla jako OSVČ po celou dobu výkonu činnosti v daném měsíci nárok na výplatu nemocenského, peněžité pomoci v mateřství nebo dlouhodobého ošetřovného (§ 5b odst. 2 zákona č. 589/1992 Sb.). Vedlejší je činnost například při zaměstnání, při nároku na výplatu invalidního důchodu, po přiznání starobního důchodu, při osobní péči o dítě do 4 let a u nezaopatřeného dítěte (§ 9 odst. 6 zákona č. 155/1995 Sb.). Tabulka pak přidá účast na pojištění, vyměřovací základ a roční pojistné, u vedlejší činnosti také rozhodnou částku. Peněžní tok po dani a pojistném odečte ta pojistná, o která varianta žádá.

## Paušální režim

`pausalniRezim` přidá rozhodné příjmy, přípustná pásma, měsíční paušální zálohu zvoleného pásma a úhrn záloh za měsíce v režimu. Je-li daň rovna paušální dani, přidá také pásmo, které určuje její výši, paušální daň, obě pojistná, jejich součet a rozdíl proti předepsaným zálohám zvoleného pásma. Záporné číslo říká, o kolik tyto zálohy převyšují roční částku modelu. Řádek `saldo pri radne uhrade stejneho pasma` vyjadřuje výsledek podle pokynu Finanční správy za předpokladu plné úhrady předepsaných záloh. Pro tento případ CLI se zadaným `tok` vypíše také částku, která poplatníkovi po těchto platbách zbude. Řádky běžné DPFO pak mají pomlčku a peněžní tok odečte paušální daň a pojistná. Není-li daň rovna paušální dani, tabulka uvede všechna nesplněná písmena § 7a odst. 1 a jejich důvody. Varianta se zdaní běžně. Stejná varianta vypočte i roční zdravotní a důchodové pojistné. Pro důchodové pojištění se bez dalších údajů předpokládá hlavní činnost po dobu uvedenou v `mesicu`. Pokud se počet měsíců pro minimum liší nebo OSVČ v přehledu dokládá vedlejší činnost, zadejte odpovídající pole v `pojistne`. [Hranice paušálního režimu](hranice-modelu.md#paušální-režim)

Při nesplnění § 7a můžete do `pausalniRezim` doplnit například `"zaplaceneZalohy": {"dan": 1200, "duchodove": 69072, "zdravotni": 39672}`. Pole `dan` je skutečně zaplacená daňová část paušálních záloh pro řádek 86 přiznání. Obě pojistné částky převezměte z evidence příslušného příjemce. Volitelná pole `srazeneZalohy`, `ostatniDanoveZalohy` a `vyplaceneBonusy` odpovídají řádkům 84, 85 a 89. Kladné `srazeneZalohy` současně aktivují výjimku podle § 38b. Do `ostatniDuchodoveZalohy` a `ostatniZdravotniZalohy` patří ostatní zálohy započitatelné za stejný rok po případných vratkách. Všech pět volitelných polí má výchozí hodnotu 0 Kč. Kladný výsledek je doplatek, záporný je přeplatek nebo částka k výplatě po započtení bonusu. Peněžní tok odečte celou roční povinnost jednou. [Pokyny k přiznání za rok 2026, 7. oddíl](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf)

## Další příkazy

- `lake exe dpfo pausalni-zaloha <rok> <pásmo>` spočítá měsíční paušální zálohu. [Paušální režim](hranice-modelu.md#paušální-režim)
- `lake exe dpfo dph <soubor.json>` vypíše roční obrat a den vzniku plátcovství DPH. [Obrat pro registraci k DPH](hranice-modelu.md#obrat-pro-registraci-k-dph)
- `python3 tools/proposals.py <soubor.json>` porovná zadané profily s místními verzemi sněmovních tisků. [Výběr tisku a čtení avíza](aviza.md)

## Doklad v JSON

Příkaz `lake exe dpfo --json examples/varianty.json` vrátí použitý rok a pro každou variantu částky, řádky, jména použitých deklarací a stálé identifikátory výkladů. Společný slovník `pravidla` obsahuje pro každou uvedenou deklaraci druh, ustanovení, znění, ELI uzlu a doslovný text. Slovník `vyklady` uvádí text komentáře a jeho umístění v kódu. U stejného uzlu použitého v obou letech odkazuje doklad na znění účinné pro daný rok. Přechodná ustanovení si ponechávají vlastní znění.

Při změně pásma během vypořádání najdete v dokladu částky obou použitých pásem. Například u živnostníka s tržbami 1,6 milionu Kč, který platil zálohy prvního pásma a oznámil druhé pásmo, doklad propojí měsíční zálohy s částkami prvního pásma a roční povinnost s částkami druhého pásma.

V `castky` je daň po bonusu, obě pojistná OSVČ, OBZP, součet odvodů a čistý tok při zadaném objektu `tok`. Neuplatněné pole má hodnotu `null`. Paušální režim používá roční částky vypočtené z jeho základů. Objekt `platby` obsahuje měsíční platby a zúčtování podle vyplněných vstupů. V `radky` jsou celé částky čísla, zlomky mají celočíselný `citatel` a `jmenovatel`. Doklad se vypíše na standardní výstup a vzniká lokálně nad zdrojovými soubory repozitáře.

## Citlivost varianty

`python3 tools/sensitivity.py examples/varianty.json --varianta 7 --pole ostatni.cpPrijmy --krok 1` přepočte příjem o korunu níže a výše. U celokorunového hodnotového testu uvede obě sousední částky, změnu odvodů, změnu toku a deklaraci v dokladu. U akcií zadejte například `--pole 'ostatni.akcie[0].prevod'` pro porovnání posledního dne před splněním časového testu s prvním dnem po něm. Pro příjmy OSVČ s vedlejší účastí hledá nástroj hranici přímo voláním modelu. Celoroční zisk 117 520 a 117 521 Kč v ukázce odpovídá tržbám 217 520 a 217 521 Kč při výdajích 100 000 Kč.

Přesun klasifikace umožňuje např. `--presun najem.prijmy osvc.zivnost` nebo `--presun kapital.ostatni ostatni.prilezitostne`. Volitelná `--castka-presunu` omezí přesun na část příjmu. `--podminka 'ostatni.kryptoPrevody[0].casovyTest'` obrátí potvrzení doby držby. Při změně tržby se stejně změní přijaté peníze v zadaném toku, při změně skutečných výdajů platby. Jinou vazbu lze určit volbou `--tok prijato|zaplaceno|beze-zmeny`. Přesun mezi paragrafy a změna podmínky zachovávají hotovost. Výstup označuje nejbližší z nalezených hranic pro každé posuzované pole samostatně.

U cenných papírů hledá přepínač `--krok 0.01` sousední příjmy po haléřích. Je-li zadán i `cpUhrn`, zůstává při posunu příjmu zachován rozdíl mezi úhrnem všech převodů a zadanými krátkodobými příjmy. Například při dalších převodech za 0,50 Kč stačí posun krátkodobého příjmu z 99 999,50 na 99 999,51 Kč. Přehled přičte změnu hotovosti k čistému toku s haléřovou přesností.

## Výplata ze s.r.o. a samostatný základ DPFO

`lake exe dpfo sro <soubor.json>` přijme například `{"rok":2026,"zisk":1000000,"mesicu":12}`. Příkaz najde nejvyšší rovnoměrnou měsíční mzdu, na kterou firma má včetně svých odvodů. Volitelná `mesicniMzda` určí částku přímo. Výstup uvádí u každé varianty hrubé mzdy, obě části pojistného, daň firmy, hrubou dividendu, srážku, roční osobní daň po bonusu a čistou částku. Kladné `rozdilCisteho` znamená, že mzda s dividendou ze zbytku zisku vynese více. Objekt `osobni` má stejný formát jako v ročním přiznání. [Předpoklady srovnání](hranice-modelu.md#mzda-a-dividenda-jednočlenné-sro)

Volba samostatného základu v roční variantě má podobu `"samostatnyZaklad":{"zahranicniDividendy":100000}`. Stejné příjmy se do `kapital` znovu nezadávají. Tuzemskou dividendu s konečnou srážkou vypočítá příkaz `sro`.
