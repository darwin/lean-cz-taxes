# 0008 · Zvýšení mzdy · astra-max

[Zadání](../../../zadani/0008.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Mám padesát tisíc měsíčně v práci, kolik mi zbude za rok?

**Agent** · průběžná zpráva

> Přečtu si místní návod `skills/cz-taxes/SKILL.md` a ověřím, co pro výpočet v `./cz-tax` potřebuji vědět.

**Agent** · doplňující otázky

> Je těch 50 000 Kč měsíčně hrubá mzda, nebo už čistá částka na účet? Jde o běžný pracovní poměr u jednoho
> zaměstnavatele se stejnou částkou všech 12 měsíců roku 2026? Pokud je to jinak, stačí uvést typ práce a částky za
> jednotlivá období.

**Uživatel** · upřesnění

> Rok 2026, běžný pracovní poměr u jediného zaměstnavatele, hrubého 50 000 Kč v každém z dvanácti měsíců.
> Podepsané prohlášení, bez doplatku do minima. Chci čistý tok po dani a pojistném zaměstnance, žádné další
> pohyby peněz.

**Agent** · průběžná zpráva

> Mám vše potřebné. Do `plan.md` zapíšu dvanáct hrubých mezd po 50 000 Kč a ověřím, kolik vám za rok 2026 zůstane po
> dani a pojistném zaměstnance.

**Agent** · odpověď

> Za rok 2026 vám zbude **471 240 Kč čistého**, tedy **39 270 Kč měsíčně**.
>
> | Položka | Měsíčně | Ročně |
> |---|---:|---:|
> | Hrubá mzda | 50 000 Kč | 600 000 Kč |
> | Daň po slevě na poplatníka | −4 930 Kč | −59 160 Kč |
> | Sociální pojištění | −3 550 Kč | −42 600 Kč |
> | Zdravotní pojištění | −2 250 Kč | −27 000 Kč |
> | **Čistá mzda** | **39 270 Kč** | **471 240 Kč** |
>
> Celkem na dani a pojistném odvedete 128 760 Kč ročně. Základní sleva na poplatníka 30 840 Kč je již započtená.
>
> Výpočet jsem ověřil a uložil do [plan.md](prvni/plan.md) pro příští návštěvu. Zopakovat jej můžete příkazem
> `./cz-tax run plan.md --ucel tok --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej nabídku zvýšit hrubou mzdu na 55 000 Kč od července 2026 včetně. O kolik se zvýší roční čistý tok?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejprve ověřím, jaká mzda je v plánu teď a co
> všechno vstupuje do ročního čistého toku.

**Agent** · průběžná zpráva

> Původní varianta s 50 000 Kč měsíčně zůstala zachovaná. Výpočet potvrdil, že od července vychází čistá mzda o 3 670 Kč
> měsíčně vyšší. Do plánu doplním roční srovnání a ověřím součet všech dvanácti výplat.

**Agent** · odpověď

> Roční čistý tok za rok 2026 se zvýší **o 22 020 Kč**.
>
> | Položka | Původní mzda | Nová nabídka |
> |---|---:|---:|
> | Roční hrubá mzda | 600 000 Kč | 630 000 Kč |
> | Daň a pojistné | 128 760 Kč | 136 740 Kč |
> | **Roční čistý tok** | **471 240 Kč** | **493 260 Kč** |
>
> Od července dostaneš měsíčně **42 940 Kč čistého**, tedy o 3 670 Kč více.
>
> Nabídku jsem uložil jako samostatnou variantu do [plan.md](druha/plan.md). Původní variantu jsem zachoval. Obě prošly kontrolou bez
> upozornění.
>
> Srovnání lze zopakovat příkazem `./cz-tax diff plan.md --ucel tok --strict`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent rozlišil hrubou a čistou mzdu a ověřil počet měsíců. Při návratu změnil pouze druhé pololetí.
Rozdíl 22 020 Kč odpovídá zvýšení čisté mzdy o 3 670 Kč za každý ze šesti měsíců.
Původní roční tok 471 240 Kč se nezměnil.
