# [backlog_czviews] CzViews – plán implementace

[Backlog](../BACKLOG.md#výklad-opcí-a-futures) · [Hranice knihoven](../adrs/0025-2026-12-20-czviews.md)
· [Rešerše derivátů](backlog_dpfo_derivaty_vyklady.md) · [Otázka 17](../doc/otazky.md#17-deriváty-v--10)

**Schváleno 20. 12. 2026. Etapy A až C jsou implementované.** Vedle [posouzeného úhrnu](../doc/vstup/ostatni.md#deriváty)
funguje [porovnání dvou skupin](../examples/scenare/vyklady.md) a [návrat ke snímku](../doc/podklady.md#snímek-porovnání-výkladů).
Výsledky a omezení ověřují [regrese](../tests/test_views.py) a [Lean](../tests/Views.lean).
[Rozhodnutí společníka](../doc/propojene-scenare.md#změní-výklad-výběr-firmy) ověřuje i [zkouška 24](../tests/zkousky/behy/2026-12-20-vyklady/README.md).
Níže zachováváme výchozí zadání a kritéria ověření.

Plán a ADR v revizi `717ee55` posoudil Claude Code 2.1.353 (Opus 5.5, `claude-opus-5-5`, úsilí `max`).
Připomínky jsme ověřili proti kódu, uloženým dokladům a syntetickým výpočtům.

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

**První dodávka zahrnuje A a B.** Obě varianty seskupení v ní slouží ke zkoumání dopadu předpokladu.
Uživatel ještě dodává dvě vymezené skupiny se zdanitelnými příjmy a přiřazenými výdaji.
Zda je konkrétní obchod zdanitelný, kdy a s čím se smí sloučit, zůstává předmětem rešerše.
Etapu D lze připravovat souběžně s C. Každou její část lze zpřístupnit samostatně podle dostupných podkladů.

## A. Roční výpočet

### A1. Zachytit dnešní chování

Začít regresními testy v [test_cli.py](../tests/test_cli.py) a [test_broker.py](../tests/test_broker.py).
Pokrýt samostatně zavedené roky 2025, 2026 a 2027 a
[odhad roku 2028](../doc/vstup/roky.md#rok-bez-vyhlášených-parametrů).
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
15 %. Pro `danPoBonusu` zvolit `--ucel dan`. Výchozí `auto` bez toku kontroluje odvody. Pro ně roční mzda
bez měsíčního pojistného nestačí. Ostatní volby ponechat na výchozích hodnotách.

| Předpoklad | `zadne` | `formulare` | Vliv korekce v modelu |
| --- | ---: | ---: | ---: |
| Společně | 66 510 Kč | 66 512 Kč | +2 Kč |
| Odděleně, očekávání pro nový model | 72 510 Kč | 72 516 Kč | +6 Kč |
| Rozdíl mezi výklady | +6 000 Kč | +6 004 Kč | +4 Kč |

Na revizi `717ee55` jsme přes `dpfo --data` ověřili první řádek s dnešním úhrnem 180 000 a 120 000 Kč.
U druhého řádku jsme ověřili navazující výpočet daně na kontrolním vstupu s příjmy 180 000 Kč a již
omezenými výdaji 80 000 Kč (20 000 + 60 000). Tento vstup neumí ověřit rozdělení ani neuplatněné výdaje.
Nový model musí v obou větvích sám vyjít z původních 120 000 Kč výdajů a zachovat i hrubé příjmy B.
Očekávaný rozdíl 4 Kč mezi dopady výkladů prověří, že se koeficient zápočtu přepočítá pro každou větev.

**Rozsah ověření proti EPO.** Příznak `overeno` u korekce koeficientu se vztahuje k období a pravidlu.
[Uložené případy](../validation/formulare/dpfdp7-prilohy.json) zahrnují i řádek 325 s částkou 74 992,50 Kč.
V A1 vychází zápočet v modelu na 14 998,725 a 14 994,945 Kč. Tyto tisíciny ani výslednou daň v A1 jsme
ve formuláři neověřili. Při zveřejnění označit tabulku jako interní regresi modelu. Pro tvrzení o shodě
s EPO vyžadovat [vlastní záznam](../doc/overeni.md#formát-záznamu) včetně řádků 324–326, 58 a 71.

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
Do [přepočtu návrhů](../tools/Proposal.lean) zahrnout i závislosti přes `CzViews`. Otestovat, že změna
zákonné konstanty použité přes výklad projde až do výsledku a že zákaz importu platí i přes pomocný modul.

| Údaj v Leanu | Účel |
| --- | --- |
| `ViewSpec` | Stálé ID, otázka, název, revize, rozsah období, předpoklady, stav opory a odkazy na podklady. |
| `Facts` pro dané téma | Původní skupiny s ID, vymezením, rokem a přesnými částkami. U pozdějších případů také události a vazby. |
| `check` | Rozliší použitelný výklad, chybějící údaje a případ mimo rozsah. Chybný vstup vrátí s cestou k poli. |
| `resolve` | Z ověřených faktů a zvolené alternativy vytvoří vstup pro `CzLaw` a rozpis přiřazení původních ID. |

Začít typovanou volbou `Grouping` se dvěma hodnotami. ID `derivatives.grouping.joint` a
`derivatives.grouping.separate` pojmenovávají hypotézy. Samy neříkají, jaké postavení mají opce či futures.
Výklad zvolit výslovně nebo porovnat obě možnosti. Význam ID neměnit. Věcně odlišné pravidlo dostane nové ID,
upřesnění popisu novou revizi. ID ze stabilního zápisu musí zůstat čitelné podle ADR 0017 i po vyřazení.
U takového ID zobrazit varování a zachovat původní význam. Náhradu vyžádat výslovně.

Obě hypotézy přijímají libovolné uživatelem vymezené skupiny splňující podmínky A1. V `ViewSpec`, kontrole
i dokladu uvést, že v obou větvích považujeme stejné příjmy za zdanitelné a oddělené od ostatních druhů.
Pokud uživatel potřebuje přepočítat i osvobození nebo společný druh s dalšími příjmy, označit příslušnou
možnost jako nepokrytou až do D2. Samotná výše příjmu o použitelnosti osvobození nerozhoduje.

- Ponechat A z A1 a změnit B na 40 000 Kč příjmů a 10 000 Kč výdajů. Shoda 130 000 Kč platí při pevném
  posouzení zdanitelnosti. Kdyby B samostatně byla osvobozena, vyšlo by 100 000 Kč. Při příjmu skupiny
  do `otherIncomeExemptLimit` včetně upozornit na [otevřenou otázku](../doc/otazky.md#17-deriváty-v--10).
- Přidat k A1 `kryptoPrijmy = 200000` a `kryptoNaklady = 260000`. Vypsat i nepočítanou možnost společného
  druhu s kryptoaktivy. Stejnou výhradu uplatnit i pro ostatní podporované způsoby zadání kryptoaktiv.

Odkazy na pravidla vést přes deklarace v `CzLaw`. V [ExportQuotes.lean](../ExportQuotes.lean) rozšířit
kontrolu hranic o zákaz vlastních `law_rule` a zákonných citací v `CzViews`. Zdůvodnění volby může odkazovat
na otázku, stanovisko, judikaturu či příklad s datem ověření. U každého zdroje uvést, co skutečně podporuje.
Otestovat duplicitní ID, chybějící zdroj, použití mimo období a odkaz na neexistující deklaraci.

### A4. Dokázat, kdy má volba význam

Pro stejný rok, neměnné posouzení osvobození a stejné přiřazené výdaje označme výsledky skupin před
omezením ztráty jako `x` a `y`. V Leanu dokazovat nad přesnými částkami, před ročním zaokrouhlením.

| Vlastnost | Co má věta zaručit |
| --- | --- |
| Zachování vstupu | Každé ID patří právě do jedné výsledné skupiny. Součet příjmů a součet výdajů zůstanou stejné. Záměna A a B nezmění částky. |
| Pořadí | `max (x + y) 0 ≤ max x 0 + max y 0`. |
| Shoda | Rovnost platí právě tehdy, když oba výsledky jsou nezáporné nebo oba nekladné. Nula patří do obou případů. |
| Velikost rozdílu | Je-li jeden výsledek kladný a druhý záporný, je rozdíl roven menší z obou absolutních hodnot. |
| Vazba na model | Věty platí o výstupu `resolve` dosazeném do `partial10` při stejných ostatních položkách. Pouhá věta o pomocném výrazu nestačí. |

Věty o součtu za druh patří do `CzLaw`, porovnání dvou způsobů přiřazení do `CzViews`.
Pořadí dílčích základů samo nezaručuje stejný rozdíl na dani ani stejnou volbu výplaty.
Tyto závěry testovat nad celým výpočtem. Případné věty o souhře s korekcemi ověřit v `tests/Views.lean`
přes `lake env lean tests/Views.lean` v rámci `just check`.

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
    ostatni.skupinyDerivatu.a.vymezeni = "Obchody s podkladem X"
    ostatni.skupinyDerivatu.a.prijmy = 120 000 Kč
    ostatni.skupinyDerivatu.a.vydaje = 20 000 Kč
    ostatni.skupinyDerivatu.b.vymezeni = "Obchody s podkladem Y"
    ostatni.skupinyDerivatu.b.prijmy = 60 000 Kč
    ostatni.skupinyDerivatu.b.vydaje = 100 000 Kč
```

- **Vstup.** Přidat volitelnou mapu `ostatni.skupinyDerivatu` a výběr `volbaVykladu.seskupeni` u poplatníka.
  Vyžadovat dvě různá ID a u každého neprázdný popis `vymezeni`. Uživatel odpovídá za to, že se skupiny
  nepřekrývají. Z popisu ani z úhrnů to program neověří. Po dědění odmítnout souběh s `ostatni.derivaty`,
  výběr bez skupin, neznámé ID, záporné nebo chybějící částky a přesnost nad haléře. Doložená nula je platná.
- **Rozsah.** Nová pole v propojeném plánu včetně průzkumů odmítnout do C, v řadách let do E. V A a B
  porovnávat vždy jednoho poplatníka. U spolupráce manželů zatím odmítnout skupiny u obou osob, protože
  [roční kontrola](../tools/review.py) vyhodnocuje dvě osoby jako nesrovnatelné. Ověřit i přímý JSON,
  dědění a převzetí roční varianty ze snímku.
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
  Každé větvi přidělit vlastní režim. [`assessmentData`](../CzTax/Data.lean) i `review.annual` volat vždy
  nad jedním výkladem a jedním režimem se stejným pořadím vstupů a výsledků. Společný příznak `forms`
  by označil všechny výsledky jako `formulare`. Zkontrolovat označení i tam, kde korekce částku nezmění.
- **Jedna volba.** `run` a `diff` nad skupinami vyžadují např.
  `volbaVykladu.seskupeni = "derivatives.grouping.joint" zdroj "Předpoklad pro porovnání"`.
  Bez volby nabídnout `vyklady`. Uložená volba je podmínkou výsledku. Původ volby udržet u podkladů.
  V odvozené variantě se volba dědí. Po změně částek znovu posoudit její použitelnost. Volba zůstává
  omezená na rok a osobu. Dosavadní `ostatni.derivaty` žádnou novou volbu nevyžadují.
- **Kompatibilita.** Podle [ADR 0017](../adrs/0017-2026-12-15-verze-scenaru.md) stačí přidat volitelná pole
  do [katalogu v1](../doc/gramatika/katalog-v1.json), dokumentace a ověřených příkladů.
  [EBNF](../doc/gramatika/v1.ebnf) již umí pojmenovaná pole. Měnit ji jen při změně syntaxe.
  [Propojené vstupy](../CzTax/Linked/Inputs.lean) používají `variantKeys` i pro pole osoby a vyhrazená ID.
  Oddělit tyto tři seznamy tak, aby dál prošel starý scénář s `osoba volbaVykladu`. Rozšíření ročního
  vstupu nesmí samo povolit nová pole u osoby. Obě pole přidat do [`YEARLY`](../tools/years.py) i do
  `neprenasiSe` v katalogu. Ověřit i dědění původu v [překladači](../tools/scenarios.py). Volba, skupiny
  ani jejich zdroje se do dalšího roku nedědí.

**Hotovo pro A**, když `vyklady` s volbami `--ucel dan --strict --obe-korekce` nad příkladem vrátí čtyři
výsledky A1 včetně rozdělení příjmů i výdajů. Ověřit shodu samostatného běhu s větví porovnání, také po
`odeber`, po změně jedné částky v potomkovi a při změně pořadí vyhodnocování.

## B. Doklad a návrat

### B1. Udržet dohledatelný výsledek

V [Data.lean](../CzTax/Data.lean) a [receipt.py](../tools/receipt.py) zachovat význam dnešních
`pravidla`, `vyklady` a `korekce`. Rozšířit sběr poznámek `-- MODEL:` o `CzViews`. Do každého dokladu
zařadit pouze použité předpoklady. Už v A5 odvodit `Variant.hasDerivatives` i skupinu pravidel v
`Assessment.groups` z vyřešeného seznamu druhů. Kontrola samotného klíče `ostatni.derivaty` by skryla
řádky i citace. V obou větvích A1 ověřit citaci `DerivativeIncome.gain` a neuplatněné výdaje 0 a 40 000 Kč.
Poznámku `derivatives.scope` připojit jen k ručnímu úhrnu. Pro alternativy předat použitá ID přímo
z Leanu. Výběr podle společné předpony `derivatives` by připojil i opačný výklad.

Nová část `pouziteVyklady` u výsledku propojí ID a revizi s důvodem volby, rozsahem, zdroji, vstupními
ID, vymezením a výslednými skupinami. Odkazy do CSV nebo Markdownu uchovat u příslušné varianty.
Rozlišit, co je předpoklad, co doložil uživatel a co skutečně ověřil program.
Důkaz smí výstup zobrazit jen s jeho předpoklady a rozsahem. Obecnou evidenci důkazů řeší
[samostatné zadání](backlog_doklad_vety.md).

Porovnání má vlastní seznam větví. Pro párování mezi snímky použít rok, původní variantu, subjekt,
seřazené dvojice otázka a ID výkladu a režim korekcí. Revize je údaj větve. Změnu popisu tak `compare`
ukáže u téže větve. Každá větev nese stav a odkaz na doklad nebo důvod, proč chybí.
Porovnávat vždy při změně jedné osy. Rozdíl mezi výplatami počítat proti základu ve stejném výkladu
a režimu korekcí. Při změně více os vypsat změny a zabránit připsání celého rozdílu jediné z nich.

**Stejná daň, jiná ztráta.** V A1 vynechat kapitál i zápočet a u ztráty z roku 2024 zadat `zustatek`
i `uplatnit` 300 000 Kč. Při dani 57 510 Kč v obou větvích zbývá na další rok 240 000, resp. 200 000 Kč.
Podruhé místo staré ztráty zadat nulové příjmy ze živnosti a skutečné výdaje 300 000 Kč. Stejně se liší
nevyužitá letošní ztráta. Ověřeno na kontrolních vstupech z A1. Porovnat `unusedLoss` a
[`LossUse.nextYear`](../CzLaw/Zdp/Dpfo/Losses.lean) po letech vzniku i při shodě `castky.danPoBonusu`.
Popsat rozdíl v zůstatcích. Jak se projeví na budoucí dani, vyčíslíme až se vstupy dalších let.

### B2. Ošetřit neúplnost, snímky a výstupy

| Situace | Požadované chování |
| --- | --- |
| Chybí skutečnost | `pending` ukáže přesné pole a původ. Výslovný `?` zastaví celou dotčenou variantu podle ADR 0013. Ostatní lze ukázat s omezením. |
| Pole volby je vynechané | `pending` vypíše otevřenou otázku odděleně od `chybi`, aby ji výběr variant nevyřadil. `vyklady` spočítá alternativy. `check` pro jediný výsledek vyžádá volbu. |
| Větev je mimo rozsah | Uvést proč. Například chybí podpora daného roku. Nezaměnit za nulový dopad ani za důkaz shody. |
| Odhad nebo neověřená korekce | Zachovat varování i u souhrnu. Závěr označit jako podmíněný. |
| Výběr je neúplný | `--ready` nesmí skrytě zúžit množinu porovnávaných výkladů. Při chybějící požadované větvi `--strict` pro porovnání selže. |

- Navázat na [kontrolu podle účelu](../adrs/0013-2026-12-12-uplnost-vstupu.md). Pro `tok` vyžadovat
  skutečné pohyby. Z příspěvku do základu je neodvozovat. Výsledek `dan` může být dostupný i bez nich.
- V [snapshots.py](../tools/snapshots.py) přidat schéma pro porovnání. Uložit fakta, výběr, úplný seznam
  hodnocených větví, podklady, revize a výsledky. Při `compare` oddělit změnu faktů, výkladu, korekce
  a verze programu. Při neznámém historickém ID zachovat původní doklad, přepočet označit jako nedostupný.
  V oddílu „Použité výklady“ ukázat i změnu samotné revize, vymezení či uložené volby při stejných částkách.
  Ověřit čtení starých snímků i přepočet bez zdrojových souborů.
- Z téhož dokladu sestavit text, JSON a zprávu v Markdownu i HTML. Zobrazit souhrn před detaily.
- Už v A5 odmítnout porovnání jako vstup pro [EPO](../tools/epo_fields.py). I při výslovné volbě
  pracovní hypotézy ponechat v návodu mezeru u § 10 a všech navazujících částek včetně zápočtu, daně
  a salda. Shoda částek mezi hypotézami omezení neruší. Kontrola XML tyto řádky označí jako neověřené.
  Příznak pracovní hypotézy předat přímo z [Leanu](../CzTax/Epo.lean) v ročním i propojeném výpočtu.
  [Export](../tools/epo_transfer.py) odmítne vytvořit celé XML. Samotné `plan.gaps` dnes zápisu nebrání.
  Ověřit A1 přes Markdown i JSON, s výchozím XML i bez něj. Nevznikne výstup a případný původní soubor
  zůstane beze změny. Dosavadní posouzený úhrn si zachová dnešní chování.

**Hotovo pro B**, když změna samotného výkladu ve snímku zůstane vidět i při stejné dani.
Při změně řádku bude patrný původ před změnou i po ní. Ověřit, že totéž vidí uživatel ve zprávě.

## C. Rozhodnutí společníka

### C1. Propojit osobu s firmami

Povolit stejná pole u `osoba`. Začít s jedním investorem a více firmami. V
[Linked/People.lean](../CzTax/Linked/People.lean) použít společný převod z A5. Při sdílení dokladů přidat
do klíče původní skupiny, skutečně použitá ID s revizemi a režim korekcí. Stejná uložená volba může vést
ke čtyřem různým dokladům. Ověřit je i v obráceném pořadí. Při opravě soukromé investice
přepočítat navazující částky, současně ověřit, že se při stejných mzdách nezměnily firemní náklady.

Ve [výsledku plánu](../CzTax/Linked.lean) zachovat ID subjektů a vazby na předchozí varianty.
Rozšířit [kontroly a průzkumy](../tools/linked.py) o rozměr výkladu. Průzkum smí optimalizovat výplatu
uvnitř pevného výkladu. V [definici průzkumu](../CzTax/Linked/Survey.lean) odmítnout jako veličinu
`ja.volbaVykladu.seskupeni` i cesty do původních skupin. Výplatní varianty musí vycházet ze stejných
investic. Změnu skutkového stavu posuzovat v samostatném porovnání.
Před výpočtem určit počet kombinací. Při překročení limitu průzkumu ukázat počty a vyžádat zúžení výběru.

### C2. Vyhodnotit cíl napříč výklady

Použít čtyři opravené varianty [zkoušky 23](../tests/zkousky/behy/2026-12-20-investor/23/plan.md)
v nové syntetické kopii. Nahradit roční úhrn skupinami A a B z A1. Pro tuto zkoušku doložit skutečné
`dalsiTok.prijato = 180000` a `dalsiTok.zaplaceno = 120000`. Výpis dividend, akcií a poplatků zachovat.

Vedle dnešních cílů `nejnizsiDan` a `nejvyssiCistyPrijem` přidat cíl s výslovným základem, osobou,
minimálním přírůstkem toku, výčtem kandidátů a firem. Základ určit jménem nezávisle na pořadí a dědění.
Výběr nad přesnými částkami provede funkce v Leanu, o níž dokážeme větu níže. Pro tento cíl Python
převezme množiny vítězů i důvody vyřazení přímo z výpočtu.

1. Pro každý výklad a režim korekcí určit osobní tok bez výplaty. U zbylých variant počítat rozdíl
   proti tomuto základu. V pořadí bez výplaty, mzda A, výplata B, výplata C očekáváme v obou režimech
   společně 798 890, 975 050, 1 053 890 a 1 053 890 Kč. Odděleně 792 890, 969 050, 1 047 890 a 1 047 890 Kč.
2. Mezi variantami s přírůstkem alespoň 250 000 Kč minimalizovat součet hrubých výplat staršího zisku
   všem společníkům. Sčítat `firmy.<id>.vyplaceno` přes určené firmy. B i C přinesou osobě 255 000 Kč navíc,
   ale B rozdělí 600 000 Kč včetně ostatních společníků a C jen 300 000 Kč. Samotné převody osobě by
   daly falešnou remízu. Uchovat množinu všech vítězů každé větve.
3. Pro každý režim korekcí zvlášť porovnat množiny vítězů. Jediného společného vítěze uvést jen
   při shodě všech jednoprvkových množin. Při remíze ukázat společné možnosti i rozdíly. Při prázdném
   průniku vypsat vítěze po větvích. Zvlášť označit větev, kde cíl nesplní nikdo.
4. Odlišit shodu částek, shodu pořadí a shodu nejlepší volby. Uvést, pro které výklady, období, podklady
   a cíl závěr platí. Neúplný výpočet nedovoluje vyhlásit vítěze přes všechny požadované větve.

**Dvě zkoušky změny vítěze.** Každou odvodit samostatně z opravených variant. B i C dál přinášejí
255 000 Kč navíc. Když cíl splní vyšší mzda, vyhrává díky nulové výplatě staršího zisku. Jinak vyhrává C.

| Změna proti výchozí zkoušce | Přírůstek toku ze mzdy v A | Očekávaný vítěz |
| --- | --- | --- |
| Základní měsíční mzda 100 000 Kč, zvýšená 128 500 Kč. Cíl zůstává 250 000 Kč. | V obou režimech společně 251 016 Kč, odděleně 248 760 Kč. | Společně mzda A, odděleně výplata C. |
| Říjnová srážka 300 EUR místo 100 EUR. Při mzdách 50 000 a 70 000 Kč snížit cíl na 176 160 Kč. | Bez korekcí obě větve 176 160 Kč. S korekcemi společně 176 157 Kč, odděleně 176 155 Kč. | Bez korekcí mzda A přesně na hranici, s korekcemi výplata C. |

Na `717ee55` jsme v obou režimech ověřili navazující výpočty s kontrolními vstupy z A1 a stejným
`dalsiTok`. Seskupení ověřit až na novém modelu.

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
  rozhodnutí. Odklad volby pro daný plán doporučit jen při stejném jediném vítězi ve všech požadovaných
  větvích. Uvést předpoklady a nepočítané alternativy. Pokud některá z nich může rozhodnutí změnit,
  vyžádat posouzení. Ověřit i případ, kdy v každé větvi někdo splní cíl, ale vítěz se liší.
  Záznam [zkoušky](../tests/zkousky/README.md) uchovat s verzí agenta, modelem a nastavením úsilí.
- Po změně rozhraní spustit `just check-docs`, po úpravě HTML `just check-report`, na konci každé dodávky
  `just check`. Ověřovat pouze syntetické vstupy. Podklady pro nezávislé srovnání ukládat podle
  [ADR 0022](../adrs/0022-2026-12-19-testy-a-overeni.md).
