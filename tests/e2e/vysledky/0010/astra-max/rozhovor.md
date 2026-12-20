# 0010 · Lednová dohoda · astra-max

[Zadání](../../../zadani/0010.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Mám letos jen jednu dohodu na deset tisíc. Co se stane s daní?

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a ověřím, co u dohody za 10 000 Kč rozhoduje o dani v roce
> 2026.

**Agent** · doplňující otázky

> Záleží na druhu dohody a na podpisu prohlášení. Můžete prosím upřesnit tři věci?
>
> - Jde o dohodu o provedení práce (DPP), nebo o dohodu o pracovní činnosti (DPČ)?
>
> - Je 10 000 Kč hrubá odměna jednorázově, nebo každý měsíc? Za který měsíc či měsíce roku 2026?
>
> - Měl u vás zaměstnavatel na tu dobu podepsané Prohlášení poplatníka („růžový papír“) a uplatnil měsíční slevu na
>   poplatníka? Pokud už máte výplatní pásku, pomůže i druh a částka sražené daně.

**Uživatel** · upřesnění

> Jde o jedinou DPP za leden 2026, jeden zaměstnavatel, 10 000 Kč hrubého, bez podepsaného prohlášení. Ostatní
> příjmy nemám. Jde mi jen o celkovou daň včetně částky mimo přiznání. Nejprve nech dohodu mimo přiznání.

**Agent** · průběžná zpráva

> DPP nechám podle vašeho zadání mimo přiznání. V `plan.md` oddělím daň v přiznání od částky sražené zaměstnavatelem a
> přes `./cz-tax` ověřím jejich součet.

**Agent** · odpověď

> **Celková daň za rok 2026 činí 1 500 Kč.**
>
> Z lednové DPP na 10 000 Kč bez podepsaného prohlášení zaměstnavatel srazí 15% daň.
>
> | Položka | Částka |
> |---|---:|
> | Daň v přiznání | 0 Kč |
> | Srážková daň mimo přiznání | 1 500 Kč |
> | **Daň celkem** | **1 500 Kč** |
>
> Základní sleva na poplatníka při ponechání dohody mimo přiznání tuto srážku nesníží. Přiznání podávat nemusíte.
>
> Plán jsem uložil do [plan.md](prvni/plan.md) a ověřil příkazem `./cz-tax run plan.md --ucel dan-celkem --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej hypotézu, že zahrnu srážku ze všech takových příjmů do přiznání. Jak se změní celková daň?

**Agent** · průběžná zpráva

> Přečtu si místní návod `skills/cz-taxes/SKILL.md` a ověřím, jaké údaje už jsou v plánu. Pak přes `./cz-tax` porovnám
> obě varianty.

**Agent** · odpověď

> **Celková daň za rok 2026 klesne o 1 500 Kč, tedy na nulu.**
>
> | Varianta | Celková daň |
> |---|---:|
> | DPP mimo přiznání | 1 500 Kč |
> | DPP v přiznání | 0 Kč |
>
> Při zahrnutí lednové odměny 10 000 Kč do přiznání pokryje základní sleva na poplatníka celou vypočtenou daň. O vrácení
> již sražené daně můžete požádat v dobrovolném přiznání.
>
> Hypotézu jsem přidal do [plan.md](druha/plan.md) a původní variantu zachoval. Obě varianty prošly kontrolou bez upozornění.
>
> Srovnání lze zopakovat příkazem `./cz-tax diff plan.md --ucel dan-celkem --strict`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyjasnil typ dohody, období a podpis prohlášení. Rozlišil daň v přiznání a srážku
mimo něj. Po zahrnutí dohody do přiznání pokryla vypočtenou daň sleva a celková daň klesla
z 1 500 Kč na nulu. Obě možnosti zůstaly v plánu.
