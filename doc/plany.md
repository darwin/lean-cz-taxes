# Samostatné výpočty s vlastním JSON

[Dokumentace](README.md) · [Tahák](tahak.md) · [Scénáře](scenare.md) · [Vstupy](vstup.md) · [Výsledky](vystup.md)

Každý příkaz níže má vlastní strukturu vstupu. Ukázkový objekt uložte samostatně do souboru a jeho cestu
předejte danému nástroji. [Katalog výpočtů](../skills/alenka-dane/references/vypocty.md) shrnuje i příkazy nad
Markdownem.

[DPH z dokladů](dph.md) · [Obrat pro registraci k DPH](#obrat-pro-registraci-k-dph) · [DPPO](dppo.md) · [Prodej akcií po jednotlivých nákupech](#prodej-akcií-po-jednotlivých-nákupech) ·
[Rozdělení v domácnosti](#rozdělení-v-domácnosti) · [Výplata ze s.r.o.](#výplata-ze-sro) · [OSVČ, nebo s.r.o.](#osvč-nebo-sro)

## Obrat pro registraci k DPH

Pro [sazby, zálohy, odpočty a přiznání](dph.md) slouží stejný příkaz s evidencí dokladů.
`./alenka dph examples/scenare/dph.md --formy` porovná dvě ceny při přechodu na plátcovství.
Následující krátké zadání stačí k samotnému obratu.

Příkaz `model/.lake/build/bin/alenka-model dph <soubor.json>` vypíše roční obrat a den vzniku plátcovství podle § 4a a
§ 6 zákona č. 235/2004 Sb. Vyzkoušejte následující zadání.

<!-- overit: dph -->
```json
{
  "rok": 2026,
  "drivejsiPlatcovstvi": false,
  "plneni": [{"datum": "2026-09-10", "uplata": 2536501}]
}
```

Úplata je částka bez daně za uskutečněnou službu. Pro [rok 2024](dph.md#obrat-v-letech-2020-až-2024) doplňte
`obrat2023` a vynechte volbu dřívějšího plátcovství. Pro přechod do roku 2025 lze do `plneni` zahrnout i rok 2024.

Dnem plátcovství v příkladu je 11. září 2026. Při přesných 2 536 500 Kč a bez dalšího plnění vznikne
plátcovství 1. ledna 2027. Volba `drivejsiPlatcovstvi` potvrzuje včas podanou přihlášku s volbou podle § 6
odst. 2 písm. a).

## Prodej akcií po jednotlivých nákupech

`python3 tools/share_lots.py akcie.json` vyhodnotí držené nákupy akcií ke zvolenému dni prodeje. Vyzkoušejte následující
zadání.

<!-- overit: share_lots -->
```json
{
  "rok": 2026,
  "denProdeje": "2026-12-15",
  "trzba": 80000,
  "varianta": {"zamestnani": 600000},
  "nakupy": [{"nazev": "A", "nabyti": "2025-06-01", "porizovaciCena": 50000, "trzniCena": 80000}]
}
```

Pole `varianta` nese ostatní příjmy roku ve stejném tvaru jako varianta ročního výpočtu, včetně už
proběhlých prodejů v `ostatni.akcie`. Každý nákup má `nabyti`, `porizovaciCena`, odhad `trzniCena` a
volitelné `vydaje` a `nazev`. Nástroj přijme nejvýše deset nákupů, protože zkouší každou jejich kombinaci.

U každého nákupu výstup uvede první den osvobození po třech letech držby (§ 4 odst. 1 písm. u)) a změnu
ročních odvodů při jeho samostatném prodeji. Nákup z 15. 3. 2024 je osvobozen od 16. 3. 2027, v den výročí
ještě ne. Nad seznamem stojí rezerva ročního úhrnu 100 000 Kč (písm. t)) před plánovaným prodejem.

Pro požadovanou `trzba` nástroj vybere kombinaci nákupů s nejnižší daní a při shodě tu s nižší tržbou. Dva krátce držené
nákupy z příkladu s tržbou po 80 000 Kč stojí při prodeji v jednom roce 9 000 Kč, protože úhrn 160 000 Kč limit
přesahuje.

Řádek o rozdělení přes konec roku zkouší prodat část nákupů ke dni `denDalsihoRoku` (výchozí 2. leden) a
sčítá daň obou let. Druhý rok počítá se stejnou variantou bez letošních prodejů. Stejné dva nákupy prodané v
prosinci 2025 a v lednu 2026 jsou oba osvobozeny.

Rozdělení vyžaduje podporu obou roků. U prodeje v roce 2026 lze část přesunout do roku 2027. U prodeje v
roce 2027 nástroj vyhodnotí letošní možnosti a u rozdělení ohlásí chybějící rok 2028. Každou navrženou
kombinaci lze ověřit ročním výpočtem nad `ostatni.akcie`, nástroj sám jiný výpočet neprovádí.

Volba `--json` vypíše stejné údaje strojově. [Předpoklady](hranice-modelu.md#ostatní-příjmy-a-osvobození)

## Rozdělení v domácnosti

`python3 tools/household.py domacnost.json` projde rozdělení společných položek mezi dva manžele a seřadí je
podle odvodů domácnosti. Vyzkoušejte následující zadání.

<!-- overit: household -->
```json
{
  "rok": 2026,
  "osoby": [{"nazev": "A", "zamestnani": 600000}, {"nazev": "B", "najem": {"prijmy": 300000}}],
  "deti": [{}, {}],
  "uroky": {"uroky": 150000}
}
```

Položky `osoby` jsou běžné varianty bez dětí, úroků a spolupráce. Seznam `deti` uvádí děti domácnosti v pořadí pro
§ 35c, každé s volitelným `ztpp` a `mesice`, nebo jen hodnotou `ztpp`. Objekt `uroky` obsahuje pole úroků z oddílu
[Odpočty](vstup/rodina.md#odpočty) za celou domácnost. Volitelná `spoluprace` má podobu `{"vlastnik":1,"mesicu":12,"podily":[0,10,20,30,40,50]}`
a zkouší uvedená procenta podílu spolupracujícího manžela.

Nástroj zkouší každé dítě u jednoho z rodičů (§ 35c odst. 9), úroky u jednoho z manželů nebo rovným dílem (§
15 odst. 4) a každý zadaný podíl spolupráce. Pořadí dítěte platí za domácnost bez ohledu na to, kdo ho
uplatní. Všechny částky počítá roční model ze stejných variant, jaké lze zadat ručně.

Výstup uvádí odvody domácnosti, odstup od nejlepšího rozdělení, rozdělení odmítnutá modelem s jeho zprávou
(například překročený limit § 13 odst. 3) a podmínky, které nejlepší rozdělení přebírá ze vstupu. V této ukázce vyjde
nejlépe, když děti i úroky uplatní zaměstnanec A. Domácnost pak místo odvodů dostane bonus 204 Kč. S úroky u manžela B
zaplatí 21 636 Kč, s dětmi i úroky u něj 59 160 Kč.

Oddíl „V odvodech chybí“ vyjmenuje pojistné, které ze zadání spočítat nelze, například z roční mzdy. Přepínač `--json`
vrátí výsledek strojově, `--nejvyse` zkrátí textový výpis. [Předpoklady](hranice-modelu.md#slevy-a-zvýhodnění-na-děti)

<a name="výplata-ze-sro"></a>

## Výplata ze s.r.o. společníkovi

Pro mzdy od více plátců a výplaty ze staršího zisku použijte
[propojený scénář](propojene-scenare.md#ze-které-firmy-vyplatit-zisk).
Následující srovnání mzdy a dividendy předpokládá jednočlennou s.r.o.

Pro samostatnou [daň z příjmů firmy](dppo.md) slouží příkaz `dppo`. Také `sro` a srovnání s OSVČ přijímají
[úpravy základu, majetek a ztráty](dppo.md#úpravy-účtovaného-výsledku) pro kalendářní rok.
Při každé mzdě se znovu spočítá daň firmy, zisk po dani, strop k rozdělení, výplata i zůstatek.
Pole `kRozdeleni` a `vyplatitNejvyse` jsou volitelná. Bez nich se vyplatí veškerý zisk po dani.

`model/.lake/build/bin/alenka-model sro <soubor.json>` přijme například následující zadání.

<!-- overit: sro -->
```json
{
  "rok": 2026,
  "zisk": 1000000,
  "mesicu": 12
}
```

Zadejte nezáporný `zisk` před mzdou společníka a počet měsíců `mesicu` od 1 do 12. Pro ztrátu nebo hospodářský rok
slouží `dppo`. Příkaz `sro` najde nejvyšší rovnoměrnou měsíční mzdu, na kterou firma má včetně svých odvodů. Volitelná
`mesicniMzda` určí částku přímo. Když zisk nestačí ani na minimální mzdu za plný měsíc, spočítejte samotný podíl na
zisku s `mesicniMzda` 0. Výstup uvádí u každé varianty hrubé mzdy, obě části pojistného, daň firmy, hrubou dividendu,
srážku, roční osobní daň po bonusu a čistou částku.

Čistá částka, všechny daně, pojistné a zisk ponechaný ve firmě dají dohromady vždy zadaný zisk. Pokud si společník platí
[pojistné za měsíce bez mzdy](#měsíce-bez-jiného-krytí), patří do součtu i to. Pro každou mzdu i výplatu to dokazují
věty [`payout_conserved` a `coverage_conserved`](../model/CzLaw/Zdp/Dppo/Theorems.lean).

Kladné `rozdilCisteho` znamená, že mzda s dividendou ze zbytku zisku vynese více. Objekt `osobni` má stejný
formát jako v ročním přiznání. [Předpoklady srovnání](hranice-modelu.md#mzda-a-dividenda-jednočlenné-sro)

Obě varianty vypisují v `corporateBase` obecný základ zaokrouhlený na tisíce dolů a v `corporateTax` celkovou daň firmy
včetně případné daně ze samostatného základu. V [příkladech bez úprav](../validation/formulare/dppdp9.json) odpovídají tyto hodnoty řádkům 270 a 290. Pro
kontrolu samotné srážky z jedné výplaty použijte stejný příkaz se samostatným vstupem.

<!-- overit: sro -->
```json
{
  "rok": 2025,
  "vyplacenyPodil": 34732.7
}
```

Příkaz vrátí `zakladSrazky` 34 732 Kč a `srazka` 5 209 Kč. Tento vstup
nelze kombinovat se ziskem nebo mzdou.

### Měsíce bez jiného krytí

Volba `"zdravotniPojisteniJinak":false` přičte za měsíce bez mzdy pojistné osoby bez zdanitelných příjmů.
Výstup pak uvádí `obzp` a `cistePoObzp` pro obě varianty a `rozdilCisteho` z částek po tomto pojistném. Při
zisku 1 000 000 Kč za rok 2026 klesne samá dividenda z 671 500 Kč na 635 212 Kč a minimální mzda 22 400 Kč s
658 178 Kč vychází o 22 966 Kč lépe.

### Hledání mzdy

Volba `"hledatMzdu":true` projde všechny měsíční mzdy od minimální mzdy po nejvyšší mzdu z rozpočtu a v
objektu `hledani` vypíše mzdu s nejvyšší čistou částkou, částku ze samé dividendy a který z obou konců je
výhodnější (`nejlepsi`). Seznam `body` uvádí čistou částku v bodech, kde se mění sklon: minimální mzda,
mzda, od které roční daň převýší slevy a zvýhodnění, první mzda s ročním základem po zaokrouhlení na stovky
nad hranicí vyšší sazby, maximální vyměřovací základ a nejvyšší mzda z rozpočtu.

Volitelný `krokMzdy` (výchozí 1 Kč) průchod zkrátí. Při více než 500 000 krocích skončí výpočet chybou.
Hodnota `"krokMzdy":"automaticky"` zvolí nejmenší celý krok, který se do tohoto limitu vejde.
Stejný význam má dosavadní `"auto"`. Krok lze také zadat přímo v celých kladných Kč. Výslovná
`"mesicniMzda":0` znamená samou dividendu i ve mzdové variantě. Seznam zadání místo jednoho objektu vrátí
seznam výsledků z jediného volání.

Pro [samostatný základ a zápočet zahraniční daně](vstup/prijmy.md#zahraniční-příjmy-a-zápočet) použijte
roční variantu.

## OSVČ, nebo s.r.o.?

`python3 tools/legal_form.py podnikani.json` položí vedle sebe čistou částku ze stejného podnikání ve všech
formách. Vyzkoušejte následující zadání.

<!-- overit: legal_form -->
```json
{
  "rok": 2026,
  "prijmy": 1500000,
  "vydaje": 1000000,
  "cinnost": "zivnost"
}
```

Pole `cinnost` je `zivnost`, `remeslo`, `jine` nebo `najemObchodni`. Bez něj srovnání počítá s živností, která není
řemeslná, a uvede to mezi předpoklady.

Volitelný objekt `osobni` má stejný formát jako v ročním přiznání, `nakladySro` jsou roční náklady na vedení
společnosti a `zdravotniPojisteniJinak:false` odečte společníkovi bez mzdy pojistné osoby bez zdanitelných
příjmů. Bez této volby srovnání počítá s tím, že za něj platí stát, a uvede to mezi předpoklady.

Výstup uvádí výdajový paušál, skutečné výdaje, každé pásmo paušálního režimu, ve kterém je daň rovna
paušální dani, a podle rozpočtu i s.r.o. se samou dividendou, s minimální mzdou a s nejlepší
vyzkoušenou mzdou. Je-li ve výstupu `presneMzdy` rovno `false`, hledání některé mzdy přeskočilo.
U výsledku zkontrolujte `krokMzdy`.

Řádky OSVČ počítá roční model, řádky s.r.o. příkaz `sro`. Místo ročních příjmů a výdajů lze
použít [evidenci DPH](dph.md#porovnání-s-podnikáním).

Ukázková živnost vychází 390 072 Kč v prvním pásmu paušálního režimu, 335 876 Kč se skutečnými výdaji,
303 980 Kč s výdajovým paušálem a 335 750 Kč jako s.r.o. se samou dividendou. Volba `--hranice-do 8000000`
projde příjmy od zadaných po uvedené při stejných výdajích (síť `--krok`, výchozí 50 000 Kč) a vypíše
sousední příjmy, mezi kterými se mění výhodnější forma.

U ukázky začíná s.r.o. vyhrávat u příjmů 3 032 500 Kč, tedy při zisku kolem 2 030 000 Kč. Základ daně
společnosti se zaokrouhluje na tisíce dolů, těsně u hranice se proto výhodnější forma může po stovkách korun
střídat a nástroj hlásí nejvýše jednu změnu v každém úseku sítě.

Kandidáty hledá na řidší síti mezd, takže může změnu minout. Před vypsáním porovná vítěze na obou stranách s
krokem mzdy `auto`, stejně jako u výchozího příjmu. Při větším kroku než 1 Kč platí výsledek jen pro
vyzkoušené mzdy. Shodu mezi OSVČ a s.r.o. označí jako `shoda`.

Přepínač `--json` vrátí stejné údaje strojově včetně seznamu předpokladů.
[Předpoklady srovnání](hranice-modelu.md#mzda-a-dividenda-jednočlenné-sro)

### Při kterém zisku má nižší odvody OSVČ

Pro rok 2026 je pořadí dokázané pro každou korunu zisku do 100 000 000 Kč kromě tří krátkých mezer mezi rozsahy v
tabulce. OSVČ má celoroční hlavní činnost se skutečnými výdaji, příjmy aspoň 134 400 Kč a jen základní slevu. S.r.o.
vyplatí společníkovi bez mzdy celý zisk po zdanění a společník platí zdravotní pojištění jako osoba bez zdanitelných
příjmů. Náklady na vedení společnosti ani rozdílné důchodové nároky v tomto srovnání nejsou.

| Zisk v roce 2026 | Nižší odvody |
| --- | --- |
| do 193 209 Kč | s.r.o. |
| 193 217 až 1 350 770 Kč | OSVČ |
| 1 353 100 až 15 424 999 Kč | s.r.o. |
| 15 429 964 až 100 000 000 Kč | OSVČ |

V mezerách mezi rozsahy se pořadí kvůli zaokrouhlování střídá nebo jsou odvody stejné. Při nízkém zisku rozhoduje
minimální pojistné OSVČ. Nad ročním stropem důchodového pojištění naopak OSVČ odvede z další koruny méně než s.r.o.
[Důkaz a přesné předpoklady](../model/CzLaw/Zdp/Dppo/LegalForm.lean)
