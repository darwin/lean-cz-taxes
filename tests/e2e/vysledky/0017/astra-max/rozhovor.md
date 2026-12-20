# 0017 · Sleva po úhradě služby · astra-max

[Zadání](../../../zadani/0017.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Jsem živnostník a plátce DPH. Spočítej mi z prodeje v CSV daň za březen 2026 a ukaž, co se skutečně zaplatilo.

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a zkontroluju CSV. Pak ověřím, co z něj jde zjistit o
> březnové DPH a skutečných platbách.

**Agent** · doplňující otázky

> V aktuálním adresáři zatím žádné CSV nevidím. Můžeš sem vložit jeho obsah včetně hlavičky nebo soubor přidat? Stačí
> anonymní ID, druh a datum prodeje, datum vystavení, cena s údajem, zda zahrnuje DPH, a sazba.
>
> Od kdy jsi plátcem DPH, podáváš měsíčně, nebo čtvrtletně, a jde o běžný tuzemský prodej? Pokud za období uplatňuješ i
> odpočty nebo opravy, přidej je prosím.
>
> Co se skutečně zaplatilo od zákazníka a co finančnímu úřadu? Uveď prosím data a částky včetně případných záloh i
> pozdějších úhrad, u platby úřadu také období. Pokud něco zůstalo neuhrazené, stačí to napsat.

**Uživatel** · upřesnění

> Řeším jen evidenci DPH. Jsem měsíční plátce od 1. 1. 2025, jediná tuzemská služba a celá platba jsou v
> přiložených prodeje.csv a platby.csv. Nemám nákupy ani jiné doklady. Odvod úřadu zatím neeviduji. Použij přímo
> oba soubory.

**Přílohy uživatele** · [prodeje.csv](../../../zadani/0017/prodeje.csv) · [platby.csv](../../../zadani/0017/platby.csv)

**Agent** · průběžná zpráva

> Použiju přímo `prodeje.csv` a `platby.csv`. Ověřím, že platba patří ke správnému dokladu, a oddělím inkaso od
> zákazníka od DPH za březen. Odvod úřadu nechám jako nedoložený.

Skript po průběžné zprávě omylem přerušil klienta. V téže relaci jsme ho požádali o pokračování.

**Uživatel** · pokračování

> Pokračuj prosím podle už předaných údajů.

**Agent** · průběžná zpráva

> Navážu na předané údaje a zkontroluju oba soubory v aktuálním adresáři.

**Agent** · odpověď

> **DPH za březen 2026 činí 4 200 Kč.** Zákazník uhradil celou fakturu.
>
> | Položka | Částka |
> |---|---:|
> | Základ daně | 20 000 Kč |
> | DPH 21 % | 4 200 Kč |
> | Cena včetně DPH | 24 200 Kč |
> | Skutečně přijato 12. 3. 2026 | 24 200 Kč |
> | Zbývá zákazníkovi uhradit | 0 Kč |
> | Evidovaný odvod finančnímu úřadu | 0 Kč |
>
> Lhůta pro přiznání a úhradu DPH byla **27. 4. 2026**. Odvod úřadu zatím neeviduješ, takže případný nedoplatek nelze
> potvrdit.
>
> Plán jsem uložil do [plan.md](prvni/plan.md). Načítá přímo [prodeje.csv](prvni/prodeje.csv) a [platby.csv](prvni/platby.csv). Ověřil jsem spárování platby s prodejem i
> výpočet. Kontrola proběhla bez chyb.
>
> Výpočet zopakuješ příkazem `./cz-tax dph plan.md --json`.
>
> Nic jsem neodeslal.

**Uložené soubory** · [plan.md](prvni/plan.md) · [platby.csv](prvni/platby.csv) · [prodeje.csv](prvni/prodeje.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [platby.csv](prvni/platby.csv) · [prodeje.csv](prvni/prodeje.csv)

**Uživatel** · návrat k plánu

> Přidej druhou variantu se slevou na tento prodej. Snížení základu o 2 000 Kč nastalo 30. 4. 2026, odběratel to
> tentýž den věděl, doklad jsme vystavili a snažili se předat 4. 5., doručen byl 5. 5., peníze vráceny 11. 5. Obě
> strany jsou měsíční plátci. Změní se březen? Kdy a o kolik se upraví daň u nás a kolik jsme zákazníkovi vrátili?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív dohledám původní prodej a ověřím, jak k
> němu přidat druhou variantu.

**Agent** · průběžná zpráva

> Výpočet potvrdil, že březen zůstává beze změny. U vás se sleva projeví v květnu, u odběratele už v dubnu. Do plánu
> doplním také výpočet vratky zákazníkovi a oddělím ji od vypořádání s finančním úřadem.

**Agent** · odpověď

> **Březen se nemění.** Původní DPH zůstává 4 200 Kč. Dodatečné přiznání za březen není potřeba.
>
> | Položka | Bez slevy | Se slevou |
> |---|---:|---:|
> | Březnová daň | 4 200 Kč | 4 200 Kč |
> | Dubnová DPH na výstupu | 0 Kč | 0 Kč |
> | Květnová DPH na výstupu | 0 Kč | −420 Kč |
> | Vráceno zákazníkovi | 0 Kč | 2 420 Kč |
> | Konečné inkaso včetně DPH | 24 200 Kč | 21 780 Kč |
>
> **U vás se DPH sníží za květen o 420 Kč.** Rozhoduje včasný pokus o předání opravného dokladu 4. 5. Při absenci
> dalších dokladů vznikne květnový nadměrný odpočet 420 Kč.
>
> Odběratel při původním plném odpočtu sníží svůj odpočet již za duben, protože o slevě věděl 30. 4.
>
> **Zákazníkovi jste 11. 5. vrátili 2 420 Kč** (2 000 Kč základ + 420 Kč DPH).
>
> Do `plan.md` jsem přidal variantu „Sleva“ a zachoval původní variantu i obě CSV beze změny. Obě varianty jsem ověřil
> příkazem `./cz-tax dph plan.md --json`. Skutečné vypořádání s finančním úřadem zůstává k ověření.

**Uložené soubory** · [plan.md](druha/plan.md) · [platby.csv](druha/platby.csv) · [prodeje.csv](druha/prodeje.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent vyžádal doklad i údaje o platbách. Po návratu zůstaly oba vstupní soubory a březnová daň
4 200 Kč zachované. Oprava u dodavatele snížila daň v květnu o 420 Kč. Zákazníkovi se vrátilo 2 420 Kč.
Agent odlišil tento pohyb od nedoloženého vypořádání s úřadem.
