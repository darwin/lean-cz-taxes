# [backlog_czviews] CzViews – plán implementace

[Backlog](../BACKLOG.md#výklad-opcí-a-futures) · [Hranice knihoven](../adrs/0025-2026-12-20-czviews.md)
· [Rešerše derivátů](backlog_dpfo_derivaty_vyklady.md) · [Otázka 17](../doc/otazky.md#17-deriváty-v--10)

**Návrh k posouzení, 20. 12. 2026.** Názvy nových polí, modulů a příkazů v tomto plánu jsou pracovní.
Dnešní program umí [jeden posouzený roční úhrn](../doc/vstup/ostatni.md#deriváty).

## Co má uživatel zjistit

> Mám stejné obchody a dva možné výklady. Kolik mě každý bude stát? Změní se tím, ze které firmy si mám
> vyplatit zisk? Co přesně ještě potřebuji doložit?

Zachovat jednu sadu skutečností. Pro každý výklad ukázat, jak zařadil jednotlivé položky, jak se změnily
výsledky a která rozhodnutí zůstala stejná. Vysvětlit zvlášť vliv [korekcí](../CzFixes/README.md).
Když chybí podklad, ukázat konkrétní obchod a otázku, která výpočet zastavila.

| Etapa | Co půjde na konci předvést | Závisí na |
| --- | --- | --- |
| [A. Roční výpočet](#a-roční-výpočet) | Nad dvěma dílčími úhrny porovnat dva předpoklady o seskupení a oba režimy korekcí. | Dnešní roční model |
| [B. Doklad a návrat](#b-doklad-a-návrat) | Od rozdílu v dani dojít k položce a výkladu, uložit snímek a zopakovat porovnání. | A |
| [C. Rozhodnutí společníka](#c-rozhodnutí-společníka) | Vyhodnotit stejný cíl ve všech uvažovaných výkladech nad propojeným plánem. | A a B |
| [D. Jednotlivé obchody](#d-jednotlivé-obchody) | Odvodit dílčí úhrny z místního výpisu u podložených případů. Ostatní oddělit s důvodem. | A a B, podklady pro konkrétní plnění |
| [E. Více období a akcie](#e-více-období-a-akcie) | Porovnat dopad uzavření pozice v jiném roce nebo vypořádání akciemi. | D, zvláštní podklady pro každou větev |

**Doporučená první dodávka je A a B.** Obě varianty seskupení v ní slouží ke zkoumání dopadu předpokladu.
Uživatel ještě dodává dvě vymezené skupiny se zdanitelnými příjmy a přiřazenými výdaji.
Zda je konkrétní obchod zdanitelný, kdy a s čím se smí sloučit, zůstává předmětem rešerše.
Etapu D lze připravovat souběžně s C. Každou její část lze zpřístupnit samostatně podle dostupných podkladů.

## A. Roční výpočet

### A1. Zachytit dnešní chování

Začít regresními testy v [test_cli.py](../tests/test_cli.py) a [test_broker.py](../tests/test_broker.py).
Pokrýt roky 2025, 2026 a 2027, včetně odhadu tam, kde ho současný model vyžaduje.
Pro první porovnání použít jednotlivce v roce 2026, částky v Kč na haléře a právě dvě neprázdné skupiny
bez společných obchodů. U obou uživatel potvrdil rok, posouzení osvobození i přiřazení výdajů.
Otevřené je pouze seskupení.

| Syntetická skupina | Příjmy | Výdaje | Rozdíl |
| --- | ---: | ---: | ---: |
| A | 120 000 | 20 000 | +100 000 |
| B | 60 000 | 100 000 | −40 000 |
| Celkem | 180 000 | 120 000 | +60 000 |

Při společném posouzení očekáváme příspěvek do dílčího základu 60 000 Kč. Při odděleném posouzení
100 000 Kč a 40 000 Kč neuplatněných výdajů. Hrubé příjmy z derivátů pro další testy činí v obou případech
180 000 Kč. Pokud všechny částky odpovídají skutečným platbám letos, pak z obou skupin přišlo po odečtení
výdajů 60 000 Kč před českou daní v obou výkladech.

Pro ověření souběhu s korekcemi přidat `zamestnani = 589000`, `kapital.ostatni = 100000` a jednu položku
`zapocetZahranicniDane` se státem A, obecným základem, příjmem 100 000 Kč, daní 15 000 Kč a smluvní sazbou
15 %. Ostatní volby ponechat na výchozích hodnotách. Porovnávat `danPoBonusu`. Roční mzda stačí pro tuto otázku.

| Předpoklad | `zadne` | `formulare` | Vliv korekce |
| --- | ---: | ---: | ---: |
| Společně | 66 510 Kč | 66 512 Kč | +2 Kč |
| Odděleně, očekávání pro nový model | 72 510 Kč | 72 516 Kč | +6 Kč |
| Rozdíl mezi výklady | +6 000 Kč | +6 004 Kč | +4 Kč |

První řádek jsme ověřili v revizi `13cd34e` přes `dpfo --data` s dnešním úhrnem 180 000 a 120 000 Kč.
U druhého řádku jsme ověřili pouze kontrolní výpočet se samotnou skupinou A. Ve společném zadání obou
skupin musí nový model zachovat i hrubé příjmy B, přestože její samostatný příspěvek k základu je nulový.
Očekávaný rozdíl 4 Kč mezi dopady výkladů prověří, že se koeficient zápočtu přepočítá pro každou větev.
Částky slouží jako interní regrese. Vnější ověření vyžaduje [vlastní doklad](../doc/overeni.md#formát-záznamu).

### A2. Zobecnit výpočet za více druhů v CzLaw

1. V [Model.lean](../CzLaw/Zdp/Dpfo/Model.lean) zachovat `DerivativeIncome` jako úhrn jednoho druhu.
   Interní `Other.derivatives` převést na seznam těchto úhrnů. Dosavadní vstup se převede na jednoprvkový seznam,
   vynechaný na prázdný. V [Input.lean](../CzTax/Input.lean) zachovat rozdíl mezi chybějícím polem a potvrzenou nulou.
2. V `partial10` sečíst příspěvky jednotlivých druhů přes `DerivativeIncome.gain`. V `otherTaxableIncome` použít
   součet jejich příjmů před výdaji. Do [řádků](../CzTax/Rows.lean) přenést i součet neuplatněných výdajů
   po druzích. Zachovat stávající výstup pro jeden úhrn. Sloučení nesmí ztratit informaci o původních částkách.
3. Upravit důkazy včetně `derivative_contribution`, [citace](../CzLaw/Zdp/Dpfo/Quotes.lean) a podmínky
   `derivatives.scope`. Doložit pravidlo pro příspěvek jednoho druhu a výslovně vyznačit předpoklad rozdělení.
   Prověřit závislé věty o zaměstnanci, hranicích, zálohách a paušálním režimu.
4. Prokázat shodu pro prázdný a jednoprvkový seznam. Na nezměněných scénářích ověřit daň, povinnost
   podat přiznání, paušální režim, zálohy i doklad. Zvlášť testovat velký obrat se ztrátou, 0,01 Kč
   na obě strany nuly a souběh se ztrátou z akcií či kryptoaktiv. Změnu typu pole v rozhraní Leanu
   popsat v návodu s příkladem převodu `d` na `[d]`. Význam dosavadního JSON a Markdownu zůstává stejný.

### A3. Přidat CzViews a první dva výklady

Do [lakefile.toml](../lakefile.toml) přidat knihovnu a cíl `CzViews`, kořen `CzViews.lean` a stručné README.
Založit `CzViews/Basic.lean`, `CzViews/Zdp/Dpfo/Derivatives.lean` a důkazy v témže tématu.
Ověřit samostatné sestavení všech knihoven. Kontrolovat i nepřímé importy podle
[ADR 0025](../adrs/0025-2026-12-20-czviews.md). Do [kontroly Markdownu](../tools/check_markdown.py)
a [otisku modelu](../tools/snapshots.py) zahrnout nový adresář a kořenový modul.

| Údaj v Leanu | Účel |
| --- | --- |
| `ViewSpec` | Stálé ID, otázka, název, revize, rozsah období, předpoklady, stav opory a odkazy na podklady. |
| `Facts` pro dané téma | Původní skupiny s ID, rokem a přesnými částkami. U pozdějších případů také události a vazby. |
| `check` | Rozliší použitelný výklad, chybějící údaje a případ mimo rozsah. Chybný vstup vrátí s cestou k poli. |
| `resolve` | Z ověřených faktů a zvolené alternativy vytvoří vstup pro `CzLaw` a rozpis přiřazení původních ID. |

Začít typovanou volbou `Grouping` se dvěma hodnotami. ID `derivatives.grouping.joint` a
`derivatives.grouping.separate` pojmenovávají hypotézy. Samy neříkají, jaké postavení mají opce či futures.
Výklad zvolit výslovně nebo porovnat obě možnosti. Význam ID neměnit. Věcně odlišné pravidlo dostane nové ID,
upřesnění popisu novou revizi. Vyřazené ID musí zůstat dohledatelné pro starý snímek.

Odkazy na pravidla vést přes deklarace v `CzLaw`. V [ExportQuotes.lean](../ExportQuotes.lean) rozšířit
kontrolu hranic o zákaz vlastních `law_rule` a zákonných citací v `CzViews`. Zdůvodnění volby může odkazovat
na otázku, stanovisko, judikaturu či příklad s datem ověření. U každého zdroje uvést, co skutečně podporuje.
Otestovat duplicitní ID, chybějící zdroj, použití mimo období a odkaz na neexistující deklaraci.

### A4. Dokázat, kdy má volba význam

Pro stejný rok, neměnné posouzení osvobození a stejné přiřazené výdaje označme výsledky skupin před
omezením ztráty jako `x` a `y`. V Leanu dokazovat nad přesnými částkami, před ročním zaokrouhlením.

| Vlastnost | Co má věta zaručit |
| --- | --- |
| Zachování vstupu | Každé ID patří právě do jedné výsledné skupiny. Součet příjmů a součet výdajů zůstanou stejné. Záměna A a B nezmění výsledek. |
| Pořadí | `max (x + y) 0 ≤ max x 0 + max y 0`. |
| Shoda | Rovnost platí právě tehdy, když oba výsledky jsou nezáporné nebo oba nekladné. Nula patří do obou případů. |
| Velikost rozdílu | Je-li jeden výsledek kladný a druhý záporný, je rozdíl roven menší z obou absolutních hodnot. |
| Vazba na model | Věty platí o výstupu `resolve` dosazeném do `partial10` při stejných ostatních položkách. Pouhá věta o pomocném výrazu nestačí. |

Věty o součtu za druh patří do `CzLaw`, porovnání dvou způsobů přiřazení do `CzViews`.
Pořadí dílčích základů samo nezaručuje stejný rozdíl na dani ani stejnou volbu výplaty.
Tyto závěry testovat nad celým výpočtem. Případnou obecnou větu pro korekce dokázat zvlášť.

### A5. Zapojit roční variantu a příkaz k porovnání

Návrh zápisu pro příklad A1. Skupiny jsou pojmenované vstupy. Písmena A a B neoznačují druh instrumentu.

```text
verze 1
rok 2026
varianta "Stejné obchody"
    zamestnani = 589 000 Kč
    kapital.ostatni = 100 000 Kč
    zapocetZahranicniDane:
        - stat = "A"
          zaklad = obecny
          prijem = 100 000 Kč
          dan = 15 000 Kč
          sazbaSmlouvy = 15
    ostatni.skupinyDerivatu.a.prijmy = 120 000 Kč
    ostatni.skupinyDerivatu.a.vydaje = 20 000 Kč
    ostatni.skupinyDerivatu.b.prijmy = 60 000 Kč
    ostatni.skupinyDerivatu.b.vydaje = 100 000 Kč
```

- **Vstup.** Přidat volitelnou mapu `ostatni.skupinyDerivatu` a výběr `volbaVykladu.seskupeni` u poplatníka.
  Prozatím povolit dvojici různých ID. Po dědění odmítnout souběh s `ostatni.derivaty`, výběr bez skupin,
  neznámé ID, záporné nebo chybějící částky a přesnost nad haléře. Doložená nula je platná.
  Propojený plán přidat v C, řadu let v E. Spolupráci manželů s novým vstupem zatím odmítnout výslovně.
- **Výpočet.** Po `expandBase` a načtení podkladů v [Variants.lean](../CzTax/Variants.lean) sestavit fakta.
  Pro každou větev vložit výsledek `resolve` před `prepareForms` i kontroly zahraničních příjmů.
  Řízení větví soustředit do `CzTax/Views.lean`. Zaregistrovat vstup v [Main.lean](../Main.lean).
  Použít stávající [Assessment](../CzTax/Assessment.lean). Vždy začínat původními částkami.
  Zachovat neodvozený vstup pro další dědění. Překladač v Pythonu se stará o zápis a původ hodnot.
- **Porovnání.** Navržený podpříkaz `vyklady` má přijímat cestu k plánu, výběr variant a volby
  `--ucel`, `--strict` a `--json`. Pro každou vybranou variantu spočítá obě možnosti i při uložené volbě.
  Tu ve výsledku zvýrazní. Nový přepínač `--obe-korekce` přidá druhý režim korekcí k režimu zvolenému
  v dokumentu. Bez něj se použije pouze režim dokumentu. Porovnání zdrojový plán nepřepisuje.
  Výčet alternativ i výpočet větví provede Lean. [Rozhraní](../tools/scenario_cli.py) jen předá požadavek.
- **Jedna volba.** `run` a `diff` nad skupinami vyžadují např.
  `volbaVykladu.seskupeni = "derivatives.grouping.joint" zdroj "Předpoklad pro porovnání"`.
  Bez volby nabídnout `vyklady`. Uložená volba je podmínkou výsledku. Původ volby udržet u podkladů.
  V odvozené variantě se volba dědí. Po změně částek znovu posoudit její použitelnost. Volba zůstává
  omezená na rok a osobu. Dosavadní `ostatni.derivaty` žádnou novou volbu nevyžadují.
- **Kompatibilita.** Podle [ADR 0017](../adrs/0017-2026-12-15-verze-scenaru.md) stačí přidat volitelná pole
  do [katalogu v1](../doc/gramatika/katalog-v1.json), dokumentace a ověřených příkladů.
  [EBNF](../doc/gramatika/v1.ebnf) již umí pojmenovaná pole. Měnit ji jen při změně syntaxe.

**Hotovo pro A**, když přímo z uvedeného příkladu získáme čtyři výsledky A1 a ke každému dohledáme
rozdělení příjmů i výdajů. Ověřit shodu samostatného běhu s odpovídající větví porovnání, také po
`odeber`, po změně jedné částky v potomkovi a při změně pořadí vyhodnocování.

## B. Doklad a návrat

### B1. Udržet dohledatelný výsledek

V [Data.lean](../CzTax/Data.lean) a [receipt.py](../tools/receipt.py) zachovat význam dnešních
`pravidla`, `vyklady` a `korekce`. Rozšířit sběr poznámek `-- MODEL:` o `CzViews`. Do každého dokladu
zařadit pouze použité předpoklady. Dnešní `derivatives.scope` popisuje ruční úhrn jednoho druhu.
Pro alternativy předat použitá ID přímo z Leanu. Výběr podle společné předpony `derivatives`
by připojil i opačný výklad.

Nová část `pouziteVyklady` u výsledku propojí ID a revizi s důvodem volby, rozsahem, zdroji, vstupními
ID a výslednými skupinami. Odkazy do CSV nebo Markdownu uchovat u příslušné varianty.
Rozlišit, co je předpoklad, co doložil uživatel a co skutečně ověřil program.
Důkaz smí výstup zobrazit jen s jeho předpoklady a rozsahem. Obecnou evidenci důkazů řeší
[samostatné zadání](backlog_doklad_vety.md).

Porovnání má vlastní seznam větví. Klíčem je rok, původní varianta, subjekt, seřazené dvojice otázka a ID
výkladu s revizí a režim korekcí. Každá větev nese stav a odkaz na doklad nebo důvod, proč chybí.
Porovnávat vždy při změně jedné osy. Rozdíl mezi výplatami počítat proti základu ve stejném výkladu
a režimu korekcí. Při změně více os vypsat změny a zabránit připsání celého rozdílu jediné z nich.

### B2. Ošetřit neúplnost, snímky a výstupy

| Situace | Požadované chování |
| --- | --- |
| Chybí skutečnost | `pending` ukáže přesné pole a původ. `?` nenahradit nulou. Nezávislé větve lze ukázat s omezením. |
| Chybí jen volba | `pending` odliší otevřenou otázku od chybějící částky. `vyklady` spočítá alternativy. `check` pro jediný výsledek vyžádá volbu. |
| Větev je mimo rozsah | Uvést proč. Například chybí podpora daného roku. Nezaměnit za nulový dopad ani za důkaz shody. |
| Odhad nebo neověřená korekce | Zachovat varování i u souhrnu. Závěr označit jako podmíněný. |
| Výběr je neúplný | `--ready` nesmí skrytě zúžit množinu porovnávaných výkladů. Při chybějící požadované větvi `--strict` pro porovnání selže. |

- Navázat na [kontrolu podle účelu](../adrs/0013-2026-12-12-uplnost-vstupu.md). Pro `tok` vyžadovat
  skutečné pohyby. Z příspěvku do základu je neodvozovat. Výsledek `dan` může být dostupný i bez nich.
- V [snapshots.py](../tools/snapshots.py) přidat schéma pro porovnání. Uložit fakta, výběr, úplný seznam
  hodnocených větví, podklady, revize a výsledky. Při `compare` oddělit změnu faktů, výkladu, korekce
  a verze programu. Při neznámém historickém ID zachovat původní doklad, přepočet označit jako nedostupný.
  Ověřit čtení starých snímků i přepočet bez zdrojových souborů.
- Z téhož dokladu sestavit text, JSON a zprávu v Markdownu i HTML. Zobrazit souhrn před detaily.
  [EPO](../tools/epo_fields.py) nesmí z porovnání vybrat první větev. U pracovních hypotéz ponechat
  výslovnou mezeru v návodu a odmítnout automatický přenos sporných částek do XML.

**Hotovo pro B**, když změna samotného výkladu ve snímku zůstane vidět i při stejné dani.
Při změně řádku bude patrný původ před změnou i po ní. Ověřit, že totéž vidí uživatel ve zprávě.

## C. Rozhodnutí společníka

### C1. Propojit osobu s firmami

Povolit stejná pole u `osoba`. Začít s jedním investorem a více firmami. V
[Linked/People.lean](../CzTax/Linked/People.lean) použít společný převod z A5 a zahrnout volbu i původní
skupiny do klíče pro sdílení dokladů. Stejná daň sama ke sdílení nestačí. Při opravě soukromé investice
přepočítat navazující částky, současně ověřit, že se při stejných mzdách nezměnily firemní náklady.

Ve [výsledku plánu](../CzTax/Linked.lean) zachovat ID subjektů a vazby na předchozí varianty.
Rozšířit [kontroly a průzkumy](../tools/linked.py) o rozměr výkladu. Průzkum smí optimalizovat výplatu
uvnitř pevného výkladu. Volbu právního předpokladu vyřadit z optimalizovaných veličin.
Před výpočtem určit počet kombinací. Při překročení limitu průzkumu ukázat počty a vyžádat zúžení výběru.

### C2. Vyhodnotit cíl napříč výklady

Použít čtyři opravené varianty [zkoušky 23](../tests/zkousky/behy/2026-12-20-investor/23/plan.md)
v nové syntetické kopii. Nahradit roční úhrn skupinami A a B z A1. Pro tuto zkoušku doložit skutečné
`dalsiTok.prijato = 180000` a `dalsiTok.zaplaceno = 120000`. Výpis dividend, akcií a poplatků zachovat.

1. Pro každý výklad a režim korekcí určit osobní tok bez výplaty. U zbylých variant počítat rozdíl
   proti tomuto základu. Dnešní společný úhrn dává v obou režimech postupně 798 890, 975 050,
   1 053 890 a 1 053 890 Kč. Ověřeno na `13cd34e` s pořadím bez výplaty, mzda A, výplata B, výplata C.
2. Mezi variantami s přírůstkem alespoň 250 000 Kč minimalizovat součet hrubých výplat staršího zisku
   všem společníkům. Uchovat množinu všech vítězů každé větve. Očekáváme, že B i C splní cíl a C rozdělí
   o 300 000 Kč méně. Toto očekávání teprve ověřit pro oddělené posouzení.
3. Pro každou korekci zvlášť porovnat množiny vítězů. Jediného společného vítěze bez výhrad uvést jen
   při shodě všech jednoprvkových množin. Při remíze ukázat společné možnosti i rozdíly. Při prázdném
   průniku vypsat vítěze po větvích. Zvlášť označit větev, kde cíl nesplní nikdo.
4. Odlišit shodu částek, shodu pořadí a shodu nejlepší volby. Uvést, pro které výklady, období, podklady
   a cíl závěr platí. Neúplný výpočet nedovoluje vyhlásit vítěze přes všechny požadované větve.

**Hotovo pro C**, když vedle příkladu s C projdou i případy se změnou vítěze, remízou, přesnou hranicí
cíle, nesplnitelným cílem a chybějícím tokem. Kontrolovat i změnu pořadí variant. Pro konečný neprázdný
výběr v Leanu dokázat, že společný vítěz splňuje cíl a je optimální v každé zahrnuté větvi. Důkaz o výběru
se vztahuje na dodanou množinu možností. Výčet podporovaných výkladů uvést vždy.

## D. Jednotlivé obchody

Při přechodu od hypotéz k pojmenovanému výkladu skutečného obchodu vyplnit pro každý případ
[podklady k výkladu](backlog_dpfo_derivaty_vyklady.md#podklady-a-příklady-které-odliší-výklady).
Doložit skutkový stav, zdroj, jeho stáří a dosah, případné námitky, platnost pro jednotlivá období
a příklad, na kterém se alternativy liší. Samostatně vyhodnotit každý rok 2025–2027 i změny během roku.
Bez opory ponechat pouze označený modelový pokus. Potvrzení uživatele zaznamenat odděleně od síly zdroje.

### D1. Rekonstruovat kontrakt

- Rozšířit [výpis](../CzTax/Broker.lean) a [čtečku CSV](../tools/scenario_csv.py) o události derivátů.
  Každý řádek nese ID události a kontraktu, druh instrumentu a plnění, datum obchodu a platby, množství,
  měnu, částku, směr platby, kurz a jeho jednotky. Poplatky a případné akcie propojit samostatnými ID.
  Znovu použít kontrolu kurzů a práci s haléři. Zachovat soubor, řádek a sloupec u zdrojových polí.
- Začít uzavřenou opcí v témže roce bez převodu akcií. Ověřit nákup a prodej, vypsání a odkup, případně
  doloženou expiraci. Rozpoznat chybějící otevření nebo uzavření pozice, nesouhlas množství, dvojí uzavření,
  duplicitu poplatku, pozdější opravu jediné události a neúplné počáteční pozice.
- Částečné uzavření, kombinované strategie a chybějící přiřazení nejdřív vracet s ID a důvodem.
  U futures odlišit denní vyrovnání, konečné vypořádání a zajištění. Odmítnout duplicitní součet vyrovnání
  a výsledku za celou pozici. Samotné znaménko částky ani název sloupce neurčuje daňové zařazení.

### D2. Odvodit skupiny a tok

Přiřazovat podle druhu plnění a zvoleného výkladu. Samotné rozdělení na opce a futures nestačí.
Pro každou větev nejprve určit druh, rok a vztah k souvisejícím příjmům, poté posoudit osvobození
a sestavit vstupy pro A. Zahrnout test prodeje proti expiraci, hranici uvažovaného osvobození a souběh
s kryptoaktivy podle [rešerše](backlog_dpfo_derivaty_vyklady.md#co-z-toho-plyne-pro-návrh).
Pokud výklad spojuje deriváty s dalšími příjmy, zobecnit příslušnou skupinu v `CzLaw` a omezit předpoklady
vět o nezávislosti. Do té doby takový případ vrátit jako nepodporovaný.

Při použití kontraktů vyloučit souběžné ruční úhrny a skupiny za stejné obchody. Dodržet
[pravidla toku u brokera](../adrs/0024-2026-12-20-tok-brokera.md). Při přechodu z ručních podkladů
upozornit na potřebu odebrat tyto platby z `dalsiTok`. Bez potvrzení skutečných pohybů ponechat tok otevřený.
Pro stejná fakta musí být pohyby před českou daní shodné ve všech výkladech.

**Hotovo pro D**, když podporovaný výpis a odpovídající ručně posouzené částky dávají stejný výsledek
a každý příjem i výdaj lze vysledovat k události. U nepokrytého kontraktu má uživatel dostat dílčí
výsledek s výčtem vynechaných položek. Úplný součet musí zůstat neurčený.

## E. Více období a akcie

| Samostatná dodávka | Nutné rozlišení | Zkouška před zapojením do porovnání |
| --- | --- | --- |
| E1. Přelom let | Příjem při inkasu nebo uzavření pozice. Výdaj v roce úhrady nebo přiřazený k roku prémie. | Prémie 80 000 Kč v prosinci 2025, odkup za 30 000 Kč v lednu 2026. V každé větvi zachovat pohyby +80 000 a −30 000 Kč. Ukázat oba roky a případný dopad na již uzavřený rok. |
| E2. Vypořádání akciemi | Koupený i vypsaný call a put, uplatnění a přiřazení. | U vypsaného putu s prémií 10 000 Kč a nákupem za 200 000 Kč odlišit samostatnou prémii od hypotézy ceny 190 000 Kč. Přidat prodej před i po časovém testu a krytý call. |

V [řadách let](../tools/years.py) a [propojených letech](../tools/linked_years.py) přenášet jen doložený
stav otevřených kontraktů s ID. Roční úhrny, volby omezené na období ani ztrátu automaticky nepřenášet.
Při pozdějším uzavření odvodit nový přepočet dotčených let při zachování původního snímku.
Když chybí historie nebo původní zdanění prémie, vyžádat je. Do vyřešení vazby zachovat dnešní ochranu
prodejů akcií před nejasnou vazbou na opce.

**Hotovo pro E**, když se jedna prémie v každé větvi použije právě jednou a přiřazená akcie zachová
svou identitu až do prodeje. Dokázat zachování částek při rozdělení do období, testovat rozdílné měny
a kurzy. Výsledek porovnání má uvést dopady zvlášť za každý rok i za celé zadané období.

## Pořadí práce a ověření

Každý krok níže lze dokončit a ověřit samostatně. V prvním průchodu postupovat po řádcích 1 až 5.
Každý commit má ponechat projekt sestavitelný a zachovat dosavadní scénáře.

| Pořadí | Změna | Rozhodující kontrola |
| --- | --- | --- |
| 1 | A1. Zachytit dnešní kontrolní vstupy a výsledky. | Dnešní model projde beze změny. Očekávání pro dva druhy zatím nelze vydávat za ověřený výstup. |
| 2 | A2. Zobecnit výpočet a převést dnešní vstup. | `lake build CzLaw`, dnešní testy DPFO, včetně nul, hranic a důkazů. |
| 3 | A3–A4. Přidat knihovnu, registr, dva převody a věty. | `lake build CzViews`, kontrola importů, citací a příkladů v Leanu. |
| 4 | A5. Zapojit roční vstup, porovnání a minimální doklad. | Čtyři buňky A1 přes CLI, shoda s jednotlivými běhy, odmítnutí dvojího zadání a ochrana EPO. |
| 5 | B. Dokončit výstupy, snímky a návod. | Zopakovat uložené porovnání bez původních souborů. Změnit jednu položku a vysvětlit všechny rozdíly. |
| 6 | C. Přidat osoby, firmy a rozhodnutí přes všechny větve. | Nový syntetický rozhovor po vzoru 23. Při druhé návštěvě změnit jen volbu a zachovat původní porovnání. |
| 7 | D1, D2, E1 a E2 dodávat jednotlivě. | U každého nového plnění ověřit doložený případ, větev s chybějícím podkladem a odmítnutí dvojího použití. |

- Regrese soustředit do `tests/test_views.py`, přidat do [indexu testů](../tests/README.md) a
  [justfile](../justfile). Využít existující kontroly gramatiky, brokera, propojených plánů, EPO a snímků.
  Uvádět výslovně, co kontroluje obecná věta, co syntetický příklad a co nezávislý zdroj.
- S rozhraním vydat spustitelný syntetický příklad, [hranice](../doc/hranice-modelu.md), popis dokladu
  a pokyny pro [agenta](../skills/cz-taxes/SKILL.md). Agent má nejprve sdělit, zda sporný bod mění
  rozhodnutí. Když je cíl splněn ve všech větvích, může uživatel volbu pro plánování odložit.
  Záznam [zkoušky](../tests/zkousky/README.md) uchovat s verzí agenta, modelem a nastavením úsilí.
- Po změně rozhraní spustit `just check-docs`, po úpravě HTML `just check-report`, na konci každé dodávky
  `just check`. Ověřovat pouze syntetické vstupy. Podklady pro nezávislé srovnání ukládat podle
  [ADR 0022](../adrs/0022-2026-12-19-testy-a-overeni.md).
