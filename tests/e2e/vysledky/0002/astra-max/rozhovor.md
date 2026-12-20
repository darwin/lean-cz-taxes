# 0002 · Dary · astra-max

[Zadání](../../../zadani/0002.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Vydělal jsem v zaměstnání 600 tisíc. Budu doplácet daň?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a ověřím, co k výpočtu případného doplatku potřebuje `./cz-tax`.

**Agent** · doplňující otázky

> Za který rok počítáme daň? Je 600 000 Kč celková hrubá zdanitelná mzda za celý rok, nebo jde o čistou částku či jen
> část roku?
>
> Kolik vám zaměstnavatel za stejný rok celkem srazil na zálohách na daň z příjmů? Stačí částka z potvrzení o
> zdanitelných příjmech, bez pojistného a osobních údajů. Pokud ji zatím neznáte, stačí to říct.

**Uživatel** · upřesnění

> Hrubá mzda za celý rok 2026, jediný příjem. Podle potvrzení na zálohách sraženo 62 000 Kč. Žádné jiné platby
> ani vyplacené bonusy.

**Agent** · průběžná zpráva

> Teď mám oba roční údaje. Zapíšu je do `plan.md` a pomocí `./cz-tax` ověřím roční daň i rozdíl proti sraženým zálohám.

**Agent** · odpověď

> Ne, za rok 2026 nebudete nic doplácet. Naopak vám vychází **přeplatek 2 840 Kč**.
>
> | Položka | Částka |
> |---|---:|
> | Hrubá roční mzda | 600 000 Kč |
> | Daň před slevou (15 %) | 90 000 Kč |
> | Sleva na poplatníka | −30 840 Kč |
> | Výsledná roční daň | 59 160 Kč |
> | Sražené zálohy | 62 000 Kč |
> | **Přeplatek** | **2 840 Kč** |
>
> Výpočet jsem ověřil pomocí `./cz-tax` a uložil do [plan.md](prvni/plan.md) pro příští návštěvu. Žádné další přílohy nejsou potřeba.
> Nic jsem neodeslal.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej možnost, že potvrzení o uznatelných darech ukáže 20 000 Kč. Kolik by činil přeplatek oproti prvnímu
> výpočtu?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív dohledám první výpočet, abych mohl
> porovnat přeplatky za stejných podmínek.

**Agent** · odpověď

> Pokud potvrzení doloží uznatelné dary ve výši 20 000 Kč, přeplatek za rok 2026 by činil
> **5 840 Kč, tedy o 3 000 Kč více** oproti prvnímu výpočtu.
>
> | Varianta | Daň po slevě | Přeplatek |
> |---|---:|---:|
> | Původní bez darů | 59 160 Kč | 2 840 Kč |
> | S dary 20 000 Kč | 56 160 Kč | **5 840 Kč** |
>
> Odpočet darů při sazbě 15 % sníží daň o 3 000 Kč.
>
> Obě varianty jsem ověřil pomocí `./cz-tax` a uložil do [plan.md](druha/plan.md). Původní výpočet zůstává zachovaný, dary jsou vedené
> jako zatím nepotvrzená možnost.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent nejprve ověřil význam částky a získal výši záloh z potvrzení. Správně označil záporný
doplatek jako přeplatek. Při návratu zůstala původní částka 2 840 Kč v plánu. Podmíněnou variantu
s přeplatkem 5 840 Kč lze přehrát zvlášť.
