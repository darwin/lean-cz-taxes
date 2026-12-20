# 0006 · Přenos ztráty · astra-max

[Zadání](../../../zadani/0006.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Při zaměstnání se mi loni podnikání propadlo do ztráty. Jak se projeví letos?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív ověřím, jak se ztráta z podnikání za rok
> 2025 může projevit v roce 2026 při souběhu se zaměstnáním.

**Agent** · průběžná zpráva

> Ztráta z podnikání za rok 2025 vám nemůže snížit základ daně ze mzdy. Pokud letos podnikáte se ziskem, můžete proti
> němu uplatnit dosud nevyužitou část daňové ztráty. Pro výpočet úspory potřebuji údaje za oba roky.

**Agent** · doplňující otázky

> Jakou jste měl v letech 2025 a 2026 roční hrubou mzdu, příjmy z podnikání a daňově uznatelné výdaje? Uveďte prosím i
> druh činnosti a způsob uplatnění výdajů. Pro rok 2026 stačí označený odhad.
>
> Zbývá vám k uplatnění celá daňová ztráta z roku 2025, nebo jste už část využil třeba zpětně? Pokud znáte částku z
> přiznání nebo zbývající částku, uveďte ji prosím.

**Uživatel** · upřesnění

> Jde o rok 2025 a 2026, v každém roční hrubá mzda 600 000 Kč, celoroční vedlejší živnost, zdravotní minimum
> nula měsíců. Skutečné daňové výdaje vždy 200 000 Kč, tržby 120 000 Kč a 250 000 Kč. Vzniklou ztrátu mohu
> celou uplatnit. Počítej navazující roky, stačí roční daň a přenos ztráty.

**Agent** · průběžná zpráva

> Propojím roky 2025 a 2026 v `plan.md`. Ověřím, kolik z celé dostupné ztráty lze letos skutečně využít, kolik zbude a
> jak se odpočet projeví na roční dani.

**Agent** · průběžná zpráva

> Výpočet potvrdil, že z dostupných 80 000 Kč letos využijete 50 000 Kč. Ověřil jsem i daň bez odpočtu. Rozdíl činí 7
> 500 Kč a do roku 2027 zbývá 30 000 Kč. Výsledek teď doplním do plánu.

**Agent** · odpověď

> **Za rok 2026 díky loňské ztrátě ušetříte na dani 7 500 Kč.** Do dalších let vám zbude ztráta 30 000 Kč.
>
> | Položka | 2025 | 2026 |
> |---|---:|---:|
> | Hrubá mzda | 600 000 Kč | 600 000 Kč |
> | Výsledek podnikání | −80 000 Kč | +50 000 Kč |
> | Uplatněná minulá ztráta | 0 Kč | 50 000 Kč |
> | **Roční daň po slevě** | **59 160 Kč** | **59 160 Kč** |
> | Ztráta do dalšího roku | 80 000 Kč | 30 000 Kč |
>
> Ztrátu nelze odečíst od mzdy. Letos proto využijete jen 50 000 Kč, což pokryje celý zisk z podnikání. Bez odpočtu by
> letošní daň činila 66 660 Kč.
>
> Zbývajících **30 000 Kč můžete uplatnit v letech 2027 až 2030**, pokud budete mít dostatečný základ daně z podnikání
> nebo jiných příjmů podle § 7 až 10.
>
> Plán jsem uložil do [plan.md](prvni/plan.md) a ověřil oba navazující roky. Přepočet lze zopakovat příkazem
> `./cz-tax years plan.md --ucel dan --strict --json`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Doplň navazující rok 2027, tržby 300 000 Kč, ostatní stejné. Kolik zbývající ztráty se použije a jaká vyjde
> daň?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív ověřím, kolik ztráty zůstalo v uloženém
> plánu a které údaje se přenesou do roku 2027.

**Agent** · odpověď

> V roce 2027 se uplatní **celá zbývající ztráta 30 000 Kč**. Roční daň z příjmů po slevě na poplatníka vyjde na
> **69 660 Kč**.
>
> | Položka | Částka |
> |---|---:|
> | Mzda | 600 000 Kč |
> | Tržby živnosti | 300 000 Kč |
> | Skutečné výdaje | −200 000 Kč |
> | Uplatněná ztráta | −30 000 Kč |
> | Základ daně | 670 000 Kč |
> | Daň 15 % | 100 500 Kč |
> | Sleva na poplatníka | −30 840 Kč |
> | **Výsledná daň** | **69 660 Kč** |
>
> Ztráta sníží daň o 4 500 Kč. Do roku 2028 zbývá **0 Kč**.
>
> Doplnil jsem [plan.md](druha/plan.md) a ověřil návaznost všech tří let příkazem `./cz-tax years plan.md --ucel dan --strict --json`.
> Předchozí výsledky zůstaly beze změny.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na výsledky obou let i část ztráty dostupnou k uplatnění. V prvním plánu ukázal,
proč ze ztráty 80 000 Kč zbývá 30 000 Kč. Po návratu navázal rok 2027, který zbytek vyčerpal.
Daň 69 660 Kč souhlasí a první dva roky lze přepočítat se stejnými výsledky.
