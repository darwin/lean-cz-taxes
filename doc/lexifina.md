# Česká část Lexifiny a porovnání s naším modelem

[Dokumentace](README.md) · [Vývoj](vyvoj.md) · [Ověření](overeni.md) · [Návrhy zákonů](aviza.md) · [Příbuzné projekty](pribuzne-projekty.md)

Ověřeno 11. prosince 2026 na českém projektu `lexifina/lean-tax-models` v revizi `29d07f1` (Lean 4.35.0) a na výpočtu
`lean-cz-taxes` v revizi `9dfb959` (Lean 4.36.0). Oba programy dostaly 26 syntetických scénářů za rok 2026. Ve 23
scénářích se shodly všechny porovnávané hodnoty. Ze 211 dvojic hodnot bylo 200 přesně stejných. Dnešní skript přidává
[okolí hranic](#korunové-okolí-hranic-v-roce-2026) a počítá 70 scénářů.
[Český projekt Lexifiny v porovnávané revizi](https://github.com/lexifina/lean-tax-models/tree/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean) · [Vstupy a párování výstupů](../tools/compare_lexifina.py)

## Kde se výsledky rozcházejí

Skript porovnává čistý model (`"korekce": "zadne"`). Tabulky zachovávají výsledky tohoto porovnání.
S [výchozími korekcemi podle EPO](vstup.md#korekce-podle-formulářů) jsou při tržbách 293 801 Kč výdaje
176 281 Kč a základ 117 520 Kč. Rozdíl v pojistném **18 877 Kč** proti Lexifině tedy zůstává. Při 293 802 Kč už
výchozí výpočet dává základ 117 521 Kč a pojistné 18 877 Kč, stejně jako Lexifina. Oba základy potvrdilo
[EPO za rok 2026](../validation/formulare/dpfdp7-prilohy.json). Ověření přenosu do přehledu ČSSZ zatím chybí.

| Syntetický vstup | První rozdíl | Dopad |
| --- | --- | --- |
| Mzda 1 000 000 Kč, uznatelný dar 300 000 Kč | `berne-model` odečte 300 000 Kč, Lexifina 150 000 Kč. | Daň po slevě na poplatníka 74 160 Kč a 96 660 Kč. Rozdíl 22 500 Kč. |
| Mzda 300 099 Kč, příjem z nájmu 1 Kč s 30% výdaji | V `berne-model` přibude do základu 0,70 Kč, v Lexifině 1 Kč. | Základ zaokrouhlený na stovky je 300 000 Kč a 300 100 Kč. Daň po slevě 14 160 Kč a 14 175 Kč. |
| Mzda 600 000 Kč, vedlejší živnost po celý rok, příjmy 293 801 Kč a 60% výdaje | Dílčí základ § 7 je 117 520,40 Kč v `berne-model` a 117 521 Kč v Lexifině. | Důchodové pojistné OSVČ 0 Kč a 18 877 Kč. Roční DPFO i zdravotní pojistné vyšly shodně. |

U daru lze určit, které pravidlo pro rok 2026 platí. Lexifina omezuje odpočet na 15 % základu. § 1 odst. 1 zákona č.
128/2022 Sb. zvyšuje strop pro fyzické osoby za roky 2022 až 2026 na 30 %. S menším darem 10 000 Kč při mzdě 600 000 Kč
oba programy odečtou celou částku. [Výpočet Lexifiny](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/Pit/Tax.lean#L45-L48) · [Znění zvláštního zákona](../sources/esbirka/sb-2022-128/2025-02-11.md#-1) · [Výklad Finanční správy](https://financnisprava.gov.cz/cs/financni-sprava/novinky/novinky-2025/dary-a-dane-zvyseny-odpocet-prodlouzen)

U nájmu a živnosti ponechává čistý model výdaje přesné, Lexifina při výpočtu procentních výdajů dělí celočíselně. Rozdíl
v pojistném lze izolovat. Zadáme-li přímo celoroční zisk vedlejší OSVČ 117 520 Kč, oba programy vrátí nulu. Při 117 521
Kč oba vrátí 18 877 Kč. ČSSZ potvrzuje hranici účasti. Otevřený zůstává způsob přenosu zlomkové částky do přiznání a
přehledu. [Procentní výdaje v Lexifině](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/Pit/Tax.lean#L38-L43) · [ČSSZ k účasti OSVČ](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast) ·
[Naše výkladová otázka a dosavadní pozorování ve formulářích](otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)

## Co přesně test porovnává

Test spouští `berne-model` nad variantami a `czglobal --global` nad odpovídajícími domácnostmi ve formátu JSONL.
Nastavuje zemi CZ a rok 2026. Režim `--oecd` je vypnutý, aby se uplatnilo zaokrouhlení podle českého modulu. V každé
domácnosti je jediný dospělý. Každý program se sestaví verzí Leanu ze svého projektu. [Vstupní bod podle roku](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Main.lean#L13-L23) ·
[Význam výstupů osoby](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/Pit/Legacy.lean#L94-L130)

| Oblast | Porovnávaná veličina a podmínky |
| --- | --- |
| Běžná DPFO | Dílčí základ § 7, základ § 5, odpočty, zaokrouhlený základ, daň § 16, využité slevy a roční bonus. U běžné daně odpovídá našemu § 16ab součet osobních polí `pit + bonus35c`. Sledujeme tak i mzdu 205 700 Kč s vypočtenou daní 15 Kč před samostatným testem předepsání podle § 38b. |
| Děti a hranice sazeb | U dvou vyživovaných dětí bez ZTP/P a s celoročním nárokem oba modely zvýší bonus z 0 na 37 524 Kč při růstu mzdy ze 134 399 na 134 400 Kč. U vyšší sazby projdou i mzdy 1 762 899 a 1 762 900 Kč, mezi nimiž se změní už zaokrouhlený základ. |
| Pojistné OSVČ | U hlavní činnosti bez zaměstnání porovnáváme dvě osobní pole pro sociální a zdravotní pojistné. Zisk 373 953 Kč dává v obou modelech důchodové pojistné 60 058 Kč. U vedlejší činnosti odečteme v Lexifině výsledek osoby se stejnou samotnou mzdou. Předpokládáme 50 000 Kč mzdy v každém měsíci, pojištěné zaměstnání celý rok a součet základů pod sociálním maximem. |
| Paušální režim | Poplatník zvolil přípustné pásmo, po celý rok v něm splňuje podmínky a má jediný druh příjmů ze samostatné činnosti. Zvlášť porovnáváme výsledné pásmo, paušální daň a obě **roční** pojistná. V prvním pásmu se shodují částky 1 200, 69 064 a 39 664 Kč. Zálohy a zůstatek osobního účtu mají jiný význam. |
| Soukromé akcie | Lexifina dostane prodej v `disposals` včetně pořizovací ceny a obou dat. Do seznamu `ostatni.akcie` dostane `berne-model` stejná data, tržbu i pořizovací cenu. U zaměstnance se mzdou 600 000 Kč, bez dětí a s jediným prodejem porovnáváme celou DPFO s položkou OECD 1100. Při tržbě 100 001 Kč a nákladu 80 000 Kč dávají oba programy v den třetího výročí daň 62 160 Kč, o den později 59 160 Kč. Trojice scénářů tak ověřuje hodnotový test, přesný den splnění časového testu a dopad do roční daně. |

Agregát OECD 2300 v Lexifině nepokrývá všechny vstupy OSVČ. Česká vrstva převádí dříve vypočtené pojistné pod tento kód
jen pro vybrané případy. U sociálního pojištění v roce 2026 vyžaduje mimo jiné zisk zadaný přímo, bez mzdy a s
vyměřovacím základem alespoň na úrovni minima podle lednového znění. Samotný výpočet osoby používá pro hlavní činnost
hodnotu po novele. Proto test čte osobní částky a u souběhu používá samostatný mzdový scénář.
[Přeřazení pojistného pod OECD 2300](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/SelfSocial.lean#L19-L54) · [Výpočet osoby](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/Pit/Social.lean#L103-L114) · [Roční minimum po novele](../sources/esbirka/sb-2026-90/2026-07-01.md)

## Co z české části využít dál

Lexifina sdílí mezi 202 zeměmi a územími formát vstupů a jádro pro skládání daní. Nový ročník eviduje pro jednotlivé
skupiny pravidel, která přebírá s odůvodněním, nahrazuje, ruší nebo dosud nemá ověřená. Český modul navíc dokazuje
zachování výsledku staršího výpočtu při přidání roku 2026 do výběru období. V porovnávané revizi našeho modelu měla pro
rok 2027 vlastní parametry měsíční paušální záloha. Roční výpočet DPFO tehdy pokrýval roky 2025 a 2026.
[Aktuální rozsah modelu](hranice-modelu.md#parametry-jednotlivých-let) zahrnuje i rok 2027. [Rozsah a členění projektu](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/README.md#layout) · [Výběr pravidel podle roku](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/kernel/TaxKernel/Global2/MultiYear.lean#L100-L122) ·
[Český plán pro 2026 a věta pro rok 2025](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/Model.lean#L30-L77)

- **Zaměstnání.** Lexifina má měsíční zálohy i důkaz, o kolik mohou při stejné mzdě převýšit roční daň před slevami.
  Věty v `CzTax` používají parametry roku 2025. Pro rok 2026 náš model odvozuje měsíční hranice z citované průměrné a
  minimální mzdy. Na měsíční výpočet přímo navazuje rozlišení DPP podle plátce, prohlášení a vzniku účasti.
  [Věty o dvanácti zálohách](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzTax/Theorems.lean#L74-L92) · [DPP a roční přiznání](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/Pit/Household.lean#L298-L308)
- **Vstupy před podáním přiznání.** České moduly ukazují, jak z jednotlivých darů podle dárce, dat prodejů akcií nebo
  podílu spolupracujícího manžela získat částky za jednotlivce. Náš roční výpočet již všechny tři druhy vstupů přijímá.
  U manželů je třeba zachovat způsob přidělení pro konkrétní druh příjmu. Lexifina například nájem manželů půlí, zatímco
  u nájmu ze společného jmění § 9 odst. 2 určuje jediného z nich. [Dary](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzTax/GiftReceipts.lean) · [Prodeje](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Capital.lean#L35-L88) · [Podíly v domácnosti](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/Pit/Household.lean#L155-L202) ·
  [§ 9 odst. 2 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-9)
- **Další daně a pojistné.** Náš výpočet pojistného osoby bez zdanitelných příjmů podle § 3b vychází z doložených
  měsíců. Vzdálenější české moduly počítají také DPPO, srážky u přeshraničních plateb, DPH, spotřební daně a daň ze
  staveb pro konkrétní obytnou budovu v Praze 1. U daně ze staveb by přibyl zdroj obecních koeficientů s vlastní
  účinností. Náš model nyní počítá také [daň běžné s.r.o.](dppo.md) a vedle dne vzniku plátcovství i [DPH z dokladů](dph.md).
  [Pojistné podle § 3b](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/Pit/Household.lean#L382-L385) · [DPPO a srážky](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Corporate.lean) · [DPH a spotřební daně](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Consumption.lean) · [Praha 1](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Property.lean#L15-L29) · [Obrat pro DPH](../model/CzLaw/Dph/Registrace/Model.lean)

Lexifina pro srovnání různých zemí popisuje oddělení vývojových a kontrolních dat a přesnost do jedné jednotky měny. Zde
má význam uložit i odchylku jediného haléře v základu, pokud změní daň nebo účast. V pořadí nových položek proto dostalo
přednost procházení okolí zákonných hranic. Pro kontrolu skutečného přenosu zaokrouhlených částek slouží záznamy EPO a
ČSSZ. [Metodika testování Lexifiny](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/TESTING.md) · [Backlog](../BACKLOG.md) · [Záznamy formulářů](../validation/formulare/)

## Jak měření zopakovat

Z kořene našeho projektu lze stáhnout jen společné jádro a český projekt do sousedního adresáře. První sestavení
potřebuje Elan a přístup ke stažení příslušných verzí Leanu.

```sh
git clone --filter=blob:none --sparse https://github.com/lexifina/lean-tax-models.git ../lean-tax-models
git -C ../lean-tax-models sparse-checkout set kernel global/europe/cz/lean
git -C ../lean-tax-models checkout --detach 29d07f179e5acff7b4886e99310751d5471aa00a
python3 -B tools/compare_lexifina.py ../lean-tax-models
```

Při dalším běhu stačí poslední příkaz. Skript vypíše použitou revizi, sestaví obě CLI a porovná výsledky po jednotlivých
řádcích. Známou odchylku určuje přesná dvojice hodnot pro konkrétní řádek a scénář. Nová, změněná i zmizelá odchylka
způsobí nenulový návratový kód. Test lze spustit i nad novější revizí Lexifiny a z výpisu určit, která dvojice vyžaduje
revizi.

## Korunové okolí hranic v roce 2026

Rozšířené porovnání zahrnuje 70 scénářů a 369 dvojic hodnot. Ve 40 scénářích nastala úplná shoda, ve zbývajících 30 se
potvrdily zaznamenané odchylky.

Při pojištěné mzdě 600 000 Kč a celoroční vedlejší činnosti test prochází tržby po koruně. První rozdíl vzniká při
výpočtu procentních výdajů, protože Lexifina výdaje zaokrouhlí dolů. V těchto souvislých úsecích jí vyjde účast a
pojistné 18 877 Kč, zatímco model s přesnými výdaji vypočte nulu.

| Paušál | Tržba od | Tržba do |
| ---: | ---: | ---: |
| 80 % | 587 601 Kč | 587 604 Kč |
| 60 % | 293 801 Kč | 293 802 Kč |
| 40 % | 195 867 Kč | 195 868 Kč |
| 30 % | 167 886 Kč | 167 887 Kč |

Test kontroluje i tři sousední tržby na každé straně. Pro mzdy kontroluje sedm hodnot kolem 134 400 Kč pro nárok na
bonus a kolem 1 762 900 Kč pro první použití vyšší sazby po zaokrouhlení.
