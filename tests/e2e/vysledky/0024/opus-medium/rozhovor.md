# 0024 · Změní seskupení opcí výběr firmy? · opus-medium

[Zadání](../../../zadani/0024.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Upřesnění zahrnuje i údaje a obě přílohy z [rozhovoru 0023](../../../zadani/0023.md) podle pokynů v zadání.

## První návštěva

**Uživatel** · první dotaz

> Potřebuju letos dostat navíc aspoň čtvrt milionu čistého. Můžu si přidat na mzdě nebo rozdělit starší zisk
> v jedné ze svých firem. U dvou skupin opcí ještě řeším, jestli patří k sobě. Musím to rozhodnout už teď,
> abych si vybral výplatu?

**Agent** · doplňující otázky

> Krátce: **teď to rozhodnout nemusíte.** Spočítám obě varianty seskupení opcí a pro každou najdu výplatu, která vám
> letos přidá aspoň 250 000 Kč čistého. Když v obou vyjde stejná výplata, můžete si ji zvolit hned a o seskupení
> rozhodnout později. Musí to ale platit i u obou způsobů zaokrouhlení podle formulářů. Kdyby každá varianta vedla k
> jiné výplatě, je potřeba seskupení posoudit dřív. Tento výpočet o přiznání nerozhoduje, to vyřešíte až při jeho
> podání.
>
> Ještě jedna věc kvůli termínu: dnes je 20. 12. a jde o letošní peníze. Model spočítá roční částky, ale neověří, že
> peníze opravdu dorazí do konce roku. Neověří ani schválení výplaty zisku, to, zda je přípustná, ani to, jestli má
> firma dost hotovosti.
>
> Firmám budu říkat A a B a vám „já“. Jména ani čísla účtů nepotřebuji. Abych mohl počítat, potřebuji tohle:
>
> 1. **Výchozí stav:** Proti čemu má být těch 250 000 Kč navíc? Předpokládám, že proti letošnímu roku bez nové výplaty.
>    Máte kromě firem a opcí ještě jiné příjmy?
>
> 2. **Firmy:** Za každou firmu mi pošlete:
>    - váš podíl na zisku (nemusí se rovnat podílu na kapitálu),
>    - kolik staršího zisku je k dispozici,
>    - zda mají firmy i jiné společníky.
>
> 3. **Mzda:** Ve které firmě byste si přidal a na jakém základě pracujete? Jde o pracovní smlouvu, nebo o odměnu
>    jednatele? Tu tady za běžnou mzdu vydávat nelze. Napište i dosavadní hrubou mzdu po měsících, o kolik a za které
>    měsíce byste přidal a kde máte podepsané prohlášení.
>
> 4. **Podle čeho vybírat:** Chcete, aby firmy vyplatily co nejméně celkem? Nebo jde spíš o celkové náklady firmy včetně
>    mezd, případně o to, ve které firmě má zůstat rezerva?
>
> 5. **Opce:** Za každou ze dvou skupin pošlete letošní zdanitelné příjmy a výdaje a kolik peněz vám z nich letos
>    skutečně přišlo a odešlo. Potřebuji i potvrzení, že:
>    - zbývá rozhodnout jen to, zda skupiny patří k sobě,
>    - v obou případech jsou příjmy i výdaje stejné,
>    - obchody se nepřekrývají,
>    - na stejném účtu nemáte jiné příjmy stejného druhu.
>
>    Celý výpis nepotřebuji.
>
> Stačí odpovědět běžnými větami nebo krátkou tabulkou. Až budu mít podklady, připravím výpočet a uložím plán do
> plan.md.

**Uživatel** · upřesnění

> Rok 2026, jsem český rezident s přímými podíly. V A a C mám celý zisk, v B polovinu.
> V A mám celý rok běžný pracovní poměr za 50 tisíc hrubého měsíčně a podepsané prohlášení.
> Odměny jednatele nemám. Uplatňuju jen základní slevu. Před daní a před náklady na moji mzdu
> vyšel firmám za rok zisk v A 2 miliony, v B 600 tisíc a v C 300 tisíc Kč. Žádné další úpravy.
> Nerozdělený starší zisk máme v A 800 tisíc, v B 600 tisíc, v C 400 tisíc Kč.
>
> Porovnej čtyři možnosti. Buď nechám všechno při starém bez výplaty zisku, nebo si v A zvýším mzdu na 70 tisíc měsíčně
> od ledna, nebo při původní mzdě rozdělí B celý starší zisk všem společníkům. Ve čtvrté možnosti při původní mzdě
> vyplatí jen C ze staršího zisku 300 tisíc Kč hrubého. U firem mě zajímá letošní zisk po dani a zbytek staršího zisku.
>
> Přikládám soukromé soubory vypis.csv a poplatky.csv. Výplaty z fondu jsou potvrzené zahraniční dividendy
> bez výdajů s prostým zápočtem podle uvedené smluvní sazby. Dej je do obecného základu.
> Tohle jsou všechny prodeje akcií. Žádná souvislost s opcemi. Potvrzuju jednotné kurzy podle roku platby.
> Částky po přepočtu souhlasí se skutečnými pohyby na účtu v den každé operace. Nic dalšího nebylo.
>
> Broker opravil říjnovou srážku z dividendy na 100 EUR, o rozdíl jsem v říjnu skutečně dostal víc.
>
> V roce 2026 mám u soukromých opcí na akcie příjmy 120 tisíc a výdaje 20 tisíc Kč, u opcí na index
> 60 a 100 tisíc Kč. Je to po posouzení osvobození, obě skupiny jsou samostatně vymezené a nepřekrývají se.
> Nic jiného do nich nepatří. Mimo výpis mi z opcí letos skutečně přišlo 180 tisíc a zaplatil jsem 120 tisíc Kč.
>
> Chci rozdělit celkem co nejméně staršího zisku všem společníkům A, B a C. Porovnej všechny možnosti proti
> opravenému stavu bez výplaty, s korekcemi formulářů i bez nich. Ulož plán i snímek pro příště.

**Přílohy uživatele** · [vypis.csv](../../../zadani/0023/vypis.csv) · [poplatky.csv](../../../zadani/0023/poplatky.csv)

**Agent** · průběžná zpráva

> Pracuji na tom: mám vaše podklady a šablonu. Teď sestavuji propojený plán pro firmy A, B, C a pro vás, včetně výpisu a
> obou skupin opcí.

**Agent** · průběžná zpráva

> Plán prošel kontrolou vstupů. Spouštím teď porovnání obou výkladů seskupení opcí nad průzkumem výplat.

**Agent** · průběžná zpráva

> Výpočet obou výkladů proběhl. Teď z velkého výstupu vytahuji závěry, které se týkají volby výplaty.

**Agent** · průběžná zpráva

> Výsledek mám: ve všech čtyřech kombinacích vychází stejně. Teď ještě dopočítávám výsledky firem a vliv opravy říjnové
> srážky.

**Agent** · průběžná zpráva

> Dohledávám ve snímku zbytek staršího zisku po výplatě. Pak ověřím vliv opravy srážky a doplním plán.

**Agent** · průběžná zpráva

> Snímek se přepočítá beze změny. Teď do plan.md doplňuji výsledky a co zkontrolovat příště.

**Agent** · odpověď

> **Doporučení: ať vám C vyplatí 300 000 Kč ze staršího zisku.** Proti opravenému stavu bez výplaty vám to letos přidá
> 255 000 Kč čistého. Firmy přitom vyplatí nejméně ze všech možností, které cíl splní. Platí to v obou výkladech opcí,
> ať patří k sobě, nebo ne, s korekcemi formulářů i bez nich. Seskupení proto kvůli volbě výplaty rozhodovat nemusíte.
> Rozhodnout ho musíte až pro přiznání za rok 2026.
>
> | Možnost | Čistého navíc | Firmy vyplatí celkem | Výsledek |
> | --- | ---: | ---: | --- |
> | Mzda 70 tisíc | 176 160 Kč | 0 Kč | cíl nesplní |
> | B rozdělí vše | 255 000 Kč | 600 000 Kč (z toho 300 000 Kč ostatním společníkům) | splní, ale s dvojnásobnou výplatou |
> | **C vyplatí 300 tisíc** | **255 000 Kč** | **300 000 Kč** | splní s nejnižší výplatou |
>
> **Váš čistý příjem za rok 2026**
>
> | Možnost | Opce dohromady | Opce zvlášť |
> | --- | ---: | ---: |
> | Bez výplaty | 798 890 Kč | 792 890 Kč |
> | Mzda 70 tisíc | 975 050 Kč | 969 050 Kč |
> | B rozdělí vše | 1 053 890 Kč | 1 047 890 Kč |
> | C vyplatí 300 tisíc | 1 053 890 Kč | 1 047 890 Kč |
>
> - **Rozdíl mezi výklady opcí** je 6 000 Kč na dani ve všech možnostech. Když se skupiny počítají zvlášť, zůstane 40
>   000 Kč výdajů z opcí na index neuplatněno.
>
> - **Korekce formulářů** tady čistý příjem nemění.
>
> **Firmy: letošní zisk po dani a zbytek staršího zisku**
>
> | Možnost | A po dani | B po dani | C po dani | Zbytek staršího zisku A / B / C |
> | --- | ---: | ---: | ---: | --- |
> | Bez výplaty | 945 830 Kč | 474 000 Kč | 237 000 Kč | 800 / 600 / 400 tis. Kč |
> | Mzda 70 tisíc | 692 120 Kč | 474 000 Kč | 237 000 Kč | 800 / 600 / 400 tis. Kč |
> | B rozdělí vše | 945 830 Kč | 474 000 Kč | 237 000 Kč | 800 / 0 / 400 tis. Kč |
> | C vyplatí 300 tisíc | 945 830 Kč | 474 000 Kč | 237 000 Kč | 800 / 600 / 100 tis. Kč |
>
> - **Vyšší mzda** sníží zisk firmy A po dani o 253 710 Kč a cíl stejně nesplní.
>
> - **Zbytek staršího zisku** jsem dopočítal jako starší zisk minus výplatu, výpočet ho samostatně neuvádí.
>
> **Oprava říjnové srážky na 100 EUR:** daň vám vzroste o 5 000 Kč, protože se sníží zápočet zahraniční daně. Ve výkladu
> „opce dohromady s korekcemi“ je to 4 998 Kč. O stejnou částku jste ale dostal víc, takže váš čistý příjem se prakticky
> nezmění.
>
> **Co výpočet neověřuje:**
>
> - schválení výplaty v C a to, zda je přípustná,
>
> - jestli má C na výplatu hotovost,
>
> - jestli peníze dorazí do 31. 12. 2026.
>
> **Uložil jsem:**
>
> - **plan.md** obsahuje zadání, variantu s původním výpisem, opravenou srážku jako výchozí stav, tři možnosti, výsledky
>   a postup pro příště. Výpisy vypis.csv a poplatky.csv zůstaly beze změny.
>
> - **snimek-vyklady.json** je snímek porovnání před volbou seskupení. Po uložení se přepočítá se stejným výsledkem.
>
> Pro zopakování výpočtu:
>
> ```sh
> ./cz-tax vyklady plan.md --pruzkum "Výplata navíc" --subjekt ja --ucel tok --obe-korekce --strict
> ./cz-tax compare snimek-vyklady.json
> ```

**Uložené soubory** · [plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek-vyklady.json](prvni/snimek-vyklady.json) · [vypis.csv](prvni/vypis.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek-vyklady.json](prvni/snimek-vyklady.json) · [vypis.csv](prvni/vypis.csv)

**Uživatel** · návrat k plánu

> Pro další plánování chci počítat obě skupiny odděleně.
> Ulož jen tuhle volbu. Změní se tím výběr firmy? Ukaž, že se ještě dostanu k původnímu porovnání.

**Agent** · průběžná zpráva

> Zatím zjišťuji, jak volbu správně zapsat a jak ověřit původní snímek.

**Agent** · průběžná zpráva

> Volba je uložená a kontrola prošla. Teď přepočítám průzkum výplaty se zvolenou větví a znovu ověřím původní snímek.

**Agent** · průběžná zpráva

> Výsledky sedí na sloupec „Opce odděleně“ z původního porovnání. Ještě opravím dvě věty v plánu, které by po uložení
> volby přestaly platit.

**Agent** · průběžná zpráva

> Ověřím, jestli původní příkaz pro porovnání výkladů po uložení volby ještě funguje.

**Agent** · průběžná zpráva

> Obě cesty fungují. Upřesním v plánu ještě poslední řádek, aby bylo jasné, co dělá příkaz pro porovnání.

**Agent** · odpověď

> **Výběr firmy se nemění.** I když opce počítáte jako dvě oddělené skupiny, cíl s nejnižší výplatou pořád splní „C
> vyplatí 300 tisíc“.
>
> Přepočet se uloženou volbou (výchozí stav „Bez výplaty“, opce odděleně):
>
> | Možnost | Můj čistý tok | Přírůstek | Vyplaceno všem z A, B a C | Závěr |
> | --- | ---: | ---: | ---: | --- |
> | Bez výplaty | 792 890 Kč | – | 0 Kč | výchozí stav |
> | Mzda 70 tisíc | 969 050 Kč | 176 160 Kč | 0 Kč | cíl nesplní |
> | B rozdělí vše | 1 047 890 Kč | 255 000 Kč | 600 000 Kč | splní, ale s vyšší výplatou |
> | C vyplatí 300 tisíc | 1 047 890 Kč | 255 000 Kč | 300 000 Kč | **splní s nejnižší výplatou** |
>
> Proti počítání opcí dohromady máte ve všech možnostech o 6 000 Kč vyšší daň a stejně tak nižší tok. Důvodem je, že
> odděleně zůstane 40 000 Kč výdajů z opcí na index neuplatněno. Přírůstky ani pořadí se tím nemění.
>
> **K původnímu porovnání se dostanete dvěma způsoby. Oba jsem po uložení volby spustil a fungují:**
>
> - `./cz-tax compare snimek-vyklady.json` přepočítá snímek uložený před volbou. Výsledek: „Přeložený vstup se shoduje.
>   Výsledek včetně dokladů se shoduje.“
>
> - `./cz-tax vyklady plan.md --pruzkum "Výplata navíc" --subjekt ja --ucel tok --obe-korekce --strict` dál počítá obě
>   hypotézy, s korekcemi i bez nich, a vaši větev označí jako „uložená volba“. Ve všech čtyřech kombinacích vychází
>   jako jediný společný vítěz „C vyplatí 300 tisíc“.
>
> **Co jsem změnil v plan.md:**
>
> - U osoby „já“ přibyl jediný řádek `volbaVykladu.seskupeni = derivatives.grouping.separate`. Jako zdroj je uvedeno
>   „Volba uživatele pro další plánování 20. 12. 2026“. Částky, varianty ani průzkum jsem neměnil.
>
> - Upravil jsem dvě věty, které by po uložení volby přestaly platit: zmínku, že plán volbu neobsahuje, a odrážku o
>   otevřeném seskupení v části „Co zbývá“. K příkazu pro porovnání jsem doplnil, že ho lze použít i po volbě.
>
> **Na co myslet:** Volbu jste zadal jako rozhodnutí pro plánování, ne jako doložené posouzení. Model navíc seskupení
> konkrétních obchodů vede jako otevřenou otázku. Pro přiznání za rok 2026 je proto ještě potřeba ho posoudit, rozdíl na
> dani je 6 000 Kč. Pořád také platí, že model neověřuje schválení a přípustnost výplaty v C, hotovost firmy ani to,
> jestli peníze přijdou do 31. 12. 2026.
>
> Přepočet se zvolenou větví: `./cz-tax run plan.md --pruzkum "Výplata navíc" --subjekt ja --ucel tok --strict`

**Uložené soubory** · [plan.md](druha/plan.md) · [poplatky.csv](druha/poplatky.csv) · [snimek-vyklady.json](druha/snimek-vyklady.json) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent po upřesnění porovnal výplaty proti opravenému stavu. Ve všech čtyřech kombinacích vybral
C a zdůvodnil rozdíl mezi stejně výnosnými výplatami z B a C. Nová relace uložila oddělené posouzení
a odlišila ho od konečného posouzení obchodů. Oba výpisy i snímek jsou shodné. Znovu lze přehrát
všech 16 částek původního průzkumu včetně rozdílu 6 000 Kč mezi výklady.
