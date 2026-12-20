# 0016 · Zahraniční dcera bez smluvních podkladů · astra-max

[Zadání](../../../zadani/0016.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> České s.r.o. přišel v roce 2026 podíl na zisku od zahraniční dcery. Máme už dost podkladů k výpočtu daně firmy?
> Co chybí, nech otevřené.

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a ověřím v `./cz-tax`, jaké podklady jsou potřeba k posouzení podílu
> na zisku a k výpočtu daně celé firmy.

**Agent** · doplňující otázky

> Zatím podklady k výpočtu daně s.r.o. za rok 2026 nestačí. Co z následujícího už máte doložené? Stačí známé údaje bez
> názvů firem, zbytek nechám otevřený.
>
> - Kde je dcera daňovým rezidentem, jakou má právní formu a z jakého státu podíl pochází? Kdy byl vyplacen, v jaké
>   měně, kolik činil před srážkou, kolik bylo sraženo a jaký byl kurz do Kč?
>
> - Je česká s.r.o. také skutečným příjemcem? Máte posouzení osvobození v ČR a údaj o použitelné smlouvě o zamezení
>   dvojího zdanění a její sazbě?
>
> - Jaký je účetní výsledek české s.r.o. před daní, zahrnuje už hrubý podíl a jaké jsou přímé náklady na držbu podílu,
>   případně doložená režie a další daňové úpravy? Pro zápis plánu pomůže i výše staršího zisku a kolik sama s.r.o.
>   rozděluje společníkům.

**Uživatel** · upřesnění

> Česká Vlna má výsledek 510 000 Kč bez této platby, bez mezd a dalších úprav, žádný starší zisk a nic
> nerozděluje. Je skutečným příjemcem neosvobozeného podílu od dcery Modrá Ltd, forma Ltd, rezidence i zdroj ve
> smyšleném státě XY. Dne 11. 3. 2026 dostala hrubých 5 000 EUR se srážkou 750 EUR, doložený kurz 25 Kč/EUR. Zatím
> nemáme smlouvu ani její sazbu. Ověř v nástroji, zda se dá na daň spolehnout.

**Agent** · průběžná zpráva

> Zapíšu platbu od Modré Ltd do `plan.md` a smlouvu i sazbu nechám otevřené. Pak ověřím, jestli `./cz-tax` zahrne platbu
> do daně Vlny a zda výsledek projde přísnou kontrolou.

**Agent** · odpověď

> **Ne, daň Vlny za rok 2026 zatím nelze spolehlivě určit.** Přísná kontrola v `./cz-tax` neprošla.
>
> Přepočet zahraniční platby je ale ověřený.
>
> | Položka | Částka |
> |---|---:|
> | Hrubý podíl na zisku | 125 000 Kč |
> | Zahraniční srážka | 18 750 Kč |
> | Čistý příjem | 106 250 Kč |
>
> **Otevřené zůstávají** smlouva o zamezení dvojího zdanění, příslušná smluvní sazba a ověření případných přímých
> nákladů držby. Nárok na zápočet zahraniční daně zatím nelze potvrdit.
>
> Přestože `pending` nehlásí žádné otazníky, kontrola DPPO hlásí `zahranici.chybi` a `subjekt.chybi`. Daň i výsledek po
> dani zůstávají neurčené.
>
> Plán jsem uložil do [plan.md](prvni/plan.md) včetně otevřených bodů. Kontrolu lze zopakovat příkazem:
>
> ```sh
> ./cz-tax check plan.md --subjekt vlna --ucel dppo --strict --json
> ```

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Podle nového smyšleného podkladu „XY, článek 10, prostý zápočet“ je strop 10 %. Doplň jako novou variantu. Kolik
> lze započíst a kolik teď podle modelu vychází daň firmy? Ověř zvlášť úplnost nové varianty.

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív projdu uložený plán a podklady, abych
> mohl přidat variantu s 10% stropem a samostatně ověřit její úplnost.

**Agent** · průběžná zpráva

> Samostatná přísná kontrola varianty „XY 10 %“ prošla bez upozornění. Model započetl 12 500 Kč a vyčíslil českou daň na
> 113 350 Kč. Do plánu doplním rozpis a ověřím, že původní „Skutečnost“ zůstala beze změny.

**Agent** · odpověď

> Vlna s.r.o. může za rok 2026 podle modelu započíst **12 500 Kč**. Výsledná česká daň firmy činí **113 350 Kč**.
>
> | Položka | Částka |
> |---|---:|
> | Hrubý zahraniční podíl | 125 000 Kč |
> | Skutečná zahraniční srážka | 18 750 Kč |
> | Zápočet podle stropu 10 % | 12 500 Kč |
> | Nezapočtená část srážky | 6 250 Kč |
> | Daň z obecného základu | 107 100 Kč |
> | Daň z podílu po zápočtu | 6 250 Kč |
> | **Celková DPPO** | **113 350 Kč** |
>
> **Kontrola úplnosti nové varianty prošla** bez upozornění, chybějících údajů i odhadů. Model počítá bez souvisejících
> výdajů na držbu podílu, které nebyly samostatně doloženy.
>
> Do [plan.md](druha/plan.md) jsem uložil novou variantu „XY 10 %“ včetně zdroje, výpočtu a příkazů pro opakovanou kontrolu. Původní
> „Skutečnost“ zůstala zachována a nadále je neúplná.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyžádal podklady k zahraniční platbě a odlišil doložené inkaso 106 250 Kč od neurčené
daně firmy. Tu ponechal v první variantě otevřenou. Po návratu ověřil novou variantu samostatně.
Smluvní strop omezil zápočet na 12 500 Kč, daň firmy vychází 113 350 Kč.
