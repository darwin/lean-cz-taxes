# 0001 · Zakázka · astra-max

[Zadání](../../../zadani/0001.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Živnost mi letos vynesla 1,2 milionu. Používám paušál. Kolik mi zbyde po všem?

**Agent** · průběžná zpráva

> Nejdřív projdu místní návod `skills/cz-taxes/SKILL.md` a ověřím, které údaje potřebuje `./cz-tax` pro výpočet daně a
> pojistného za rok 2026.

**Agent** · doplňující otázky

> Jakou živnost provozujete a co znamená „paušál“? Uplatňujete v přiznání výdaje procentem z příjmů (kolik %), nebo
> platíte jednu měsíční paušální daň (které pásmo)?
>
> Je 1,2 milionu Kč za rok 2026 částka před výdaji, nebo zisk? Kolik vám skutečně přišlo od zákazníků a kolik jste za
> podnikání zaplatil bez daně z příjmů a pojistného?
>
> Šlo všech 12 měsíců o hlavní činnost s běžnými minimy pojistného? Pokud ne, uveďte prosím měsíce hlavní a vedlejší
> činnosti a případné výjimky z minim.

**Uživatel** · upřesnění

> Je to rok 2026 a běžná živnost s výdaji 60 %, hlavní celý rok s oběma minimy po všech 12 měsíců. Přišlo
> všech 1 200 000 Kč, zaplatil jsem 350 000 Kč. Počítej čistý tok po ročních odvodech.

**Agent** · průběžná zpráva

> Pro výpočet daně použiju 60% výdajový paušál. Z přijatých 1 200 000 Kč odečtu skutečně zaplacených 350 000 Kč a roční
> daň i obě pojistná. Plán uložím do `plan.md` a ověřím ho přes `./cz-tax`.

Skript po průběžné zprávě omylem přerušil klienta. V téže relaci jsme ho požádali o pokračování.

**Uživatel** · pokračování

> Pokračuj prosím podle už předaných údajů.

**Agent** · průběžná zpráva

> Mám vše potřebné. Ověřím v `./cz-tax` nastavení obou minim a výpočet čistého toku za rok 2026.

**Agent** · odpověď

> Za rok 2026 vám po skutečných výdajích a všech povinných odvodech zůstane **692 088 Kč čistého**, tedy v průměru
> **57 674 Kč měsíčně**.
>
> | Položka | Ročně |
> |---|---:|
> | Příjmy ze živnosti | 1 200 000 Kč |
> | Skutečné výdaje | −350 000 Kč |
> | Daň po slevě na poplatníka | −41 160 Kč |
> | Sociální pojištění | −77 088 Kč |
> | Zdravotní pojištění | −39 664 Kč |
> | **Čistý příjem** | **692 088 Kč** |
>
> Celkové roční odvody činí **157 912 Kč**.
>
> Díky 60% výdajovému paušálu uplatníte daňové výdaje 720 000 Kč, přestože jste skutečně utratil jen 350 000 Kč. Základ
> daně tak činí 480 000 Kč.
>
> Výpočet zahrnuje roční povinnosti. Případné doplatky či přeplatky závisejí na zaplacených zálohách.
>
> **Plán jsem uložil do [plan.md](prvni/plan.md)** a ověřil bez upozornění. Výpočet můžete kdykoliv zopakovat příkazem
> `./cz-tax run plan.md --ucel tok --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej nabídku za 100 000 Kč navíc, letos celou zaplacenou. Další náklady zaplatím 10 000 Kč, ostatní
> stejné. O kolik mi zbude víc?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív ověřím, z jakého plánu mám vycházet a jak
> jsou v něm započítané náklady.

**Agent** · průběžná zpráva

> Výpočet vychází na **77 576 Kč navíc**. Ověřil jsem, že se změnily jen tržby, přijaté peníze a zaplacené náklady. Do
> `plan.md` doplním rozpis obou variant vedle sebe.

**Agent** · odpověď

> **Za rok 2026 ti zbude o 77 576 Kč víc.**
>
> | Položka | Změna |
> |---|---:|
> | Příjem ze zakázky | +100 000 Kč |
> | Skutečné náklady | −10 000 Kč |
> | Daň z příjmů | −6 000 Kč |
> | Sociální pojištění | −6 424 Kč |
> | Zdravotní pojištění | 0 Kč |
> | **Čistý přínos** | **+77 576 Kč** |
>
> Při zachování 60% výdajového paušálu se základ daně zvýší jen o 40 000 Kč. Zdravotní pojištění zůstane na ročním
> minimu.
>
> Celkem ti tedy za rok zůstane **769 664 Kč** oproti původním 692 088 Kč.
>
> Obě varianty jsem uložil do [plan.md](druha/plan.md) a ověřil příkazem `./cz-tax diff plan.md --ucel tok --strict --detail`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent před výpočtem rozlišil oba významy paušálu, tržby a zisk. Vyžádal si skutečné platby
a rozsah hlavní činnosti. Z plánu po návratu vychází opět 692 088 Kč. Nová zakázka přidá
77 576 Kč. Rozpis vysvětluje i nezměněné zdravotní pojistné.
