# Kolik si vyplatit a ze které firmy

## První rozhovor

Když se společník ptá „Jak si mám vyplatit peníze?“, nejdřív zjisti, podle čeho bude vybírat.
Při různých podílech na zisku může dostat stejně čistého, i když každá firma rozdělí jinou částku.
Pokud zatím zmínil jen více firem a zahraniční fondy, můžeš začít třeba takto.

> Firmám můžeme říkat A a B. Nejdřív si ujasníme, co chcete porovnat.
>
> - Chcete dostat určitou částku na účet, nebo vybíráte mezi mzdou a podílem na zisku?
> - Pro který rok to řešíte? Jste český daňový rezident a máte podíly přímo v českých s.r.o.?
> - Kdo drží zahraniční investici a co se letos stalo? Stačí zatím rozlišit držení, výplatu a prodej.

Pokud chce jen vyzkoušet ovládání, použij [ukázku dvou firem](../../../doc/spolecnik.md).
Samostatné HTML s předpočítanými možnostmi vytvoří
`python3 -B tools/owner.py examples/spolecnik.json --html NOVÝ.html`. Nabídni tlačítko
**Porovnat stejný příjem ze dvou firem**. Vlastní hodnoty vyžadují nový výpočet.

## Co si vyžádat podle cíle

Chybějící částky nech doplnit po firmách, třeba do krátké tabulky. Při srovnání samotných podílů
se na podrobnosti o mzdách můžeš doptat až ve chvíli, kdy uživatel chce znát svůj celoroční příjem.

| Otázka | Co potřebuješ |
| --- | --- |
| Kolik mi přijde z podílů? | Kdo vyplácí komu, podíl příjemce na zisku, dostupný starší zisk a zvažované hrubé výplaty všem společníkům. |
| Mzda, nebo podíl? | Druh vztahu, hrubá mzda po měsících, kde je podepsané prohlášení, další příjmy a okolnosti ovlivňující roční výsledek. Odměnu jednatele nelze v tomto plánu vydávat za běžnou mzdu. |
| Jak dopadne firma? | Pro daň a výsledek firmy zjisti výsledek před daní a před náklady na modelované mzdy. Ověř, co už účetnictví zahrnuje, aby se stejný náklad nebo výnos nezapočítal dvakrát. |

U „vyplatím si 300 tisíc“ vyjasni, zda jde o čistý cíl, vlastní hrubý podíl, nebo částku pro všechny.
`vyplataZisku` je částka pro všechny. `ucast.ja.podilNaZisku` nemusí být stejný jako podíl na kapitálu.
Pokud potřebuje peníze na účtu do určitého dne, ověř termín převodu. Roční součet ho nezaručuje.
Schválení výplaty, její přípustnost a dostupnou hotovost [model neověřuje](../../../doc/hranice-modelu.md#propojené-roční-plány).
U [holdingu](../../../doc/fond-a-holding.md) sleduj každý převod až ke konečnému příjemci.

## Co znamená „mám fond v zahraničí“

- Zjisti, zda jde o podílové listy či ETF, svěřenskou strukturu, nebo jinou investici. Samotné držení
  ani hodnota portfolia nedokládají výplatu. U prodeje nebo odkupu ověř, zda případ pokrývá
  [model prodejů](../../../doc/vstup/ostatni.md). Nezapisuj jej automaticky jako dividendu.
- U výplaty zjisti příjemce (osoba, firma či fond) a druh příjmu podle podkladu. Pro
  [zahraniční převod](../../../doc/fond-a-holding.md#zahraniční-převody) potřebuješ mimo jiné stát zdroje,
  rezidenci, datum, měnu, hrubou částku, srážku, kurz a doložený smluvní režim. U firmy ověř i osvobození.
  `klasifikace = "podilNaZisku"` u zahraničního fondu vyžaduje doložené posouzení.
  Sazbu, klasifikaci ani nárok na zápočet neodvozuj z názvu fondu nebo sídla brokera.
  Pokud investor dostal výplatu v cizí měně nebo na stejném účtu obchodoval s deriváty, použij také
  [pokyny k zápočtu a oddělení obchodů](rozhovor.md#zaměstnání-domácnost-a-investice).
- Pokud chybí podklad, pojmenuj přesně, co má uživatel zjistit u správce nebo poradce.
  Samostatně lze porovnat třeba tuzemské podíly po srážce. V plánu uveď, která platba čeká na posouzení
  a ve kterých výsledcích tedy chybí. Při návratu zkontroluj i tyto poznámky.
  Neodstraňuj zadaný převod kvůli průchodu kontrolou. [Příklad s chybějícím posudkem](../../../examples/scenare/zahranici.md)
  ukazuje, proč ani prázdné `pending` nestačí. Při `zahranici.chybi` nevyhlašuj celkové pořadí.

## Když má společník soukromý výpis

Ponech [výpis u osoby ve stejném plánu jako firmy](../../../examples/scenare/investor.md).
Pod hlavičkou `osoba` použij `broker.udalosti = csv vypis.csv` a případně `broker.poplatky = csv poplatky.csv`.
Roční úhrny vytvoří model. Při opravě v nové variantě stačí třeba `ja.broker.udalosti.leden.srazka`.
Původní soubory zachovej. Dividendy z výpisu už nezadávej ani jako převod, ani přes `zahranicniDividenda`.

Pro [osobní tok](../../../doc/propojene-scenare.md#jak-připojit-soukromý-výpis) ověř skutečné pohyby.
`tokBrokera = podleVypisu` použij jen po potvrzení dat a korunových částek. Jinak vyžádej skutečné
`tokBrokera.prijato` a `tokBrokera.zaplaceno` za rok. Nákup zaplacený dříve už letošní tok nesnižuje.
Do `dalsiTok` zahrň jen ostatní pohyby, například doložené platby za opce mimo výpis.
Při návratu vysvětli zvlášť změnu pohybů na účtu a změnu roční daně po zápočtu.

## Od plánu k odpovědi

Pro dvě firmy se mzdami ověř nabídku let a použij náhled `./cz-tax init --sablona spolecnik --rok 2026 --json`.
Přizpůsob [propojený plán](../../../doc/propojene-scenare.md#ze-které-firmy-vyplatit-zisk) skutečnému počtu firem.
Pro samotné podíly stačí osoba, firmy s účastmi, starší zisky a výplaty. Nevyžaduj kvůli šabloně mzdy
ani účetní výsledek. Při změně jedné firmy zachovej druhou i původní variantu.

| Co kontroluješ | Příklad pro ID `ja` a `prvni` |
| --- | --- |
| Přijaté podíly po srážkách | `./cz-tax run PLÁN.md --subjekt ja --ucel vyplaty --strict --json` |
| Osobní tok za celý rok včetně mezd | `./cz-tax run PLÁN.md --subjekt ja --ucel tok --strict --json` |
| Výsledek firmy po dani | `./cz-tax run PLÁN.md --subjekt prvni --ucel vysledek --strict --json` |

Čti [výsledky podle ID](../../../doc/vystup.md#výsledky-propojeného-plánu). Ukaž, kolik dostane člověk,
kolik firma rozdělí všem a kolik z toho připadne ostatním hrubého. Při změně mzdy doplň náklad firmy
a podle dostupných podkladů i změnu její daně. Rozliš letošní výsledek po dani, zbývající starší zisk a hotovost.

U cílové částky ukaž i rozdíl proti cíli. Při stejném čistém příjmu může rozhodovat třeba to, ve které
firmě si chce společník ponechat rezervu. Nižší výplata ostatním sama o sobě nepředstavuje daňovou úsporu.
Při [průzkumu možností](vypocty.md#propojený-roční-plán) porovnávej nabídky při stejném cíli a omezeních.
Nejvyšší osobní příjem může jen znamenat, že firmy vydaly víc peněz.
Pořadí platí jen mezi spočítanými srovnatelnými variantami.
