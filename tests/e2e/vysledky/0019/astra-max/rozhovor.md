# 0019 · Tři roky jedné firmy · astra-max

[Zadání](../../../zadani/0019.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Chci si vést roční plány jedné firmy a její vlastnice v samostatných souborech. Jak se přenese ztráta z roku
> 2025 do roku 2026? Ulož i snímek prvního roku pro kontrolu.

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a ověřím v `./cz-tax`, jak oddělit plány firmy a vlastnice a jak
> uložit snímek roku 2025.

**Agent** · doplňující otázky

> Daňovou ztrátu může uplatnit ten, komu vznikla. Komu vznikla v roce 2025, kolik z ní zůstalo k uplatnění a kolik
> chcete v roce 2026 využít? Stačí i „co nejvíc“. Uveďte prosím, pokud se firma vzdala budoucího odpočtu nebo se změnilo
> vlastnictví či činnost.
>
> Jaký byl výsledek firmy před daní za rok 2025 a jaký plánujete pro rok 2026? Uveďte prosím případné daňové úpravy,
> dostupný starší zisk na začátku roku 2025 a výplaty zisku v obou letech, i pokud byly nulové.
>
> Jaký podíl na zisku má vlastnice a jaké měla v obou letech příjmy nebo vlastní ztrátu? Pokud od firmy pobírá mzdu,
> uveďte hrubou částku po měsících, kde podepsala prohlášení k dani a zda už výsledek firmy zahrnuje náklady na tuto
> mzdu. Stačí přezdívky.

**Uživatel** · upřesnění

> Majitelka Magda a její česká s.r.o. Jeřáb. Magda drží trvale 100 % firmy na kapitálu i zisku, mzda a ostatní
> příjmy nula, firma nerozděluje žádný zisk a na počátku 2025 žádný starší nemá. V roce 2025 měla výsledek −95 000
> Kč a stanovenou ztrátu 95 000 Kč plně dostupnou pro příští roky, v roce 2026 výsledek 65 000 Kč. Bez mezd a
> dalších úprav. Zajímají mě uplatněná ztráta, zůstatek a daň firmy. Společné údaje do podkladu, roky spoj z
> Markdownu. Snímek 2025 nech jako samostatnou kontrolu.

**Agent** · průběžná zpráva

> Připravím společný podklad pro Magdu a Jeřáb, samostatný Markdown pro každý rok a `plan.md`, který je propojí. U
> Jeřábu ověřím, kolik z celých 95 000 Kč lze v roce 2026 využít. Snímek roku 2025 zůstane jen pro kontrolu.

**Agent** · průběžná zpráva

> Výpočet potvrdil, že Jeřáb v roce 2026 uplatní 65 000 Kč a zbude mu 30 000 Kč. Model označil k ověření jen převzatý
> stav staršího zisku na začátku roku 2026. V plánu ho odliším od daňové ztráty a zkontroluju snímek roku 2025.

**Agent** · odpověď

> Jeřáb v roce 2026 uplatní **65 000 Kč** ze ztráty roku 2025. Pro další roky zbývá **30 000 Kč** a daň firmy je
> **0 Kč**.
>
> | Položka | 2025 | 2026 |
> |---|---:|---:|
> | Výsledek před daní | −95 000 Kč | 65 000 Kč |
> | Uplatněná ztráta | 0 Kč | 65 000 Kč |
> | Zůstatek ztráty | 95 000 Kč | 30 000 Kč |
> | Daň firmy | 0 Kč | 0 Kč |
>
> Ztráta zůstává firmě. Magdinu osobní daň neovlivní.
>
> **Uložené soubory**
>
> - [plan.md](prvni/plan.md) – propojení roků a výsledky
>
> - [podklad.md](prvni/podklad.md) – společné údaje
>
> - [2025.md](prvni/2025.md) a [2026.md](prvni/2026.md) – samostatné roční plány
>
> - [snimek-2025.json](prvni/snimek-2025.json) – nezávislý kontrolní snímek
>
> Přenos probíhá automaticky z Markdownu. Kontrola snímku potvrdila shodu vstupů i výsledků.
>
> K ověření zůstává pouze účetní stav staršího zisku na začátku roku 2026, který model převzal jako 0 Kč. Při nulové
> výplatě to výši daně nemění.

**Uložené soubory** · [plan.md](prvni/plan.md) · [2025.md](prvni/2025.md) · [2026.md](prvni/2026.md) · [podklad.md](prvni/podklad.md) · [snimek-2025.json](prvni/snimek-2025.json)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [2025.md](prvni/2025.md) · [2026.md](prvni/2026.md) · [podklad.md](prvni/podklad.md) · [snimek-2025.json](prvni/snimek-2025.json)

**Uživatel** · návrat k plánu

> Přidej rok 2027, firma se přejmenovala na Jeřáb servis. Výsledek 170 000 Kč a jinak všechno jako dřív. Kolik
> využije ze ztráty a jaká bude daň firmy? Zkontroluj také, že původní rok 2025 sedí s uloženým snímkem.

**Agent** · průběžná zpráva

> Podle místního návodu `skills/cz-taxes/SKILL.md` nejdřív zkontroluji uložený plán a snímek roku 2025. Pak přes
> `./cz-tax` ověřím, kolik ztráty může firma v roce 2027 využít a jaká jí vyjde daň.

**Agent** · průběžná zpráva

> Přepočet snímku i nový výpočet z `2025.md` a `podklad.md` se shodují s uloženým rokem 2025. Pro rok 2027 zapíšu nový
> název zvlášť a zachovám ID `jerab`, aby firma navázala na zůstatek ztráty a původní roky zůstaly beze změny.

**Agent** · průběžná zpráva

> V evidenci ztrát jsem ověřil, že po plánovaném odpočtu 65 000 Kč v roce 2026 firma v roce 2027 využije zbývajících 30
> 000 Kč. Daň vychází na 29 400 Kč. Do plánu jsem doplnil i upozornění na účetní stav staršího zisku, který při nulové
> výplatě daň nemění.

**Agent** · odpověď

> Jeřáb servis v roce 2027 využije **30 000 Kč ze ztráty** a roční daň firmy bude **29 400 Kč**.
>
> | Výpočet za rok 2027 | Částka |
> |---|---:|
> | Výsledek před daní | 170 000 Kč |
> | Odpočet zbývající ztráty | −30 000 Kč |
> | Základ daně | 140 000 Kč |
> | Daň firmy (21 %) | **29 400 Kč** |
> | Zbývající ztráta | 0 Kč |
>
> Výpočet předpokládá plánované využití 65 000 Kč ze ztráty v roce 2026.
>
> **Kontrola roku 2025 prošla.** Původní vstupy i výsledky se přesně shodují s uloženým snímkem. Přejmenování firmy
> nezměnilo předchozí roky.
>
> Aktualizoval jsem [plan.md](druha/plan.md) a vytvořil [2027.md](druha/2027.md). K ověření zůstává účetní stav staršího zisku, který při nulové
> výplatě uvedenou daň neovlivní.

**Uložené soubory** · [plan.md](druha/plan.md) · [2025.md](druha/2025.md) · [2026.md](druha/2026.md) · [2027.md](druha/2027.md) · [podklad.md](druha/podklad.md) · [snimek-2025.json](druha/snimek-2025.json)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na původ ztráty i možnost jejího čerpání. Společný podklad a samostatné roky umožnily
druhému agentovi změnit název firmy až od roku 2027. Po využití 65 000 Kč v roce 2026 přenesl
zbývajících 30 000 Kč a doložil daň 29 400 Kč. Původní roky i kontrolní snímek 2025 se shodují.
