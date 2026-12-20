# 0009 · Odhad pro rok 2028 · astra-max

[Zadání](../../../zadani/0009.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Zkus mi odhadnout odvody pro rok 2028 při příjmu 900 tisíc.

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a ověřím, jak umí `./cz-tax` pracovat s rokem 2028.

**Agent** · doplňující otázky

> Co představuje 900 000 Kč za rok 2028? U mzdy stačí potvrdit, jestli jde o 12 × 75 000 Kč hrubého. U OSVČ prosím uveď,
> jestli jde o tržby, nebo zisk, druh činnosti, výdaje či paušál a zda jde o hlavní činnost celý rok s běžnými minimy.
> Pokud jde o jiný příjem, stačí ho popsat.
>
> Pro rok 2028 potřebuje model předpoklad o průměrné a minimální mzdě v ČR. Mám použít pravidla roku 2027 a obě mzdy
> ponechat na úrovni roku 2027, nebo chceš zadat vlastní roční růst v procentech či částky pro rok 2028? Do odvodů
> zahrnu daň z příjmů i tvoje sociální a zdravotní pojištění.

**Uživatel** · upřesnění

> Běžná živnost celý rok hlavní, výdaje 60 %, dvanáct měsíců obou minim. Pravidla 2027, předpokládám růst
> průměrné mzdy 5 % a minimální 3 %. Jde mi o součet roční daně a obou pojistných.

**Agent** · průběžná zpráva

> Budu počítat s ročními tržbami 900 000 Kč a 60% výdajovým paušálem. Do `plan.md` zapíšu i oba předpoklady růstu mezd a
> ověřím, že `./cz-tax` zahrne daň i obě pojistná za všech 12 měsíců.

**Agent** · odpověď

> Pro rok 2028 ti při příjmu 900 000 Kč vycházejí **celkové roční odvody na 133 632 Kč**.
>
> | Položka | Ročně |
> |---|---:|
> | Daň z příjmů po slevě na poplatníka | 23 160 Kč |
> | Sociální pojištění | 66 531 Kč |
> | Zdravotní pojištění | 43 941 Kč |
> | **Celkem** | **133 632 Kč** |
>
> V průměru je to **11 136 Kč měsíčně**, tedy 14,85 % příjmů.
>
> Po uplatnění 60% výdajového paušálu činí základ daně 360 000 Kč. U obou pojistných se uplatní zákonná minima.
>
> Jde o odhad podle pravidel roku 2027 s předpokládaným růstem průměrné mzdy o 5 % a minimální mzdy o 3 %. Skutečné
> odvody se mohou změnit podle pravidel roku 2028.
>
> Plán včetně předpokladů a výsledků jsem uložil do [plan.md](prvni/plan.md). Výpočet prošel kontrolou a můžeš ho zopakovat příkazem
> `./cz-tax run plan.md --ucel odvody --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Při stejných předpokladech přidej variantu tržeb 950 000 Kč. O kolik vzrostou roční odvody?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejprve v uloženém plánu ověřím, se kterou
> variantou mám tržby 950 000 Kč porovnat.

**Agent** · odpověď

> Roční odvody za rok 2028 vzrostou podle odhadu **o 3 000 Kč**.
>
> | Roční odvody | Tržby 900 000 Kč | Tržby 950 000 Kč | Rozdíl |
> |---|---:|---:|---:|
> | Daň z příjmů | 23 160 Kč | 26 160 Kč | +3 000 Kč |
> | Sociální pojištění | 66 531 Kč | 66 531 Kč | 0 Kč |
> | Zdravotní pojištění | 43 941 Kč | 43 941 Kč | 0 Kč |
> | **Celkem** | **133 632 Kč** | **136 632 Kč** | **+3 000 Kč** |
>
> Při 60% výdajovém paušálu vzroste základ daně o 20 000 Kč. Obě pojistná zůstávají na minimu.
>
> Zachoval jsem původní předpoklady odhadu pro rok 2028, včetně pravidel roku 2027 a očekávaného růstu mezd.
>
> Novou variantu jsem uložil do [plan.md](druha/plan.md) a ověřil příkazem `./cz-tax diff plan.md --ucel odvody --strict --json`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyžádal druh příjmu i předpoklady růstu mezd. Obě varianty používají stejná pravidla
roku 2027 a růst o 5 % a 3 %. Výsledky 133 632 Kč a 136 632 Kč jsou výslovně odhady.
Zvýšila se pouze daň, obě pojistná zůstala stejná.
