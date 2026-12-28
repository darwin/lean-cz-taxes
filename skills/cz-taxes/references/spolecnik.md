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

Pokud chce jen vyzkoušet ovládání, použij [ukázku dvou firem](../../../doc/propojene-scenare.md#ze-které-firmy-vyplatit-zisk).
Samostatné HTML s předpočítanými možnostmi vytvoří
`./alenka zprava examples/scenare/spolecnik.md --pruzkum "Výplaty" --html --vystup NOVÝ.html`. Stránka začne nejlepší
nabídkou. Navrhni snížit výplatu z Ateliéru na 500 000 Kč, stisknout **Použít jako základ**, vrátit Ateliéru milion
a místo něj snížit výplatu z Dílny na 300 000 Kč. Společníkovi zbude stejně. Vlastní hodnoty vyžadují nový výpočet.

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
  ukazuje, proč ani prázdné `otazky` nestačí. Při `zahranici.chybi` nevyhlašuj celkové pořadí.

U **daně české firmy** mohou `subjekt.chybi` a `zahranici.chybi` popisovat tutéž platbu. Ověř příjemce,
ID platby a konkrétní důvod. Když chybí smluvní podklady, vyžádej si `smlouva` a `sazbaSmlouvy`.
Na zaúčtování se ptej, jen pokud není jasné, zda výsledek firmy už obsahuje přijatý výnos
(`vynosyZahrnuty`). Přímé náklady držby (`primeNaklady`) řeš u osvobozeného příjmu.
Po doplnění podkladů ověř novou variantu samostatně přes
`./alenka over PLÁN.md --subjekt ID --varianta NÁZEV --ucel dppo --striktni --json`.

## Když má společník soukromý výpis

Ponech [výpis u osoby ve stejném plánu jako firmy](../../../examples/scenare/investor.md). Pod hlavičkou `osoba` použij
`investicniVypis.udalosti = csv vypis.csv` a případně `investicniVypis.poplatky = csv poplatky.csv`. Roční úhrny vytvoří
model. Při opravě v nové variantě stačí třeba `ja.investicniVypis.udalosti.leden.srazka`. Původní soubory zachovej.
Dividendy z výpisu už nezadávej ani jako převod, ani přes `zahranicniDividenda`.

Aby šlo určit, [kolik osobě zbude](../../../doc/propojene-scenare.md#jak-připojit-soukromý-výpis), ověř skutečné pohyby.
`tokZVypisu = podleVypisu` použij jen po potvrzení dat a korunových částek. Jinak vyžádej skutečné
`tokZVypisu.prijato` a `tokZVypisu.zaplaceno` za rok. Nákup zaplacený dříve do letošních plateb nepatří.
Do `dalsiTok` zahrň jen ostatní pohyby, například doložené platby za opce mimo výpis.

Při opravě srážky porovnej dvě varianty, které se liší jen touto opravou. Pokud přibyly i další obchody,
vytvoř řadu „Původní“ → „Opravená srážka“ → „Doplněné obchody“. Poslední varianta dědí opravenou srážku.
V plném výstupu `spocitej --json` bez `--souhrn` najdi pro osobu s ID `ja` položky `varianty[].osoby.ja`.
V každém kroku porovnej `tokBrokera`, `zapocet`, `danPoBonusu` a `tokPoOdvodech`.

**Zápočet čti přímo z pole `zapocet` před opravou a po ní.** Z rozdílu celokorunových daní ho kvůli
zaokrouhlení nezjistíš. Zlomek `citatel` / `jmenovatel` zachovej přesně i při odečítání.
Například `{"citatel":847,"jmenovatel":8}` znamená 105,875 Kč. Pokud v odpovědi nebo v plánu
částku zaokrouhlíš, označ ji jako přibližnou. Přesný dopad na daň uveď zvlášť.

Při otevřeném výkladu může původní stav chybět v průzkumu výplat. Místo `--pruzkum` vyber oba stavy jménem.

```bash
./alenka vyklady PLÁN.md --varianta "Před" --varianta "Po" --subjekt ja --ucel tok --obe-korekce --striktni --json
```

V poli `vetve` spáruj „Před“ a „Po“ podle stejného `id` výkladu a režimu `korekce`. Údaje osoby najdeš
v `doklady[doklad].varianty[sloupec].osoby.ja`. Uvádíš-li přesné částky, vyčísli je i pro případnou výjimku.
Shoda vítězů průzkumu o dopadu opravy nevypovídá.

## Když je otevřené seskupení opcí

Ověř, že zbývá posoudit [jen seskupení](rozhovor.md#zaměstnání-domácnost-a-investice).
Zeptej se, proti čemu a o kolik víc má osobě zbýt a které firmy máš do celkové výplaty všem zahrnout.
Ujisti se, že uživatel chce skutečně minimalizovat tuto výplatu. Může mu jít třeba o náklady včetně mezd.

Pro [cíl výplaty](../../../doc/propojene-scenare.md#změní-výklad-výběr-firmy) ulož obě skupiny a pohyby
u stejné osoby. V průzkumu vypiš názvy kandidátů a ID firem. Změnu soukromých investic proveď předem
ve společném základu. Zachovej původní řádky i ID. Pro obě hypotézy použij
`./alenka vyklady PLÁN.md --pruzkum NÁZEV --subjekt ja --ucel tok --obe-korekce --striktni --json`.

1. Začni odpovědí, zda se výběr změní. V `zavery` ověř každý režim korekcí zvlášť. Odklad rozhodnutí
   o seskupení pro tento plán doporuč jen při stejném `jedinySpolecny` ve všech požadovaných režimech.
   Podmínkou je úplný výsledek, potvrzené podklady a vyloučení dalších možností, které by změnily pořadí.
2. Uveď, pro který rok, firmy, základ, cíl, hypotézy a režimy závěr platí. V `doklady[].rozhodnuti`
   zkontroluj `vitezove`, přírůstky, hrubé výplaty a důvody. Při remíze vypiš průnik i rozdíly.
   Když je průnik prázdný, uveď vítěze po větvích. Odliš nesplnitelný cíl od nedoložených příjmů a plateb.
3. Zmiň hranice z `pouziteVyklady`. Když by rozhodlo třeba jiné osvobození, přiřazení k akciím
   nebo stejný druh s jinými příjmy, vyžádej posouzení. Závěr o volbě výplaty nerozhoduje o přiznání.
4. Ulož [snímek](../../../doc/podklady.md#snímek-porovnání-výkladů) před volbou. Při návratu změň
   jen vyžádaný údaj. Porovnej výsledek `spocitej` se zvolenou větví a ověř původní snímek přes `snimek porovnej`.

## Od plánu k odpovědi

Pro dvě firmy se mzdami ověř nabídku let a použij náhled `./alenka zaloz --sablona spolecnik --rok 2026 --json`.
Přizpůsob [propojený plán](../../../doc/propojene-scenare.md#ze-které-firmy-vyplatit-zisk) skutečnému počtu firem.
Pro samotné podíly stačí osoba, firmy s účastmi, starší zisky a výplaty. Nevyžaduj kvůli šabloně mzdy
ani účetní výsledek. Při změně jedné firmy zachovej druhou i původní variantu.

| Co kontroluješ | Příklad pro ID `ja` a `prvni` |
| --- | --- |
| Přijaté podíly po srážkách | `./alenka spocitej PLÁN.md --subjekt ja --ucel vyplaty --striktni --json` |
| Kolik osobě zbude za celý rok včetně mezd | `./alenka spocitej PLÁN.md --subjekt ja --ucel tok --striktni --json` |
| Výsledek firmy po dani | `./alenka spocitej PLÁN.md --subjekt prvni --ucel vysledek --striktni --json` |

Čti [výsledky podle ID](../../../doc/vystup.md#výsledky-propojeného-plánu). Ukaž, kolik dostane člověk,
kolik firma rozdělí všem a kolik z toho připadne ostatním hrubého. Při změně mzdy doplň náklad firmy
a podle dostupných podkladů i změnu její daně. Rozliš letošní výsledek po dani, zbývající starší zisk a hotovost.

U cílové částky ukaž i rozdíl proti cíli. Když v obou možnostech zbude stejně, může rozhodovat třeba to, ve které
firmě si chce společník ponechat rezervu. Nižší výplata ostatním sama o sobě nepředstavuje daňovou úsporu.
Při [průzkumu možností](vypocty.md#propojený-roční-plán) porovnávej nabídky při stejném cíli a omezeních.
Nejvyšší osobní příjem může jen znamenat, že firmy vydaly víc peněz.
Pořadí platí jen mezi spočítanými srovnatelnými variantami.
