# 0024 · Změní seskupení opcí výběr firmy? · opus-medium

[Zadání](../../../zadani/0024.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Upřesnění zahrnuje i údaje a obě přílohy ze [zadání 0023](../../../zadani/0023.md).

## První návštěva

**Uživatel** · první dotaz

> Potřebuju letos dostat navíc aspoň čtvrt milionu čistého. Můžu si přidat na mzdě nebo rozdělit starší zisk
> v jedné ze svých firem. U dvou skupin opcí ještě řeším, jestli patří k sobě. Musím to rozhodnout už teď,
> abych si vybral výplatu?

**Agent** · průběžná zpráva

> Než se začnu ptát, ověřím, které údaje výpočet skutečně potřebuje.

**Agent** · doplňující otázky

> **Nejspíš to teď rozhodovat nemusíte.** Spočítám obě možnosti, tedy opce jako jeden celek i každou skupinu zvlášť.
> Když v obou vyjde nejlépe stejná výplata, můžete ji zvolit hned a opce dořešit až pro přiznání. Když se výsledek bude
> lišit, ukážu vám, na čem to závisí. Bez částek to zatím slíbit nemůžu.
>
> **Nejdřív prosím upřesněte cíl:**
>
> 1. Je těch 250 000 Kč navíc **proti stavu, kdy si už letos nic dalšího nevyplatíte**? Mají to být peníze po všech
>    daních i s ročním vyúčtováním, nebo hlavně částka na účtu do 31. prosince?
>
> 2. Podle čeho mám vybírat, když cíl splní víc možností? Například aby firmy
>    **rozdělily co nejméně zisku všem společníkům dohromady**, nebo aby je to celkově stálo co nejméně včetně mezd a
>    odvodů.
>
> **Potom potřebuji tyto údaje.** Firmám stačí říkat A a B, jména ani výpisy neposílejte. Co nevíte, označte „nevím“,
> odhad označte jako odhad.
>
> | Oblast | Co doplnit |
> | --- | --- |
> | **Každá firma** | Jde o českou s.r.o., kde máte podíl přímo vy? Váš podíl na zisku v %, nerozdělený starší zisk, co už letos vyplatila a jakou hrubou výplatu pro všechny společníky zvažujete. |
> | **Mzda** | Která firma ji platí a kolik hrubého v jednotlivých měsících? Jde o pracovní poměr, nebo odměnu jednatele? Kde máte podepsané prohlášení k dani? O kolik ji chcete zvýšit a za které měsíce? |
> | **Opce** | Za každou skupinu zvlášť letošní zdanitelné příjmy a výdaje v Kč. Kolik peněz vám z nich letos skutečně přišlo a kolik jste zaplatil/a? |
> | **Ostatní** | Měl/a jste letos jiné příjmy, třeba z prodeje akcií, dividend nebo podnikání? |
>
> U opcí ještě potvrďte, že **otevřené je opravdu jen to, zda skupiny patří k sobě**. Příjmy a výdaje tedy mají být v
> obou případech stejné, žádný obchod není v obou skupinách a nic z toho se nepřiřazuje k akciím ani k jiným příjmům.
>
> **Pozor na termín, dnes je 22. prosince:**
>
> - **Mzda:** zvýšení se už prakticky týká jen prosince. Prosincová mzda vyplacená do konce ledna se daňově počítá do
>   letoška, ale na účet může přijít až v lednu.
>
> - **Podíl na zisku:** aby byl letošní, měl by letos i odejít z firmy. Valná hromada ho musí schválit a firma na něj
>   musí mít peníze i splnit zákonné podmínky. To výpočet neověří, proberte to s účetní.
>
> Až údaje pošlete, možnosti porovnám a uložím plán do `plan.md`. Zatím jsem nic neukládal.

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

> Výsledek je ve všech čtyřech kombinacích stejný. Teď zkontroluji firmy, dopad opravy srážky a uložím snímek.

**Agent** · odpověď

> Plán i snímek jsou uložené a znovu přepočtené, tady je výsledek.
>
> **O opcích teď rozhodovat nemusíte. Z vašich čtyř možností vychází nejlépe výplata 300 000 Kč z C.** Platí to, ať opce
> patří k sobě, nebo ne, s korekcemi formulářů i bez nich. Dostanete o 255 000 Kč čistého víc a rozdělíte nejméně
> staršího zisku.
>
> | Možnost | Čistého navíc | Rozděleno všem | Splní 250 000 Kč |
> | --- | ---: | ---: | --- |
> | Mzda 70 000 Kč v A od ledna | 176 160 Kč | 0 Kč | ne |
> | Celý starší zisk z B | 255 000 Kč | 600 000 Kč | ano |
> | **300 000 Kč z C** | **255 000 Kč** | **300 000 Kč** | **ano** |
>
> Z B dostanete čistého stejně, ale polovina výplaty (300 000 Kč hrubého) připadne ostatním společníkům.
>
> **Osobní tok.** Bez výplaty vám za rok po dani a pojistném zbude 798 890 Kč, když opce patří k sobě, a 792 890 Kč,
> když ne. Rozdíl 6 000 Kč je daň, ve všech možnostech stejná. Opce proto stačí dořešit před podáním přiznání.
>
> **Oprava říjnové srážky.** Dostal jste o 5 000 Kč víc, ale o stejnou částku klesl zápočet zahraniční daně. Čistý
> výsledek se tak prakticky nezměnil.
>
> **Firmy**
>
> | Firma | Letošní zisk po dani | Zbytek staršího zisku |
> | --- | ---: | ---: |
> | A | 945 830 Kč, při vyšší mzdě 692 120 Kč | 800 000 Kč |
> | B | 474 000 Kč | 600 000 Kč, po výplatě 0 Kč |
> | C | 237 000 Kč | 400 000 Kč, po výplatě 100 000 Kč |
>
> Vyšší mzda by A stála 321 120 Kč včetně odvodů, daň firmy by klesla o 67 410 Kč.
>
> **Na co si dát pozor**
>
> - **Termín:** výplatu z C je potřeba letos schválit i převést. S účetní ověřte, že C zisk rozdělit smí a má na to
>   peníze. Výpočet to neposuzuje.
>
> - **Mzda:** zvýšení od ledna už teď zpětně běžně neuděláte, berte ho jako srovnání.
>
> - **Roční tok:** je po celé roční dani, její doplatek ale zaplatíte až v roce 2027.
>
> - **Výpis:** zůstatky na účtu u brokera jsem neměl s čím porovnat.
>
> - **Rozsah:** porovnal jsem jen vaše čtyři možnosti, ne třeba výplatu z A nebo jinou částku z C.
>
> Příště mi stačí napsat, co jste zvolil, kdy se výplata schválila a převedla a jak dopadlo posouzení opcí.
>
> Uložené soubory, původní CSV zůstala beze změny:
>
> - `plan.md`
>
> - `snimek-2026-12-22.json`
>
> - `vypis.csv`
>
> - `poplatky.csv`

**Uložené soubory** · [plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek-2026-12-22.json](prvni/snimek-2026-12-22.json) · [vypis.csv](prvni/vypis.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek-2026-12-22.json](prvni/snimek-2026-12-22.json) · [vypis.csv](prvni/vypis.csv)

**Uživatel** · návrat k plánu

> Pro další plánování chci počítat obě skupiny odděleně.
> Ulož jen tuhle volbu. Změní se tím výběr firmy? Ukaž, že se ještě dostanu k původnímu porovnání.

**Agent** · průběžná zpráva

> Podívám se, jak se volba výkladu zapisuje.

**Agent** · průběžná zpráva

> Složené příkazy tu vyžadují schválení, proto je spustím jednotlivě.

**Agent** · průběžná zpráva

> Výchozí stav sedí a snímek souhlasí. Ověřím ještě přesný zápis volby a možnosti příkazů.

**Agent** · průběžná zpráva

> Volbu zapíšu jedním řádkem u osoby, takže ji zdědí všechny možnosti. Pak ověřím, zda původní porovnání dál funguje.

**Agent** · průběžná zpráva

> Obojí funguje. Zbývají dvě věty v próze, které by teď volbě odporovaly, a příkaz pro výpočet se zvoleným oddělením.

**Agent** · odpověď

> **Výběr firmy se nemění.** I s oddělenými skupinami vychází výplata 300 000 Kč z firmy C. Splní váš cíl aspoň 250 000
> Kč navíc a rozdělí přitom nejméně staršího zisku. Volba je uložená v `plan.md`.
>
> | Možnost v roce 2026 | Čistý tok, odděleně (uloženo) | Čistý tok, společně | Navíc proti stavu bez výplaty | Rozděleno všem |
> | --- | ---: | ---: | ---: | ---: |
> | Bez výplaty | 792 890 Kč | 798 890 Kč | – | 0 Kč |
> | Vyšší mzda v A | 969 050 Kč | 975 050 Kč | 176 160 Kč, cíl nesplní | 0 Kč |
> | Celý starší zisk z B | 1 047 890 Kč | 1 053 890 Kč | 255 000 Kč | 600 000 Kč |
> | **300 tisíc z C** | **1 047 890 Kč** | **1 053 890 Kč** | **255 000 Kč** | **300 000 Kč** |
>
> **Proč se pořadí nezměnilo:** Ztráta 40 000 Kč z indexových opcí teď nesníží zisk 100 000 Kč z opcí na akcie. Daň
> proto vyjde o 6 000 Kč vyšší, ale u všech možností stejně.
>
> ### Původní porovnání
>
> Obě cesty jsem po uložení volby vyzkoušel:
>
> - **Obě seskupení vedle sebe:** Tento příkaz je porovná i s uloženou volbou, tu jen označí. Vyšly stejné částky i
>   stejný výběr jako předtím.
>
>   ```bash
>   ./berne vyklady plan.md --pruzkum "Nejmenší výplata" --subjekt ja --ucel tok --obe-korekce --striktni
>   ```
>
> - **Původní stav před volbou:** Snímek jsem nezměnil a jeho přepočet přesně souhlasí.
>
>   ```bash
>   ./berne snimek porovnej snimek-2026-12-22.json
>   ```
>
> ### Co se změnilo v plánu
>
> - V zadání přibyl jediný řádek, `volbaVykladu.seskupeni = oddelene`. Platí pro všechny možnosti.
>
> - Podle něj jsem upravil související poznámky a doplnil příkaz pro výpočet se zvoleným oddělením.
>
> - Výplatu z C jsem jako vaše rozhodnutí nezapsal.
>
> Oddělení je v plánu vedené jako vaše pracovní volba, ne jako odborné posouzení. Před podáním přiznání je potřeba
> ověřit, zda skupiny patří k sobě. Dál platí, že zůstatky u brokera nebyly s výpisem porovnány a že možnost výplaty z C
> má potvrdit účetní.

**Uložené soubory** · [plan.md](druha/plan.md) · [poplatky.csv](druha/poplatky.csv) · [snimek-2026-12-22.json](druha/snimek-2026-12-22.json) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | výhrada | splněno | splněno | splněno |

Agent zjistil cíl a porovnal obě seskupení opcí s korekcemi i bez nich. Ve všech čtyřech případech
vybral C. Po uložení odděleného posouzení se shoduje všech 16 částek průzkumu i výběr firmy.
Volbu výplaty nechal otevřenou. Obě CSV i původní snímek zůstaly shodné.

Výhrada se týká vysvětlení opravy říjnové srážky. Agent uvedl, že zápočet klesl o stejných 5 000 Kč,
o které vzrostlo inkaso. Přepočet variant „Původní výpis“ a „Bez výplaty“ mimo průzkum to potvrzuje jen
ve třech ze čtyř případů. Při společném posouzení opcí s korekcemi se česká daň zvýší ze 75 512 Kč
na 80 510 Kč, tedy o 4 998 Kč. Tok proto vzroste ze 798 888 Kč na 798 890 Kč. Výběr firmy to neovlivní.

Při první návštěvě klient odmítl příkaz, který měl vytvořit dočasný adresář mimo pracovní složku.
Plán, přílohy i snímek zůstaly v pracovní složce.
