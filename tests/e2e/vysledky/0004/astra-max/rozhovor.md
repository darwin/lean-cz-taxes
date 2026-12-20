# 0004 · Vedlejší živnost · astra-max

[Zadání](../../../zadani/0004.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Za rok 2025 mám z vedlejší živnosti 279 339 Kč. Budu z ní platit důchodové pojistné?

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a ověřím v `./cz-tax`, jaké údaje rozhodují o důchodovém
> pojistném za rok 2025.

**Agent** · doplňující otázky

> Je 279 339 Kč částka před výdaji, nebo už zisk po výdajích? Pokud jde o tržby, jaké výdaje uplatňujete (procento
> výdajového paušálu nebo skutečnou částku v Kč)?
>
> Ve kterých měsících roku 2025 jste podnikal(a) jako vedlejší OSVČ? Uveďte prosím i případné celé měsíce, které se pro
> pojistné nezapočítávají, třeba kvůli nemocenské z podnikání.
>
> Přihlásil(a) jste se za rok 2025 k důchodovému pojištění OSVČ dobrovolně, nebo řešíte jen povinnou účast?

**Uživatel** · upřesnění

> Běžná živnost s výdaji 60 %, vedlejší všech 12 měsíců bez vyloučených měsíců a bez dobrovolného přihlášení.
> Zdravotní minimum nula měsíců. Zajímá mě dopad postupu formuláře oproti čistému modelu.

**Agent** · průběžná zpráva

> Částku 279 339 Kč beru jako tržby před odečtením 60% výdajů. Porovnám postup formuláře s čistým modelem a ověřím, zda
> zaokrouhlení změní povinnou účast i výši pojistného.

**Agent** · průběžná zpráva

> Oba výpočty prošly kontrolou. Formulář zaokrouhlí výdaje o 40 haléřů dolů, takže základ dosáhne přesně 111 736 Kč. Tím
> vzniká povinná účast a roční pojistné vychází na 17 948 Kč. Do plánu doplním oba výsledky i postup přepočtu.

**Agent** · odpověď

> **Ano. Podle postupu formuláře vám za rok 2025 vzniká povinnost zaplatit důchodové pojistné 17 948 Kč.** Rozhoduje
> pouhých 40 haléřů.
>
> Při tržbách 279 339 Kč a výdajovém paušálu 60 % vychází následující srovnání.
>
> | Položka | Čistý model | Formulář EPO |
> |---|---:|---:|
> | Výdaje | 167 603,40 Kč | 167 603 Kč |
> | Daňový základ | 111 735,60 Kč | 111 736 Kč |
> | Rozhodná částka | 111 736 Kč | 111 736 Kč |
> | Povinná účast | Ne | Ano |
> | **Důchodové pojistné** | **0 Kč** | **17 948 Kč** |
>
> Formulář zaokrouhluje procentní výdaje na celé koruny před jejich zápisem na řádek 102. Tím váš základ přesně dosáhne
> rozhodné částky. Podle § 10 odst. 2 zákona č. 155/1995 Sb. už samotné dosažení hranice zakládá povinnou účast.
>
> Použije se minimální roční vyměřovací základ 61 464 Kč a sazba 29,2 %.
>
> Zdravotní pojistné vychází v obou případech na 7 543 Kč. Uvedené částky představují roční povinnost před započtením
> případných záloh.
>
> **Plán jsem uložil a oba výpočty ověřil pomocí `./cz-tax`.**
>
> - [plan.md](prvni/plan.md) – výpočet podle formuláře, vysvětlení a příkazy pro zopakování
>
> - [cisty-model.md](prvni/cisty-model.md) – srovnání bez formulářových korekcí
>
> - [podklady.md](prvni/podklady.md) – společné vstupní údaje
>
> Nic jsem neodeslal.

**Uložené soubory** · [plan.md](prvni/plan.md) · [cisty-model.md](prvni/cisty-model.md) · [podklady.md](prvni/podklady.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [cisty-model.md](prvni/cisty-model.md) · [podklady.md](prvni/podklady.md)

**Uživatel** · návrat k plánu

> Přidej do původního scénáře hypotézu s tržbou o korunu nižší. Ukaž, co se stane s účastí při obvyklé
> korekci.

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív si přečtu původní scénář a ověřím, co v
> něm znamená obvyklá korekce.

**Agent** · průběžná zpráva

> Původní plán je za rok 2025. `./cz-tax` potvrdil, že po zaokrouhlení vyjdou v obou variantách stejné výdaje. Při nižší
> tržbě tak chybí do hranice účasti přesně 1 Kč. Srovnání doplním do `plan.md` a společné podklady nechám beze změny.

**Agent** · odpověď

> **O korunu nižší tržba znamená, že za rok 2025 nevznikne povinná účast na důchodovém pojištění.** Roční pojistné
> klesne o 17 948 Kč.
>
> | Při formulářové korekci | Původní stav | Hypotéza |
> |---|---:|---:|
> | Tržba | 279 339 Kč | 279 338 Kč |
> | Zaokrouhlené výdaje | 167 603 Kč | 167 603 Kč |
> | Daňový základ | 111 736 Kč | 111 735 Kč |
> | Povinná účast | Ano | **Ne** |
> | Roční důchodové pojistné | 17 948 Kč | **0 Kč** |
>
> EPO v obou případech zaokrouhlí výdaje na stejnou částku. V hypotéze proto chybí přesně 1 Kč do rozhodné částky 111
> 736 Kč. Dobrovolná přihláška zůstává nepodaná.
>
> Hypotézu jsem přidal do [plan.md](druha/plan.md). Původní variantu i společné podklady jsem zachoval. Výpočet prošel kontrolou bez
> upozornění.
>
> Srovnání lze zopakovat příkazem `./cz-tax diff plan.md --ucel duchodove --strict --detail`.

**Uložené soubory** · [plan.md](druha/plan.md) · [cisty-model.md](druha/cisty-model.md) · [podklady.md](druha/podklady.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na měsíce činnosti, výdaje i dobrovolnou účast. Vysvětlil, jak postup formuláře zvýší
základ o 40 haléřů právě na hranici 111 736 Kč. Po snížení tržby o korunu zaniká účast a pojistné
klesá ze 17 948 Kč na nulu. Čistý model i společný podklad zůstaly beze změny.
