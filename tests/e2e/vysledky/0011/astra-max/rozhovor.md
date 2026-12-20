# 0011 · Dítě po půlrocích · astra-max

[Zadání](../../../zadani/0011.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> S manželem chceme vidět, kolik celkem zaplatíme na dani za rok 2026, když dceru uplatní on. Rodinu ulož zvlášť
> do rodina.md, budeme to používat opakovaně.

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a ověřím, jak `./cz-tax` pracuje s údaji o rodině. Pak se
> zeptám na chybějící podklady pro výpočet.

**Agent** · doplňující otázky

> Jaké příjmy jste měli za rok 2026 každý zvlášť? Stačí označení „já“ a „manžel“, druh příjmu a částka. U zaměstnání
> stačí roční hrubá mzda. Případné odhady prosím označte.
>
> Žila s vámi oběma dcera ve společné domácnosti celý rok 2026 a mohli jste ji oba uplatnit jako první dítě za všech 12
> měsíců? Má průkaz ZTP/P? Pokud se nárok během roku měnil, uveďte prosím konkrétní měsíce.

**Uživatel** · upřesnění

> Jsme Lea a Petr, manželé, a s jedinou dcerou Julií žijeme ve společné domácnosti celý rok. Julie je první dítě,
> bez ZTP/P. Podmínky pro uplatnění plníme oba celý rok. Já mám hrubou mzdu za rok 114 000 Kč, Petr 720 000 Kč.
> Pouze zaměstnání, u každého jen základní sleva. Petr uplatní všech dvanáct měsíců. Zajímá nás součet po
> bonusech.

**Agent** · průběžná zpráva

> Podklady jsou úplné. Do `rodina.md` uložím členy domácnosti a údaje o nároku na Julii. V `plan.md` nechám mzdy za rok
> 2026 a Petrovo uplatnění všech 12 měsíců. Pak ověřím daň každého z vás i součet po bonusech.

**Agent** · odpověď

> **Za rok 2026 zaplatíte dohromady na dani z příjmů 61 956 Kč** po započtení všech uvedených slev a zvýhodnění.
>
> | Položka | Lea | Petr |
> |---|---:|---:|
> | Hrubá roční mzda | 114 000 Kč | 720 000 Kč |
> | Daň před slevami | 17 100 Kč | 108 000 Kč |
> | Využitá sleva na poplatníka | 17 100 Kč | 30 840 Kč |
> | Zvýhodnění na Julii | 0 Kč | 15 204 Kč |
> | Daňový bonus | 0 Kč | 0 Kč |
> | **Výsledná daň** | **0 Kč** | **61 956 Kč** |
>
> Petr využije celé zvýhodnění na Julii za všech 12 měsíců. Vaši daň plně pokryje základní sleva na poplatníka.
>
> Jde o roční daňovou povinnost bez pojistného a před zohledněním zaplacených záloh.
>
> **Uloženo a ověřeno** pomocí `./cz-tax` bez chyb a chybějících údajů.
>
> - [plan.md](prvni/plan.md) – roční plán, mzdy a uplatnění Julie Petrem.
>
> - [rodina.md](prvni/rodina.md) – samostatný rodinný podklad pro opakované použití.
>
> Výpočet můžete kdykoliv zopakovat příkazem `./cz-tax run plan.md --subjekt rodina --ucel dan --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

**Uživatel** · návrat k plánu

> Co by se změnilo, kdyby Petr uplatnil jen leden až červen a já červenec až prosinec? Přidej takovou variantu a
> porovnej nás i domácnost.

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a dosavadní plán. Pak v `./cz-tax` ověřím, jak se rozdělení
> měsíců projeví u vás, u Petra a za celou domácnost.

**Agent** · průběžná zpráva

> Při rozdělení po pololetích vychází roční daň domácnosti o 7 602 Kč vyšší. Petrovi se o tuto částku sníží sleva na
> Julii. Vám už základní sleva pokryje celou daň a příjem na roční bonus nestačí. Do plánu doplním srovnání i důvod
> rozdílu.

**Agent** · odpověď

> **Rozdělením zvýhodnění na Julii po pololetích byste jako domácnost zaplatili za rok 2026 o 7 602 Kč více.**
> Výhodnější je ponechat celý rok Petrovi.
>
> ### Roční daň po bonusech
>
> | Varianta | Vy (Lea) | Petr | Domácnost |
> |---|---:|---:|---:|
> | Petr celý rok | 0 Kč | 61 956 Kč | 61 956 Kč |
> | Petr leden–červen, vy červenec–prosinec | 0 Kč | 69 558 Kč | 69 558 Kč |
> | **Rozdíl** | **0 Kč** | **+7 602 Kč** | **+7 602 Kč** |
>
> **Proč se rozdělení nevyplatí?**
>
> - Petr využije pouze polovinu zvýhodnění, tedy 7 602 Kč z původních 15 204 Kč.
>
> - Vám už základní sleva na poplatníka pokryje celou daň. S ročním příjmem 114 000 Kč navíc nedosáhnete hranice 134 400
>   Kč pro roční daňový bonus. Vaše polovina zvýhodnění proto zůstane nevyužitá.
>
> Srovnání zahrnuje roční daň z příjmů bez pojistného a vypořádání záloh.
>
> Novou variantu i výsledky jsem uložil do [plan.md](druha/plan.md). Původní varianta i [rodina.md](druha/rodina.md) zůstaly zachované. Obě varianty
> prošly kontrolou.
>
> Přepočet můžete zopakovat příkazem:
>
> ```sh
> ./cz-tax diff plan.md --subjekt lea --subjekt petr --subjekt rodina --ucel dan --strict
> ```

**Uložené soubory** · [plan.md](druha/plan.md) · [rodina.md](druha/rodina.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyžádal příjmy i nárok na dítě a rodinu uložil zvlášť. Druhý agent vysvětlil změnu
u obou rodičů. Petr zaplatí o 7 602 Kč více, Lea při svém příjmu druhou polovinu nevyužije.
Původní varianta i rodinný podklad se shodují.
