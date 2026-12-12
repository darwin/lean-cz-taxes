# Rozbor variant a termíny

[Reference JSON](vstup.md) · [Scénáře](scenare.md) · [Výsledky](vystup.md) · [Dokumentace](README.md)

[Katalog příkazů s ukázkami](../skills/cz-taxes/references/vypocty.md) uvádí podporované formáty. Roční
nástroje níže pracují s variantami po rozbalení základů. Číslování variant začíná jedničkou. Soukromé
soubory i výsledky ukládejte mimo projekt.

[Citlivost varianty](#citlivost-varianty) · [Rezervy do zákonných hranic](#rezervy-do-zákonných-hranic) · [Zpětný výpočet](#zpětný-výpočet) · [Průběh odvodů přes rozsah příjmu](#průběh-odvodů-přes-rozsah-příjmu) · [Zpráva o variantách](#zpráva-o-variantách) · [Platební kalendář](#platební-kalendář) · [Další příkazy](#další-příkazy)

## Citlivost varianty

`python3 tools/sensitivity.py examples/varianty.json --varianta 7 --pole ostatni.cpPrijmy --krok 1` přepočte
příjem o korunu níže a výše. U celokorunového hodnotového testu uvede obě sousední částky, změnu odvodů,
změnu toku a deklaraci v dokladu.

U akcií zadejte například `--pole 'ostatni.akcie[0].prevod'` pro porovnání posledního dne před splněním
časového testu s prvním dnem po něm. Pro příjmy OSVČ s vedlejší účastí hledá nástroj hranici přímo voláním
modelu. Přehled všech hranic varianty najednou dává `tools/reserves.py`.

Celoroční zisk 117 520 a 117 521 Kč v ukázce odpovídá tržbám 217 520 a 217 521 Kč při výdajích 100 000 Kč.

Přesun klasifikace umožňuje např. `--presun najem.prijmy osvc.zivnost` nebo
`--presun kapital.ostatni ostatni.prilezitostne`. Volitelná `--castka-presunu` omezí přesun na část příjmu.
`--podminka 'ostatni.kryptoPrevody[0].casovyTest'` obrátí potvrzení doby držby.

Při změně tržby se stejně změní přijaté peníze v zadaném toku, při změně skutečných výdajů platby. Jinou
vazbu lze určit volbou `--tok prijato|zaplaceno|beze-zmeny`. Přesun mezi paragrafy a změna podmínky
zachovávají hotovost. Výstup označuje nejbližší z nalezených hranic pro každé posuzované pole samostatně.

U cenných papírů hledá přepínač `--krok 0.01` sousední příjmy po haléřích. Je-li zadán i `cpUhrn`, zůstává
při posunu příjmu zachován rozdíl mezi úhrnem všech převodů a zadanými krátkodobými příjmy. Například při
dalších převodech za 0,50 Kč stačí posun krátkodobého příjmu z 99 999,50 na 99 999,51 Kč. Přehled přičte
změnu hotovosti k čistému toku s haléřovou přesností.

## Rezervy do zákonných hranic

`python3 tools/reserves.py examples/varianty.json --varianta 7` vypíše všechny hranice, které model u
varianty měří: rozhodné příjmy pásem a úhrn ostatních příjmů v paušálním režimu, hranici vyšší sazby, 200 Kč
podle § 38b, minimum a strop darů, spoření na stáří, úroky z úvěru na bydlení, hodnotové testy cenných
papírů, kryptoaktiv a příležitostných příjmů, příjem manžela, příjem pro daňový bonus, rozhodnou částku
vedlejší činnosti, maximální vyměřovací základ a obrat pro DPH.

Hodnoty mezí pocházejí z konstant modelu a výstup `--data` je uvádí u každé varianty v seznamu `hranice`.

- `druh` rozlišuje strop (nad ním se částka dál nezapočte), mez (překročením se mění režim) a práh (výhoda vznikne až jeho dosažením).
- `rezerva` je vzdálenost veličiny od hranice na straně, na které podmínka platí. Záporná rezerva znamená, že je veličina na druhé straně.
- `zmenaPole` říká, o kolik korun se musí změnit první pole vstupu, které veličinu ovlivňuje, aby hranice změnila stav. Sloupce za hranicí porovnávají sousední hodnoty. U cenných papírů s haléřovou částí v `cpPrijmy` nebo `cpUhrn` je krok jeden haléř, jinak jedna koruna. O stejnou částku se posouvá i zadaný úhrn.
- Když změně brání pevný `duchodovyUrcenyZaklad`, u hranice se zobrazí `omezeni`. Zpráva uvede všechny takové hranice zvlášť.

Varianta `CP 100 000` má u cenných papírů rezervu 0 Kč a další koruna sníží čistý tok o 7 499 Kč. Obrat pro
DPH nástroj odhaduje příjmy ze samostatné činnosti a dopad registrace nepočítá. Limity spolupráce podle § 13
hlídá už kontrola vstupu. Přepínač `--json` vrátí stejné údaje strojově.

## Zpětný výpočet

`python3 tools/goal_seek.py vstup.json --pole osvc.zivnost --cil 600000 --do 1500000` najde hodnoty pole,
při kterých sledovaná částka dosáhne cíle. Výchozí částkou je `tokPoOdvodech`, volba `--castka` nabízí i
`odvody`, `danPoBonusu`, `zdravotni` a `duchodove`. Přepínač `--nejvyse` hledá hodnoty, při kterých částka
cíl nepřekročí, a `--proti 2` sleduje rozdíl proti jiné variantě téhož souboru.

Výstup uvádí souvislé intervaly s částkou na obou krajích a se sousední hodnotou za každým krajem. Čistý tok
není všude rostoucí. Cíl proto může splnit víc oddělených intervalů. Položka `pruchod` uvádí `uplny`, pokud
nástroj vyhodnotil každou korunu rozsahu, jinak `priblizny`.

Jen při úplném průchodu prázdný seznam vylučuje řešení. Úplný průchod vynutí `--krok 1`. Celoroční hlavní
živnost s 60% paušálem a s tokem rovným tržbám dosáhne za rok 2026 čistých 600 000 Kč poprvé při tržbách 711
570 Kč.

## Průběh odvodů přes rozsah příjmu

`python3 tools/income_profile.py vstup.json --pole osvc.zivnost --do 1500000` projde pole po kroku `--krok`
(výchozí 1 000 Kč) a vrátí pro každou variantu:

- `useky` se stálou sazbou změny odvodů v procentech pole, s odvody a čistým tokem na obou krajích,
- `skoky` mezi sousedními korunami s hranicí modelu, která při nich změnila stav,
- `poklesyToku`, tedy skoky, při kterých čistý tok klesne.

Kořenový seznam `pruseciky` uvádí hodnoty, od kterých se pořadí dvou variant podle odvodů obrátí. Přepínač
`--csv` vypíše úseky jako tabulku.

Průchod nejdřív rozdělí rozsah tam, kde podíl příjmů změní mez paušálního pásma. Pak dohledá změny stavu
mezi vzorky na korunu. Skoky a změny sazby hledá také podle odchylky od přímky mezi body kroku. Krátký úsek
mezi vzorky může uniknout. Položky `pruchod` a `krok` mají stejný význam jako u zpětného výpočtu.

U CSV se upozornění na přibližný průchod vypíše na chybový výstup. Odchylku do 40 Kč neodliší od schodů,
které do odvodů vnáší zaokrouhlení základu daně na stovky. Bod, ve kterém se mění jen sazba, proto zúží jen
na okolí zlomu a mezi dva sousední úseky může vložit krátký přechodový úsek.

## Zpráva o variantách

`python3 tools/report.py vstup.json` sestaví z dokladu srovnání variant v Markdownu, s přepínačem `--html`
jako samostatnou stránku. Zpráva uvádí:

- pořadí variant podle čistého toku a varianty bez toku podle odvodů,
- složení odvodů a rozdíly proti základu, které spočítal model,
- pravidla, která nepoužily všechny varianty, s citací a zněním,
- podmínky převzaté ze vstupu a použité výklady,
- tři nejbližší hranice každé varianty se změnou odvodů a toku za hranicí.

Text je šablona nad daty. Každé číslo zprávy stojí v dokladu nebo v přepočtu hranic z `tools/reserves.py` a
dva běhy nad stejným vstupem dají stejný soubor. Zpráva nad skutečnými částkami patří mimo repozitář.

## Platební kalendář

`python3 tools/payment_calendar.py vstup.json --varianta 1 --lhuta 4` sestaví chronologický seznam plateb a
podání jedné varianty. Volba `--lhuta` je lhůta přiznání v měsících podle § 136 daňového řádu: 3 (výchozí),
4 při pozdějším elektronickém podání nebo 6 při podání poradcem.

Každý řádek uvádí den, událost, částku, příjemce a ustanovení. Den, který připadl na sobotu, neděli nebo
svátek, je posunut na nejbližší pracovní den a řádek vypíše i původní den.

Do kalendáře patří zálohy na důchodové pojistné splatné do konce měsíce a zdravotní zálohy splatné do osmého
dne následujícího měsíce, obojí podle rozpisů `pojistne.duchodoveZalohy` a `pojistne.zdravotniZalohy`, dále
paušální zálohy do dvacátého dne měsíce, přiznání s doplatkem daně, při povinném přiznání oba přehledy do
měsíce po jeho lhůtě, doplatky pojistného do osmi dnů po podání přehledu a zálohy na daň v dalším zálohovém
období.

Doplatek daně vyžaduje `platbyDane` a doplatky pojistného pole `zaplaceno` v rozpisu záloh. Bez nich řádek
uvede celou roční částku a řekne to. Volby `--podani-prehledu-duchodove` a `--podani-prehledu-zdravotni`
zadají den skutečného podání přehledu, jinak se počítá s posledním dnem lhůty.

Pod seznamem stojí lhůta oznámení o vstupu do paušálního režimu nebo o změně pásma pro následující rok.

Pokud se paušální daň určí podle jiného pásma, kalendář odliší oznámení za skončený rok (§ 38ldb) od změny
pásma na další rok. Při zvýšení pásma uvádí splatnost doplatku, při snížení den vyměření. U obou nese
událost `zaRok`, `zvolenePasmo` a `vyslednePasmo`. Hodnota `castka: null` u vypořádání znamená, že skutečnou
částku je třeba ověřit u správce daně.

Zálohy podle § 38a se řídí dvěma lhůtami. Období začne po posledním dni lhůty za počítaný rok (`--lhuta`) a
skončí posledním dnem lhůty za následující rok (`--dalsi-lhuta`, výchozí stejná). Příkaz `terminy` jim říká
`lhutaPriznani` a `dalsiLhutaPriznani`. Při šestiměsíční lhůtě za rok 2025 může být červnová záloha 2026
splatná ještě podle daně za rok 2024. Samostatný kalendář za rok 2025 její výši nezná a neuvádí ji.

Bez povinnosti podat přiznání je lhůta přehledu pro zdravotní pojišťovnu 8. dubna a pro ČSSZ 31. července
následujícího roku bez ohledu na `--lhuta`. Při dani rovné paušální dani oba přehledy odpadají. Byl-li
poplatník v paušálním režimu třeba jen část roku a podmínky paušální daně nesplnil, pro doplatek se i
dřívější podání počítá k poslednímu dni lhůty.

U platby uvádí JSON den podání `podaniPrehledu` a den pro výpočet splatnosti `rozhodnePodani`. Samostatný
příkaz `terminy` přijímá pro tyto výjimky přepínače `bezPriznani` a `nesplneniPausalu`.

Živnost s elektronickým přiznáním za rok 2026 podává přiznání a platí doplatek daně do pondělí 3. května
2027, protože 1. květen je sobota. Oba přehledy podává do 3. června 2027 a doplatky pojistného platí do 11.
června 2027. Součet záloh a doplatku se rovná roční částce varianty.

Samotné lhůty bez částek vypíše `lake exe dpfo terminy soubor.json` se vstupem
`{"rok":2026,"lhutaPriznani":4}`. [Předpoklady](hranice-modelu.md#lhůty-a-splatnost)

## Další příkazy

- `python3 tools/proposals.py <soubor.json>` porovná zadané profily s místními verzemi sněmovních tisků. [Výběr tisku a čtení avíza](aviza.md)
- `lake exe dpfo radky` vypíše jako seznam JSON všechny řádky, které tabulka umí zobrazit, s jedním zástupcem za měsíc, plátce, rok ztráty a nemovitou věc. Z něj se počítá, které řádky porovnává některý [vnější případ](overeni.md#přehled-a-pokrytí).
