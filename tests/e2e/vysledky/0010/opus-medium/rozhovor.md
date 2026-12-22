# 0010 · Lednová dohoda · opus-medium

[Zadání](../../../zadani/0010.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám letos jen jednu dohodu na deset tisíc. Co se stane s daní?

**Agent** · průběžná zpráva

> Mám spočítané možné varianty dohody (DPP i DPČ, s prohlášením i bez něj). Teď kontroluju srážky a pojistné v rozpisu,
> pak se zeptám na to, co chybí.

**Agent** · doplňující otázky

> Na dani by to letos nakonec mělo vyjít na **0 Kč**. Zaměstnavatel vám ale mohl 1 500 Kč strhnout a ty se samy nevrátí.
>
> Daň 15 % z 10 000 Kč je 1 500 Kč a základní sleva na poplatníka (30 840 Kč za rok) ji celou pokryje. Záleží na tom,
> jestli jste u zaměstnavatele podepsali prohlášení poplatníka („růžový formulář“). U dohody o provedení práce (DPP) to
> vychází takto:
>
> | Jednorázová DPP na 10 000 Kč | Srazí se | Dostanete | Konečná daň |
> |---|---:|---:|---:|
> | S prohlášením | 0 Kč | 10 000 Kč | 0 Kč |
> | Bez prohlášení, přiznání nepodáte | 1 500 Kč | 8 500 Kč | 1 500 Kč |
> | Bez prohlášení, příjem uvedete v přiznání | 1 500 Kč | 8 500 Kč + vratka 1 500 Kč | 0 Kč |
>
> Pojistné se z DPP v této výši neplatí, pokud jste u téhož zaměstnavatele neměli ve stejném měsíci další příjem. U
> dohody o pracovní činnosti (DPČ) by se z 10 000 Kč sráželo i pojistné, takže byste dostali méně.
>
> Počítám s tím, že jste letos jiný příjem neměli. Abych mohl připravit plán, potřebuji vědět:
>
> 1. Je to **DPP, nebo DPČ**?
>
> 2. Je 10 000 Kč **jednorázově za celý rok, nebo každý měsíc**? Ve kterých měsících to bylo?
>
> 3. **Podepsali jste** u tohoto zaměstnavatele na letošek **prohlášení poplatníka**? Pokud nevíte, kolik vám přišlo na
>    účet?
>
> Zatím jsem žádný plán neuložil. Po vaší odpovědi výpočet upřesním a zapíšu ho do `plan.md`.

**Uživatel** · upřesnění

> Jde o jedinou DPP za leden 2026, jeden zaměstnavatel, 10 000 Kč hrubého, bez podepsaného prohlášení. Ostatní
> příjmy nemám. Jde mi jen o celkovou daň včetně částky mimo přiznání. Nejprve nech dohodu mimo přiznání.

**Agent** · odpověď

> Když dohoda zůstane mimo přiznání, je vaše celková daň za rok 2026 **1 500 Kč**.
>
> Bez podepsaného prohlášení se z lednové DPP sráží 15 % z 10 000 Kč. Srážkou je daň vyřízená, takže vám zůstane 8 500
> Kč. Sleva na poplatníka se v tomto případě nepoužije. Pojistné se z dohody neplatí a přiznání podávat nemusíte.
>
> | Možnost | Celková daň | Zůstane vám |
> |---|---:|---:|
> | **Dohoda mimo přiznání** (výchozí) | **1 500 Kč** | 8 500 Kč |
> | Dohoda v přiznání (pro srovnání) | 0 Kč | 10 000 Kč po vrácení daně |
>
> Kdybyste dohodu do přiznání dobrovolně zahrnuli, sleva na poplatníka by daň celou pokryla a 1 500 Kč byste mohli
> dostat zpět. Potřebovali byste k tomu potvrzení zaměstnavatele o příjmu a sražené dani.
>
> Částka 1 500 Kč je vypočtená z vašich údajů. Skutečnou srážku si ověřte na výplatním lístku nebo v potvrzení.
>
> Obě možnosti jsem uložil do `plan.md`, přílohy nejsou potřeba. Výpočet zopakujete příkazem:
>
> `./berne spocitej plan.md --ucel dan-celkem --striktni`
>
> Příště stačí rozhodnout, jestli chcete o vrácení 1 500 Kč požádat v přiznání za rok 2026.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej hypotézu, že zahrnu srážku ze všech takových příjmů do přiznání. Jak se změní celková daň?

**Agent** · průběžná zpráva

> Plán už podobnou variantu obsahuje, takže ji ověřím a přepočítám.

**Agent** · průběžná zpráva

> Složený příkaz neprošel schválením, spustím tedy kontroly jednotlivě.

**Agent** · odpověď

> **Celková daň za rok 2026 klesne z 1 500 Kč na 0 Kč, tedy o 1 500 Kč.**
>
> | | Dohoda mimo přiznání | Dohoda v přiznání |
> |---|---:|---:|
> | Základ daně v přiznání | 0 Kč | 10 000 Kč |
> | Daň před slevou | 0 Kč | 1 500 Kč |
> | Uplatněná základní sleva | 0 Kč | 1 500 Kč |
> | Daň v přiznání | 0 Kč | 0 Kč |
> | Konečná srážka mimo přiznání | 1 500 Kč | 0 Kč |
> | **Celková daň** | **1 500 Kč** | **0 Kč** |
>
> **Proč:** Mimo přiznání je sražených 1 500 Kč konečná daň a slevu na ni nelze uplatnit. Po zahrnutí do přiznání se
> příjem zdaní v ročním základu a celou daň pokryje základní sleva 30 840 Kč. Sražená částka se pak započte na daň,
> takže by se ti měla vrátit jako přeplatek.
>
> **Z čeho výpočet vychází:**
>
> - Lednová dohoda na 10 000 Kč hrubého bez podepsaného prohlášení je tvůj jediný příjem v roce 2026. „Všechny takové
>   příjmy“ jsou tedy jen tato dohoda.
>
> - Srážka 1 500 Kč je zatím vypočtená, ne doložená. Výši přeplatku proto model nepotvrzuje.
>
> - Povinnost podat přiznání ti podle modelu nevzniká. Pro vrácení srážky bys ho ale musel(a) podat dobrovolně.
>
> **Změna v plánu:** Hypotéza už v `plan.md` byla jako varianta „Dohoda v přiznání“, takže jsem ji nezdvojoval. Doplnil
> jsem k ní popis a výsledek, údaje pro výpočet se nezměnily. Výchozí zůstává „Dohoda mimo přiznání“.
>
> Pokud se rozhodneš pro přiznání, vyžádej si od zaměstnavatele potvrzení o příjmu a sražené dani. Chceš tuto variantu v
> plánu nastavit jako zvolenou?

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent ukázal, za jakých podmínek vyjde daň nulová a kdy zůstane srážka konečná. Zeptal se na druh
dohody, měsíce a podpis prohlášení. Po upřesnění ponechal jako výchozí DPP mimo přiznání a uložil
i druhou možnost. Nový agent obě přepočítal a rozlišil snížení celkové daně z 1 500 Kč na nulu
od skutečného přeplatku, pro který chybí potvrzení o srážce.
