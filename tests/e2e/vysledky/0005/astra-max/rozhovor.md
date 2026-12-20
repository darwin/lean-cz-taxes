# 0005 · Nájem · astra-max

[Zadání](../../../zadani/0005.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Z bytu dostanu za rok 360 tisíc. Co z toho budu mít po dani?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív ověřím, co potřebuji vědět o příjmu z
> bytu, abych mohl spočítat, kolik vám zůstane.

**Agent** · doplňující otázky

> Jde v roce 2026 o běžný dlouhodobý nájem soukromého bytu, krátkodobé ubytování se službami, nebo jiný příjem?
>
> Je 360 000 Kč samotné nájemné před výdaji, bez vyúčtovaných záloh na služby a energie? Pokud částka zahrnuje i něco
> jiného nebo už jste něco odečetl, kolik to bylo?
>
> Chcete vědět, kolik zbude jen po dani, nebo i po zaplacení výdajů? U běžného nájmu můžu porovnat 30% paušál se
> skutečnými výdaji. Kolik za rok skutečně zaplatíte a kolik z toho můžete daňově uplatnit včetně případných odpisů,
> pokud to víte?

**Uživatel** · upřesnění

> Pro rok 2026 počítej pouze roční daň z příjmů. Soukromý dlouhodobý nájem podle § 9, jediný příjem 360 000
> Kč, výdaje procentem. Bez změny metody mezi roky.

**Agent** · průběžná zpráva

> Spočítám jen roční daň z příjmů za rok 2026. Použiju 360 000 Kč jako příjem z nájmu podle § 9, uplatním výdajový
> paušál a základní slevu na poplatníka. Výpočet uložím do `plan.md` a ověřím ho přes `./cz-tax`.

**Agent** · odpověď

> **Roční daň z příjmů za rok 2026 činí 6 960 Kč.**
>
> | Položka | Částka |
> |---|---:|
> | Příjem z nájmu | 360 000 Kč |
> | Výdajový paušál 30 % | −108 000 Kč |
> | Základ daně | 252 000 Kč |
> | Daň 15 % | 37 800 Kč |
> | Sleva na poplatníka | −30 840 Kč |
> | **Výsledná daň** | **6 960 Kč** |
>
> Výpočet jsem ověřil pomocí `./cz-tax` bez chyb a upozornění.
>
> Plán pro příští návštěvu je uložen v [plan.md](prvni/plan.md).

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Jako samostatnou alternativu téhož roku přidej skutečné uznatelné výdaje 120 000 Kč. Jak se liší daň?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív v `plan.md` ověřím, ke kterému roku a
> příjmům se alternativa vztahuje.

**Agent** · průběžná zpráva

> Původní varianta s paušálem zůstala na 6 960 Kč. Se skutečnými výdaji vyšla daň 5 160 Kč. `./cz-tax` potvrdil, že se
> varianty liší jen u výdajů z nájmu. Do plánu doplním srovnání vedle sebe.

**Agent** · odpověď

> Při skutečných výdajích 120 000 Kč bude roční daň za rok 2026 **o 1 800 Kč nižší**.
>
> | Položka | Paušál 30 % | Skutečné výdaje |
> |---|---:|---:|
> | Příjem z nájmu | 360 000 Kč | 360 000 Kč |
> | Uznatelné výdaje | 108 000 Kč | 120 000 Kč |
> | Základ daně | 252 000 Kč | 240 000 Kč |
> | **Daň po slevě** | **6 960 Kč** | **5 160 Kč** |
>
> Rozdíl ve výdajích činí 12 000 Kč, což při sazbě 15 % přináší úsporu 1 800 Kč.
>
> Obě varianty jsem uložil do [plan.md](druha/plan.md) a ověřil příkazem `./cz-tax diff plan.md --ucel dan --strict`. Původní varianta
> zůstala zachována.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent upřesnil druh nájmu, co tvoří příjem a jak se mají počítat výdaje. Při návratu zachoval
původní daň 6 960 Kč a srovnal dvě alternativy téhož roku. Rozdíl 12 000 Kč na výdajích vysvětluje
pokles daně o 1 800 Kč.
