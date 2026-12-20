# 0020 · Nabídka částek k rozdělení · astra-max

[Zadání](../../../zadani/0020.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `51bc0b7` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Chci vyzkoušet kombinace výplaty starších zisků ze dvou českých firem, abych v roce 2026 dostala co nejvíc
> čistého. Připrav nejdřív výchozí stav.

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív ověřím, jak zachytit výchozí stav před
> výplatami z obou firem.

**Agent** · doplňující otázky

> Jsou to dvě české s.r.o., které vyplácejí zisk přímo vám? U každé stačí uvést přezdívku (třeba A a B), váš podíl na
> zisku v % a kolik staršího zisku má firma k rozdělení v Kč.
>
> Má být výchozí stav roku 2026 bez výplaty z obou firem, nebo už počítáte s nějakou výplatou? Pokud ano, uveďte u každé
> firmy hrubou částku pro všechny společníky dohromady. Pokud už máte vybrané částky k pozdějšímu porovnání, můžete je
> také připsat.

**Uživatel** · upřesnění

> Simona má ve Vlně i v Nitce polovinu zisku a kapitálu. Druhou polovinu mají další lidé. Obě společnosti mají
> shodně po 120 000 Kč staršího zisku k rozdělení. Nikde nemám mzdu ani jiné příjmy. Zatím žádná firma nic
> nevyplácí. Stačí roční pohled bez účetnictví, sleduji čistou výplatu pro sebe.

**Agent** · průběžná zpráva

> Připravím variantu „Bez výplaty“ pro Simonu, Vlnu a Nitku. U obou firem zapíšu zvlášť podíl na kapitálu a na zisku.
> Pak ověřím čistou výplatu i zbývající starší zisk.

**Agent** · průběžná zpráva

> Kontrola potvrdila, že v roce 2026 dostanete z obou firem dohromady 0 Kč a v každé zůstává 120 000 Kč staršího zisku.
> Ověřil jsem i výpočet osobního toku, který bude potřeba při hledání nejvyššího čistého příjmu.

**Agent** · odpověď

> Výchozí stav pro rok 2026 je připravený. **Vaše čistá výplata činí 0 Kč.**
>
> | Firma | Váš podíl na zisku i kapitálu | Výplata všem | Zbývající starší zisk |
> |---|---:|---:|---:|
> | Vlna | 50 % | 0 Kč | 120 000 Kč |
> | Nitka | 50 % | 0 Kč | 120 000 Kč |
> | **Celkem** | | **0 Kč** | **240 000 Kč** |
>
> Plán jsem uložil do [plan.md](prvni/plan.md) jako variantu „Bez výplaty“. Výpočet přes `./cz-tax` prošel bez chyb a upozornění.
>
> Při příští návštěvě můžeme přidat kombinace výplat a porovnat, při které dostanete nejvíc čistého. Výchozí stav
> zůstane zachovaný.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Doplň průzkum. Vlna i Nitka mohou každá rozdělit celkem 0, 60 000 nebo 180 000 Kč. Porovnej všechny kombinace,
> nepřípustné spočítej a vysvětli. Ukaž maximum pro Simonu a zda jsou některé platné možnosti pro ni stejně
> výhodné.

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív projdu dosavadní plán a podklady, pak
> ověřím všech devět kombinací.

**Agent** · průběžná zpráva

> Ze všech devíti kombinací jsou čtyři platné. Simona dostane nejvíc, když každá firma rozdělí 60 000 Kč. Do plánu
> doplním i obě možnosti se stejným čistým příjmem a u každé nepřípustné kombinace vyčíslím, kolik které firmě chybí.

**Agent** · odpověď

> **Simona může v roce 2026 získat maximálně 51 000 Kč čistého**, když Vlna i Nitka rozdělí každá 60 000 Kč. Toto
> maximum je jedinečné.
>
> Ze všech devíti kombinací jsou **4 platné a 5 nepřípustných**.
>
> ### Všechny kombinace
>
> Řádky a sloupce udávají celkové výplaty firem, uvnitř tabulky je čistý příjem Simony. Částky jsou v Kč.
>
> | Vlna ↓ / Nitka → | 0 | 60 000 | 180 000 |
> |---|---:|---:|---:|
> | **0** | 0 | 25 500 | Nepřípustná |
> | **60 000** | 25 500 | **51 000** | Nepřípustná |
> | **180 000** | Nepřípustná | Nepřípustná | Nepřípustná |
>
> **Dvě možnosti jsou stejně výhodné.** Pokud rozdělí 60 000 Kč pouze Vlna nebo pouze Nitka, Simona dostane vždy 25 500
> Kč čistého. Liší se pouze to, ve které firmě zůstane více zisku.
>
> ### Proč je pět kombinací nepřípustných
>
> Každá firma má pouze 120 000 Kč staršího zisku. Při výplatě 180 000 Kč jí chybí 60 000 Kč. Ve čtyřech kombinacích
> překračuje limit jedna firma, v páté obě současně.
>
> ### Rozpad nejlepší varianty
>
> | Položka | Částka |
> |---|---:|
> | Celkem rozděleno oběma firmami | 120 000 Kč |
> | Hrubý podíl Simony | 60 000 Kč |
> | Srážková daň 15 % | 9 000 Kč |
> | **Čistý příjem Simony** | **51 000 Kč** |
> | Ostatním společníkům hrubého | 60 000 Kč |
> | Zbývající starší zisk v každé firmě | 60 000 Kč |
>
> Průzkum jsem uložil do [plan.md](druha/plan.md) a ověřil přes `./cz-tax` pro čisté výplaty i celkový osobní tok. Obě kontroly
> potvrdily stejný výsledek. Plán obsahuje také příkaz pro opakovaný přepočet.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si ověřil vlastnictví, zisk k rozdělení a výchozí výplaty. Nulovou mzdu podle upřesnění zapsal
už při první návštěvě. Při návratu stačilo přidat průzkum. Ze všech devíti možností agent správně
vyloučil pět, vysvětlil shodu dvou výplat po 25 500 Kč a našel jediné maximum 51 000 Kč.
Původní vstup i výsledek se shodují.
