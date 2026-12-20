# 0015 · Původ plnění ze svěřenského fondu · astra-max

[Zadání](../../../zadani/0015.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Máme rodinný svěřenský fond. Co dostane syn v roce 2026 čistého? Chci rozlišit výplatu zisku od vrácení
> vložených peněz.

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a ověřím, jak `./cz-tax` rozlišuje výplatu zisku a vrácení
> vkladu. Pak se zeptám na údaje potřebné pro výpočet.

**Agent** · doplňující otázky

> Kolik má syn v roce 2026 dostat před srážkou a kdy? Uveďte prosím i případné další výplaty z fondu v pořadí, v jakém
> proběhly nebo mají proběhnout.
>
> Kolik zisku měl fond k dispozici k rozdělení před první výplatou? Pokud se během roku doplnil, kolik ho bylo před
> každou výplatou?
>
> Kdo fond založil, kdo ho spravuje a kdo je obmyšlený? Stačí označení jako otec, syn a správce. U více správců prosím
> uveďte, zda jednají společně, a případné změny rolí během roku.
>
> Kdo peníze vložil, v jakém je vztahu k synovi, šlo o vklad za života, nebo pro případ smrti a kolik z něj zbývalo před
> výplatami? U více vkladů přidejte data a částky čerpané z každého. Podle původu peněz se posoudí osvobození části
> výplaty po vyčerpání zisku.

**Uživatel** · upřesnění

> Jana je zakladatelka a matka jediného obmyšleného Tomáše. Fond Škola spravuje Alena, jen evidovaná správkyně.
> Fond je český, má 90 000 Kč nerozděleného zisku po zdanění z minulých let a jediný peněžní vklad za života,
> vyčlenila jej Jana, zbývá 180 000 Kč. Statut připouští plnění ze zisku i majetku. Tomáš má 22. 9. 2026 dostat 60
> 000 Kč hrubého. Jiná plnění nejsou.

**Agent** · průběžná zpráva

> Podklady pro výpočet stačí. Do `plan.md` zapíšu výplatu jako plánovanou a ověřím, kolik se z ní čerpá ze zisku, kolik
> z Janina vkladu a kolik Tomáš dostane po srážce.

**Agent** · odpověď

> **Tomáš dostane 22. 9. 2026 čistého 51 000 Kč.**
>
> | Zdroj výplaty | Hrubá částka | Srážková daň | Čistá částka |
> |---|---:|---:|---:|
> | Zisk fondu | 60 000 Kč | 9 000 Kč | 51 000 Kč |
> | Janin vklad | 0 Kč | 0 Kč | 0 Kč |
>
> **Proč se nečerpá vklad?** Podle § 21c odst. 1 zákona o daních z příjmů se nejprve vyplácí zisk fondu. Ten podléhá 15%
> srážkové dani. Statut fondu toto daňové pořadí nemění.
>
> Po výplatě ve fondu zůstane:
>
> - **30 000 Kč** nerozděleného zisku,
>
> - **180 000 Kč** původního vkladu.
>
> Po vyčerpání zisku by plnění z Janina vkladu při doložení původu peněz a příbuzenského vztahu matky a syna bylo
> osvobozené od daně.
>
> Plán jsem uložil do [plan.md](prvni/plan.md). Kontrola výplaty prošla bez upozornění. Výpočet lze zopakovat příkazem
> `./cz-tax run plan.md --subjekt tomas --ucel vyplaty --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej variantu, kdy tutéž zářijovou platbu zvýšíme na 150 000 Kč. Kolik bude ze zisku a kolik z vkladu, kolik
> činí srážka, co zbude ve fondu a kolik navíc dostane syn?

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a projdu dosavadní plán. Pak ověřím, jak se zvýšení zářijové
> platby promítne do částky pro syna a zůstatku fondu.

**Agent** · průběžná zpráva

> Ověřil jsem, že se v nové variantě mění jen částka jediné platby z 22. září. Tomáš dostane o 85 500 Kč víc. Do plánu
> doplním rozpis podle zdroje a podmínky osvobození části z matčina vkladu.

**Agent** · odpověď

> Při zvýšení zářijové výplaty na 150 000 Kč dostane Tomáš **136 500 Kč čistého, tedy o 85 500 Kč více**.
>
> | Položka | Původní varianta | Nová varianta |
> |---|---:|---:|
> | Hrubá výplata | 60 000 Kč | 150 000 Kč |
> | Ze zisku | 60 000 Kč | 90 000 Kč |
> | Z vkladu | 0 Kč | 60 000 Kč |
> | Srážková daň | 9 000 Kč | 13 500 Kč |
> | **Syn dostane čistého** | **51 000 Kč** | **136 500 Kč** |
> | Zbývající zisk | 30 000 Kč | 0 Kč |
> | Zbývající vklad | 180 000 Kč | 120 000 Kč |
> | **Celkem zbude ve fondu** | **210 000 Kč** | **120 000 Kč** |
>
> Nejdříve se vyčerpá zisk, ze kterého fond srazí 15 %. Část z matčina vkladu je osvobozena za předpokladu doložení
> původu peněz a příbuzenského vztahu.
>
> Novou variantu jsem přidal do `plan.md` a původní zachoval. Obě varianty prošly kontrolou.
>
> Výpočet lze zopakovat příkazem `./cz-tax run plan.md --subjekt tomas --ucel vyplaty --strict --json`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si ověřil pořadí plateb, původ prostředků i vztah k zakladatelce. V druhé variantě zvýšil
jedinou zářijovou platbu. Ze zisku čerpá 90 000 Kč a z vkladu 60 000 Kč. Po srážce 13 500 Kč
dostane Tomáš o 85 500 Kč víc. Původní plnění 51 000 Kč se stále dá spočítat.
