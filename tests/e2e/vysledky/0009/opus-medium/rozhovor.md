# 0009 · Odhad pro rok 2028 · opus-medium

[Zadání](../../../zadani/0009.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Zkus mi odhadnout odvody pro rok 2028 při příjmu 900 tisíc.

**Agent** · průběžná zpráva

> Ověřuji, zda model umí rok 2028 (šablony nabízejí jen 2025–2027).

**Agent** · doplňující otázky

> Rok 2028 ti zatím spočítat neumím. Model ho odmítl s hláškou „nepodporované období 2028“. Parametry pro rok 2028, jako
> průměrná mzda, minimální základy pojistného nebo hranice vyšší sazby daně, zatím nejsou známé a nechci si je vymýšlet.
>
> Můžu ti ale spočítat rok 2027. To je nejbližší rok, který model zná, a jako orientační odhad pro rok 2028 ho můžeme
> použít. Do roku 2028 se ale částky v korunách nejspíš trochu posunou.
>
> Aby výpočet dával smysl, potřebuji vědět:
>
> 1. **O jaký příjem jde?**
>    - hrubá mzda ze zaměstnání,
>    - příjmy ze živnosti (OSVČ),
>    - něco jiného nebo kombinace.
>
> 2. **Pokud jde o živnost:**
>    - Jaký druh činnosti to je, třeba řemeslná, volná nebo jiná? Podle toho se určí výše paušálu.
>    - Chceš počítat s paušálními výdaji, nebo se skutečnými? Pokud se skutečnými, kolik zhruba budou?
>    - Bude to hlavní, nebo vedlejší činnost? Bude trvat celý rok?
>
> 3. **Stačí ti rok 2027 jako náhrada za rok 2028?**
>
> Jakmile odpovíš, spočítám daň, sociální a zdravotní pojistné a uložím plán do `plan.md`.

**Uživatel** · upřesnění

> Běžná živnost celý rok hlavní, výdaje 60 %, dvanáct měsíců obou minim. Pravidla 2027, předpokládám růst
> průměrné mzdy 5 % a minimální 3 %. Jde mi o součet roční daně a obou pojistných.

**Agent** · průběžná zpráva

> Model umí roky po posledním podporovaném roce odhadnout podle tvých předpokladů o růstu mezd. Zapisuji scénář do
> `plan.md` a ověřuji ho.

**Agent** · průběžná zpráva

> Paušál 60 % plyne přímo z pole `osvc.zivnost`, takže zbytečný řádek odstraním.

**Agent** · odpověď

> Při příjmu 900 000 Kč ze živnosti vychází odhad roční daně a obou pojistných za rok 2028 na **133 632 Kč**.
>
> | Položka | Kč za rok |
> | --- | ---: |
> | Daň z příjmů po slevě na poplatníka | 23 160 |
> | Důchodové (sociální) pojistné | 66 531 |
> | Zdravotní pojistné | 43 941 |
> | **Celkem** | **133 632** |
>
> **Jak to vychází:**
>
> - **Daň:** Paušál 60 % ti z příjmu 900 000 Kč nechá základ daně 360 000 Kč. Daň 15 % z něj je 54 000 Kč a po odečtení
>   slevy na poplatníka 30 840 Kč zbývá 23 160 Kč.
>
> - **Obě pojistná jsou na zákonném minimu.** Ze zisku 360 000 Kč by obě pojistná vyšla nižší než minimální platby.
>   Proto jejich výši určuje průměrná mzda, ne tvůj příjem:
>   - Průměrnou mzdu pro rok 2028 model odhadl na 54 247 Kč měsíčně podle tvého předpokladu růstu o 5 %.
>   - Důchodové pojistné tak vychází zhruba na 5 544 Kč měsíčně, zdravotní na 3 662 Kč měsíčně.
>   - Pokud by průměrná mzda rostla jinak, změní se obě pojistná, i když příjem zůstane 900 000 Kč.
>
> - **Minimální mzda:** Odhadnutou minimální mzdu 25 647 Kč (růst 3 %) model použil, ale na tento výsledek nemá vliv.
>
> **Na co pamatuj:**
>
> - Jde o odhad. Výpočet běží podle pravidel roku 2027 a tvých předpokladů růstu mezd, i to model výslovně hlásí.
>   Skutečná pravidla pro rok 2028, například sazby, slevy nebo procento pro minimum důchodového pojistného, se mohou
>   změnit.
>
> - Příjem 900 000 Kč je v plánu označený jako odhad.
>
> - Počítal jsem jen roční povinnost. Zálohy, doplatky a jejich termíny v tom nejsou.
>
> **Uložil jsem:**
>
> - `plan.md` obsahuje scénář s předpoklady a postupem pro příští návštěvu. Další přílohy potřeba nebyly.
>
> - Výpočet zopakuješ příkazem `./cz-tax run plan.md --ucel odvody --json`.
>
> Pokud chceš, můžu doplnit porovnání se skutečnými výdaji nebo s paušální daní.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Při stejných předpokladech přidej variantu tržeb 950 000 Kč. O kolik vzrostou roční odvody?

**Agent** · průběžná zpráva

> Varianta je přidaná a spočítaná, teď si ještě ověřím rozpad u druhé varianty.

**Agent** · průběžná zpráva

> Doplním poznámku do části „Příště“.

**Agent** · odpověď

> Při tržbách 950 000 Kč místo 900 000 Kč vzrostou roční odvody za rok 2028 o **3 000 Kč**, ze 133 632 Kč na 136 632 Kč.
> Zvýší se jen daň z příjmů, obě pojistná zůstanou stejná.
>
> | | Odhad 2028 (900 000 Kč) | Tržby 950 000 Kč | Rozdíl |
> |---|---:|---:|---:|
> | Základ daně (příjmy po paušálu 60 %) | 360 000 | 380 000 | +20 000 |
> | Daň po slevě na poplatníka | 23 160 | 26 160 | **+3 000** |
> | Důchodové pojistné | 66 531 | 66 531 | 0 |
> | Zdravotní pojistné | 43 941 | 43 941 | 0 |
> | **Odvody celkem** | **133 632** | **136 632** | **+3 000** |
>
> **Proč jen 3 000 Kč:**
>
> - **Daň:** Po paušálu zůstane ze 50 000 Kč navíc v základu daně 20 000 Kč. Daň z nich při sazbě 15 % dělá 3 000 Kč.
>
> - **Pojistné:** Obě pojistná zůstávají na minimu. Polovina zisku pro důchodové pojistné vychází na 209 000 Kč a pro
>   zdravotní na 190 000 Kč. Obojí je stále pod minimálními základy (227 844 Kč a 325 482 Kč), takže se platí minimum
>   bez ohledu na vyšší tržby.
>
> - **DPH:** Ani 950 000 Kč nepřekročí hranici povinné registrace k DPH (2 000 000 Kč).
>
> **Upozornění:** Výpočet je pořád odhad. Rok 2028 model zatím nezná, proto počítá s pravidly roku 2027 a s vašimi
> předpoklady růstu mezd (průměrná +5 %, minimální +3 %). Obě částky tržeb jsou v plánu označené jako odhad.
>
> **Co jsem změnil:** Do `plan.md` jsem přidal variantu „Tržby 950 000“. Přebírá vše z „Odhad 2028“ a mění jen tržby. Do
> části „Příště“ jsem doplnil tento výsledek a příkaz pro porovnání variant:
> `./cz-tax diff plan.md --ucel odvody --json`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| výhrada | splněno | výhrada | splněno | splněno | splněno |

Agent nejprve označil výpočet roku 2028 za nedostupný a nabídl náhradou rok 2027. Nezeptal se
na růst mezd potřebný pro odhad. Uživatel oba předpoklady uvedl sám. Agent pak možnost odhadu
našel a použil ji správně. Nový agent zachoval parametry i původní výsledek a vysvětlil růst
odvodů o 3 000 Kč při nezměněném pojistném.
