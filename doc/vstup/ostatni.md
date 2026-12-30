# Prodeje, dary a ostatní příjmy

[Reference JSON](../vstup.md) · [Scénáře](../scenare.md) · [Výsledky](../vystup.md) · [Dokumentace](../README.md)

[Podíly](ostatni.md#podíly-v-obchodních-korporacích) · [Akcie](ostatni.md#akcie-podle-data-nabytí) ·
[Nemovitosti](ostatni.md#nemovitosti) · [Dary](ostatni.md#přijaté-dary) ·
[Roční úhrny](ostatni.md#roční-úhrny-a-souhrnný-vstup)

## Ostatní příjmy

Všechny zdejší skupiny patří do objektu `ostatni`. Pro jediný krátkodobý prodej cenných papírů lze zadat
například `{"cpPrijmy":100001,"cpNaklady":50000}`.
[Příklad s rozdílem jedné koruny](../../examples/scenare/domacnost.md) ukazuje význam celoročního úhrnu.

Pro příležitostné příjmy použijte `prilezitostne` a `prilezitostneNaklady`. Před zadáním zkontrolujte
[rozsah a výjimky](../hranice-modelu.md#ostatní-příjmy-a-osvobození).

### Podíly v obchodních korporacích

Podíl v obchodní korporaci bez cenného papíru zadejte do seznamu `ostatni.podily`. Například
`{"nabyti":"1993-01-01","prevod":"2024-09-09","cena":120000000,"prijato":58000000,"nabyvaciCena":100000,"trzniHodnotaPriPrevodu":100000000}`
znamená splátku 58 mil. Kč v roce přiznání. Bez `prijato` se počítá celá kladná `cena`. Převod musí být nejpozději v
roce příjmu. Splátku lze zadat po překročení pěti let držby. Pro příjem roku 2025 po tomto testu lze místo nabývací ceny
zvolit tržní hodnotu celého podílu podle § 10 odst. 9.

Při převodu před 31. prosincem 2024 použijte `trzniHodnotaPriPrevodu`, jinak `trzniHodnota2024`. Částky lze
zadat na haléře.

Tabulka uvádí za každý druh převodů osvobozenou část, zdanitelné příjmy a uznané výdaje po časovém testu a
stejné dvě částky pro ostatní převody. Ztrátu lze započíst jen v rámci druhu.

### Akcie podle data nabytí

Přímo nabyté soukromé akcie lze zadat jako `ostatni.akcie`. Každý prodej obsahuje `nabyti`, `prevod` ve tvaru
RRRR-MM-DD, `trzba`, `porizovaciCena` a volitelně další související `vydaje`. Model sečte všechny tržby za rok a poté
vyloučí prodeje po třetím výročí nabytí. U zaknihovaných akcií rozhoduje den připsání na účet, ne den obchodu
([pokyn D-59 k § 4](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf#page=3)). U akcií nabytých bezúplatně patří do `porizovaciCena` i do souhrnných nákladů cena podle zákona o
oceňování majetku ke dni nabytí (§ 10 odst. 5).

V den výročí ještě doba tří let překročena není. Seznam nahrazuje souhrnná pole `cp…`. Pokrývá běžné akcie
držené výhradně v soukromém majetku, bez dědictví, přeměn, zaměstnaneckých opcí a smluv o budoucím převodu
(§ 4 odst. 1 písm. u)). Převod musí proběhnout v roce přiznání. Akcie převedené před 31. prosincem 2024 a zaplacené
v roce 2025 proto zadejte souhrnně přes `cpUhrn` a `cpNakladyCasovyTest`. Vymění-li vám firma akcie za jiné
o stejné celkové jmenovité hodnotě, zadejte původní den nabytí. Při vyšší hodnotě začíná tříletá doba znovu
([3 Afs 249/2024-45](https://www.zakonyprolidi.cz/judikat/nsscr/3-afs-249-2024-45)).
Seznam umí sestavit také [výpis se spárovanými prodeji](prijmy.md#spárované-prodeje-akcií).

### Nemovitosti

Prodej nemovité věci ze soukromého majetku patří do seznamu `ostatni.nemovitosti`. Každý prodej obsahuje `nabyti` a
`prodej` ve tvaru RRRR-MM-DD, `cena`, `nabyvaciCena` a volitelně další `vydaje` na technické zhodnocení, opravy a
prodej. Hodnotu vlastní práce do nich nepočítejte. U věci nabyté bezúplatně zadejte do `nabyvaciCena` cenu podle zákona
o oceňování majetku ke dni nabytí a u nemovitosti, kterou jste při nájmu odpisovali, její zůstatkovou cenu (§ 10 odst.
5). Pole `bydlisteOd` uvádí den, od kterého měl prodávající v rodinném domě nebo jednotce bydliště bez přerušení až do
prodeje. U jednotky ho zadejte, jen když k ní z nebytových prostorů patří nejvýš garáž, sklep nebo komora (§ 4 odst. 1
písm. a)).

Pole `bytovaPotreba` potvrzuje, že získané prostředky použije na vlastní bytovou potřebu za podmínek § 4b
odst. 2, a to všechny. Částečné použití nepočítáme.
Model posoudí osvobození podle § 4 odst. 1 písm. a) a b) a zdanitelný rozdíl zahrne do § 10.
Tabulka přidá příjem z prodeje, jeho osvobozenou část, základ a u každé nemovitosti první den, od kterého je
prodej osvobozen i bez použití prostředků na bytovou potřebu.

Byt nabytý 1. 6. 2021 bez bydliště prodávajícího je osvobozen od 2. 6. 2031 a při prodeji v roce 2026 za 6
000 000 Kč s nabývací cenou 4 000 000 Kč vstoupí do § 10 základ 2 000 000 Kč. Věc nabytá před rokem 2021 se
řídí dřívější dobou 5 let. `python3 tools/sensitivity.py vstup.json --pole 'ostatni.nemovitosti[0].prodej'`
porovná poslední zdanitelný den s prvním osvobozeným.
[Předpoklady](../hranice-modelu.md#ostatní-příjmy-a-osvobození)

### Přijaté dary

Soukromé peněžní dary obdarovaného rezidenta patří do `ostatni.prijateDary`. Každý obsahuje syntetické
číselné označení `darce`, `castka`, příznak `prilezitostny` a případně `osvobozeni` podle § 10 odst. 3 písm.
c) bodu 1 (`pribuzny`) nebo 2 (`domacnost`).

Vstup potvrzuje všechny podmínky daného bodu. U ostatních příležitostných darů se limit 50 000 Kč (do roku 2023 jen 15
000 Kč) posuzuje za každého dárce zvlášť. Zdanitelná část vstoupí do § 10 a do testu ostatních příjmů paušální daně. Do
limitu dárce počítáme jen příležitostné dary. Příjmy osvobozené podle § 4 a § 4a, například dědictví nebo dar
prokazatelně použitý na vzdělávání či léčení, sem nezadávejte. Jejich osvobození model neposuzuje.

### Kryptoaktiva do roku 2025

Za roky 2020 až 2024 model zahrnuje do zdanitelných převodů i částky do 100 000 Kč a převody po dlouhé držbě.
Uveďte i jejich náklady. To platí pro roční úhrny, `kryptoCasovyTest` i datované převody.
Hodnotový ani časový test u kryptoaktiv tehdy neplatil.

V roce 2025 lze zadat `ostatni.kryptoPrevody` s položkami `prevod` (datum), `prijmy`, `naklady` a
`casovyTest` (potvrzené splnění podmínek držby). Příjem do 14. února včetně vstupuje do § 10. Teprve od 15.
února se převody započítávají pro hodnotové a časové osvobození.

U souhrnného vstupu patří starší převody do `kryptoBezTestu` a `kryptoNakladyBezTestu`. Do `kryptoUhrn`
uveďte jen převody od účinnosti a všechny dlouhodobé z nich rozepište v `kryptoCasovyTest`.
[Stanovisko GFŘ k roku 2025](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/Zapis_KV_KDP_04_26.pdf#page=41)

### Roční úhrny a souhrnný vstup

`cpUhrn` a `kryptoUhrn` jsou samostatné roční úhrny pro hodnotový test, včetně převodů osvobozených dobou
držby. Do `cpPrijmy` či `kryptoPrijmy` patří zbývající převody a do nákladů jen výdaje k nim. Při vynechání
úhrnu jej tvoří samotné zadané příjmy.

Při souhrnném vstupu splnění časového testu potvrzuje uživatel. Do `ostatni.kryptoCasovyTest` lze zadat seznam
kvalifikovaných převodů s poli `prijmy` a `naklady`. Při převodech po zavedení stropu zahrne model z 50 mil. Kč s
náklady 10 mil. Kč do § 10 příjem 10 mil. Kč a výdaje 2 mil. Kč. Při současném zadání `kryptoUhrn` do něj zahrňte i tyto
kvalifikované převody, jinak jej model sestaví ze zadaných částek. Každý převod patří pouze do jedné skupiny.

Od roku 2026 lze rozpis dlouhodobých převodů vynechat, pokud rozdíl `kryptoUhrn − kryptoPrijmy` nepřesáhne
40 milionů Kč. Nad touto hranicí musí `kryptoCasovyTest` pokrýt celý rozdíl a u každé položky musí být
uvedeny i náklady, třeba nulové. Za rok 2025 je úplný rozpis nutný i pod hranicí kvůli společnému stropu s
cennými papíry a podíly.

U souhrnného vstupu představuje rozdíl `cpUhrn − cpPrijmy` příjem z dlouhodobých převodů. Jejich doložené
výdaje patří do `cpNakladyCasovyTest`. U jednotlivé dlouhodobé akcie lze za rok 2025 zvolit
`trzniHodnota2024` podle § 10 odst. 9 k 31. prosinci 2024.

### Deriváty

Máte-li doklady jednotlivých plnění opcí a futures, můžete [spojit kontrakty a porovnat
výklady](../kontrakty.md). Tato cesta pracuje i se společným druhem s kryptoaktivy.

Máte-li posouzené roční úhrny zdanitelných soukromých obchodů jednoho samostatného druhu v § 10,
uveďte je v Kč na haléře. Například při příjmech 150 000 Kč a výdajích 160 000 Kč zadejte
`"ostatni":{"derivaty":{"prijmy":150000,"vydaje":160000}}`. Obě částky jsou povinné, i když některá vyšla nula.

Model uvede 10 000 Kč neuplatněných výdajů a k základu přičte nulu. Tato ztráta nesníží zisk z akcií
ani krypta. Pro povinnost podat přiznání a podmínky paušální daně se počítá příjem před výdaji.
Při výpočtu záloh na daň se § 10 vynechává. Do dalšího roku se tyto úhrny nedědí.

Zadáním potvrzujete rok, samostatný druh, vyřešené osvobození a výdaje k těmto zdanitelným příjmům.
Z obchodního výpisu nebo samotného čistého zisku tyto údaje nelze odvodit. Při nejasném zařazení
opcí a futures, přelomu let či přiřazení prémie k akciím nechte údaje otevřené
([otázka 17](../otazky/otazka_dpfo_zdaneni_derivatu.md)). Zaměstnanecké opce sem nepatří.

#### Porovnání dvou skupin

Pokud zbývá posoudit, zda dvě skupiny tvoří jeden druh příjmu, můžete spočítat dopad obou hypotéz.
U obou musí platit stejné období, zdanitelnost příjmů a přiřazení výdajů. Skupiny se nesmějí
překrývat ani sdílet druh s dalšími příjmy. Program tyto předpoklady z úhrnů neověří.

V [ukázce se zahraniční daní](../../examples/scenare/vyklady.md) tvoří každou skupinu tři položky
v `ostatni.skupinyDerivatu.<id>`. Zvolte dvě různá ID, například `a` a `b`. Do `vymezeni` napište,
které obchody skupina obsahuje. Do `prijmy` a `vydaje` zapište nezáporné částky před omezením výdajů
v Kč na haléře, včetně doložených nul. Souběžně nelze zadat `ostatni.derivaty`.

| Hodnota `volbaVykladu.seskupeni` | Kdy se omezí výdaje do výše příjmů |
| --- | --- |
| `"spolecne"` | Jednou po součtu obou skupin |
| `"oddelene"` | U každé skupiny zvlášť |

V Markdownu můžete napsat například `volbaVykladu.seskupeni = spolecne`. [Stálá ID v dokladu](../gramatika/v1.md#názvy-polí-a-voleb)
platí dál i ve vstupu. [Příkaz `vyklady`](../scenare.md#porovnání-výkladů) lze použít bez volby. Pro jednotlivý výsledek
uložte výslovný předpoklad s jeho zdrojem. V letech 2020–2027 můžete skupiny zadat i u jedné osoby
v [plánu s firmami](../propojene-scenare.md#změní-výklad-výběr-firmy). V záhlaví osoby pište stejné cesty,
ve variantě přidejte před cestu ID osoby. Spolupráce manželů a řada let zůstávají mimo tento rozsah.
Při změně osvobození nebo společném druhu s kryptoaktivy nestačí ani jedna z těchto hypotéz.

### Převody bez osvobození

`cpBezTestu`, `kryptoBezTestu` a příslušné `cpNakladyBezTestu`, `kryptoNakladyBezTestu` patří zdanitelným
převodům v § 10 bez nároku na hodnotové osvobození. Příkladem je krátkodobý převod elektronického peněžního
tokenu. Token do `kryptoUhrn` nepatří.

Do `cpBezTestu` a `cpNakladyBezTestu` patří výhradně příjmy a výdaje z převodů cenných papírů.
Kdybyste do `cpBezTestu` zapsali zisk z futures 500 000 Kč, model by proti němu uplatnil i ztrátu
200 000 Kč ze zdanitelných prodejů akcií a vykázal základ 300 000 Kč. Takový výsledek je chybný.
Posouzené úhrny zadejte zvlášť jako [deriváty](#deriváty).

U obchodního majetku posuďte zařazení do § 7 a zákonné výluky po ukončení činnosti (§ 4 odst. 1 písm. t, u,
zj a zk). Při souběhu vyplňte roční úhrn podle příslušného písmene. Každý zdanitelný převod zadejte jen
jednou. Pro časový test kmenového listu platí pět let, u papírů nabytých uplatněním kvalifikované
zaměstnanecké opce podle § 6a se osvobození podle písm. u) neuplatní.
