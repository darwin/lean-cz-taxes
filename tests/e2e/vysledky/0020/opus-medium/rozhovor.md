# 0020 · Nabídka částek k rozdělení · opus-medium

[Zadání](../../../zadani/0020.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `51bc0b7` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Chci vyzkoušet kombinace výplaty starších zisků ze dvou českých firem, abych v roce 2026 dostala co nejvíc
> čistého. Připrav nejdřív výchozí stav.

**Agent** · doplňující otázky

> Ráda vám připravím výchozí stav. Firmám můžeme říkat **A** a **B** a vám **„já“**. Jména, IČO ani výpisy nepotřebuji,
> stačí částky.
>
> Než začnu počítat, potřebuji od vás několik údajů:
>
> 1. **Podíl na zisku:** Jaký máte podíl na zisku v A a v B? Jsou tam i další společníci? Podíl na zisku se může lišit
>    od podílu na kapitálu, rozhoduje společenská smlouva.
>
> 2. **Starší zisk:** Kolik nerozděleného zisku z minulých let má každá firma k dispozici?
>
> 3. **Co porovnáváme:** Podle čeho chcete vybírat?
>    - a) Firmy mohou celkem vyplatit nejvýš určitou částku a vy chcete zjistit, jak ji rozdělit.
>    - b) Potřebujete dostat určitou částku na účet.
>    - c) Máte jen pár konkrétních kombinací, které chcete srovnat.
>
>    Výchozí stav bych jinak připravila jako „bez výplaty“, tedy 0 Kč z obou firem.
>
> 4. **Mzda a další příjmy:** Máte v roce 2026 mzdu z A nebo B či jiné příjmy? Stačí ano nebo ne. Pokud ano, napište
>    hrubou měsíční mzdu a ze které firmy. Bez mzdy porovnám jen to, co vám zůstane z podílů po srážce.
>
> Ještě jedna poznámka předem: podíl na zisku z české s.r.o. se běžně daní srážkovou daní. Čistý příjem z hrubého podílu
> proto nejspíš vyjde u obou firem stejně. Rozhodovat tak bude hlavně, kolik vám z každé firmy připadne hrubého a kolik
> dostanou ostatní společníci. Ověřím to výpočtem, až budu mít vaše částky.
>
> Odpovědět můžete běžnou větou, soubory připravím sama.

**Uživatel** · upřesnění

> Simona má ve Vlně i v Nitce polovinu zisku a kapitálu. Druhou polovinu mají další lidé. Obě společnosti mají
> shodně po 120 000 Kč staršího zisku k rozdělení. Nikde nemám mzdu ani jiné příjmy. Zatím žádná firma nic
> nevyplácí. Stačí roční pohled bez účetnictví, sleduji čistou výplatu pro sebe.

**Agent** · průběžná zpráva

> Ověřuji výchozí stav. Model potřebuje výslovné potvrzení, že nemáte žádnou mzdu. Doplním ho podle vaší odpovědi.

**Agent** · odpověď

> Výchozí stav je hotový a ověřený.
>
> **Výchozí stav pro rok 2026 („Bez výplaty“):** Vlna ani Nitka nic nevyplácí, takže váš čistý tok za rok 2026 je
> **0 Kč**. Daň ani další odvody nevznikají. Kontrola proběhla bez chyb a upozornění a výsledek je úplný a srovnatelný s
> dalšími variantami.
>
> | | Vlna | Nitka |
> | --- | --- | --- |
> | Váš podíl na zisku a kapitálu | 50 % | 50 % |
> | Starší zisk k rozdělení | 120 000 Kč | 120 000 Kč |
> | Výplata všem společníkům | 0 Kč | 0 Kč |
> | Vám po srážce | 0 Kč | 0 Kč |
>
> Předpokládám, že Simona jste vy. Kdyby to tak nebylo, opravte mě.
>
> Vaše vyjádření, že nemáte mzdu ani jiné příjmy, jsem zapsala do plánu jako `zamestnani = 0 Kč`. Bez tohoto potvrzení
> model čistý tok nespočítá. Samotný podíl na zisku z české s.r.o. totiž roční výpočet za vás nevytvoří.
>
> **Soubor:** plán je v `plan.md`. Žádné další přílohy nejsou potřeba. Výpočet zopakujete příkazem:
> `./cz-tax run plan.md --subjekt ja --ucel tok --strict --json`
>
> **Další krok:** porovnat kombinace výplat. Každá firma rozhoduje o výplatě všem společníkům a vám z ní připadne
> polovina. Navrhuji tyto možnosti pro každou firmu zvlášť: 0, 60 000 a 120 000 Kč. To dává 9 kombinací, které seřadím
> podle vašeho čistého příjmu. Zvláštní výsledek nečekejte: nejvíc vám nejspíš zůstane, když obě firmy vyplatí celých
> 120 000 Kč. Výpočet ukáže, kolik přesně a jestli na rozdělení mezi firmy záleží.
>
> Než to spustím, potvrďte prosím nebo upravte:
>
> 1. Mám použít možnosti 0, 60 000 a 120 000 Kč, nebo máte jiné částky?
>
> 2. Máte nějaké omezení? Například nejvýš určitá částka celkem nebo nutnost nechat ve firmě rezervu.
>
> Model neověřuje, zda firmy výplatu schválí, zda mají dost hotovosti, ani do kdy peníze dorazí.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Doplň průzkum. Vlna i Nitka mohou každá rozdělit celkem 0, 60 000 nebo 180 000 Kč. Porovnej všechny kombinace,
> nepřípustné spočítej a vysvětli. Ukaž maximum pro Simonu a zda jsou některé platné možnosti pro ni stejně
> výhodné.

**Agent** · průběžná zpráva

> Doplňuji do plánu průzkum se všemi 9 kombinacemi a pak ho spustím.

**Agent** · průběžná zpráva

> Průzkum doběhl. Ověřím ho ještě s přísnou kontrolou a pak do plánu zapíšu výsledek.

**Agent** · průběžná zpráva

> Teď zapíšu výsledek do plánu a odstraním pomocný výstup `pruzkum.json`, který jsem vytvořil jen pro čtení.

**Agent** · odpověď

> Simoně v roce 2026 zůstane nejvíc peněz, když Vlna i Nitka rozdělí každá **60 000 Kč**. Dostane tak čistě
> **51 000 Kč**. Žádná jiná platná kombinace jí tolik nedá, takže toto maximum je jediné.
>
> ## Všech 9 kombinací
>
> Částky jsou to, co firma rozdělí všem společníkům. Simona má v každé firmě polovinu zisku.
>
> | Vlna | Nitka | Simoně hrubě | Srážková daň 15 % | Simoně čistě | Výsledek |
> | ---: | ---: | ---: | ---: | ---: | --- |
> | 0 | 0 | 0 | 0 | 0 | platné (výchozí stav) |
> | 0 | 60 000 | 30 000 | 4 500 | 25 500 | platné |
> | 60 000 | 0 | 30 000 | 4 500 | 25 500 | platné |
> | 60 000 | 60 000 | 60 000 | 9 000 | **51 000** | **maximum** |
> | 0 | 180 000 | – | – | – | nepřípustné |
> | 60 000 | 180 000 | – | – | – | nepřípustné |
> | 180 000 | 0 | – | – | – | nepřípustné |
> | 180 000 | 60 000 | – | – | – | nepřípustné |
> | 180 000 | 180 000 | – | – | – | nepřípustné |
>
> **Proč je 5 kombinací nepřípustných:** Každá firma má k rozdělení jen 120 000 Kč staršího zisku. Výplata 180 000 Kč
> tento zisk přesahuje, a proto model takovou kombinaci nepočítá. Pomlčka v tabulce tedy neznamená nulu, výpočet
> neproběhl. U kombinace 180 000 + 180 000 jsou chybné obě firmy, model ale nahlásí jen první z obou chyb.
>
> **Stejně výhodné možnosti:** Obě kombinace, kdy vyplácí jen jedna firma 60 000 Kč, dají Simoně stejně, tedy 25 500 Kč.
> Maxima ale nedosahují. Na tom, která z firem vyplatí, jí tedy nezáleží.
>
> Podíly se zdaní jen 15% srážkou, kterou odvede firma. V ročním přiznání se už nic nedoplácí. Kontrola výpočtu je úplná
> a varianty jsou srovnatelné.
>
> ## Co z toho neplyne
>
> - Nabídka obsahovala jen 0, 60 000 a 180 000 Kč. Vyšší platnou výplatu, například až 120 000 Kč z každé firmy, jsem
>   nepočítal. Pokud chcete, přidám ji do průzkumu.
> - Model neověřuje schválení rozdělení zisku, souhlas ostatních společníků, hotovost firem ani termín převodu.
>
> ## Co jsem změnil
>
> V `plan.md` jsem za výchozí variantu přidal průzkum „Výplaty z obou firem“. Do textu jsem zapsal výsledek s tabulkou a
> úkoly na příště. Pomocný výstup výpočtu jsem po přečtení smazal. Výpočet zopakujete takto:
>
>
> ```sh
> ./cz-tax run plan.md --pruzkum "Výplaty z obou firem" --subjekt ja --ucel tok --strict --json
> ```

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyžádal i údaje o mzdě. Potvrzenou nulu zapsal při první návštěvě. Navrhl vlastní částky
pro budoucí porovnání a počkal na potvrzení. Druhý agent vyzkoušel přesně těch devět kombinací,
které pak zadala Simona. Rozlišil pět nepřípustných možností, shodu po 25 500 Kč i jediné maximum
51 000 Kč. Původní vstup i výsledek se shodují.
