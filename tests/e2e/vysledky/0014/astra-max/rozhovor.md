# 0014 · Dcera vyplácí zisk matce · astra-max

[Zadání](../../../zadani/0014.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Máme malý český holding. V roce 2026 dcera vyplatí zisk matce. Kolik se dostane k vlastníkovi a kolik zůstane
> uvnitř skupiny?

**Agent** · průběžná zpráva

> Nejdřív si projdu místní návod `skills/cz-taxes/SKILL.md` a ověřím, jak `./cz-tax` počítá výplatu zisku v holdingu.
> Pak se zeptám na údaje, které ovlivní výsledek.

**Agent** · doplňující otázky

> Samotnou výplatou dcery získá peníze matka. Kdo je konečným vlastníkem a kolik má matka v roce 2026 vyplatit dál,
> případně přes koho? Stačí označení bez jmen. Zajímá vás zůstatek z těchto převodů, nebo i celoroční výsledek firem po
> dani?
>
> Kolik má dcera a kolik matka k rozdělení ze staršího zisku a kolik každá rozdělí hrubého všem příjemcům dohromady?
> Uveďte prosím i data rozhodnutí a výplat, pokud je znáte.
>
> Jaký podíl na kapitálu a jaký podíl na zisku má matka v dceři a vlastník v matce? Od kdy drží matka podíl nepřetržitě
> a máte u výplaty dcery potvrzené ostatní podmínky osvobození od srážkové daně?

**Uživatel** · upřesnění

> Dana vlastní 100 % Koruny a ta od 1. 2. 2023 nepřetržitě 100 % Listu, shodně kapitál i zisk. Obě společnosti
> jsou běžná česká s.r.o., ostatní podmínky osvobození mezi nimi včetně skutečného vlastnictví příjmu jsou
> doložené. List má starší zisk 500 000 Kč, dne 1. 6. 2026 schválí závěrku i rozdělení 360 000 Kč, zaplatí 18. 6.
> Koruna má vlastní starší zisk 240 000 Kč a zatím nic nevyplácí. Zajímají mě jen tyto převody a srážky.

**Agent** · průběžná zpráva

> Připravím `plan.md` pro List, Korunu a Danu. Oddělím částku, kterou Koruna přijme, od staršího zisku obou firem a
> ověřím srážku i to, kolik skutečně dostane Dana.

**Agent** · odpověď

> **Dana v roce 2026 dostane 0 Kč. Celých 360 000 Kč zůstane uvnitř skupiny.** Srážková daň bude nulová.
>
> | Převod | Hrubá výplata | Srážková daň | Čistý příjem |
> |---|---:|---:|---:|
> | List → Koruna | 360 000 Kč | 0 Kč | 360 000 Kč |
> | Koruna → Dana | 0 Kč | 0 Kč | 0 Kč |
>
> Výplata z Listu je osvobozená podle § 19 ZDP. Koruna drží 100% podíl déle než požadovaných 12 měsíců a ostatní
> podmínky máte doložené.
>
> **Po výplatě zbude ve firmách:**
>
> - **List** – 140 000 Kč staršího zisku.
>
> - **Koruna** – 240 000 Kč vlastního staršího zisku a 360 000 Kč přijatého podílu.
>
> Z původních 740 000 Kč tedy skupinu nic neopustí. Přijatý podíl Koruny eviduji samostatně, jeho další rozdělení Daně
> by vyžadovalo samostatné posouzení.
>
> Plán jsem uložil do [plan.md](prvni/plan.md) a ověřil bez chyb. Výpočet lze zopakovat příkazem
> `./cz-tax run plan.md --ucel vyplaty --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej možnost, že Koruna schválí závěrku i rozdělení 180 000 Kč z vlastního staršího zisku dne 3. 9. 2026 a
> vyplatí je 10. 9. Daně. Ukaž čistou platbu Daně, srážku a změnu peněz v Koruně. Nezapočítej vnitřní převod
> dvakrát.

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a stávající plán. Pak přes `./cz-tax` ověřím výplatu Daně,
> srážku i změnu peněz v Koruně.

**Agent** · průběžná zpráva

> Původní varianta zůstala beze změny. Výpočet pro novou variantu potvrdil 153 000 Kč čistého pro Danu a srážku 27 000
> Kč. Do plánu doplním pohyby peněz po jednotlivých platbách, aby bylo vidět, jak se červnový převod mezi firmami v
> součtu vyruší.

**Agent** · odpověď

> **Dana dostane 10. 9. 2026 čistého 153 000 Kč.** Koruna z hrubého podílu 180 000 Kč srazí 15 % daně, tedy 27 000 Kč,
> kterou má odvést do 2. 11. 2026.
>
> | Položka | Původní varianta | Nová varianta |
> |---|---:|---:|
> | Čistá platba Daně | 0 Kč | 153 000 Kč |
> | Srážková daň | 0 Kč | 27 000 Kč |
> | Změna peněz v Koruně po odvodu daně | +360 000 Kč | **+180 000 Kč** |
> | Zbývající starší zisk Koruny | 240 000 Kč | 60 000 Kč |
>
> Osvobozený převod 360 000 Kč z Listu do Koruny se uvnitř skupiny vyruší. **Z obou firem dohromady odejde 180 000 Kč.**
>
> Novou variantu jsem uložil do [plan.md](druha/plan.md) a původní zachoval. Obě prošly kontrolou bez upozornění.
>
> Výpočet zopakuješ příkazem `./cz-tax run plan.md --ucel vyplaty --strict`.
>
> Model neověřuje dostupnost hotovosti ani přípustnost rozdělení zisku.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent ověřil podmínky převodu mezi firmami i to, komu má platit Koruna. V druhé variantě rozlišil
153 000 Kč pro Danu, 27 000 Kč srážky a čistou změnu peněz v Koruně o 180 000 Kč. Vnitřní převod
nezapočítal do odtoku ze skupiny. Původní výplata Daně zůstala nulová.
