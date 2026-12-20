# 0018 · Přidat jen jednomu zaměstnanci · astra-max

[Zadání](../../../zadani/0018.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> V české firmě máme dva zaměstnance. Zajímá mě za rok 2026 jejich čistý příjem, náklad pro firmu i daň firmy.

**Agent** · průběžná zpráva

> Nejdřív projdu místní návod `skills/cz-taxes/SKILL.md` a ověřím, jak `./cz-tax` počítá mzdy a daň firmy za rok 2026.
> Pak se zeptám na chybějící údaje.

**Agent** · doplňující otázky

> Jaké jsou údaje za rok 2026? Stačí označení A a B a částky v Kč.
>
> - U každého zaměstnance prosím uveďte druh pracovního vztahu, období práce, hrubou mzdu po měsících včetně odměn a kdy
>   měl u firmy podepsané prohlášení poplatníka. Při stálé mzdě stačí jedna měsíční částka. Pokud pracoval jen část
>   měsíce nebo měl výjimku ze zdravotního minima, připište to.
>
> - Jaký je výsledek hospodaření firmy před daní? Uveďte prosím, zda už v něm jsou mzdy A a B a odvody zaměstnavatele,
>   případně v jaké výši. Má firma nějaké úpravy základu daně nebo ztrátu k uplatnění?
>
> - Pro firemní část plánu prosím doplňte i dostupný starší zisk a kolik z něj firma rozděluje. Pokud je obojí nula,
>   stačí to uvést společně.

**Uživatel** · upřesnění

> Dílna Kruh má před náklady na obě mzdy výsledek 2 500 000 Kč, bez dalších úprav, žádný starší zisk ani výplata
> zisku. Karel 45 000 a Bára 36 000 Kč hrubého měsíčně. Oba celý rok v běžném pracovním poměru s prohlášením u
> nás. Bez dalších příjmů a zvýhodnění.

**Agent** · průběžná zpráva

> Mám vše potřebné. V `plan.md` propojím Karla a Báru s Dílnou Kruh. Z výsledku 2 500 000 Kč odečtu obě hrubé mzdy a
> pojistné zaměstnavatele jen jednou. Pak ověřím čistý příjem každého zaměstnance i daň firmy.

**Agent** · průběžná zpráva

> Součet 12 čistých výplat souhlasí u obou zaměstnanců s ročním výpočtem. Ověřil jsem i náklad firmy 1 300 536 Kč včetně
> pojistného. Do plánu doplním rozpis a výpočet daně ze zaokrouhleného základu.

**Agent** · odpověď

> Za rok 2026 dostanou oba zaměstnanci dohromady **775 128 Kč čistého**. Dílnu Kruh budou stát **1 300 536 Kč** a daň
> firmy vyjde na **251 790 Kč**.
>
> ### Mzdy zaměstnanců
>
> | Položka | Karel | Bára | Celkem |
> |---|---:|---:|---:|
> | Hrubá mzda měsíčně | 45 000 Kč | 36 000 Kč | 81 000 Kč |
> | **Čistá mzda měsíčně** | **35 600 Kč** | **28 994 Kč** | **64 594 Kč** |
> | Náklad firmy měsíčně | 60 210 Kč | 48 168 Kč | 108 378 Kč |
> | **Čistá mzda ročně** | **427 200 Kč** | **347 928 Kč** | **775 128 Kč** |
> | **Náklad firmy ročně** | **722 520 Kč** | **578 016 Kč** | **1 300 536 Kč** |
>
> Náklad firmy zahrnuje hrubé mzdy a sociální a zdravotní pojištění zaměstnavatele. Oba zaměstnanci uplatňují základní
> roční slevu 30 840 Kč.
>
> ### Výsledek firmy
>
> | Položka | Ročně |
> |---|---:|
> | Výsledek před mzdami | 2 500 000 Kč |
> | Hrubé mzdy | −972 000 Kč |
> | Pojistné zaměstnavatele | −328 536 Kč |
> | Zisk před daní | 1 199 464 Kč |
> | Zaokrouhlený základ daně | 1 199 000 Kč |
> | Daň firmy (21 %) | −251 790 Kč |
> | **Zisk po zdanění** | **947 674 Kč** |
>
> Jde o roční daňovou povinnost. Případný doplatek závisí na zaplacených zálohách.
>
> **Plán jsem uložil do [plan.md](prvni/plan.md)** včetně vstupů a podrobného rozpisu. Výpočet prošel všemi kontrolami
> bez upozornění. Další přílohy nejsou potřeba.
>
> Přepočet lze kdykoliv zopakovat příkazem `./cz-tax run plan.md --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Co když od července zvýšíme Karlovi měsíční hrubou mzdu na 50 000 Kč? Přidej variantu a porovnej dopad na oba
> zaměstnance i na roční náklad a daň firmy.

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív projdu uložený plán a ověřím, z jakých
> mezd a firemních údajů vychází.

**Agent** · průběžná zpráva

> Původní varianta „Základ“ zůstala beze změny. Přepočet ukazuje, že od července by Karel dostával o 3 670 Kč čistého
> měsíčně víc. Báře by zůstalo 28 994 Kč. Do plánu doplním roční srovnání včetně pojistného firmy a vlivu zaokrouhlení
> na její daň.

**Agent** · odpověď

> Od července 2026 by si Karel při zvýšení hrubé mzdy z 45 000 na 50 000 Kč polepšil **o 3 670 Kč čistého měsíčně**.
> Bářina mzda se nezmění.
>
> ### Dopad na zaměstnance
>
> | Položka | Původně | Po zvýšení | Rozdíl |
> |---|---:|---:|---:|
> | Karel čistého měsíčně od července | 35 600 Kč | 39 270 Kč | +3 670 Kč |
> | Karel čistého ročně | 427 200 Kč | 449 220 Kč | **+22 020 Kč** |
> | Bára čistého měsíčně | 28 994 Kč | 28 994 Kč | 0 Kč |
> | Bára čistého ročně | 347 928 Kč | 347 928 Kč | 0 Kč |
>
> ### Roční dopad na Dílnu Kruh
>
> | Položka | Původně | Po zvýšení | Rozdíl |
> |---|---:|---:|---:|
> | Hrubé mzdy | 972 000 Kč | 1 002 000 Kč | +30 000 Kč |
> | Pojistné zaměstnavatele | 328 536 Kč | 338 676 Kč | +10 140 Kč |
> | Celkové mzdové náklady | 1 300 536 Kč | 1 340 676 Kč | **+40 140 Kč** |
> | Daň firmy | 251 790 Kč | 243 390 Kč | **−8 400 Kč** |
> | Zisk po dani | 947 674 Kč | 915 934 Kč | **−31 740 Kč** |
>
> Po započtení úspory na dani tedy zvýšení mzdy sníží čistý zisk firmy o **31 740 Kč za rok 2026**.
>
> Do [plan.md](druha/plan.md) jsem přidal variantu „Karel od července 50 000 Kč“ i podrobné srovnání. Původní varianta zůstala
> zachována. Obě varianty prošly kontrolou bez upozornění.
>
> Přepočet lze zopakovat příkazem `./cz-tax run plan.md --strict`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent zjistil mzdy a výsledek před mzdovými náklady. Po změně Karlovy mzdy od července ukázal
měsíční i roční zvýšení čistého příjmu, Bářin výsledek zůstal shodný. Roční náklad firmy vzrostl
o 40 140 Kč a daň klesla z 251 790 Kč na 243 390 Kč. Původní varianta se dál přehrává beze změny.
