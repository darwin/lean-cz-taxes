# Rozbor variant a termíny

[Dokumentace](README.md) · [Tahák](tahak.md) · [Scénáře](scenare.md) · [Vstupy](vstup.md) · [Výsledky](vystup.md)

[Katalog příkazů s ukázkami](../skills/alenka-dane/references/vypocty.md) uvádí podporované formáty. Roční
nástroje níže pracují s variantami po rozbalení základů. Číslování variant začíná jedničkou. Soukromé
soubory i výsledky ukládejte mimo projekt.

[Citlivost varianty](#citlivost-varianty) · [Rezervy do zákonných hranic](#rezervy-do-zákonných-hranic) · [Zpětný výpočet](#zpětný-výpočet) · [Průběh odvodů přes rozsah příjmu](#průběh-odvodů-přes-rozsah-příjmu) ·
[Zpráva o variantách](#zpráva-o-variantách) · [Zpráva o průzkumu](#zpráva-o-průzkumu) · [Platební kalendář](#platební-kalendář) · [Další příkazy](#další-příkazy)

## Citlivost varianty

`python3 tools/sensitivity.py examples/varianty.json --varianta 7 --pole ostatni.cpPrijmy --krok 1` přepočte
příjem o korunu níže a výše. U celokorunového hodnotového testu uvede obě sousední částky, změnu odvodů,
o kolik víc nebo méně zbude a deklaraci v dokladu.

U akcií zadejte například `--pole 'ostatni.akcie[0].prevod'` pro porovnání posledního dne před splněním
časového testu s prvním dnem po něm. U hodnotového i časového testu cenných papírů odpovídá odkaz v poli
`ustanoveni` roku scénáře. Pro příjmy OSVČ s vedlejší účastí hledá nástroj hranici přímo voláním modelu.
Přehled všech hranic varianty najednou dává `tools/reserves.py`.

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
změnu hotovosti k částce, která zbude, s haléřovou přesností.

## Rezervy do zákonných hranic

`python3 tools/reserves.py examples/varianty.json --varianta 7` vypíše všechny hranice, které model u varianty měří:
rozhodné příjmy pásem a úhrn ostatních příjmů v paušálním režimu, hranici vyšší sazby, 200 Kč podle § 38b a u daně ze
samostatného základu i úhrn příjmů (daň se nepředepíše při splnění kterékoli z nich), minimum a strop darů, spoření na
stáří, úroky z úvěru na bydlení, do roku 2023 i penzijní spoření a životní pojištění, do roku 2023 a od roku 2027
školkovné, hodnotové testy cenných papírů, kryptoaktiv a příležitostných příjmů, příjem manžela, příjem pro daňový
bonus, nejnižší bonus 100 Kč, rozhodnou částku vedlejší činnosti, maximální vyměřovací základ a obrat pro DPH.

Hodnoty mezí pocházejí z konstant modelu a výstup `--data` je uvádí u každé varianty v seznamu `hranice`.

- `druh` rozlišuje strop (nad ním se částka dál nezapočte), mez (překročením se mění režim) a práh (výhoda vznikne až
  jeho dosažením).
- `rezerva` je vzdálenost veličiny od hranice na straně, na které podmínka platí. Záporná rezerva znamená, že je
  veličina na druhé straně.
- `zmenaPole` říká, o kolik korun se musí změnit první pole vstupu, které veličinu ovlivňuje, aby hranice změnila stav.
  Sloupce za hranicí porovnávají sousední hodnoty. U cenných papírů s haléřovou částí v `cpPrijmy` nebo `cpUhrn` je krok
  jeden haléř, jinak jedna koruna. O stejnou částku se posouvá i zadaný úhrn.
- Když změně brání pevný `duchodovyUrcenyZaklad`, u hranice se zobrazí `omezeni`. Zpráva uvede všechny takové hranice
  zvlášť.

Varianta `CP 100 000` má u cenných papírů rezervu 0 Kč a po další koruně zbude o 7 499 Kč méně. Obrat pro DPH nástroj
odhaduje příjmy ze samostatné činnosti a dopad registrace nepočítá. U spolupracujících manželů ho měří podnikateli před
rozdělením příjmů. Limity spolupráce podle § 13 hlídá už kontrola vstupu. Přepínač `--json` vrátí stejné údaje strojově.

## Zpětný výpočet

Při jakých tržbách zbude [živnostníkovi s výdajovým paušálem](../examples/scenare/osvc.md)
alespoň 300 000 Kč? V [katalogu](../skills/alenka-dane/references/vypocty.md#co-se-změní) najdete první
průchod širším rozsahem. Okolí nalezené hranice můžete projít po koruně.

<!-- overit: cil -->
```bash
python3 -B tools/goal_seek.py examples/scenare/osvc.md --pole osvc.zivnost --cil 300000 --od 1495300 --do 1495320 --krok 1
```

| Záznam v `intervaly[0]` | Tržby | Zbude |
| --- | ---: | ---: |
| `pred` | 1 495 307 Kč | 299 999 Kč |
| `od` | 1 495 308 Kč | 300 000 Kč |
| `do` | 1 495 320 Kč | 300 011 Kč |

V tomto rozsahu tedy první vyhovující tržby činí **1 495 308 Kč**. Poslední řádek leží na horní
mezi hledání. O vyšších tržbách tento konkrétní průchod nic neříká.

Výchozí částkou je `tokPoOdvodech`, volba `--castka` nabízí i
`odvody`, `danPoBonusu`, `zdravotni` a `duchodove`. Přepínač `--nejvyse` hledá hodnoty, při kterých částka
cíl nepřekročí, a `--proti 2` sleduje rozdíl proti jiné variantě téhož souboru.

Výstup uvádí souvislé intervaly s částkou na obou krajích a se sousední hodnotou za každým krajem. Z vyšších
tržeb nemusí vždy zbýt víc. Cíl proto může splnit víc oddělených intervalů. Položka `pruchod` uvádí `uplny`, pokud
nástroj vyhodnotil každou korunu rozsahu, jinak `priblizny`.

Jen při úplném průchodu prázdný seznam vylučuje řešení. Úplný průchod vynutí `--krok 1`.
Záleží i na tom, kolik peněz skutečně odešlo. Například z celoroční hlavní živnosti s 60% paušálem
a bez zaplacených výdajů zbude za rok 2026 aspoň 600 000 Kč poprvé při tržbách 711 570 Kč.

## Průběh odvodů přes rozsah příjmu

Stejný scénář má tři varianty. Zkuste u každé z nich zvýšit tržby z 1 499 999 Kč na 1 500 002 Kč.
Krok `--krok 1` projde každou korunu, výchozí krok je 1 000 Kč.

<!-- overit: skok -->
```bash
python3 -B tools/income_profile.py examples/scenare/osvc.md --pole osvc.zivnost --od 1499999 --do 1500002 --krok 1
```

U varianty „První pásmo“ se mezi 1 500 000 Kč a 1 500 001 Kč zvýší roční odvody ze 109 928 Kč
na 196 020 Kč. Při překročení hranice model v tomto scénáři přejde na běžný výpočet. Po přičtení
jedné koruny tržeb zbude o **86 091 Kč** méně. [Předpoklady paušálního režimu](vstup/pausalni-rezim.md)

| Ve variantě | Co sledovat |
| --- | --- |
| `useky` | Úseky se stálou sazbou změny odvodů v procentech pole. Na obou krajích uvádí odvody a kolik zbude. |
| `skoky` | Sousední koruny s velkou změnou a hranice modelu, které při ní změnily stav |
| `poklesyToku` | Skoky, po kterých zbude méně |

Kořenový seznam `pruseciky` uvádí hodnoty, od kterých se pořadí dvou variant podle odvodů obrátí. Přepínač
`--csv` vypíše úseky jako tabulku.

Průchod nejdřív rozdělí rozsah tam, kde podíl příjmů změní mez paušálního pásma. Pak dohledá změny stavu
mezi vzorky na korunu. Skoky a změny sazby hledá také podle odchylky od přímky mezi body kroku. Krátký úsek
mezi vzorky může uniknout. Položky `pruchod` a `krok` mají stejný význam jako u zpětného výpočtu.

U CSV se upozornění na přibližný průchod vypíše na chybový výstup. Odchylku do 40 Kč neodliší od schodů,
které do odvodů vnáší zaokrouhlení základu daně na stovky. Bod, ve kterém se mění jen sazba, proto zúží jen
na okolí zlomu a mezi dva sousední úseky může vložit krátký přechodový úsek.

## Zpráva o variantách

`python3 tools/report.py examples/scenare/osvc.md` sestaví z dokladu srovnání variant v Markdownu.
Stejný výstup pro Markdown dává `./alenka zprava examples/scenare/osvc.md`. S přepínačem
`--html` dostanete samostatnou stránku pro prohlížeč. Zvolte nový soubor mimo repozitář.
Volba `--vystup` uloží zprávu do nového souboru v existující složce. Odmítne i existující symbolický odkaz.
Bez této volby se výsledek vypíše na standardní výstup. Přesměrování `>` může přepsat starší zprávu
ještě před kontrolou vstupu.

```bash
./alenka zprava examples/scenare/osvc.md --html --vystup ~/srovnani.html
./alenka zprava examples/denik/2026/plan.md --varianta Skutečnost --ucel doplatek --html --vystup ~/doplatek.html
```

V [galerii](galerie.md) uvidíte výběr dvou variant pomocí opakované volby `--varianta`.

![Skutečné výdaje proti výdajovému paušálu a složení odvodů OSVČ](obrazky/zprava.png)

Klikněte na řádek varianty. Z klávesnice přejděte do tabulky klávesou Tab a výběr měňte šipkami.
Souhrn, výpočet i podklady se přepnou společně. Na úzké obrazovce zůstane v tabulce výsledek
a případný rozdíl. Složení odvodů vybrané varianty najdete nad tabulkou.

**Rozdíl** porovnává výsledek s výchozí variantou. Její název je nad tabulkou, u různých
základů přímo pod částkou. V oddílu **Jak vyšel výsledek** uvidíte i příspěvek daně a obou
pojistných, pokud je lze porovnat. **Odhadované vstupy** rozbalíte v upozornění nad výsledkem.

Když má spolupracující osoba stejné jméno jako jiná osoba nebo varianta, zpráva u ní doplní roli a název
varianty, ke které patří. Pokud už někdo používá i tento popisek, zpráva k němu přidá číslo.
Výchozí variantu pro porovnání vždy určuje dědění ve scénáři.

V oddílu **Vlastní porovnání** můžete vybraný řádek porovnat s jinou srovnatelnou variantou.
Tím nezměníte původní rozdíly v tabulce ani dědění vstupů. U otázky, kolik zbude, ukáže vodopádový graf,
z čeho se rozdíl skládá, tedy změnu peněz před odvody a jednotlivé odvody. Nižší daň má v grafu
kladnou částku, protože díky ní zbude více.
Když se jednotlivé složky nedají srovnat, graf použije celkové odvody.

**Tisk pro konzultaci** shrne vybraný výsledek, případné vlastní porovnání, předpoklady a otevřené
otázky. Z vynechaných variant uvede jen počet. U krátkého scénáře se vejde na jednu A4.
Dlouhá upozornění se vytisknou celá i na další straně.
Přehled může obsahovat soukromé údaje obou variant. Tlačítko **Tisk / PDF** nahoře zachová běžný tisk
včetně otevřených oddílů.

Přes **Ukázat podklady** přejděte na hodnoty, zdroje a data potvrzení. Změněná pole jsou první,
šipka vede od původní hodnoty k nové. Ze změněného seznamu jsou nahoře jen pole a řádky, které se liší.
U [složené varianty](scenare.md#skládání-variant) stojí vedle změněné hodnoty všechny posuny, které k ní od základu vedly.
Kliknutím na paragraf v rozpisu otevřete příslušnou citaci. V oddílu **Použitá ustanovení** můžete hledat
podle paragrafu, textu i názvu varianty bez ohledu na diakritiku.

V oddílu [Věty k použitým pravidlům](vystup.md#věty-k-použitým-pravidlům) zjistíte, který výrok
ověřil Lean a kde najdete jeho předpoklady. V roční HTML zprávě můžete hledat například
`employee_first_tax` nebo `CzLaw.Zdp.Dpfo.compute`. Při hledání zůstávají vidět meze důkazů.

**Tisk / PDF** zahrne přehled všech vypočtených variant a otevřené oddíly vybrané varianty.
Pokud máte otevřený seznam citací nebo vět, vytisknou se jen položky, které odpovídají hledání.
Stránka funguje bez připojení k síti. Bez JavaScriptu vedou názvy v tabulce přímo
na jednotlivé rozpisy.

V obou formátech najdete

- pořadí podle [účelu srovnání](scenare.md#stačí-údaje-pro-moji-otázku), neúplné varianty mimo pořadí
  a upozornění na předpoklady. Volby `--ucel` a `--striktni` přijímá i samostatný `report.py`,
- složení odvodů a rozdíly proti základu, které spočítal model,
- pravidla, která nepoužily všechny varianty, s citací a zněním,
- podmínky převzaté ze vstupu a použité výklady,
- tři nejbližší hranice každé varianty a o kolik se za nimi změní odvody i částka, která zbude.

Zpráva vychází ze vstupu, dokladu a přepočtu hranic z `tools/reserves.py`. Dva běhy stejné verze
nad stejným vstupem dají stejný soubor. **HTML obsahuje i rozbalené vstupy a názvy podkladů**,
včetně zavřených oddílů. Zprávu se skutečnými údaji ukládejte mimo repozitář.

### Jak poznat verzi modelu

Přípona `-dev` ve výpisu `./alenka --version` i v diagnostice označuje vývojovou verzi. Například
`2027.1-dev` je příprava prvního stabilního vydání `2027.1`. I ve staženém archivu bez Gitu je poznáte
podle stejného označení. [Číslo vydání](rozhodnuti/0074-2026-12-27-cislo-vydani.md) zůstává stejné
i při výpočtu za starší rok. Zdaňovací období určuje scénář.

V zápatí HTML zpráv, včetně návodu a kontroly EPO, najdete verzi Alenky a **otisk zdrojů modelu**.
Porovnejte jeho začátek s údajem `zdroje modelu SHA-256` ve výstupu `./alenka --version`.
Otisk zahrnuje kód v Leanu, nastavení sestavení, verzi Leanu a katalog polí. Při shodných zdrojích
je stejný i na jiném počítači. [Výběr ke sdílení](#výběr-ke-sdílení) uvádí také otisk spustitelného
programu `alenka-model`, který se může mezi počítači lišit.

Shoda zdrojů modelu sama o sobě neověří vstupní částky, použité volby ani nástroje v Pythonu.
Pro opakování konkrétního výpočtu uložte [snímek](vystup.md#co-obsahuje-snímek).

### Výběr ke sdílení

Před konzultací použijte `zprava --ke-sdileni`. Vznikne samostatný Markdown nebo s volbou `--html`
statická stránka k vytištění. **Výstup obsahuje částky a názvy vybraných variant.** Před předáním
zkontrolujte i názvy. Mohou prozradit, komu výpočet patří.

```bash
./alenka zprava examples/denik/2026/plan.md --varianta Skutečnost --ke-sdileni --html --vystup ~/konzultace.html
./alenka zprava examples/scenare/osvc.md --varianta "První pásmo" --varianta "Skutečné výdaje" --ke-sdileni
./alenka zprava examples/scenare/spolecnik.md --varianta "Současný stav" --subjekt jan --ke-sdileni
```

První `--varianta` určuje hlavní výsledek. Druhá je volitelný základ porovnání. Rozdíl je první částka
minus druhá. Pro nesrovnatelné výsledky rozdíl chybí. Volbou `--ucel` můžete rozsah zúžit třeba na roční daň.
V propojeném plánu vyberte právě jeden `--subjekt`. U domácnosti dostanete její souhrn.

Výběr obsahuje rok, výsledek pro daný účel, související částky, upozornění a označení modelu.
Vstupy, zdroje, cesty k souborům, ostatní varianty a podrobnosti jiných subjektů v něm nejsou ani skrytě.
Výběr je určen pro roční varianty s jedním výsledkem. U samostatné DPFO se spolupracující osobou
jsou výsledky dva. Pro průzkum nebo porovnání výkladů nejprve zapište vybranou možnost do roční varianty.

### Zpráva o průzkumu

U [průzkumu](scenare.md#průzkum-celých-variant) nahradí seznam variant přepínače. Každé zkoušené pole má vlastní řádek.

```bash
./alenka zprava examples/scenare/pruzkum.md --pruzkum "Co mě letos čeká" --html --vystup ~/pruzkum.html
```

![Přepínače okolností a voleb nad výsledkem a tabulkou všech kombinací](obrazky/pruzkum.png)

- Zaškrtněte, co nastane, a vyberte, co zvolíte. Souhrn, výpočet i podklady se přepnou společně a zpráva hned řekne,
  jestli jde v dané situaci o nejlepší volbu. Stejně funguje kliknutí na částku v tabulce.
- Čárkovaný přepínač teď vybrat nejde, protože by taková kombinace neexistovala. Kombinace, kterou nejde spočítat,
  ukáže místo částky důvod.
- Oddíl **Kolik která změna přidá** uvádí i to, se kterými dalšími změnami je přínos nejmenší a největší.
- **Vložit vybranou kombinaci do scénáře** nabídne hotovou hlavičku. Chybí u kombinací, které už ve scénáři jsou.
- Nejbližší hranice zpráva hledá jen u základu a u nejlepších voleb. Projít všechny kombinace by trvalo i minuty.

Když je voleb víc než 40, tabulka obsahuje jen ty nejlepší a celou rozbalíte pod ní.

V Markdownu zpráva začíná stejnou tabulkou i závěry. V [propojeném plánu](scenare.md#propojený-plán) patří tabulka
subjektu průzkumu. V HTML uvidíte jeho výsledek hned nad přepínači. Odkaz **Výsledek ↓** vás přenese k částkám
za jednotlivé osoby a firmy. Přes **Zpět k volbě ↑** můžete výběr upravit.

## Platební kalendář

Pro [daň firmy](dppo.md) použijte `python3 -B tools/payment_calendar.py examples/dppo.json --dppo`.
Kalendář převezme období i způsob podání z firemního JSON. Zobrazí přiznání, doplatek a zálohy.
V `--json` najdete události v `udalosti` a případný `preplatek` zvlášť bez data vrácení.
Lhůty [DPH](dph.md) najdete přímo ve výstupu `dph`, pro přiznání v `priznani[].lhuta.den`, pro souhrnné hlášení
v `souhrnnaHlaseni[].lhuta.den` a pro přihlášku identifikované osoby v `identifikovanaOsoba.prihlaskaDo`.

### Přiznání a zálohy fyzické osoby

`python3 tools/payment_calendar.py examples/scenare/osvc.md --varianta 1 --lhuta 4` sestaví chronologický
seznam plateb a podání jedné varianty. Volba `--lhuta` udává lhůtu přiznání v měsících podle § 136
daňového řádu. Výchozí hodnota je 3. Při pozdějším elektronickém podání zadejte 4, při podání poradcem 6.

U varianty s [ročním zúčtováním](vstup/platby.md#roční-zúčtování-zaměstnavatelem) kalendář uvede lhůtu pro žádost,
den, do kterého ho zaměstnavatel provede, a vyplacenou částku. Za rok 2027 zákon samostatný den pro provedení neuvádí,
výsledek patří do hlášení za březen. Událost proto chybí. Přiznání se zobrazí, jen když je povinné nebo zvolené.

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
dřívější podání počítá k poslednímu dni lhůty přehledu. Za rok 2021 to byl poslední den lhůty přiznání.

U platby uvádí JSON den podání `podaniPrehledu` a den pro výpočet splatnosti `rozhodnePodani`. Samostatný
příkaz `terminy` přijímá pro tyto výjimky přepínače `bezPriznani` a `nesplneniPausalu`.

V [ukázce OSVČ](../examples/scenare/osvc.md) s `--lhuta 4` vychází termín přiznání a případného doplatku
na pondělí 3. května 2027. U obou přehledů kalendář počítá s podáním 3. června a případné doplatky
pojistného uvádí k 11. červnu. **Částka 59 160 Kč k 3. květnu je celá roční daň** první varianty.
Pro určení doplatku chybějí [údaje o zaplacených zálohách](vstup/platby.md#zaplacené-zálohy).
Stejně tak u obou pojistných vidíte roční částky před odečtením záloh.

Samotné lhůty bez částek vypíše `model/.lake/build/bin/alenka-model terminy soubor.json` se vstupem
`{"rok":2026,"lhutaPriznani":4}`. Samotný příkaz `terminy` přijme i [odhad roku](vstup/roky.md#rok-bez-vyhlášených-parametrů). Platební kalendář potřebuje rok s
vyhlášenými parametry. [Předpoklady](hranice-modelu.md#lhůty-a-splatnost)

## Zpětná zkouška odhadu

`python3 tools/estimate.py vstup.json` provede zpětnou zkoušku na roce, který už vyhlášené parametry má.
Tento příklad používá mzdu 600 000 Kč.

<!-- overit: estimate -->
```json
{
  "rok": 2026,
  "odhad": {"pravidlaRoku": 2025, "prumernaMzda": 48967, "minimalniMzda": 22400},
  "varianty": [{"zamestnani": 600000}]
}
```

Nástroj spočítá rok 2026 podle pravidel období 2025 se skutečnými mzdami i podle vyhlášených pravidel.

U každé varianty vypíše řádky, které se liší, a ustanovení, jejichž citace se mezi oběma obdobími změnila.
Rozdíl bez změněného ustanovení ukončí nástroj chybou. Živnost s příjmem 1 200 000 Kč, jedním dítětem a minimem po celý
rok vyjde v obou výpočtech na 142 708 Kč, s rozpisem záloh se liší zálohy do června 2026 podle přechodného ustanovení
zákona č. 90/2026 Sb. [Předpoklady](hranice-modelu.md#rok-bez-vyhlášených-parametrů)

## Další příkazy

- `python3 tools/proposals.py <soubor.json>` porovná zadané profily s místními verzemi sněmovních tisků.
  S volbou `--vety` místo profilů zjistí, [které věty by přestaly platit](aviza.md#které-věty-by-přestaly-platit).
  [Výběr tisku a čtení avíza](aviza.md)
- `model/.lake/build/bin/alenka-model radky` vypíše jako seznam JSON všechny řádky, které tabulka umí zobrazit, s jedním
  zástupcem za měsíc, plátce, rok ztráty a nemovitou věc. Z něj se počítá, které řádky porovnává některý
  [vnější případ](overeni.md#přehled-a-pokrytí).
