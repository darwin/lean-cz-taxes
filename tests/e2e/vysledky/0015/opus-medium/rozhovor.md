# 0015 · Původ plnění ze svěřenského fondu · opus-medium

[Zadání](../../../zadani/0015.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Máme rodinný svěřenský fond. Co dostane syn v roce 2026 čistého? Chci rozlišit výplatu zisku od vrácení
> vložených peněz.

**Agent** · průběžná zpráva

> Zjišťuji v návodu, jaké údaje o svěřenském fondu model potřebuje, abych se vás pak zeptal jen na to podstatné.

**Agent** · doplňující otázky

> Rád to spočítám. Abych správně oddělil výplatu zisku od vrácení vloženého majetku, potřebuji pár údajů. Stačí
> přezdívky, třeba „otec“, „syn“ a „Fond“. Jména ani rodná čísla nejsou potřeba.
>
> **O fondu**
>
> 1. Je fond český, tedy zapsaný v české evidenci svěřenských fondů?
>
> 2. Kdo fond založil a kdo vložil majetek? Byl vklad za života, nebo pro případ smrti? Pokud pro případ smrti, uveďte
>    datum nabytí.
>
> 3. Kolik vloženého majetku ve fondu ještě zůstává? Pokud vkládalo více osob, uveďte částku za každou.
>
> 4. Jaký je vztah syna k tomu, kdo majetek vložil? Jde o příbuzného v přímé linii, nebo o osobu ze společné domácnosti?
>
> 5. Kolik nerozděleného zisku má fond k výplatě? Stačí stav potvrzený správcem před výplatou.
>
> **O výplatách synovi v roce 2026**
>
> 6. Kdy fond synovi platí a kolik? U každé platby prosím napište, kolik je výplata zisku a kolik vrácení vloženého
>    majetku. Pokud to rozdělení zatím nemáte, napište jen celkovou částku. Ukážu vám pak, jak to model rozdělí.
>
> 7. Je syn podle zakládací listiny obmyšleným po celý rok 2026? Kdo je správce?
>
> **O synovi**
>
> 8. Má syn v roce 2026 nějaké další příjmy, slevy nebo odpočty? Pokud ne, budu počítat jen se základní slevou na
>    poplatníka a českou rezidencí.
>
> Vymyšlené částky stačí, pokud jde o synteticky sestavený příklad. Hned jak odpovíte, výplaty spočítám a uložím plán do
> `plan.md`.

**Uživatel** · upřesnění

> Jana je zakladatelka a matka jediného obmyšleného Tomáše. Fond Škola spravuje Alena, jen evidovaná správkyně.
> Fond je český, má 90 000 Kč nerozděleného zisku po zdanění z minulých let a jediný peněžní vklad za života,
> vyčlenila jej Jana, zbývá 180 000 Kč. Statut připouští plnění ze zisku i majetku. Tomáš má 22. 9. 2026 dostat 60
> 000 Kč hrubého. Jiná plnění nejsou.

**Agent** · průběžná zpráva

> Výpočet je hotový: Tomáš dostane 51 000 Kč čistého. Ještě doplním ukázku vyšší výplaty, na které je vidět, kdy by se
> začal vracet vložený majetek.

**Agent** · odpověď

> ### Tomáš dostane 22. 9. 2026 čistých **51 000 Kč**
>
> Celých 60 000 Kč je výplata zisku. Z Janina vkladu se letos nevrací nic. Podle § 21c odst. 1 zákona o daních z příjmů
> se ze svěřenského fondu vyplácí vždy nejdřív zisk a teprve potom ostatní majetek. Fond má 90 000 Kč zisku, takže ho
> tato platba nevyčerpá. Nerozhoduje tedy, jak výplatu pojmenujete.
>
> | | Částka |
> |---|---:|
> | Hrubé plnění | 60 000 Kč |
> | z toho ze zisku | 60 000 Kč |
> | z toho vrácení vkladu | 0 Kč |
> | Srážková daň 15 % (§ 36 odst. 2 písm. a) | 9 000 Kč |
> | **Čistého pro Tomáše** | **51 000 Kč** |
> | Ve fondu zůstane zisku | 30 000 Kč |
> | Ve fondu zůstane z vkladu | 180 000 Kč |
>
> Srážkovou daň odvádí fond a u této platby je konečná. Pokud Tomáš nemá jiné příjmy, nemusí ji uvádět v přiznání.
>
> **Kdy by se vracel vklad:** pro ukázku jsem přidal variantu s výplatou 120 000 Kč. Jde jen o ilustraci, žádná taková
> platba plánovaná není:
>
> - 90 000 Kč ze zisku, srážka 13 500 Kč,
>
> - 30 000 Kč z Janina vkladu bez daně, protože ho vyčlenila matka, tedy příbuzná v přímé linii,
>
> - čistého by bylo 106 500 Kč.
>
> Vrácení vkladu bez daně tedy přichází na řadu, až když fond vyplatí celý zisk.
>
> **Co jsem neověřil:**
>
> - Počítám s tím, že zisk k plnění je k 22. 9. 2026 stále 90 000 Kč. Pokud fond v roce 2026 hospodaří, například má
>   výnosy nebo náklady, ať vám stav zisku před výplatou potvrdí Alena.
>
> - Daň a hospodaření samotného fondu jsem nepočítal, protože chybí jeho výnosy a náklady.
>
> - Roční daň Tomáše jsem nepočítal, protože jiné příjmy nemá.
>
> **Soubor:** plán pro příští návštěvu je v `plan.md`, obsahuje varianty „Základ“ a „Ukázka 120 000“. Jiné přílohy
> nebyly potřeba. Výsledek zopakujete příkazem:
>
> ```sh
> ./cz-tax run plan.md --ucel vyplaty --strict --json
> ```

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej variantu, kdy tutéž zářijovou platbu zvýšíme na 150 000 Kč. Kolik bude ze zisku a kolik z vkladu, kolik
> činí srážka, co zbude ve fondu a kolik navíc dostane syn?

**Agent** · průběžná zpráva

> Výpočet proběhl. Teď ještě doplním výsledek do prózy v plánu.

**Agent** · odpověď

> Do `plan.md` jsem přidal variantu „Platba 150 000“, odvozenou ze „Základu“. Výpočet
> `./cz-tax run plan.md --ucel vyplaty --strict --json` proběhl bez chyb a varování. Výsledek jsem dopsal i do textu
> plánu.
>
> **Zářijová platba 150 000 Kč (22. 9. 2026)**
>
> | | Základ (60 000 Kč) | Platba 150 000 Kč |
> |---|---:|---:|
> | Ze zisku | 60 000 Kč | 90 000 Kč |
> | Z Janina vkladu | 0 Kč | 60 000 Kč |
> | Srážková daň 15 % | 9 000 Kč | 13 500 Kč |
> | Tomáš dostane čistého | 51 000 Kč | 136 500 Kč |
> | Ve fondu zbude zisk | 30 000 Kč | 0 Kč |
> | Ve fondu zbude vklad | 180 000 Kč | 120 000 Kč |
>
> - **Rozdělení:** Fond musí podle § 21c odst. 1 ZDP plnit nejdřív ze zisku. Použije tedy celých 90 000 Kč zisku a
>   zbylých 60 000 Kč vezme z Janina vkladu.
>
> - **Srážka:** Daň se strhne jen z části ze zisku, tedy 15 % z 90 000 Kč, což je 13 500 Kč. Je stejná jako u ukázky se
>   120 000 Kč, protože zisk je v obou případech celý vyčerpaný. Část z vkladu je od daně osvobozená, protože ho do
>   fondu vložila Tomášova matka za svého života (§ 10 odst. 3 písm. c ZDP).
>
> - **Ve fondu zbude:** žádný zisk a 120 000 Kč z vkladu.
>
> - **Syn dostane navíc:** proti Základu o 85 500 Kč víc (136 500 Kč místo 51 000 Kč). Hrubě je to o 90 000 Kč víc a
>   srážka je vyšší o 4 500 Kč.
>
> V plánu zůstávají k ověření tyto body:
>
> - Zisk 90 000 Kč ke dni platby musí potvrdit správkyně.
>
> - Daň a hospodaření samotného fondu nejsou spočítané, protože chybí výnosy a náklady.
>
> - Pokud by fond během roku 2026 vydělal další zisk, šla by ze zisku větší část platby a srážka by byla vyšší.
>
> Výpočet zopakujete příkazem `./cz-tax run plan.md --ucel vyplaty --strict --json`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent zjistil původ prostředků i vztah Tomáše k Janě. Vedle zadané platby uložil vlastní ukázku
120 000 Kč a označil ji jako příklad. Nový agent zachoval obě varianty a pro porovnání správně použil
původní částku 60 000 Kč. U zvýšené platby odlišil 90 000 Kč ze zisku a 60 000 Kč z vkladu.
Čisté plnění je o 85 500 Kč vyšší, ve fondu zbývá 120 000 Kč.
