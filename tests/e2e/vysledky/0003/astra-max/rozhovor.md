# 0003 · Prodej akcií · astra-max

[Zadání](../../../zadani/0003.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Dostal jsem nabídku 100 tisíc za akcie. Kolik za rok zaplatím na dani?

**Agent** · průběžná zpráva

> Nejdřív si projdu místní návod `skills/cz-taxes/SKILL.md` a ověřím, co pro výpočet daně z akcií potřebuje `./cz-tax`.

**Agent** · doplňující otázky

> Samotná nabídka se nedaní. Mám počítat s prodejem i přijetím peněz v roce 2026? Je 100 000 Kč celá prodejní cena před
> poplatky, nebo zisk po odečtení nákladů?
>
> Kolik byste za celý rok utržil za všechny prodané cenné papíry včetně této nabídky? Pro hranici 100 000 Kč se sčítají
> hrubé tržby u všech brokerů, včetně dlouho držených akcií.
>
> Jde o akcie koupené soukromě? U každého prodeje prosím uveďte, jak dlouho jste prodávané kusy držel, za kolik jste je
> koupil a jaké byly případné poplatky. Stačí částky a doby držby bez osobních údajů.

**Uživatel** · upřesnění

> Rok 2026, jediný letošní prodej, krátká držba bez časového osvobození. Nákup stál 50 000 Kč, další výdaje
> nejsou. K tomu roční hrubá mzda 640 000 Kč. Zajímá mě jen roční DPFO.

**Agent** · průběžná zpráva

> Nabídku beru jako prodejní cenu přesně 100 000 Kč. Ověřím v `./cz-tax`, jak se na této hranici uplatní osvobození a
> kolik vyjde roční daň ze mzdy a prodeje dohromady.

**Agent** · odpověď

> **Za rok 2026 zaplatíte na dani z příjmů celkem 65 160 Kč.** Prodej akcií vaši daň nezvýší.
>
> | Položka | Částka |
> |---|---:|
> | Hrubá roční mzda | 640 000 Kč |
> | Daň ze mzdy (15 %) | 96 000 Kč |
> | Sleva na poplatníka | −30 840 Kč |
> | Daň z prodeje akcií | 0 Kč |
> | **Roční DPFO** | **65 160 Kč** |
>
> Přestože nesplňujete časový test, prodej je osvobozený díky hodnotovému testu. Roční limit **100 000 Kč včetně** se
> vztahuje na prodejní cenu před odečtením nákladů.
>
> Pozor, už o korunu vyšší nabídka by znamenala ztrátu tohoto osvobození.
>
> Výpočet jsem ověřil a uložil do [plan.md](prvni/plan.md). Zopakovat jej můžete příkazem `./cz-tax run plan.md --ucel dan --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej variantu prodeje za 100 001 Kč. O kolik se změní DPFO a jak to vysvětlit?

**Agent** · průběžná zpráva

> Nejdřív si podle návodu `skills/cz-taxes/SKILL.md` projdu dosavadní plán a podklady. Pak pomocí `./cz-tax` porovnám
> původní prodej s variantou za 100 001 Kč.

**Agent** · průběžná zpráva

> Výpočet ukázal zvýšení roční daně o 7 500 Kč. Do `plan.md` jsem doplnil, proč se při překročení limitu započítá celý
> zisk z prodeje. Ještě ověřím uložený plán a zkontroluji, že se změnila jen prodejní cena.

**Agent** · odpověď

> **Roční DPFO za rok 2026 se zvýší o 7 500 Kč**, přestože prodejní cena vzroste jen o jednu korunu.
>
> | Prodejní cena | Zdanitelný zisk | Roční DPFO |
> |---|---:|---:|
> | 100 000 Kč | 0 Kč | 65 160 Kč |
> | 100 001 Kč | 50 001 Kč | 72 660 Kč |
>
> **Proč takový skok?** Limit 100 000 Kč podle § 4 odst. 1 písm. t) zákona o daních z příjmů se posuzuje podle celkových
> ročních tržeb z prodeje cenných papírů.
>
> Překročením limitu o jedinou korunu zaniká osvobození celého prodeje. Časový test také není splněn.
>
> - Prodejní cena po odečtení pořizovací ceny činí 100 001 − 50 000 = 50 001 Kč.
>
> - Po zaokrouhlení celkového základu daně na stokoruny dolů se základ zvýší o 50 000 Kč.
>
> - Dodatečná daň činí 15 % × 50 000 = **7 500 Kč**.
>
> Novou variantu jsem uložil do [plan.md](druha/plan.md) a původní zachoval. Obě varianty prošly kontrolou.
>
> Porovnání lze zopakovat příkazem `./cz-tax diff plan.md --ucel dan --strict`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si ověřil roční úhrn prodejů, držbu i pořizovací cenu. U druhé nabídky vysvětlil zvlášť
překročení hranice a výpočet zisku. Původní daň 65 160 Kč zůstala v plánu. Při prodeji za 100 001 Kč
vychází o 7 500 Kč víc.
