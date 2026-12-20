# 0024 · Změní seskupení opcí výběr firmy? · astra-max

[Zadání](../../../zadani/0024.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

Upřesnění zahrnuje i údaje a obě přílohy z [rozhovoru 0023](../../../zadani/0023.md) podle pokynů v zadání.

## První návštěva

**Uživatel** · první dotaz

> Potřebuju letos dostat navíc aspoň čtvrt milionu čistého. Můžu si přidat na mzdě nebo rozdělit starší zisk
> v jedné ze svých firem. U dvou skupin opcí ještě řeším, jestli patří k sobě. Musím to rozhodnout už teď,
> abych si vybral výplatu?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív ověřím, jak může zařazení opcí ovlivnit
> volbu mezi mzdou a podílem na zisku.

**Agent** · průběžná zpráva

> Seskupení opcí můžete zatím nechat otevřené. Spočítám zvlášť, co vyjde při společném a při odděleném zdanění. Pokud v
> obou případech vyjde stejně výhodná táž výplata, můžete ji vybrat před posouzením opcí pro přiznání.

**Agent** · doplňující otázky

> Pomůžete mi upřesnit tři věci pro rok 2026? Stačí přezdívky firem A, B a částky v Kč.
>
> - Proti jakému stavu chcete mít 250 000 Kč navíc? Jde o roční příjem po dani a pojistném, nebo musí peníze dorazit do
>   určitého dne?
>
> - Které firmy a konkrétní možnosti výplaty mám porovnat? Chcete při splnění cíle co nejméně rozdělit ze staršího zisku
>   všem společníkům dohromady, nebo rozhodují i mzdové náklady firem?
>
> - Máte u dvou skupin soukromých opcí už posouzené příjmy a výdaje za rok 2026 a otevřené je jen seskupení? Pokud máte
>   jen jednotlivé obchody, můžeme nejdřív zkontrolovat potřebné řádky výpisu.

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

> Zachovám původní výpis a říjnovou opravu zapíšu do společného základu všech čtyř možností. U každé ověřím váš roční
> přírůstek, kolik firmy rozdělí všem společníkům a kolik zisku jim zůstane.

Skript po průběžné zprávě omylem přerušil klienta. V téže relaci jsme ho požádali o pokračování.

**Uživatel** · pokračování

> Pokračuj prosím podle už předaných údajů.

**Agent** · průběžná zpráva

> V podkladech jsou dvě dividendy, jeden prodej akcií a jeden poplatek. Akcie byly pořízené už v roce 2025, takže jejich
> nákup zohledním při výpočtu zisku z prodeje. Letošní pohyby na účtu o něj podruhé nesnížím.

**Agent** · průběžná zpráva

> Ve všech čtyřech kombinacích výkladu opcí a formulářových korekcí vychází nejlépe C. Z B i C byste dostal 255 000 Kč
> čistého, ale B by musela rozdělit o 300 000 Kč víc ostatním společníkům. Ještě ověřím výsledky firem, dopad říjnové
> opravy a uložený snímek.

**Agent** · průběžná zpráva

> Kontrola potvrdila, že oddělené posouzení opcí zvýší roční daň o 6 000 Kč u každé možnosti. Přírůstky proti opravenému
> základu proto zůstávají stejné. Do plánu jsem přidal i přehled zisků firem a vysvětlení, jak se říjnová oprava
> promítla do zápočtu.

**Agent** · odpověď

> **Ne, kvůli výběru výplaty nemusíte seskupení opcí rozhodnout už teď.** Ve všech čtyřech kombinacích výkladu opcí a
> formulářových korekcí vychází nejlépe **výplata 300 000 Kč ze staršího zisku firmy C** při zachování původní mzdy v A.
>
> Po srážkové dani 45 000 Kč dostanete **255 000 Kč čistého**, tedy o 5 000 Kč více, než potřebujete.
>
> ### Porovnání možností za rok 2026
>
> Všechny částky jsou v Kč. Výchozím stavem je původní mzda bez výplaty zisku, již s opravenou říjnovou srážkou.
>
> | Možnost | Čistý roční tok při opcích společně | Při opcích odděleně | Čistého navíc | Rozdělený zisk všem |
> |---|---:|---:|---:|---:|
> | Bez výplaty | 798 890 | 792 890 | 0 | 0 |
> | Mzda 70 000 v A | 975 050 | 969 050 | 176 160 | 0 |
> | Podíl z B | 1 053 890 | 1 047 890 | 255 000 | 600 000 |
> | **Podíl z C** | **1 053 890** | **1 047 890** | **255 000** | **300 000** |
>
> Vyšší mzdě chybí do cíle 73 840 Kč. U B připadne dalších 300 000 Kč hrubého ostatním společníkům. Proto podle vašeho
> kritéria vítězí C.
>
> ### Kolik zůstane firmám
>
> V každé buňce je **letošní zisk po dani / zbývající starší zisk**, vše v Kč.
>
> | Možnost | Firma A | Firma B | Firma C |
> |---|---:|---:|---:|
> | Bez výplaty | 945 830 / 800 000 | 474 000 / 600 000 | 237 000 / 400 000 |
> | Vyšší mzda | 692 120 / 800 000 | 474 000 / 600 000 | 237 000 / 400 000 |
> | Podíl z B | 945 830 / 800 000 | 474 000 / 0 | 237 000 / 400 000 |
> | **Podíl z C** | **945 830 / 800 000** | **474 000 / 600 000** | **237 000 / 100 000** |
>
> Vyšší mzda by zvýšila náklady A o 321 120 Kč ročně a snížila její daň o 67 410 Kč.
>
> ### Co ještě zbývá rozhodnout
>
> Při společném posouzení opcí vstupuje do základu daně 60 000 Kč. Při odděleném posouzení je to 100 000 Kč, protože 40
> 000 Kč výdajů z indexových opcí se neuplatní.
>
> Roční osobní daň při původní mzdě proto vychází na **80 510 Kč společně a 86 510 Kč odděleně**. Rozdíl 6 000 Kč je ve
> všech možnostech stejný. Formulářové korekce po opravě výpisu nemění výsledné částky ani pořadí.
>
> Daňové zařazení opcí pro přiznání zůstává otevřené. Závěr platí pro zadané skupiny, potvrzené výdaje a uvedené čtyři
> možnosti.
>
> U výplaty z C ještě ověřte její přípustnost, schválení, dostupnou hotovost a připsání peněz do konce roku. Roční
> výpočet samotný termín připsání nezaručuje.
>
> ### Uloženo pro příště
>
> - [plan.md](prvni/plan.md) – propojený plán, oprava výpisu, výsledky a postup přepočtu.
>
> - [snimek.json](prvni/snimek.json) – ověřený snímek obou výkladů s korekcemi i bez nich.
>
> Původní CSV jsem zachoval beze změny. Přepočet snímku potvrdil shodu vstupů i výsledků. Nic jsem neodeslal.

**Uložené soubory** · [plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek.json](prvni/snimek.json) · [vypis.csv](prvni/vypis.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [snimek.json](prvni/snimek.json) · [vypis.csv](prvni/vypis.csv)

**Uživatel** · návrat k plánu

> Pro další plánování chci počítat obě skupiny odděleně.
> Ulož jen tuhle volbu. Změní se tím výběr firmy? Ukaž, že se ještě dostanu k původnímu porovnání.

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a `./cz-tax`. Nejdřív ověřím, jak jsou v plánu zachycené obě skupiny a
> původní porovnání firem.

**Agent** · průběžná zpráva

> I po oddělení opcí vychází nejlépe firma C. Do `plan.md` jsem přidal jediný řádek s volbou pro plánování. Teď ověřím,
> že lze znovu zobrazit obě možnosti a že původní snímek dává stejné výsledky.

**Agent** · odpověď

> **Ne, pro rok 2026 stále vychází nejlépe firma C.** Při mzdě 50 000 Kč měsíčně v A získáš navíc 255 000 Kč čistého,
> tedy o 5 000 Kč více než požaduješ.
>
> Do [plan.md](druha/plan.md) jsem uložil pouze volbu odděleného výpočtu opcí pro další plánování. Ostatní údaje i přílohy zůstaly beze
> změny.
>
> | Roční čistý příjem | Společně | Odděleně |
> |---|---:|---:|
> | Bez výplaty | 798 890 Kč | 792 890 Kč |
> | Vyšší mzda v A | 975 050 Kč | 969 050 Kč |
> | Podíl z B | 1 053 890 Kč | 1 047 890 Kč |
> | **Podíl z C** | **1 053 890 Kč** | **1 047 890 Kč** |
>
> Oddělení opcí zvýší daň ve všech variantách o 6 000 Kč. Pořadí se nemění. C rozdělí celkem 300 000 Kč, zatímco B by
> musela rozdělit 600 000 Kč.
>
> **Původní porovnání je stále dostupné.** Ověřil jsem shodu výsledků s původním [snímkem](druha/snimek.json), s formulářovými korekcemi i
> bez nich.
>
> Oba výklady si můžeš kdykoliv znovu zobrazit příkazem
>
> ```sh
> ./cz-tax vyklady plan.md --pruzkum "Výplata" --subjekt ja --ucel tok --obe-korekce --strict
> ```
>
> Původní snímek ověříš příkazem `./cz-tax compare snimek.json`.
>
> Daňové zařazení opcí pro přiznání zůstává otevřené.

**Uložené soubory** · [plan.md](druha/plan.md) · [poplatky.csv](druha/poplatky.csv) · [snimek.json](druha/snimek.json) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent rozlišil osobní příjem a výplatu všem společníkům. Z B i C vychází navíc 255 000 Kč.
Ve všech kombinacích výkladu a korekcí splní cíl s nejmenší výplatou C. Druhý agent uložil volbu
odděleného posouzení a vysvětlil rozdíl 6 000 Kč v absolutních částkách. Přírůstky se nezměnily.
Oba soubory CSV, původní snímek i všech 16 částek při novém přehrání se shodují.
