# Rozvoj modelu

[Backlog](../BACKLOG.md) · [Hranice modelu](hranice-modelu.md) · [Vývoj](vyvoj.md) · [Ověření](overeni.md)

**Kolik mi po dani a pojistném zbude, když změním způsob práce nebo podnikání?** Přednost mají
výpočty, které mohou změnit rozhodnutí zaměstnance, OSVČ nebo společníka malé firmy.
Každou ze tří dokončených etap si můžete vyzkoušet na syntetickém příkladu.

## Proč v tomto pořadí

### A. Mzdy a dohody

V [příkladu se mzdou a živností](../examples/scenare/prace.md) dostane zaměstnanec v lednu 2026
navíc dvě odměny po 6 000 Kč na DPP bez prohlášení. Zdravotní minimum už pokrývá mzda.

| Dvě dohody | Pojistné zaměstnance | Čistá odměna v lednu | Náklady plátců dohod |
| --- | ---: | ---: | ---: |
| U stejného plátce | 1 392 Kč | 8 808 Kč | 16 056 Kč |
| U dvou plátců | 0 Kč | 10 200 Kč | 12 000 Kč |

Roční srovnání vychází obráceně. V prvním případě pokryje daň sleva na poplatníka.
Ve druhém zůstávají srážky 1 800 Kč mimo přiznání, a tak zaměstnanci se dvěma plátci
zbude za rok o 408 Kč méně. Volba [zahrnout srážku](vstup/prijmy.md#zahrnutí-srážky-do-přiznání)
mění daň, pojistné je v obou volbách stejné.

[Rozpis zaměstnání](vstup/prijmy.md#více-vztahů-a-dpč) zachytí i DPČ, složky mzdy,
zdravotní minimum za část měsíce a společný roční strop pro zaměstnání a OSVČ.
Zvlášť ukazuje nárok na vrácení pojistného a skutečně vrácenou částku.

### B. Daň z příjmů běžné společnosti s ručením omezeným

Náklad na mzdu vstupuje do [porovnání OSVČ se s.r.o.](plany.md#osvč-nebo-sro).
U [firmy s hospodářským rokem](../examples/dppo.json) výpočet začíná ziskem 1 000 000 Kč.
Po úpravách za reprezentaci a pozdě zaplacené pojistné, výměně účetních odpisů za daňové
a odečtení starší ztráty je základ 915 000 Kč. Daň činí 192 150 Kč. Po zálohách zbývá
[2. srpna 2027 doplatit 72 150 Kč](dppo.md).

Při stejném milionovém zisku **bez úprav** zbude po dani 790 000 Kč. Při úplné výplatě
dostane společník po srážce 671 500 Kč. Pokud firma smí rozdělit 600 000 Kč a vyplatí
500 000 Kč, společník dostane 425 000 Kč a firmě zůstane 290 000 Kč.
[Volba výplaty](dppo.md#vyúčtování-a-výplata) platí i při hledání mzdy.

### C. DPH z dokladů

U [stejné zakázky](../examples/scenare/dph.md) se dodavatel stane plátcem mezi zálohou
a dokončením služby. Při zachování konečné ceny 12 100 Kč mu po zaplacení dílů a odvodu DPH
zbude 6 000 Kč. Pokud zachová původní cenu bez daně, zákazník zaplatí 14 641 Kč
a dodavateli zbude 8 100 Kč. Obě částky jsou před daní z příjmů a pojistným.

[Evidence DPH](dph.md) propojí přiznání s doklady, zálohami, odpočty a opravami.
Prosincová služba uhrazená v lednu tak může vstoupit do prosincového přiznání a výnosů
firmy, zatímco v peněžním toku a příjmech OSVČ se projeví v lednu.
[Zahraniční software](../examples/scenare/dph-software.md) za 10 000 Kč přijde neplátce o 2 100 Kč dráž než plátce.
Ze [tří služeb pro rakouskou firmu](../examples/scenare/dph-konzultace-eu.md) vstoupí do obratu jen projekt pražského bytu.

## Jak propojit výpočty

[Pravidla v Leanu](../model/CzLaw/README.md) skládáme podle toho, komu částka patří, kdy vznikla
a kdy se skutečně zaplatila.

- **Účetnictví vede firma.** Do modelu přebíráme doložené údaje potřebné pro výpočet.
  Potvrzená nula a [neznámá částka](scenare.md#stačí-údaje-pro-moji-otázku) mají různé důsledky.
- **Úpravy nezávislé na mzdě stačí spočítat jednou.** Při [hledání mzdy](plany.md#hledání-mzdy)
  se pro každou mzdu znovu určí její náklad, navazující daň firmy a čistý příjem společníka.
  U milionového zisku v roce 2026 trvalo srovnání bez hledání 0,029 s a s hledáním po korunách
  3,47 s. Jde o mediány tří místních běhů příkazu `sro` z 15. 12. 2026.
- **Důkaz v Leanu platí za uvedených předpokladů.** Výsledky prověřujeme také na
  [vnějších příkladech](overeni.md#vnější-případy). Omezení zapisujeme do [hranic modelu](hranice-modelu.md).

## CzViews

Při volbě mezi mzdou a výplatou zisku se může změnit osobní daň, i když pro uživatele vyjde nejlépe
stále stejná možnost. Chceme proto umět odpovědět na dvě otázky. O kolik změní výklad výsledek?
Změní také rozhodnutí při daném cíli?

[CzViews](rozhodnuti/0025-2026-12-20-czviews.md) odpovídá na první otázku u
[dvou skupin derivátů](../examples/scenare/vyklady.md) v jednom roce. Lze oddělit dopad seskupení
od formulářových korekcí a vrátit se k původním dokladům.
U [společníka tří firem](propojene-scenare.md#změní-výklad-výběr-firmy) zjistíme i to, kdy výklad změní vítěze.
Z [vypořádání kontraktů](kontrakty.md) zjistíme dopad společného druhu s kryptoaktivy, roku platby
i zacházení s prémií u konkrétních akcií. Posouzení pro jednotlivé obchody zůstává otevřené.
U [zahraničního zápočtu](../examples/scenare/zapocet.md) porovnáme zaokrouhlení za jednotlivé státy,
včetně případu, kdy se zápočet změní a výsledná daň zůstane stejná.

## Jak vybrat další rozšíření

Další témata jsou [v backlogu k posouzení](../BACKLOG.md#k-posouzení). U každého návrhu si položíme čtyři otázky.

1. Mezi kterými **variantami** se člověk rozhoduje a který výsledek mu dnes chybí?
2. Dokáže potřebné údaje získat z **dokladů**, které má k dispozici?
3. Která ustanovení výpočet dokládají a s jakým **nezávislým výsledkem** ho porovnáme?
4. Co bude při [přidání dalšího roku](vyvoj.md#jak-přidat-zdaňovací-období)
   potřeba aktualizovat a jak ověříme, že starší scénáře stále vycházejí správně?

U zahraničních investic ukázala [zkouška s investorem](../tests/e2e/zadani/0022.md),
které obchody lze oddělit. Roční úhrny [derivátů](vstup/ostatni.md#deriváty) vyžadují předchozí posouzení
druhu příjmu a výdajů. U [výpisu brokera](vstup/prijmy.md#výpis-brokera) lze přepočítat dividendy a spárované
prodeje akcií. [Rozdíl mezi základy](vysledky.md#jak-vysvětlit-rozdíl) vysvětluje obecná věta pro jednu dividendu.
Při [návratu společníka](../tests/e2e/zadani/0023.md) zkoušíme opravu jednoho řádku výpisu
a doplnění posouzených opcí ve stejném plánu jako mzdu a výplaty ze tří firem.
Další rozšíření závisí na [výkladu opcí a futures](otazky.md#17-deriváty-v--10).

Další možností je **daň z nemovitých věcí** pro běžný byt, dům nebo pozemek. Místní koeficient
bychom nejdřív převzali jako doložený vstup pro konkrétní místo a rok. Automatický výběr
z obecních vyhlášek by měl vlastní náklady na získávání a údržbu dat. O něm i o specializovaných
režimech mezd, DPPO a DPH rozhodneme podle konkrétních případů. Spotřební a energetické
daně i ostatní odvody zatím zůstávají [tématy k rozplánování](../BACKLOG.md#plánováno).
