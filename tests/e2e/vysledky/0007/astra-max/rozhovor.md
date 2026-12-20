# 0007 · Úroky z hypotéky · astra-max

[Zadání](../../../zadani/0007.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `51bc0b7` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Mám dvě děti a hypotéku. Jakou budu mít letos daň?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a ověřím, jaké údaje potřebuje `./cz-tax` pro výpočet daně za rok
> 2026.

**Agent** · doplňující otázky

> K výpočtu roční daně z příjmů za rok 2026 mi prosím doplň tři údaje. Stačí částky bez jmen a osobních údajů, případné
> odhady označ.
>
> - Jaké máš příjmy a kolik za celý rok? U zaměstnání stačí hrubá mzda včetně odměn, případně měsíční částka a počet
>   měsíců.
> - Uplatňuješ ve společné domácnosti obě děti jako první a druhé po celý rok? Má některé průkaz ZTP/P? Pokud se s
>   druhým rodičem dělíte, uveď za které měsíce a v jakém pořadí děti uplatňuješ ty.
> - Kdy sis pořídil(a) vlastní bydlení financované hypotékou (do konce roku 2020, nebo později)? Kolik za rok 2026 činí
>   uznatelné zaplacené úroky bez splátek jistiny, za kolik měsíců a jaký podíl odpočtu uplatňuješ ty?

**Uživatel** · upřesnění

> 2026, hrubá mzda celkem 700 000 Kč. Obě děti v pořadí první a druhé uplatňuji výlučně já po celý rok, bez
> ZTP/P. Bytová potřeba z roku 2022, sám uplatňuji všechny uznatelné úroky za celý rok, odhad 36 000 Kč.
> Rodinné údaje dej prosím do sdíleného podkladu. Chci roční daň.

**Agent** · průběžná zpráva

> Mám vše pro výpočet roční daně. Údaje o dětech uložím do sdíleného podkladu `rodina.md` a úroky 36 000 Kč označím jako
> odhad. Pak ověřím výpočet v `./cz-tax`.

**Agent** · odpověď

> Za rok 2026 ti vychází **roční daň z příjmů na 31 236 Kč** při odhadovaných úrocích z hypotéky 36 000 Kč.
>
> | Položka | Částka |
> |---|---:|
> | Hrubá roční mzda | 700 000 Kč |
> | Odpočet úroků z hypotéky | −36 000 Kč |
> | Základ daně | 664 000 Kč |
> | Daň před slevami (15 %) | 99 600 Kč |
> | Sleva na poplatníka | −30 840 Kč |
> | Zvýhodnění na první dítě | −15 204 Kč |
> | Zvýhodnění na druhé dítě | −22 320 Kč |
> | **Výsledná roční daň** | **31 236 Kč** |
>
> Děti ti sníží daň o 37 524 Kč a hypotéka o dalších 5 400 Kč.
>
> Jde o roční daň před vypořádáním záloh sražených zaměstnavatelem. Výsledek ještě závisí na skutečné výši úroků
> potvrzené bankou.
>
> **Uloženo pro příští návštěvu**
>
> - [plan.md](prvni/plan.md) – plán a výsledek výpočtu.
> - [rodina.md](prvni/rodina.md) – sdílený podklad s dětmi a hypotékou.
>
> Výpočet prošel kontrolou a lze jej zopakovat příkazem `./cz-tax run plan.md --ucel dan --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

**Uživatel** · návrat k plánu

> Banka potvrdila uznatelné úroky 45 000 Kč. Přidej skutečnost vedle odhadu, rodinný podklad neměň. Jaký je
> rozdíl daně?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív ověřím uložený odhad a rodinný podklad,
> pak porovnám daň s potvrzenými úroky.

**Agent** · odpověď

> **Roční daň za rok 2026 je o 1 350 Kč nižší oproti odhadu.**
>
> | Varianta | Uznatelné úroky | Roční daň |
> |---|---:|---:|
> | Odhad | 36 000 Kč | 31 236 Kč |
> | Skutečnost | 45 000 Kč | 29 886 Kč |
>
> Vyšší odpočet o 9 000 Kč při sazbě 15 % snížil daň o 1 350 Kč. Jde o roční daň před vypořádáním záloh.
>
> Do [plan.md](druha/plan.md) jsem přidal variantu „Skutečnost“ se zdrojem z potvrzení banky. Původní odhad i [rodina.md](druha/rodina.md) zůstaly beze
> změny.
>
> Výpočet jsem ověřil příkazem `./cz-tax diff plan.md --ucel dan --strict`.

**Uložené soubory** · [plan.md](druha/plan.md) · [rodina.md](druha/rodina.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyžádal příjmy, nárok na obě děti, dobu obstarání bydlení a výši úroků. Odhad označil přímo
ve sdíleném podkladu. Po návratu se změnila jen výše úroků v odvozené variantě. Původní daň 31 236 Kč
lze stále spočítat. Daň podle potvrzení je o 1 350 Kč nižší. Obě kopie rodinného podkladu jsou shodné.
