# 0009 · Odhad pro rok 2028 · opus-medium

[Zadání](../../../zadani/0009.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Zkus mi odhadnout odvody pro rok 2028 při příjmu 900 tisíc.

**Agent** · doplňující otázky

> Prošel jsem návod a ověřil, jak nástroj počítá rok 2028. Zatím jsem nic nepočítal ani neukládal, protože výsledek
> závisí na třech věcech, které potřebuji od vás.
>
> 1. **Z čeho těch 900 tisíc bude?**
>    - **Zaměstnání:** je to hrubá mzda za celý rok, rozložená rovnoměrně do 12 měsíců u jednoho zaměstnavatele?
>    - **Živnost (OSVČ):** jsou to roční tržby, nebo zisk po odečtení výdajů? O jakou činnost jde (řemeslo, jiná
>      živnost, svobodné povolání)? Chcete výdaje procentem z příjmů, skutečné výdaje (v jaké výši), nebo paušální daň?
>      Půjde o hlavní činnost po celý rok?
>    - **Něco jiného**, třeba nájem, podíl na zisku nebo kombinace: stačí krátce popsat.
>
> 2. **Jaký růst mezd mám předpokládat?** Nástroj má pravidla jen do roku 2027, takže rok 2028 bude odhad podle nich.
>    Potřebuji k němu roční růst **průměrné** a **minimální** mzdy v procentech, případně přímo částky pro rok 2028.
>    Pokud vlastní odhad nemáte, navrhuji pracovně 5 % u obou. Je to jen můj ilustrativní předpoklad, ne prognóza.
>    Souhlasíte?
>
> 3. **Co má být ve výsledku?** Pod „odvody“ bych zahrnul daň z příjmů, sociální i zdravotní pojištění. Vyhovuje to tak?
>    U zaměstnání mi ještě řekněte, zda chcete vidět i pojistné, které platí zaměstnavatel.
>
> Počítám s českou rezidencí a základní slevou na poplatníka, bez dalších příjmů, slev a odpočtů.
>
> Stačí krátká odpověď, například: „Zaměstnání, hrubá mzda, 5 % u obou, bez zaměstnavatele.“ Potom odhad spočítám a
> uložím do `plan.md`.

**Uživatel** · upřesnění

> Běžná živnost celý rok hlavní, výdaje 60 %, dvanáct měsíců obou minim. Pravidla 2027, předpokládám růst
> průměrné mzdy 5 % a minimální 3 %. Jde mi o součet roční daně a obou pojistných.

**Agent** · průběžná zpráva

> Rozumím, 900 tisíc beru jako roční tržby. Zapíšu plán a ověřím ho.

**Agent** · odpověď

> **Za rok 2028 vychází daň a obě pojistná odhadem na 133 632 Kč**, tedy v průměru asi 11 136 Kč měsíčně.
>
> | Položka | Kč za rok |
> |---|---:|
> | Daň z příjmů po slevě na poplatníka | 23 160 |
> | Důchodové pojistné | 66 531 |
> | Zdravotní pojistné | 43 941 |
> | **Celkem** | **133 632** |
>
> **Proč to tak vychází**
>
> - **Daň:** po odečtení 60 % výdajů zbude základ 360 000 Kč. Daň 15 % je 54 000 Kč a sleva na poplatníka ji sníží o 30
>   840 Kč.
>
> - **Pojistné:** obě pojistná se platí z minimálního základu, protože základ z vašeho zisku je nižší:
>
> | Pojistné | Základ ze zisku | Minimální základ |
> |---|---:|---:|
> | Důchodové | 198 000 Kč | 227 844 Kč |
> | Zdravotní | 180 000 Kč | 325 482 Kč |
>
> Menší změna tržeb proto změní jen daň, pojistné zůstane stejné. Závisí hlavně na odhadu průměrné mzdy: když poroste
> rychleji než o 5 %, zvýší se i odvody. Růst minimální mzdy o 3 % tento výsledek neovlivňuje.
>
> **Předpoklady**
>
> - Částku 900 000 Kč beru jako roční tržby, ne jako zisk.
>
> - Použil jsem pravidla roku 2027. Průměrná mzda vychází na 54 247 Kč a minimální na 25 647 Kč. Skutečné parametry i
>   zákony pro rok 2028 se mohou lišit.
>
> - Počítám s běžným minimem důchodového pojištění, ne se sníženým minimem pro začínající OSVČ.
>
> - Jde o povinnost za celý rok, ne o doplatek. Ten závisí na zaplacených zálohách. Dobrovolné nemocenské pojištění v
>   součtu není.
>
> Zadání, výsledek a seznam věcí k ověření při příští návštěvě jsou v `plan.md`, další přílohy nejsou potřeba. Výpočet
> zopakujete příkazem `./berne spocitej plan.md --ucel odvody`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Při stejných předpokladech přidej variantu tržeb 950 000 Kč. O kolik vzrostou roční odvody?

**Agent** · průběžná zpráva

> Varianta je spočítaná a zapsaná, ještě ověřuji konečnou podobu plánu.

**Agent** · odpověď

> Při tržbách 950 000 Kč vzrostou roční odvody za rok 2028 **o 3 000 Kč**, ze 133 632 Kč na 136 632 Kč.
>
> | Kč za rok | Tržby 900 000 | Tržby 950 000 | Rozdíl |
> | --- | ---: | ---: | ---: |
> | Daň z příjmů po slevě | 23 160 | 26 160 | +3 000 |
> | Důchodové pojistné | 66 531 | 66 531 | 0 |
> | Zdravotní pojistné | 43 941 | 43 941 | 0 |
> | **Celkem** | **133 632** | **136 632** | **+3 000** |
>
> **Proč jen daň:** Z 50 000 Kč navíc se po odečtení výdajů 60 % zvýší základ daně o 20 000 Kč a z toho je 15 % právě 3
> 000 Kč. Obě pojistná zůstávají na ročním minimu, takže se nemění.
>
> **Předpoklady:** Ostatní údaje jsou stejné jako minule. Jde o odhad podle pravidel roku 2027 s růstem průměrné mzdy o
> 5 % a minimální mzdy o 3 %. Skutečné parametry roku 2028 mohou částky změnit. Výsledek je roční povinnost, ne doplatek
> po zálohách.
>
> **Změny v plánu:** Do `plan.md` jsem přidal variantu „Tržby 950 000 Kč“, která se od původní liší jen tržbami, a
> doplnil jsem otázku, tabulku výsledků a příkaz pro porovnání. Původní varianta zůstala beze změny a další přílohy
> nejsou potřeba.
>
> Srovnání zopakujete příkazem `./berne porovnej plan.md --ucel odvody --detail`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyžádal druh příjmu i předpoklady růstu obou mezd. Pro rok 2028 použil pravidla roku 2027
a v plánu zachoval růst průměrné mzdy o 5 % a minimální mzdy o 3 %. Po přidání vyšších tržeb zůstala
obě pojistná na minimu. Celý rozdíl mezi 133 632 Kč a 136 632 Kč připadá na daň.
