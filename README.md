# lean-cz-taxes

**Počítáme české daně v [Leanu 4](https://lean-lang.org).** Pro stejné příjmy a výdaje lze porovnat, kolik OSVČ
zbude po dani a pojistném při uplatnění skutečných výdajů, při využití výdajového paušálu a v paušálním režimu.

Český sesterský projekt **[thewulf7/lean-cz-law](https://github.com/thewulf7/lean-cz-law)** hledá v předpisech
z e-Sbírky například odkazy na chybějící odstavce nebo duplicitní číslování. Jeho nálezy zveřejňuje
**[Žurnálka](https://zurnalka.cz/)**.

Náš model pro roky 2025 a 2026 převádí pravidla daně z příjmů fyzických osob (zákon č. 586/1992 Sb.) na spustitelný
výpočet. U OSVČ na dílčí základ podle § 7 navazuje výpočet zdravotního pojistného (zákon č. 592/1992 Sb.)
a důchodového pojistného (zákon č. 589/1992 Sb.). Vlastnosti výpočtu ověřuje jádro Leanu a každá částka
převzatá ze zákona má doslovnou citaci ustanovení. Skript ověří citaci proti otevřeným datům
[e-Sbírky](https://opendata.eselpoint.cz/) a hodnotu částky proti citaci. Samostatně lze určit den vzniku plátcovství DPH, měsíční pojistné OBZP a paušální zálohu pro rok 2027.

Plánovaná rozšíření a jejich pořadí uvádí [backlog](BACKLOG.md).

This Lean 4 model computes annual Czech personal income tax for 2025 and 2026 and the annual public health and pension
insurance premiums of a self-employed person, including the flat-rate regime with its flat tax and monthly flat
advances. Its proofs cover selected rules and thresholds. A command-line tool compares
JSON scenarios, and the build checks statutory quotations against the official e-Sbírka texts and reference
scenarios against rows of the official tax return and pension insurance forms.

Projekt navazuje na úvahy o jazyce [Catala](https://catala-lang.org) (2023–2025) a na kanadský projekt
[lean-canadian-law](https://github.com/richardsondx/lean-canadian-law). Ten vedle křížových odkazů ve federálních
zákonech ověřuje i vlastnosti výpočtu dávky Canada Workers Benefit. České i zahraniční příklady formalizace práva
a náměty pro tento model shrnuje [index sesterských projektů](doc/sesterske-projekty.md).

## Co umí (fáze 1)

- **Výpočet za roky 2025 a 2026** pro daňového rezidenta: dílčí základy § 6, § 7 (paušál i skutečné výdaje), § 8 (kapitálový majetek), § 9,
  vybrané § 10 s osvobozením do limitu (cenné papíry, kryptoaktiva, příležitostné příjmy), skladba základu podle
  § 5, nezdanitelné části § 15 (dary, úroky, spoření na stáří), daň § 16 se zaokrouhlením, slevy § 35ba
  a § 35bb, daňové zvýhodnění a bonus § 35c a předepsanou daň podle § 38b.
- **Věty o změně příjmu** (`CzLaw/Zdp/Dpfo/Theorems.lean`). Každých dalších 100 Kč základu zvýší daň podle § 16 nejvýše o 23 Kč. U zaměstnance bez dětí se sraženou zálohou připadne uvnitř jedné stovky celý přírůstek mzdy do modelovaného toku po dani. Přechodem přes stovku může tok klesnout nejvýše o 22 Kč. Této meze dosáhne zvýšení mzdy z 2 000 099 na 2 000 100 Kč.
- **Zdravotní pojistné OSVČ za roky 2025 a 2026** (`CzLaw/ZdravotniPojistne/Osvc/`). Vyměřovacím základem je 50 % dílčího základu § 7, nejméně však minimální vyměřovací základ. V příkladech za rok 2026 činí minimum 24 483,50 Kč za každý kalendářní měsíc, ve kterém pro OSVČ platil, za celý rok 293 802 Kč. Pojistné činí 13,5 % a zaokrouhluje se na celé koruny nahoru. Věty dokazují, že pod hranicí minima už nižší základ pojistné nesníží: s minimem po celý rok činí pojistné 39 664 Kč až do dílčího základu 587 604 Kč včetně ztráty. Každých dalších 1 000 Kč základu zvýší pojistné nejvýše o 68 Kč. Živnosti s příjmy 1 500 000 Kč ušetří skutečné výdaje 1 000 000 Kč proti paušálu 15 000 Kč na dani. Na pojistném ušetří s minimem po celý rok jen 836 Kč, bez minima 6 750 Kč.
- **Důchodové pojistné OSVČ za roky 2025 a 2026** (`CzLaw/SocialniPojistne/Osvc/`). Pojistné na důchodové pojištění a příspěvek na státní politiku zaměstnanosti činí 29,2 % vyměřovacího základu. Model vezme 55 % dílčího základu § 7, uplatní minimum a maximum a zaokrouhlí vyměřovací základ na celé koruny nahoru (§ 5d). Hlavní činnost zakládá účast na pojištění vždy. V příkladech za rok 2026 činí její celoroční minimální vyměřovací základ 205 668 Kč a pojistné z něj 60 056 Kč platí OSVČ až do dílčího základu 373 941 Kč včetně ztráty. Vedlejší činnost zakládá účast až od rozhodné částky a věty dokazují její přesnou hranici: při celoroční vedlejší činnosti a dílčím základu 117 520 Kč účast nevzniká a neplatí se nic, při 117 521 Kč vzniká a pojistné činí 18 877 Kč. Při šesti měsících hlavní a šesti měsících vedlejší činnosti bez vyloučených měsíců rozhoduje polovina ročního základu. Při celkovém základu 117 513 Kč vyjde roční pojistné 30 028 Kč, při 117 514 Kč už 39 466 Kč. Při jediném druhu činnosti zvýší každých dalších 1 000 Kč základu účastníkovi pojistné nejvýše o 161 Kč. Roční pojistné nepřekročí 686 322 Kč. Živnosti s příjmy 1 500 000 Kč ušetří skutečné výdaje 1 000 000 Kč proti paušálu na důchodovém pojistném 16 060 Kč. Věty rozlišují také měsíční minimální zálohy a roční pojistné. Při hlavní činnosti po celý rok zaplatí OSVČ na minimálních zálohách 5 720 Kč do června a 5 005 Kč od července celkem 64 350 Kč, o 4 294 Kč víc než roční pojistné. Na žádost podle zákona č. 90/2026 Sb. jí správa vrátí 4 290 Kč už v roce 2026.
- **Paušální režim za roky 2025 a 2026** (`CzLaw/Zdp/PausalniRezim/`). Model určí rozhodné příjmy každého pásma podle skladby příjmů ze samostatné činnosti, přípustná pásma, zda je daň rovna paušální dani a roční částku daně a pojistného. V příkladech za rok 2026 činí měsíční paušální zálohy 9 162, 16 745 a 27 139 Kč, shodně s částkami Finanční správy. Souhlasí i snížení zálohy prvního pásma z 9 984 Kč a přeplatek 4 932 Kč po šesti zálohách v původní výši. Při zaokrouhlení pojistného z ročních základů vychází v modelu celkem 109 928, 200 936 a 325 666 Kč. Dvanáct předepsaných záloh stejného pásma tyto částky převýší o 16, 4 a 2 Kč. Při splnění podmínek a řádném zaplacení záloh stejného pásma Finanční správa uvádí nulové roční vypořádání. CLI ukáže výsledek ročního zaokrouhlení i peněžní tok podle skutečné výše předepsaných plateb. U živnosti s výdaji 60 % končí první pásmo na příjmech 1 500 000 Kč. Při příjmu o korunu vyšším a včasném oznámení druhého pásma vzrostou roční daň a pojistné o 91 008 Kč. Bez oznámení se daň vypočte běžně. Živnosti s příjmy 1 500 000 Kč a platbami 1 000 000 Kč, které jsou zároveň skutečnými výdaji, zbude po řádném zaplacení dvanácti měsíčních záloh prvního pásma 390 056 Kč. Výpočet z ročních základů dává 390 072 Kč. Při běžném zdanění zbude se skutečnými výdaji 335 876 Kč a s výdaji paušálem 303 980 Kč. [Vypořádání a zaokrouhlení](doc/otazky.md#10-roční-pojistné-v-paušálním-režimu)
- **Skoky.** Při zvýšení ceny cenných papírů ze 100 000 na 100 001 Kč může roční tok po dani klesnout o 7 499 Kč. Modul `Cliffs.lean` dokazuje i celé pásmo cen do bodu zvratu pro tento scénář.
- **Citace.** Příkaz `just check` ověří každý úryvek z modulů `Quotes.lean` proti příslušnému uzlu znění v `sources/esbirka/` a vypíše počet citací, pokrytých deklarací a číselných hodnot. Každá citace nese druh: opora pravidla, podmínka přenesená na vstup, nebo ustanovení mimo model. Počítající deklarace musí mít aspoň jednu oporu a výpis uvádí počty podle druhu. Ke každé číselné konstantě patří alespoň jeden úryvek s jedinou číselnou hodnotou. Kontrola ji rozpozná jako částku v Kč, procento, násobek, díl (dvanáctinu) nebo desetinné číslo. Průměrná mzda a hranice sazby a bonusu se z takto ověřených konstant počítají.
- **Nález v textu zákona** (`tools/findings.py`): § 35c odst. 7 odkazuje na „maximální výši daňového bonusu
  podle odstavce 3“, kterou odstavec 3 od 1. 1. 2021 neobsahuje.
- **Varianty ze souboru** (`lake exe dpfo <soubor.json>`): tabulka výpočtu pro několik variant vedle sebe.
- **Porovnání s formuláři** (`examples/formulare/`). Syntetické případy obsahují řádky, které dopočítaly
  elektronické přiznání EPO a přehled pro ČSSZ. `just check` je porovná s výpočtem modelu řádek
  po řádku a každý rozdíl musí mít zapsaný důvod.

## Jak to spustit

K sestavení potřebujete Lean 4 s Lake. Příkaz `just check` navíc používá `just`, Bash a Python 3.9 nebo novější
(pouze standardní knihovnu). Verzi Leanu pro tento projekt vybere `elan` podle souboru `lean-toolchain`.

- Na macOS s Homebrew nainstalujte nástroje příkazem `brew install elan-init just python`. [Balíček elan-init](https://formulae.brew.sh/formula/elan-init)
- Na Ubuntu 24.04 nainstalujte `sudo apt install just python3 git curl`, potom spusťte instalátor elanu a v novém terminálu přejděte do adresáře projektu. [Instalace elanu](https://lean-lang.org/install/manual/), [balíčky just pro další systémy](https://just.systems/man/en/packages.html)

```bash
lake build
just check
lake exe dpfo examples/varianty.json
```

Poslední příkaz porovná jedenáct syntetických variant. [Vstupní JSON](examples/varianty.json) · [Očekávaný výstup](examples/varianty.txt)

Jedno ustanovení včetně jeho podřízených uzlů zobrazíte takto:

```bash
python3 tools/law_show.py sources/esbirka/sb-1992-586/2026-08-01.jsonl norma/cast_1/par_16
```

### Formát variant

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

Neznámý klíč, chybný typ nebo výslovné `null` ukončí výpočet chybou s cestou k poli.
Částky se zadávají jako nezáporná čísla v Kč. U cenných papírů, převodů v `kryptoCasovyTest` a úplat pro obrat DPH lze zadat i haléře, například `100000.01`. Ostatní částky se zadávají v celých Kč, například jako `1000`, `1000.0` nebo `1e3`. Úvodní značku BOM CLI přeskočí.
`skutecneVydaje` určuje daňové výdaje při volbě `skutecne`. Bez něj CLI tuto volbu odmítne, aby opomenutá částka neznamenala nulové výdaje. Při volbě `pausal` se pole nepoužije a může zůstat pro porovnání variant. `deti` je seznam: prostý `true`/`false` (průkaz ZTP/P) bere
děti v pořadí 1, 2, 3…; objekt `{"poradi": n, "ztpp": b}` určí pořadí dítěte v domácnosti, které rozhoduje
o částce i tehdy, když si rodiče děti rozdělí (§ 35c odst. 1).
Pořadí musí být kladné a v každém měsíci jedinečné. Samotné druhé či třetí dítě lze zadat objektem.
Paušály i další mezivýsledky jsou přesné zlomky koruny. Celý snížený základ se zaokrouhlí na stovky dolů (§ 16 odst. 2).
Přiznání uvádí každý řádek v celých Kč. Základ se proto může od formuláře lišit o jednu stovku a daň podle § 16 o 15 Kč, v horním pásmu o 23 Kč ([otázka 9](doc/otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).
Daň podle § 16ab je roční vypočtená daň. Při dani do 200 Kč včetně nebo celkových zdanitelných příjmech do 50 000 Kč včetně se podle § 38b daň nepředepíše. Pole `vybranoSrazkou: true` označuje výjimku, kdy byla z těchto příjmů skutečně vybrána daň nebo záloha srážkou.
Hrubé příjmy, výdaje a odpočty se zadávají nezáporně, počet měsíců je 0 až 12. Ztráta může vzniknout až rozdílem příjmů a uznatelných výdajů. Vratky vyžadující záporný vstup jsou mimo rozsah výpočtu.
`zdravotniMinimumMesicu` je počet kalendářních měsíců roku, ve kterých pro OSVČ platil minimální vyměřovací základ (řádek 6 přehledu pro zdravotní pojišťovnu). Měsíc se nezapočte, pokud po celý kalendářní měsíc poplatník nebyl OSVČ, měl jako OSVČ nárok na nemocenské či peněžitou pomoc v mateřství (v roce 2026 také na dlouhodobé ošetřovné), anebo pro něj platila výjimka z minima. Výjimku má zaměstnanec, který ze zaměstnání odvádí pojistné aspoň z minimálního vyměřovacího základu zaměstnance, osoba, za kterou platí pojistné stát, držitel průkazu ZTP nebo ZTP/P a osoba v důchodovém věku bez nároku na důchod (§ 3a odst. 3 a 4 zákona č. 592/1992 Sb.). Hodnota 12 tedy znamená činnost po celý rok bez výjimky, hodnota 0 výjimku po celý rok. V roce 2025 lze do `jinaVyjimka` zahrnout i osobní celodenní péči splňující tehdejší § 3 odst. 8 písm. c). U varianty, která byla aspoň část roku v paušálním režimu a nesplnila § 7a, použije CLI vždy 12 měsíců (§ 3a odst. 7 věta druhá). Tabulka pak přidá roční pojistné a při zadaném objektu `tok` také peněžní tok po dani i pojistném.
Pro šest měsíců hlavní a šest měsíců vedlejší činnosti bez vyloučení stačí zadat `"pojistne": {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6}`. Každý měsíc výkonu patří k jednomu druhu. Pokud důvod pro vedlejší činnost trval alespoň po část doby výkonu v daném měsíci, počítá se měsíc jako vedlejší (§ 9 odst. 7 zákona č. 155/1995 Sb.). Měsíc se do minima nezapočte, pokud měla jako OSVČ po celou dobu výkonu činnosti v daném měsíci nárok na výplatu nemocenského, peněžité pomoci v mateřství nebo dlouhodobého ošetřovného (§ 5b odst. 2 zákona č. 589/1992 Sb.). Vedlejší je činnost například při zaměstnání, při nároku na výplatu invalidního důchodu, po přiznání starobního důchodu, při osobní péči o dítě do 4 let a u nezaopatřeného dítěte (§ 9 odst. 6 zákona č. 155/1995 Sb.). Tabulka pak přidá účast na pojištění, vyměřovací základ a roční pojistné, u vedlejší činnosti také rozhodnou částku. Peněžní tok po dani a pojistném odečte ta pojistná, o která varianta žádá.
`pausalniRezim` přidá rozhodné příjmy, přípustná pásma, měsíční paušální zálohu zvoleného pásma a úhrn záloh za měsíce v režimu. Je-li daň rovna paušální dani, přidá také pásmo, které určuje její výši, paušální daň, obě pojistná, jejich součet a rozdíl proti předepsaným zálohám zvoleného pásma. Záporné číslo říká, o kolik tyto zálohy převyšují roční částku modelu. Řádek `saldo pri radne uhrade stejneho pasma` vyjadřuje výsledek podle pokynu Finanční správy za předpokladu plné úhrady předepsaných záloh. Pro tento případ CLI se zadaným `tok` vypíše také částku, která poplatníkovi po těchto platbách zbude. Řádky běžné DPFO pak mají pomlčku a peněžní tok odečte paušální daň a pojistná. Není-li daň rovna paušální dani, tabulka uvede všechna nesplněná písmena § 7a odst. 1 a jejich důvody. Varianta se zdaní běžně. Stejná varianta vypočte i roční zdravotní a důchodové pojistné. Pro důchodové pojištění se bez dalších údajů předpokládá hlavní činnost po dobu uvedenou v `mesicu`. Pokud se počet měsíců pro minimum liší nebo OSVČ v přehledu dokládá vedlejší činnost, zadejte odpovídající pole v `pojistne`. [Hranice paušálního režimu](#paušální-režim)
Při nesplnění § 7a můžete do `pausalniRezim` doplnit například `"zaplaceneZalohy": {"dan": 1200, "duchodove": 69072, "zdravotni": 39672}`. Pole `dan` je skutečně zaplacená daňová část paušálních záloh pro řádek 86 přiznání. Obě pojistné částky převezměte z evidence příslušného příjemce. Volitelná pole `srazeneZalohy`, `ostatniDanoveZalohy` a `vyplaceneBonusy` odpovídají řádkům 84, 85 a 89. Kladné `srazeneZalohy` současně aktivují výjimku podle § 38b. Do `ostatniDuchodoveZalohy` a `ostatniZdravotniZalohy` patří ostatní zálohy započitatelné za stejný rok po případných vratkách. Všech pět volitelných polí má výchozí hodnotu 0 Kč. Kladný výsledek je doplatek, záporný je přeplatek nebo částka k výplatě po započtení bonusu. Peněžní tok odečte celou roční povinnost jednou. [Pokyny k přiznání za rok 2026, 7. oddíl](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf)

Soubor se skutečnými částkami držte mimo repozitář.

### Porovnání s formuláři

Dne 9. 12. 2026 jsme porovnali model s živými formuláři za **období 2025**. Finanční správa už vydala přiznání za rok 2026 a jeho pokyny. PDF tiskopis 25 5405 vzor 30 řádky nedopočítává. Elektronické přiznání DPFDP7 v této verzi připouští pouze roky 2024 a 2025. Nejnovější dostupný roční přehled ePortálu ČSSZ byl za rok 2025. U všech osmi záznamů dnes porovnáváme stejný rok příjmů a zachováváme hodnoty, které formulář při ověření ukázal. [Tiskopisy FS pro rok 2026](https://financnisprava.gov.cz/cs/dane/danove-tiskopisy?rok=2026), [struktura EPO](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7), [přehled ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2025)

- Dvě zadání téže mzdy a daru ukazují, co způsobí posun řádku 46 o korunu. Třetí případ ověřuje i § 8 a vyúčtování paušálních záloh. Při dani 675 Kč a zaplacené daňové části 1 200 Kč ukázalo EPO na řádku 91 částku −525 Kč. [Příklady darů](examples/formulare/dpfdp7.json), [příklad vypořádání](examples/formulare/dpfdp7-pausal.json)
- Pět běhů přehledu ČSSZ zachycuje celoroční hlavní i vedlejší činnost. Při základu 373 953 Kč ukázal formulář vyměřovací základ 205 675 Kč a pojistné 60 058 Kč, shodně s modelem. Další příklady zachycují obě strany hranice účasti pro každý rok. Rozhodná částka je 111 736 Kč pro rok 2025 a 117 521 Kč pro rok 2026. Při výpočtu za rok 2025 souhlasí všechny porovnávané řádky ČSSZ. [Řádky přehledu](examples/formulare/cssz-osvc.json), [ČSSZ – povinná účast](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast)

`just check` spustí každý případ přes `dpfo` s rokem uvedeným v záznamu. K testům jsme přidali řešené příklady a dvanáct zveřejněných hranic ČSSZ. Samostatně lze spustit srovnání s 804 mzdovými scénáři OECD. [Testovací data a postup pro rok 2025](doc/overeni-2025.md)

| Pole | Význam |
| --- | --- |
| `formular` | Název formuláře, označení a verze jeho struktury a adresa. |
| `radky` | Řádky formuláře podle čísla. `model` je název řádku tabulky `dpfo`, se kterým se hodnota porovnává. Řádky bez něj se jen uchovávají. |
| `priklady[].varianta` | Syntetický vstup ve [formátu variant](#formát-variant). |
| `priklady[].obdobi`, `overeno` | Zdaňovací období nastavené ve formuláři a den, kdy byl formulář vyplněn. |
| `priklady[].obdobiModelu`, `srovnatelnost` | Rok, za který počítá model. Liší-li se od období formuláře, `srovnatelnost` uvádí, proč lze příklad přesto porovnat. |
| `priklady[].zadano` | Řádky zapsané do prázdného formuláře. |
| `priklady[].hodnoty` | Všechny odečtené řádky. Kromě zadaných je dopočítal formulář. |
| `priklady[].odchylky` | Hodnoty modelu na řádcích, kde se od formuláře liší (`model`), a důvod rozdílu (`duvod`). |

Kontrola neprojde, pokud se porovnávaný řádek liší bez zapsané odchylky nebo pokud zapsaná odchylka už neplatí.
První dva příklady zachycují dar nad 30% stropem při mzdě 300 142 Kč. Formulář strop nepočítá a řádek 46 přijme
v celých Kč tak, jak ho poplatník zapíše. S 90 043 Kč vyjde daň stejně jako v modelu, s 90 042 Kč o 15 Kč vyšší
([otázka 9](doc/otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).

### Porovnání s Lexifinou

Příkaz `python3 -B tools/compare_lexifina.py ../lean-tax-models` porovná syntetické případy roku 2026 s českým modelem Lexifiny. U mzdy, OSVČ, paušálních pásem a prodejů akcií kontroluje odpovídající částky v obou programech. [Získání porovnávané revize, výsledky a příčiny rozdílů](doc/lexifina.md)

## Struktura

| cesta | obsah |
| --- | --- |
| `CzLaw/Basic.lean` | přesné racionální částky v Kč a společné zaokrouhlení |
| `CzLaw/Quote.lean` | struktura a druh citace, export číselných hodnot ke kontrole (společné) |
| `CzLaw/DanovyRad/Rounding/` | pravidla a citace, zákon č. 280/2009 Sb.: zaokrouhlení daně (§ 146) |
| `CzLaw/Zdp/Dpfo/Params.lean` | parametry DPFO pro oba roky a částky ze zákona |
| `CzLaw/Zdp/Dpfo/Model.lean` | DPFO: výpočet (`compute`), peníze po dani (`cash`) a po pojistném (`cashAfterPremiums`) |
| `CzLaw/Zdp/Dpfo/Theorems.lean` | obecné vlastnosti výpočtu a konkrétní první kladná daň zaměstnance |
| `CzLaw/Zdp/Dpfo/Cliffs.lean` | skoky, pásmo do bodu zvratu a početní regrese |
| `CzLaw/Zdp/Dpfo/Quotes.lean` | DPFO: doslovné citace ustanovení |
| `CzLaw/ZdravotniPojistne/Osvc/Model.lean` | zdravotní pojistné OSVČ, zákon č. 592/1992 Sb.: vyměřovací základ, minimum a roční pojistné (§ 2 a § 3a), v paušálním režimu základ pásma a záloha (§ 3a odst. 5 až 7 a § 8a) |
| `CzLaw/ZdravotniPojistne/Osvc/Advances.lean` | měsíční zálohy běžné OSVČ a vypořádání zaplaceného pojistného |
| `CzLaw/ZdravotniPojistne/Osvc/Theorems.lean` | vlastnosti pojistného, hranice minima a částky roku 2026 |
| `CzLaw/ZdravotniPojistne/Osvc/Quotes.lean` | zdravotní pojistné OSVČ: doslovné citace ustanovení |
| `CzLaw/ZdravotniPojistne/Obzp/` | měsíční pojistné osoby bez zdanitelných příjmů podle § 3b |
| `CzLaw/SocialniPojistne/Osvc/Model.lean` | důchodové pojistné OSVČ, zákony č. 589/1992 Sb. a č. 155/1995 Sb.: účast na pojištění, rozhodná částka, vyměřovací základ, roční pojistné, minimální zálohy a roční vypořádání, v paušálním režimu základ pásma, záloha a pojistné (§ 5b odst. 3 a § 14 odst. 3) |
| `CzLaw/SocialniPojistne/Osvc/Theorems.lean` | vlastnosti pojistného, hranice účasti při vedlejší činnosti, minimální zálohy pro oba roky a vypořádání podle zákona č. 90/2026 Sb. |
| `CzLaw/SocialniPojistne/Osvc/Quotes.lean` | důchodové pojistné OSVČ: doslovné citace ustanovení včetně obou podob § 14 odst. 5 |
| `CzLaw/Zdp/PausalniRezim/Band.lean` | pásmo paušálního režimu, které sdílí model režimu s oběma modely pojistného |
| `CzLaw/Zdp/PausalniRezim/Model.lean` | paušální režim, zákon č. 586/1992 Sb.: rozhodné příjmy a přípustná pásma (§ 2a), paušální daň (§ 7a), paušální zálohy (§ 38lk) a roční částka |
| `CzLaw/Zdp/PausalniRezim/Theorems.lean` | vlastnosti pásem, vypořádání záloh, zálohy a roční částky roku 2026 a srovnání s běžným zdaněním |
| `CzLaw/Zdp/PausalniRezim/Advance.lean` | paušální záloha podle roku a pásma včetně přirážky EET OFF od roku 2027 |
| `CzLaw/Zdp/PausalniRezim/BreakEven.lean` | důkazy bodů zvratu pro všechna pásma a rodinné slevy |
| `CzLaw/Zdp/PausalniRezim/Quotes.lean` | paušální režim: doslovné citace ustanovení |
| `CzLaw/Dph/Registrace/` | obrat a den vzniku plátcovství podle § 4a a § 6 zákona č. 235/2004 Sb. |
| `Main.lean` | CLI `dpfo` pro varianty daně a pojistného |
| `sources/esbirka/<předpis>/<znění>` | text znění vygenerovaný z otevřených dat e-Sbírky (needitovat, otisky hlídá `just check`) |
| `tools/` | extrakce z e-Sbírky, kontrola citací, ověření nálezu, testy příkazů a shody s formuláři |
| `examples/` | syntetické varianty s očekávaným výstupem a řádky oficiálních formulářů k porovnání s modelem |
| `doc/otazky.md` | otevřené otázky a vyřešená výkladová rozhodnutí |

### Jak přidat další předpis

Číselný parametr období nese rok použití prostřednictvím `LawPeriod`. Úryvek dokládající jeho hodnotu se označuje `.ruleFor 2026` nebo příslušným jiným ročníkem. Datum účinnosti zdrojového předpisu může patřit do předchozího roku. Kontrola ověřuje hodnotu pro každý ročník samostatně.

Struktura je `CzLaw/<předpis>/<téma>/` a jmenný prostor ji kopíruje (`CzLaw.Zdp.Dpfo`). Předpis se jmenuje
zažitou zkratkou nebo krátkým názvem (`Zdp` = zákon o daních z příjmů, `DanovyRad`, `ZdravotniPojistne` = zákon
o pojistném na veřejné zdravotní pojištění, `SocialniPojistne` = zákon o pojistném na sociální zabezpečení,
`Dph` = zákon o dani z přidané hodnoty); pod ním téma, protože jeden zákon může nést víc samostatných výpočtů (`Zdp/Dpfo`,
`Zdp/PausalniRezim`, `ZdravotniPojistne/Osvc`).

1. Přidejte znění do `sources/manifest.json` a obnovte přiložené texty příkazem `just sources`. Předpis, jehož pravidla model používá pro celé období, zapište také do `periods.<rok>.acts` se všemi zněními účinnými v tomto období.
2. Přidejte modul s pravidly a modul `Quotes.lean` ve stejném tématu. Právně významné deklarace označte atributem `law_rule`. V citaci uveďte druh (`.rule`, `.input`, `.excluded`), jména deklarací, znění, cestu ELI a doslovný úryvek. Částku ze zákona zaveďte jako samostatnou číselnou konstantu `law_rule`, její citace musí částku obsahovat.
3. Přidejte importy nových modulů (včetně vět) do kořene `CzLaw.lean` a seznam citací tématu do `CzLaw.allQuotes`. Tím Lake téma při sestavení zpracuje a exportér předá všechny jeho citace ke kontrole.
4. Spusťte `just check`. Samostatné téma s pravidly a citacemi ukazuje `CzLaw/DanovyRad/Rounding/`, téma navazující na jiný předpis `CzLaw/ZdravotniPojistne/Osvc/`. Téma, jehož ustanovení se během období změnilo, ukazuje `CzLaw/SocialniPojistne/Osvc/`.

## Zdroj dat

[Manifest dávky](sources/manifest.json) uvádí vydání, URL, velikost a SHA-256 každého exportu, původní ELI, účinnost a očekávaný počet uzlů každého znění. Příkaz `just fetch` ověří tři archivy (cca 1,8 GB) před nahrazením místních souborů. `just sources` ověří jejich totožnost, účinnost nedatovaného sdělení podle metadat a propojení fragmentů před zveřejněním celé sady.

Klíč `periods` obsahuje pro každý ročník začátek, konec a předpisy použité v tomto období. `just sources` pro každý předpis vybere poslední znění účinné k začátku období a všechny změny do jeho konce. Datum účinnosti u nedatovaného ELI ověří v metadatech. `just check` porovná roky s výčtem `Params` v Leanu. U společného pravidla stačí jeden úryvek, pokud má celý příslušný uzel stejné znění i v druhém roce. Přeřazení paragrafu pod novou hlavu zachová jeho identitu. Změněný text potřebuje citaci každé podoby, přečíslovaný odstavec citaci pro každý příslušný rok. `.inYear` vymezuje roční působnost a `.effectiveFrom` začátek pravidla během roku. U každé věty `law_rule` s prvním parametrem typu `Params` kontrola vyžaduje právní oporu ve všech ročnících. Takto je ověřena například věta `tax16_mono` o neklesající dani podle § 16.

Po obnově zapíše `just sources` do manifestu SHA-256 každého přiloženého souboru. `just check` ověřuje otisky i to, že každé deklarované znění má právě soubory JSONL a Markdown, takže ruční úprava textu znění, chybějící nebo přebytečný soubor kontrolou neprojde. Nezávislé sestavení jinam porovná s manifestem `python3 -BEs tools/source_manifest.py verify --out <adresář>`.

Adresy vydavatele poskytují denní export. Pokud už obsahují novější dávku, použijte archivované soubory odpovídající hashům, např. `just bulk=/cesta/k/davce sources`. Pro běžný `just check` jsou potřebná znění přiložena v repozitáři.

## Hranice modelu

Roční výpočet DPFO, pojistného OSVČ, OBZP, paušálního režimu a obratu pro DPH pokrývá roky 2025 a 2026. Příkaz `pausalni-zaloha` přijímá i rok 2027. Číselné příklady níže bez vyznačeného roku odpovídají výchozímu období 2026.

| Vybrané hodnoty | 2025 | 2026 |
| --- | ---: | ---: |
| Průměrná mzda pro zákonné limity | 46 557 Kč | 48 967 Kč |
| Měsíční minimální mzda | 20 800 Kč | 22 400 Kč |
| Roční hranice vyšší sazby DPFO | 1 676 052 Kč | 1 762 812 Kč |
| Měsíční hranice účasti u DPP | 11 500 Kč | 12 000 Kč |
| Paušální záloha prvního pásma po vypořádání změn během roku | 8 716 Kč | 9 162 Kč |

Předpoklady jednotlivých funkcí označuje v kódu komentář `-- MODEL:`.

### Poplatník a příjmy

Při nesplnění paušální daně se za rok 2025 důvod k podání přiznání vyhodnotí podle obecných podmínek § 38g. Pro rok 2026 zakládá povinnost přímo odstavec 7.

- Tuzemské DPP se zadávají do seznamu `dpp`. Pro každého plátce a měsíc uveďte jediný záznam, např. `{"platce":1,"mesic":1,"odmeny":[6000,6000],"prohlaseni":false}`. Číselné označení plátce je syntetické. Pro podepsané prohlášení lze zadat měsíční `osobni`. Tabulka ukáže účast na nemocenském pojištění, srážku, zálohu a bonus. Při souběhu s běžnou měsíční mzdou u téhož plátce zadejte stejné číslo `platce` také u mzdy. DPP od ní převezme prohlášení. Společnou zálohu i případný bonus pak najdete v řádku mzdy, měsíční slevy se zadávají u mzdy jen jednou. Bez čísla u mzdy se předpokládá zaměstnavatel odlišný od plátců DPP. Do roční mzdy zapsané dohody znovu nezahrnujte. Volba `zahrnoutSrazkuDpp` v běžném přiznání zahrne všechny příjmy podle § 6 odst. 4 z předaných DPP a započte související daň. Předpokladem volby je úplný seznam všech takových příjmů rezidenta. Srážku z DPP již nepřičítejte k zálohám z potvrzení. [Finanční správa k souběhu mzdy a dohody u jednoho zaměstnavatele](https://app.fs.gov.cz/dotazy-verejnosti/dotaz/prijem-z-hlavniho-pracovniho-pomeru-a-dpp-u-jednoho-zamestnavatele-3282)

- Model DPFO pokrývá rezidenta s tuzemskými příjmy a se zahraničními kapitálovými příjmy v obecném základu. Paušální režim (§ 2a, § 7a) počítá samostatný model popsaný [níže](#paušální-režim). Výpočet nezahrnuje účast společníků v. o. s. a komplementářů k. s. ani ostatní zahraniční příjmy. Model počítá také zdravotní a důchodové pojistné OSVČ, zálohy a zdravotní pojistné OBZP podle statusu v jednotlivých měsících. Pojistné zaměstnanců a zaměstnavatelů ani nemocenské pojištění OSVČ nepočítá.
- Do § 8 vstupují zdanitelné příjmy připadající rezidentovi po osvobození a rozdělení mezi manžely (§ 8 odst. 7), v Kč před případnou zahraniční daní. Tuzemské dividendy a běžné úroky ze soukromých účtů zdaněné konečnou srážkou se vynechají (§ 8 odst. 3). Zahraniční dividendy a další hrubé výnosy v obecném základu patří do `kapital.ostatni`. Model předpokládá, že poplatník nezvolil samostatný základ podle § 16a a neuplatňuje vyloučení dvojího zdanění podle § 38f. Zvláštní sazbu podle § 36 model počítá u tuzemských DPP zadaných do seznamu `dpp`.
- U zápůjčky nebo úvěru model odečte jen zaplacený úrok z částek použitých na jeho poskytnutí, nejvýše do výše přijatého úroku. Při splacení dluhopisu nebo vkladního listu tvoří příjem již kladný rozdíl proti pořizovací ceně každého papíru (§ 8 odst. 2). Prodej cenného papíru patří do § 10. U zahraničních penzijních a pojistných plnění se zadává již přidělená část zákonného snížení podle § 8 odst. 6. Model u jedné výplaty uplatní snížení nejvýše do její výše. [Finanční správa – kapitálové příjmy](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/fyzicke-osoby/kapitalove-prijmy)
- Soukromé převody cenných papírů přijímají tržby, náklady a roční úhrny s přesností na haléře. Při nákladech 80 000 Kč a prodeji za 100 000 Kč je příjem osvobozen. Při prodeji za 100 000,01 Kč už do § 10 vstoupí 20 000,01 Kč. Přesná částka se přenese do základu, zaokrouhlení se uplatní až podle § 16 odst. 2. Ostatní částky mají přesnost uvedenou u daného vstupu.
- U § 7 a § 9 předpokládáme jednoduchý případ, ve kterém stačí od připravených příjmů odečíst uznatelné výdaje podle § 23 až 33. Odpis může být daňovým výdajem bez letošní platby. Osobní útrata patří pouze do peněžního toku. Varianty paušálu a skutečných výdajů porovnávají jeden rok. Přechod mezi roky může podle § 23 odst. 8 vyžadovat úpravu předchozího základu, zejména o pohledávky, dluhy či zásoby. Zbývající letošní ztrátu model vypíše. Do `drivejsiZtraty` lze zadat již pravomocně stanovené ztráty v pořadí požadovaného uplatnění. Položka obsahuje `rok`, dostupný `zustatek`, částku `uplatnit` a volitelně `vzdani` práva na budoucí odpočet. Model ukáže skutečný odpočet proti § 7 až 10 a částku převoditelnou do dalšího roku. Zpětný odpočet nepokrývá.
- Spolupracuje-li výhradně manžel, lze zadat původní činnost do `osvc` a připojit např. `"spoluprace":{"podilProcent":45,"mesicu":6,"manzel":{}}`. Výstup má sloupec pro každou osobu. Objekt `manzel` může obsahovat její vlastní běžné vstupy, `umrti` označuje úmrtí některého z obou. Pro zlomková procenta lze uvést celočíselný čitatel v `podilProcent` a `jmenovatelPodilu`. Model rozdělí každou kategorii příjmů i výdaje přesně, včetně případného zlomku koruny. Výdaje paušálem vycházejí z původní činnosti před rozdělením. U ostatních spolupracujících osob zadejte již přidělené částky. U společných příjmů ověřte § 12. Při nerovném dělení, pro které tento paragraf vyžaduje prokázanou výši, zvolte skutečné výdaje. Pole `jine` nezahrnuje autorské příspěvky samostatně zdaněné srážkou podle § 7 odst. 6. Příjem z nájmu ze společného jmění uveďte celý jen u jednoho z manželů (§ 9 odst. 2).

### Ostatní příjmy a osvobození

- Přímo nabyté soukromé akcie lze zadat jako `ostatni.akcie`. Každý prodej obsahuje `nabyti`, `prevod` ve tvaru RRRR-MM-DD, `trzba`, `porizovaciCena` a volitelně další související `vydaje`. Model sečte všechny tržby za rok a poté vyloučí prodeje po třetím výročí nabytí. V den výročí ještě doba tří let překročena není. Seznam nahrazuje souhrnná pole `cp…`. Pokrývá běžné akcie držené výhradně v soukromém majetku, bez dědictví, přeměn a zaměstnaneckých opcí.

- Soukromé peněžní dary obdarovaného rezidenta patří do `ostatni.prijateDary`. Každý obsahuje syntetické číselné označení `darce`, `castka`, příznak `prilezitostny` a případně `osvobozeni` podle § 10 odst. 3 písm. c) bodu 1 (`pribuzny`) nebo 2 (`domacnost`). Vstup potvrzuje všechny podmínky daného bodu. U ostatních příležitostných darů se limit 50 000 Kč posuzuje za každého dárce zvlášť. Zdanitelná část vstoupí do § 10 a do testu ostatních příjmů paušální daně.

- V roce 2025 lze zadat `ostatni.kryptoPrevody` s položkami `prevod` (datum), `prijmy`, `naklady` a `casovyTest` (potvrzené splnění podmínek držby). Příjem do 14. února včetně vstupuje do § 10. Teprve od 15. února se převody započítávají pro hodnotové a časové osvobození. U souhrnného vstupu patří starší převody do `kryptoBezTestu` a `kryptoNakladyBezTestu`. Do `kryptoUhrn` uveďte jen převody od účinnosti a všechny dlouhodobé z nich rozepište v `kryptoCasovyTest`. [Stanovisko GFŘ k roku 2025](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/Zapis_KV_KDP_04_26.pdf#page=41)
- Strop 40 mil. Kč se v roce 2025 rozděluje poměrně mezi příjmy po časovém testu z cenných papírů a kryptoaktiv. Model předpokládá, že současně neprodáváte podíly v obchodních korporacích nepředstavované cenným papírem podle § 4 odst. 1 písm. q), které do stropu také patří. U souhrnného vstupu představuje rozdíl `cpUhrn − cpPrijmy` příjem z dlouhodobých převodů. Jejich doložené výdaje patří do `cpNakladyCasovyTest`. U jednotlivé dlouhodobé akcie lze za rok 2025 zvolit `trzniHodnota2024` podle § 10 odst. 9 k 31. prosinci 2024. V roce 2026 se strop vztahuje pouze na kryptoaktiva.
- `cpUhrn` a `kryptoUhrn` jsou samostatné roční úhrny pro hodnotový test, včetně převodů osvobozených dobou držby. Do `cpPrijmy` či `kryptoPrijmy` patří zbývající převody a do nákladů jen výdaje k nim. Při vynechání úhrnu jej tvoří samotné zadané příjmy. Při souhrnném vstupu splnění časového testu potvrzuje uživatel. Do `ostatni.kryptoCasovyTest` lze zadat seznam kvalifikovaných převodů s poli `prijmy` a `naklady`. Z převodů za 50 mil. Kč s náklady 10 mil. Kč model po uplatnění stropu zahrne do § 10 příjem 10 mil. Kč a výdaje 2 mil. Kč. Při současném zadání `kryptoUhrn` do něj zahrňte i tyto kvalifikované převody, jinak jej model sestaví ze zadaných částek. Každý převod patří pouze do jedné skupiny. Příjem z podílů připadajících na podílové listy při zrušení podílového fondu má v § 4 odst. 1 písm. t) vlastní limit 100 000 Kč. Model ho nepočítá a do `cpPrijmy` ani `cpUhrn` nepatří. Pořadí obou testů dokládá Finanční správa jen pro cenné papíry, u kryptoaktiv jde o analogii modelu. Zda do úhrnu patří i převody bez nároku na osvobození, zůstává otevřené ([otázka 2](doc/otazky.md#2-co-se-počítá-do-limitu-100-000-kč-u-cenných-papírů-a-kryptoaktiv--4-odst-1-písm-t-a-zj)).
- `cpBezTestu`, `kryptoBezTestu` a příslušné `cpNakladyBezTestu`, `kryptoNakladyBezTestu` patří zdanitelným převodům v § 10 bez nároku na hodnotové osvobození. Příkladem je krátkodobý převod elektronického peněžního tokenu. Token do `kryptoUhrn` nepatří. U obchodního majetku posuďte zařazení do § 7 a zákonné výluky po ukončení činnosti (§ 4 odst. 1 písm. t, u, zj a zk). Při souběhu vyplňte roční úhrn podle příslušného písmene. Každý zdanitelný převod zadejte jen jednou. Pro časový test kmenového listu platí pět let, u papírů nabytých uplatněním kvalifikované zaměstnanecké opce podle § 6a se osvobození podle písm. u) neuplatní.
- Limit 50 000 Kč se v tomto modelu vztahuje na úhrn běžných příležitostných příjmů podle § 10 odst. 1 písm. a). Převody podle písm. b) a c) mají jiné podmínky. Zvláštní výdaje zemědělské výroby ani zákonný příjem 1 000 Kč na včelstvo při nejvýše 50 včelstvech nejsou zahrnuty. U zdanitelných prodejů zahrňte prokazatelné výdaje podle § 10 odst. 4 a 5, u papírů také příslušnou nabývací či pořizovací cenu a související poplatky při nákupu a prodeji. Náklady osvobozené části se do daňových výdajů nezapočtou, u částečného osvobození je rozdělte poměrně.
- Ze zdanitelných převodů jiných věcí podle § 10 odst. 1 písm. b) bodu 3 jsou podporována pouze kryptoaktiva. Rozsah společného započtení s jinými věcmi řeší [otázka 5](doc/otazky.md#5-kryptoaktiva-jako-druh-příjmu-v--10).

### Nezdanitelné části základu

Úroky připadající na podíl v bytovém družstvu podle novely č. 176/2025 Sb. lze do uznatelného vstupu zahrnout od roku 2026. Za rok 2025 platí pro úroky § 15 odst. 3 a 4 a pro příspěvky na stáří § 15 odst. 5 a 6.

- Za roky 2025 a 2026 lze u darů odečíst až 30 % základu podle § 1 odst. 1 zákona č. 128/2022 Sb. Do `dary` patří doložená hodnota po ověření příjemce, účelu, ocenění a podílu poplatníka na společném daru (§ 15 odst. 1). Model ponechává procentní strop přesný až do zaokrouhlení sníženého základu podle § 16 odst. 2. Při základu 300 142 Kč je 30 % přesně 90 042,60 Kč. Po maximálním odpočtu se zdaní 210 000 Kč. Řádek 46 přiznání je v celých Kč a elektronický formulář strop sám nepočítá ani jeho překročení při zápisu nehlásí. S 90 042 Kč vyjde základ 210 100 Kč a daň o 15 Kč vyšší než v modelu, s 90 043 Kč vyjde daň stejně ([otázka 9](doc/otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2), [řádky formuláře](examples/formulare/dpfdp7.json)).
- `uroky` a `urokyMesicu` jsou úroky a měsíce placení pro bytové potřeby obstarané od 1. 1. 2021 (150 000 Kč ročně). U dříve obstarané bytové potřeby a jejího kvalifikovaného refinancování zadejte `urokyStare` a `urokyStareMesicu` (300 000 Kč ročně). Každý limit se krátí na dvanáctiny. Při souběhu lze celkem uplatnit až 300 000 Kč za domácnost. [Metodika Finanční správy, příklady souběhu](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-ke-zmene-vyse-limitu-uhrnne-castky-uroku.pdf)
- Společný strop 300 000 Kč model krátí podle `urokyDomacnostMesicu`, počtu měsíců, ve kterých domácnost platila úroky z kteréhokoli úvěru. Při šesti měsících nového úvěru s úroky 75 000 Kč a šesti měsících starého s úroky 150 000 Kč lze uplatnit 150 000 Kč, pokud se měsíce kryjí (`"urokyDomacnostMesicu": 6`), a 225 000 Kč, pokud na sebe navazují (`"urokyDomacnostMesicu": 12`). Souběh zákon výslovně neřeší a krácení společného stropu je čtení modelu, viz [otázka 8](doc/otazky.md#8-souběh-starých-a-nových-úvěrů-na-bydlení--15-odst-4).
- Před zadáním úroků ověřte financovanou bytovou potřebu, vlastnictví či členství a trvalé bydlení osob podle § 15 odst. 3 až 5. Při smíšeném užití zadejte poměrnou část připadající na bydlení. U úvěru bytového družstva patří do úhrnu částka zaplacená členem připadající na jeho podíl. Při spoluvlastnictví podílu nebo společném jmění uplatňuje odpočet jedna osoba nebo všechny stejným dílem.
- Úroky zadávejte v uznatelné výši za celou domácnost. Při jediném uplatňujícím se použije celý přípustný odpočet. Při dělení zadejte také `urokyPodilPoLimitu`, svůj podíl po omezení za domácnost. U jedné smlouvy uplatňuje odpočet jediný zletilý účastník nebo všichni rovným dílem. Při 200 000 Kč úroků z nového úvěru a dvou účastnících s rovným dílem uvede každý `{"uroky":200000,"urokyPodilPoLimitu":75000}`.
- Do `sporeni` patří daňově způsobilá část příspěvků z potvrzení poskytovatelů. U dotčených penzijních produktů se posuzuje každý měsíc a část nad hranicí pro nejvyšší státní příspěvek (§ 15 odst. 7). Například potvrzených 18 000 Kč na spoření a 9 000 Kč na podporované pojištění dlouhodobé péče zadejte jako 27 000 Kč. Limit 48 000 Kč platí společně. Navrácení dřívější daňové podpory podle § 15b výpočet nepokrývá.

### Slevy a zvýhodnění na děti

- U manžela zadejte vedle potvrzení ostatních podmínek `osobni.mesiceManzela`. U dítěte lze zadat např. `{"poradi":1,"mesice":[7,8,9,10,11,12]}`. Měsíce se číslují od ledna jako 1. Vynechaný seznam znamená celý rok, prázdný žádný měsíc. Stejné pořadí lze použít v různých měsících. Příjem manžela se testuje za celý rok. Při narození 15. července náleží za červenec až prosinec na první dítě 7 602 Kč a na manžela od srpna 10 350 Kč. Při narození 1. července lze za splnění ostatních podmínek uplatnit i červenec na manžela, tedy 12 420 Kč.
- Před osobními slevami předpokládáme nulový odpočet na podporu výzkumu a vývoje i odborného vzdělávání (§ 34 odst. 4) a žádné slevy podle § 35, § 35a ani § 35b. Uplatnění slevy podle § 35a nebo § 35b navíc vylučuje zvýhodnění na dítě (§ 35c odst. 1).
- `manzelSDitetemDo3` potvrzuje v uplatněných měsících soužití s manželem (včetně partnera podle § 21e odst. 3) a vyživovaným dítětem poplatníka do tří let. U vnuka vyžaduje § 35bb odst. 3 péči nahrazující péči rodičů. `prijemManzela` je zákonný vlastní příjem za rok po výlukách v § 35bb odst. 4, například po vyloučení rodičovského příspěvku. Peněžitá pomoc v mateřství se započítává. Příznaky ZTP/P potvrzují zákonný nárok na průkaz příslušné osoby.
- `deti` zahrnuje jen vyživované děti podle § 35c odst. 6 v jedné domácnosti v EU/EHP. Totéž dítě může za stejný měsíc uplatnit jen jeden poplatník. U vnuka musí jeho rodičům chybět dostatečný příjem k uplatnění nároku. Zletilé dítě do 26 let musí splnit podmínky přípravy na povolání či zdravotních překážek a nesmí mu být přiznán invalidní důchod třetího stupně. `invalidita` potvrzuje přiznaný invalidní důchod nebo příslušnou zákonnou alternativu, včetně souběhu se starobním důchodem (§ 35ba odst. 1 písm. c a d).
- Pro bonus vstupují do součtu § 6 a § 7 hrubé příjmy po výlukách v § 35c odst. 4. Vyřaďte osvobozené příjmy, příjmy vyňaté podle § 38f a příjmy zdaněné srážkou, ledaže se uplatní § 36 odst. 6 nebo 7. Zahraniční a zvláštní srážkové režimy vyžadující další výpočty model nepokrývá.

### Roční daň a peněžní tok

- Řádek `podat priznani § 38g` uvede výsledek i důvod. V objektu `priznani` lze potvrdit `soubezniPlatci` a `prohlaseniUVsech` pro zaměstnání podléhající záloze. Pokud jsou zaměstnání zadaná po měsících a plátci se v žádném měsíci nepřekrývají, CLI rozpozná postupná zaměstnání. Při chybějících údajích tabulka pojmenuje potřebný údaj. Výpočet pokrývá tuzemské příjmy rezidenta, vykázanou ztrátu, zaměstnaneckou výjimku a paušální režim. Zvláštní povinnosti z důvodu zahraničních příjmů a dodanění dřívějších osvobození vyžadují samostatné posouzení.

- Běžnou mzdu u jednoho zaměstnavatele za měsíc lze zadat polem `mzdyPoMesicich` místo ročního `zamestnani`. Každá položka má jedinečný `mesic` (1 až 12), `hrubaMzda`, volitelné měsíční `osobni` a `prohlaseni` (výchozí `true`). Roční mzda je součet. Roční nároky se zadávají u varianty. Tabulka ukáže měsíční zálohy a bonusy i oba součty. Skutečné platby z potvrzení patří do `platbyDane`. Dvanáct mezd po 30 001 Kč dává při základní slevě zálohy 23 340 Kč a roční daň 23 160 Kč.

- Pro řádek 91 běžného přiznání zadejte `platbyDane` s částkou `srazeneZalohy` před vrácením přeplatku, případně `vracenyPreplatek`, `ostatniDanoveZalohy` a `vyplaceneBonusy`. Vynechané volitelné částky činí nula. Při mzdě 600 000 Kč a zálohách 60 000 Kč vychází přeplatek 840 Kč. Výslovná nula znamená známou nulovou platbu, vynechaný objekt ponechá řádek neurčený. Při nesplnění paušální daně patří stejné údaje do `pausalniRezim.zaplaceneZalohy`.

- Roční nárok na bonus a rozdíl předepsané daně a tohoto nároku jsou výsledky za celý rok. U dvou dětí činí při příjmu 134 400 Kč roční bonus 37 524 Kč. Skutečná platba či vratka závisí také na zálohách, již vyplacených měsíčních bonusech a žádosti o výplatu (§ 35c odst. 11 a 12). Roční zúčtování zaměstnavatele včetně pravidla zachování měsíčních bonusů (§ 35d odst. 6) je mimo výpočet.
- Volitelný objekt `tok` obsahuje obě částky `prijato` a `zaplaceno` za rok v Kč, před DPFO. U mzdy vyjděte z peněžní částky před sraženou DPFO. Do plateb zahrňte i peněžní dary, zaplacené úroky a letošní nákupy. Směna či dřívější pořizovací cena do letošních plateb nevstupují. Tabulka odečte od tohoto toku roční daň po zohlednění nároku na bonus. Při mzdě 600 000 Kč a peněžním daru 10 000 Kč dá `{"prijato":600000,"zaplaceno":10000}` po roční DPFO 532 340 Kč. Výsledek časově přiřazuje daň k roku výpočtu. Bez objektu `tok` částku nelze určit.

### Zdravotní pojistné OBZP

Objekt `obzp` obsahuje příznak `trvalyPobyt` v ČR a tři seznamy měsíců `zamestnani`, `osvc` a `stat`. Uveďte i prázdné seznamy. Do seznamu patří měsíc s alespoň jedním dnem zaměstnání zakládajícího účast, samostatné činnosti nebo platby státem. Za každý celý měsíc bez takového statusu vyjde při trvalém pobytu v ČR v roce 2026 částka 3 024 Kč. Příjem z nájmu výsledek neurčuje. Roční součet pojistného OBZP se odečte od peněžního toku po pojistném. Při paušálním režimu po část roku se pojistné OBZP za zbývající měsíce promítne také do toku po úhradě paušálních záloh. [VZP k pojistnému OBZP](https://www.vzp.cz/platci/informace/obzp)

### Zdravotní pojistné OSVČ

- V roce 2025 u pokračující činnosti může mít státní pojištěnec nulové roční minimum a současně platit zálohu z předchozího přehledu. V prvním roce činnosti státní pojištěnec zálohy neplatí. Do `zamestnaniHlavniZdroj` zadejte měsíce souběhu se zaměstnáním, kdy SVČ nebyla hlavním zdrojem příjmů (§ 8 odst. 3 v roce 2025). Pole `zamestnaniSMinimem` určuje roční minimum samostatně. Do `neschopnost` patří celé měsíce pracovní neschopnosti nebo karantény pro zproštění zálohy podle § 7 odst. 2. Nárok na dávku rozhodný pro krácení ročního minima se zadává v `jinaVyjimka`. V roce 2026 se zálohy neplatí ani v dalších měsících bez minima podle § 3a.
- Pro měsíční rozpis u jedné pojišťovny slouží `pojistne.zdravotniZalohy`. Seznam `cinnost` obsahuje měsíce výkonu (výchozí celý rok). Do `stat`, `zamestnaniSMinimem` a `jinaVyjimka` patří celé měsíce splňující odpovídající výjimku podle § 3a. Z nich model odvodí také počet měsíců s ročním minimem. Při `zahajeni:true` činí povinná měsíční záloha s minimem 3 143 Kč za rok 2025 a 3 306 Kč za rok 2026. U pokračující činnosti platí `dosavadniZaloha` alespoň v nové minimální výši do měsíce, za který již platí nový `prehled` s poli `mesic`, `vymerovaciZaklad` a `mesicuVykonu`. Do `mesic` patří měsíc podání nebo zákonné lhůty podle § 8 odst. 2. Případná individuálně povolená snížení záloh se neposuzují. Volitelné `zaplaceno` je skutečně započtená platba za rok. [VZP k výjimkám od roku 2026](https://www.vzp.cz/o-nas/tiskove-centrum/otazky-tydne/ktere-osvc-nemusi-hradit-zalohy-v-roce-2026)

- Model počítá pojistné OSVČ za zvolený kalendářní rok (§ 2, § 3a a § 4 odst. 2 zákona č. 592/1992 Sb.). Daňovým základem je dílčí základ § 7 z modelu DPFO, tedy jen tuzemské příjmy. Pojistné OSVČ, jejíž daň je rovna paušální dani, popisuje oddíl [Paušální režim](#paušální-režim). Kdo je OSVČ podle § 5 písm. b) zákona č. 48/1997 Sb., posoudí uživatel.
- Počet měsíců s minimem určí model z rozpisu `zdravotniZalohy` nebo ze zadaného počtu `zdravotniMinimumMesicu`. Podle tohoto počtu krátí roční minimum (§ 3a odst. 4). Zda některá skutečnost podle § 3a odst. 3 a 4 nastala a trvala celý kalendářní měsíc, neposuzuje. Neporovnává ani počet měsíců s ostatními údaji varianty, například se mzdou ze zaměstnání.
- Při ztrátě a bez minima vychází vyměřovací základ i pojistné nulové. Zákon záporný základ neupravuje. Přehled OSVČ v takovém případě zapíše jako vyměřovací základ minimální základ, tedy nulu, a vzorce VZP uvádějí: „V případě záporného výsledku se výsledná hodnota nahrazuje nulou.“ [VZP – vzorce pro výpočet pojistného](https://www.vzp.cz/platci/informace/osvc/vymerovaci-zaklad-a-vypocet-pojistneho/vypocet-vyse-pojistneho/vzorce-pro-vypocet-pojistneho)
- CLI vypočte roční pojistné. Při zadání skutečných plateb v běžném rozpisu záloh nebo v přehledu po nesplnění § 7a ukáže i doplatek či přeplatek. Pojistné ze souběžného zaměstnání (§ 3) nepočítá. Nepočítá ani změnu pojišťovny během roku, při které přehled dělí pojistné podle měsíců pojištění (řádek 5).
- Řádky tabulky odpovídají přehledu pro zdravotní pojišťovnu. Dílčí základ § 7 je řádek 3 přehledu (řádek 37 přiznání a řádek 113 přílohy č. 1), počet měsíců s minimem řádek 6, minimální základ řádek 9, vyměřovací základ řádek 14 a pojistné řádek 16. Přiznání uvádí dílčí základ v celých Kč, model ho přebírá přesně. Pojistné se proto může od přehledu lišit nejvýše o 1 Kč ([otázka 9](doc/otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)). [Přehled OSVČ za rok 2025](https://www.vzp.cz/formulare/prehled-osvc-2025.pdf) · [Poučení k přehledu](https://www.vzp.cz/formulare/prehled-osvc-2025-pouceni.pdf)
- Pojistné OSVČ není daňovým výdajem (§ 25 odst. 1 písm. g) zákona o daních z příjmů), do `skutecneVydaje` proto nepatří. Řádek s peněžním tokem po dani a pojistném odečte roční pojistné od toku po DPFO. Platby pojistného a záloh do `tok.zaplaceno` nezahrnujte.

### Důchodové pojistné OSVČ

- Model počítá pojistné na důchodové pojištění a příspěvek na státní politiku zaměstnanosti OSVČ za zvolený kalendářní rok (§ 5b, § 6 odst. 2, § 7 odst. 1 písm. e) bod 1 a § 15a odst. 5 zákona č. 589/1992 Sb.). Daňovým základem je dílčí základ § 7 z modelu DPFO, tedy jen tuzemské příjmy. Pojistné OSVČ, jejíž daň je rovna paušální dani, popisuje oddíl [Paušální režim](#paušální-režim). Kdo je OSVČ podle § 9 zákona č. 155/1995 Sb., posoudí uživatel.
- Druh činnosti a počet jejích měsíců přebírá model ze vstupu. Zda je činnost vedlejší podle § 9 odst. 6 zákona č. 155/1995 Sb. a které měsíce se započtou, neposuzuje. Při změně během roku rozdělí model dílčí základ § 7 podle započtených měsíců. Pro účast za vedlejší činnost použije měsíce podle § 10 odst. 2 a 3 zákona č. 155/1995 Sb., pro pojistné měsíce podle § 5b odst. 1 a 2 zákona č. 589/1992 Sb. Pokud po vyloučení nezbude pro některý z poměrů žádný měsíc, CLI umí rozdělit jen nulový základ. [Otázka k nulovému počtu měsíců](doc/otazky.md#11-rozdělení-základu-bez-započteného-měsíce)
- Účast na pojištění při vedlejší činnosti vzniká, když daňový základ dosáhne rozhodné částky (§ 10 odst. 2 a 3 zákona č. 155/1995 Sb.). Ta za rok 2026 činí 117 521 Kč a za každý nezapočtený měsíc se snižuje o 9 794 Kč. Přihlášku k účasti podle § 10 odst. 4 model nepočítá, pod rozhodnou částkou proto vyměří pojistné pouze za případnou hlavní činnost. [ČSSZ – OSVČ v kostce](https://www.cssz.gov.cz/web/cz/osvc-v-kostce)
- Pro rozhodnou částku podle § 10 odst. 3 zákona č. 155/1995 Sb. se k nároku na výplatu nemocenského počítá také prvních 14 dnů dočasné pracovní neschopnosti. Počet měsíců pro minimum podle § 5b odst. 2 zákona č. 589/1992 Sb. se proto může lišit. Při základu 110 000 Kč a 12 měsících pro minimum vychází při 12 měsících pro rozhodnou částku pojistné 0 Kč, při 11 měsících 18 877 Kč. Oba počty přebírá model ze vstupu. [ČSSZ – povinná účast OSVČ](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast)
- Dvanáct zaokrouhlených dvanáctin převyšuje rozhodnou částku o 7 Kč. Bez jediného započteného měsíce tak vychází rozhodná částka záporná, při nulovém počtu měsíců i pro minimum to pojistné neovlivní (věta `secondary_without_months_2026`).
- Při jediném druhu činnosti vychází model z 55 % daňového základu a uplatní příslušné minimum. Podle § 5d se vyměřovací základ zaokrouhlí na celé koruny nahoru. Například při dílčím základu 373 953 Kč a celoroční hlavní činnosti vyjde 55 % na 205 674,15 Kč. Pojistné z 205 675 Kč činí 60 058 Kč. Vyšší základ, který si OSVČ může určit, model nepočítá. Nejnižší měsíční vyměřovací základ činí při hlavní činnosti 35 % průměrné mzdy, tedy 17 139 Kč, a při vedlejší 11 %, tedy 5 387 Kč. Při zahájení po dvaceti kalendářních letech bez SVČ se za hlavní měsíce uplatní nižší základ 12 242 Kč v roce zahájení a dvou následujících letech. Do `pojistne.zahajeniOsvc` zadejte `rok` zahájení a případně `posledniPredchoziRok` výkonu před zahájením. Vynechaný předchozí rok znamená první zahájení. Bez objektu platí obecné minimum. Zproštění záloh po pětileté přestávce trvá jen v roce zahájení a následujícím roce mimo paušální režim. Roční pojistné se vypočte i při zproštění. [ČSSZ k zahájení činnosti](https://www.cssz.cz/web/cz/zalohy-na-pojistne-na-duchodove-pojisteni)
- Při změně druhu činnosti model podle pokynů ČSSZ zaokrouhluje 55 % z poměrného daňového základu každého pojištěného druhu zvlášť nahoru. Při účasti i za vedlejší činnost porovná tři částky. První je součet obou takto vypočtených základů, druhá je součet minim za hlavní a vedlejší měsíce a třetí je hlavní minimum plus vypočtený základ z vedlejší činnosti. Na nejvyšší z nich uplatní roční maximum. Například při šesti měsících každého druhu a základu 240 000 Kč rozhodne třetí částka, tedy 102 834 + 66 000 = 168 834 Kč. Bez účasti za vedlejší měsíce použije model jen hlavní podíl a jeho minimum. [Pokyny ČSSZ k přehledu za rok 2025, řádky 25 až 27](https://eportal.cssz.cz/documents/20122/35805/OSVC_2025_Pokyny%2Bk%2Bvypln%C4%9Bn%C3%AD.pdf#page=2)
- Zákon č. 90/2026 Sb. snížil od 1. 7. 2026 nejnižší měsíční vyměřovací základ při hlavní činnosti ze 40 % na 35 % průměrné mzdy. Podle jeho čl. II bodu 5 se roční vyměřovací základ za rok 2026 počítá z nižšího základu ve všech měsících. Model proto cituje obě podoby § 14 odst. 5 i přechodné ustanovení ([otázka 6](doc/otazky.md#6-které-znění-platí-pro-rok-2026)). [ČSSZ – změna pojistného od 1. 7. 2026](https://www.cssz.gov.cz/web/cz/-/informace-pro-osvc-o-zmene-pojistneho-na-duchodove-pojisteni-od-1-7-2026)
- Maximální vyměřovací základ je 48násobek průměrné mzdy, tedy 2 234 736 Kč v roce 2025 a 2 350 416 Kč v roce 2026. Při souběhu zadejte do `pojistne.zakladyZeZamestnani` úhrn vyměřovacích základů ze všech potvrzení zaměstnavatelů. Výchozí úhrn je nula. Pro základ OSVČ zbude nejvýše rozdíl do maxima, i kdyby byl nižší než minimum. Při vyčerpání maxima zaměstnáním činí pojistné OSVČ nula. Případný přeplatek zaměstnance zůstává mimo výpočet. [ČSSZ – vyměřovací základy a zálohy v roce 2026](https://www.cssz.gov.cz/zalohy-na-pojistne-na-duchodove-pojisteni)
- V běžném přehledu lze zadat `pojistne.starobniDuchodMesicu`, počet měsíců výkonu s důchodovým věkem a nárokem na výplatu plného starobního důchodu po celý měsíc. Podmínku za měsíc úmrtí lze splnit od jeho počátku do dne úmrtí. Výstup ukáže pojistné před slevou, poměrnou část konečného základu, slevu zaokrouhlenou nahoru a pojistné po slevě. Při základu 198 000 Kč a devíti celých měsících z dvanácti je sleva 9 653 Kč. Samostatnou žádost o slevu při dani rovné paušální dani model nepokrývá. [Příklad ČSSZ](https://www.cssz.gov.cz/web/cz/sleva-na-pojistnem-pro-osvc-ktera-je-pozivatelem-starobniho-duchodu)
- Věty pro důchodové pojištění určují výši minimálních záloh. Při hlavní činnosti činí v roce 2025 po celý rok 4 759 Kč, do června 2026 pak 5 720 Kč a od července 5 005 Kč, protože zálohy za dřívější měsíce se podle čl. II bodu 1 zákona č. 90/2026 Sb. stanoví podle dosavadního znění. Při vedlejší činnosti činí 1 496 Kč v roce 2025 a 1 574 Kč v roce 2026. Zálohu zaokrouhluje model na celé koruny nahoru jako pojistné (§ 7 odst. 3), částky ČSSZ tomu odpovídají. Při zadání historie činnosti určí CLI také zproštění záloh podle § 14 odst. 9, které se vztahuje na zahájení od 1. ledna 2025. Výše zálohy z přehledu za předchozí rok (§ 14 odst. 2 a 4), jiné měsíční výjimky a splatnost vyžadují samostatné posouzení.
- Vypořádání (§ 14 odst. 11 a 12) odečte od ročního pojistného zaplacené zálohy bez částky vrácené na žádost podle čl. II bodu 2 zákona č. 90/2026 Sb. Vratku za měsíce do června počítá model jen pro OSVČ, která by i podle nového znění platila minimální zálohu, tedy 715 Kč za měsíc. Při hlavní činnosti po celý rok s minimálními zálohami vznikne přeplatek 4 294 Kč. Po vratce 4 290 Kč zbývají 4 Kč, o které dvanáct zaokrouhlených záloh 5 005 Kč převýší roční pojistné (věta `minimum_advances_settlement_2026`). Novela tak OSVČ s minimem po celý rok ušetří 8 577 Kč, stejně jak uvádí ČSSZ (věta `amendment_saving_2026`).
- Přiznání uvádí dílčí základ v celých Kč, model ho přebírá přesně. Pojistné se proto může od přehledu o příjmech a výdajích lišit nejvýše o 1 Kč. Výjimkou je vedlejší činnost těsně u rozhodné částky, kde zaokrouhlení rozhodne o účasti. Živnost s příjmy 293 801 Kč a paušálem 60 % má přesný dílčí základ 117 520,40 Kč a účast v modelu nevzniká. S výdaji zaokrouhlenými na koruny dolů by základ činil 117 521 Kč a pojistné 18 877 Kč ([otázka 9](doc/otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).
- Pojistné není daňovým výdajem (§ 25 odst. 1 písm. g) zákona o daních z příjmů), do `skutecneVydaje` proto nepatří. Řádek s peněžním tokem po dani a pojistném odečte ta roční pojistná, o která varianta žádá. Platby pojistného a záloh do `tok.zaplaceno` nezahrnujte.

### Paušální režim

Při nesplnění podmínek tabulka vypíše všechna posuzovaná pásma a jednotlivé důvody podle § 7a odst. 1. Překročení pásma, příjem ze zaměstnání a překročení úhrnu § 8 až 10 se vyhodnotí samostatně.

Měsíční zálohu spočítá `lake exe dpfo pausalni-zaloha 2027 1`. Příkaz vypíše daň, obě pojistná i součet. Platné přihlášení k EET OFF zadáte například volbou `--eet-off 1000000`, jejímž argumentem jsou rozhodné příjmy z předchozího roku. V prvním pásmu se záloha zvýší z 9 661 na 11 061 Kč. Druhé a třetí pásmo činí 16 745 a 27 139 Kč. Za rok 2026 lze stejným příkazem spočítat zálohu po novele. Roční přiznání v JSON má volitelný kořenový klíč `rok` s výchozí hodnotou 2026. [Finanční správa k zálohám na rok 2027](https://financnisprava.gov.cz/cs/financni-sprava/media-a-verejnost/tiskove-zpravy-gfr/tiskove-zpravy-2026/pausalni-dan-2027-nove-zalohy-a-moznost-eet-off)

Pro celoroční hlavní OSVČ s obecným minimem, bez dalších příjmů a odpočtů, udává tabulka první zisk v celých Kč, při kterém je příslušné pásmo přísně výhodnější než běžné zdanění. Poplatník musí splnit podmínky pásma. Každá buňka uvádí hranici podle roční částky modelu a podle dvanácti skutečně uhrazených záloh stejného pásma. Děti uplatňuje jeden rodič v pořadí od prvního dítěte po celý rok, bez ZTP/P. [Důkaz pro libovolný zisk a nezáporné skutečné výdaje](CzLaw/Zdp/PausalniRezim/BreakEven.lean)

| Celoroční nároky vedle základní slevy | I. pásmo | II. pásmo | III. pásmo |
| --- | ---: | ---: | ---: |
| Pouze základní sleva | 273 700 / 273 800 | 613 001 / 613 019 | 942 900 / 942 900 |
| Jedno dítě | 374 500 / 374 526 | 653 219 / 653 237 | 983 100 / 983 106 |
| Dvě děti | 446 344 / 446 400 | 712 273 / 712 291 | 1 042 149 / 1 042 161 |
| Tři děti | 536 000 / 536 015 | 785 900 / 785 900 | 1 115 800 / 1 115 800 |
| Manžel | 405 500 / 405 573 | 678 700 / 678 712 | 1 008 600 / 1 008 600 |
| Manžel a jedno dítě | 454 470 / 454 500 | 718 917 / 718 934 | 1 048 800 / 1 048 801 |
| Manžel a dvě děti | 526 300 / 526 395 | 777 970 / 777 986 | 1 107 846 / 1 107 852 |
| Manžel a tři děti | 610 900 / 610 928 | 851 600 / 851 600 | 1 181 497 / 1 181 500 |

Bez rodinných slev a při zisku 613 000 Kč se roční částka druhého pásma právě rovná běžným odvodům. Při příjmu 1 500 000 Kč přestává mít první pásmo výhodu v ročním srovnání od skutečných výdajů 1 226 301 Kč. Při 60% výdajovém paušálu překročí běžné odvody roční částku prvního pásma při příjmu 684 250 Kč.

- Model počítá rok poplatníka, který je na konci roku v paušálním režimu (§ 2a, § 7a a § 38lk zákona o daních z příjmů). Podmínky vstupu kromě rozhodných příjmů přebírá ze vstupu: OSVČ v důchodovém i zdravotním pojištění, žádná registrace k DPH, žádná účast v v. o. s. či k. s., žádné insolvenční řízení, žádná závislá činnost k 1. lednu a včas podané oznámení o vstupu (§ 2a odst. 1 písm. a, c a d). Totéž platí pro podmínky § 7a odst. 1 písm. c) a d), pro příjem z převodu nebo nájmu majetku dříve zařazeného v obchodním majetku, který patří mezi příjmy ze samostatné činnosti (§ 7a odst. 4), a pro vyloučení dvojího zdanění (§ 7a odst. 5).
- Rozhodné příjmy pásma závisí na skladbě příjmů ze samostatné činnosti (§ 2a odst. 5). První pásmo končí na 1 000 000 Kč, na 1 500 000 Kč, tvoří-li aspoň 75 % příjmů příjmy s výdaji 80 % nebo 60 % (`remeslo` a `zivnost`), a na 2 000 000 Kč, tvoří-li je příjmy s výdaji 80 %. Druhé pásmo končí na 1 500 000 Kč, při stejném podílu příjmů s výdaji 80 % nebo 60 % na 2 000 000 Kč. Třetí pásmo končí na 2 000 000 Kč. Rozhodné příjmy tvoří příjmy § 7 varianty, osvobozené a srážkově zdaněné příjmy se do nich nepočítají (§ 2a odst. 6). Úroky z účtu určeného k podnikání se přičtou k rozhodným příjmům, podíl příjmů s výdaji 60 % nebo 80 % tím může klesnout (§ 2a odst. 7 písm. b).
- Přípustná pásma jsou pásma, jejichž rozhodné příjmy příjmy varianty nepřesáhly. Pro příjmy předchozího roku jsou to pásma, která lze zvolit při vstupu nebo při změně pásma (§ 2a odst. 1 písm. b) a odst. 4). Pro letošní příjmy jsou to pásma, podle kterých může být daň rovna paušální dani. Příjmy předchozího roku model nezná, splnění podmínky vstupu proto přebírá.
- Daň je rovna paušální dani, nemá-li poplatník příjmy ze zaměstnání zahrnované do základu daně a mají-li jeho zdanitelné příjmy podle § 8 až 10 před odpočtem výdajů celkem nejvýše 50 000 Kč (§ 7a odst. 1 písm. b). Úrok z podnikatelského účtu už patří do rozhodných příjmů pásma. Při běžném zdanění vstoupí do § 8 a nezvyšuje základ pojistného OSVČ. Při překročení příjmů zvoleného pásma je k paušální dani potřeba včasné oznámení přípustného vyššího pásma (§ 7a odst. 1 písm. a) bod 2). Například při příjmu ze živnosti 1 500 001 Kč zadá poplatník pro oznámené druhé pásmo `"pausalniRezim": {"pasmo": 1, "oznamenePasmo": 2}`. Bez oznámení vyjde běžná daň. Při splnění limitu nižšího pásma lze oznámit také snížení (§ 7a odst. 6). Přesáhne-li příjem i limit oznámeného pásma, posoudí se původní zvolené pásmo. Měsíční zálohy za daný rok vždy určuje původní volba. Nad 2 000 000 Kč žádné pásmo nezbývá. [FS – dotazy a odpovědi k paušální dani](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/dotazy-a-odpovedi/dotazy-a-odpovedi-k-pausalni-dani)
- Paušální daň je počet měsíců v režimu krát záloha na daň pásma: 100, 4 963 nebo 9 320 Kč (§ 7a odst. 6, § 38lk odst. 7). Slevy na dani ani daňové zvýhodnění na dítě model v paušálním režimu nepočítá: daň se rovná paušální dani a k podanému daňovému přiznání se nepřihlíží (§ 38lh odst. 1).
- Důchodové pojistné se počítá z měsíčního vyměřovacího základu pásma krát počet měsíců v režimu (§ 5b odst. 3 a § 14 odst. 3 zákona č. 589/1992 Sb.). V prvním pásmu je to nejnižší měsíční základ při hlavní činnosti zvýšený o 15 %, za rok 2026 tedy 19 710 Kč. Ve druhém pásmu je to 28 050 Kč a ve třetím 42 900 Kč. Snížení nejnižšího základu zákonem č. 90/2026 Sb. platí pro zálohy i roční pojistné paušalistů po celý rok 2026 (čl. II body 4 a 5). Je-li daň rovna paušální dani, rozhodná částka vedlejší činnosti se nepoužije (§ 10 odst. 7 zákona č. 155/1995 Sb.). ČSSZ váže potvrzení doby pojištění také na úhradu předepsaného pojistného. Slevu podle § 14bb model nepočítá. [ČSSZ – OSVČ v paušálním režimu](https://www.cssz.gov.cz/web/cz/osvc-v-pausalnim-rezimu)
- Zdravotní pojistné se počítá ze základu pásma: v prvním pásmu z minimálního vyměřovacího základu 293 802 Kč, ve druhém z 319 200 Kč, ve třetím ze 470 400 Kč. Základ se krátí podle počtu měsíců v režimu (§ 3a odst. 5 až 7 zákona č. 592/1992 Sb.). Záloha činí 13,5 % z dvanáctiny základu (§ 8a). Model ji zaokrouhluje nahoru jako pojistné (§ 2 odst. 2), zálohy Finanční správy tomu odpovídají.
- Paušální záloha je součet zálohy na daň a záloh na obě pojistná zvoleného pásma (§ 38lk odst. 2). Za rok 2026 činí 9 162, 16 745 a 27 139 Kč. Zákon č. 90/2026 Sb. snížil od 1. 7. 2026 zálohu prvního pásma z 9 984 Kč, a to i za měsíce od ledna (čl. II bod 4). Kdo zaplatil šest záloh v původní výši, má přeplatek 4 932 Kč. Může o něj snížit zálohu splatnou 20. 7. 2026, ze které pak zaplatí 4 230 Kč, nebo pozdější zálohy (věta `first_band_reduction_2026`). [FS – paušální daň v roce 2026](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok), [FS – změna záloh od 1. 7. 2026](https://app.fs.gov.cz/dotazy-verejnosti/dotaz/zmena-pausalnich-zaloh-pro-prvni-pasmo-od-1-7-2026-4578)
- Model sčítá paušální daň a obě pojistná vypočtená z ročních základů (§ 38la odst. 3 a § 38lj). Každé pojistné zaokrouhlí jednou a zálohu každý měsíc. Pro stejné pásmo předepsané zálohy pokryjí roční částku a rozdíl činí méně než 2 Kč za měsíc (věta `settlement_bounds`). Podle Finanční správy při řádné úhradě záloh a splnění podmínek stejného pásma na konci roku nevzniká doplatek ani přeplatek. Stav konkrétního účtu a samostatné předpisy obou ročních pojistných zůstávají mimo výpočet. [Postup Finanční správy](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/obecne-informace) [Otázka 10](doc/otazky.md#10-roční-pojistné-v-paušálním-režimu)
- `mesicu` je počet kalendářních měsíců roku v paušálním režimu. Úhrn záloh přiřadí model měsícům, za které se platí, i když je záloha za měsíc zahájení činnosti splatná až v dalším měsíci (§ 38lk odst. 5). Zahájení činnosti během roku (§ 2a odst. 2), její přerušení nebo ukončení (§ 2a odst. 3 a § 7a odst. 2) ani další důvody, pro které poplatník přestává být poplatníkem v paušálním režimu (§ 2a odst. 8), neposuzuje.
- Při nesplnění § 7a se do běžného přiznání i obou přehledů zahrne celý rok včetně měsíců v režimu. Při výpočtu zdravotního pojistného zůstane celoroční minimum i za jediný měsíc v režimu (§ 3a odst. 7 zákona č. 592/1992 Sb.). Podle postupu ČSSZ se u vedlejší činnosti oznámené v přehledu použije rozhodná částka podle § 10 odst. 2 a 3 zákona č. 155/1995 Sb. Při změně druhu činnosti se důchodové pojistné vypočte a vypořádá za obě části roku stejně jako v běžném přehledu. Model posuzuje povinnou účast a zohledňuje případný nárok na snížené minimum při zahájení. [ČSSZ – OSVČ v paušálním režimu](https://www.cssz.gov.cz/osvc-v-pausalnim-rezimu), [ČSSZ – povinná účast](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast)
- Daňová část zaplacených paušálních záloh se započte jednou na daň. Částky převedené ze společného účtu na pojistné se započtou u jednotlivých pojištění (§ 38lm odst. 2 ZDP, § 13a odst. 10 zákona č. 589/1992 Sb., § 8 odst. 7 zákona č. 592/1992 Sb.). Příklad `uroky 50 001` v CLI tak ukáže vedle sebe doplatek daně 15 960 Kč a přeplatky 9 016 Kč na důchodovém a 8 Kč na zdravotním pojistném. [Příklad vstupu](examples/varianty.json)

Výkladová rozhodnutí modelu (např. „příjem podle § 6 nebo 7“ jako součet) jsou v
[`doc/otazky.md`](doc/otazky.md).

## Obrat pro registraci k DPH

Příkaz `lake exe dpfo dph <soubor.json>` vypíše roční obrat a den vzniku plátcovství podle § 4a a § 6 zákona č. 235/2004 Sb. Vstup může mít podobu `{"rok":2026,"drivejsiPlatcovstvi":false,"plneni":[{"datum":"2026-09-10","uplata":2536501}]}`. Úplata je částka bez daně za uskutečněnou službu. Dnem plátcovství v příkladu je 11. září 2026. Při přesných 2 536 500 Kč a bez dalšího plnění vznikne plátcovství 1. ledna 2027. Volba `drivejsiPlatcovstvi` potvrzuje včas podanou přihlášku s volbou podle § 6 odst. 2 písm. a). Model pokrývá dosavadního neplátce se sídlem v tuzemsku, běžné tuzemské zdanitelné služby a jeden kalendářní rok. Ostatní druhy plnění, záporné opravy a jiné důvody registrace vyžadují zvláštní posouzení. [Finanční správa k obratu a vzniku plátcovství](https://financnisprava.gov.cz/cs/financni-sprava/novinky/novinky-2025/informace-ke-zmenam-v-platcovstvi-dph-2025)

## Licence

Kód je pod licencí [MIT](LICENSE). Texty předpisů v `sources/esbirka/` pocházejí z otevřených dat e-Sbírky; právní předpisy
jsou úředními díly a autorskoprávní ochraně nepodléhají (§ 3 písm. a) zákona č. 121/2000 Sb., autorský zákon).
