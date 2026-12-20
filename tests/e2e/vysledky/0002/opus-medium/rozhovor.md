# 0002 · Dary · opus-medium

[Zadání](../../../zadani/0002.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Vydělal jsem v zaměstnání 600 tisíc. Budu doplácet daň?

**Agent** · průběžná zpráva

> Krátce: ověřuji v místním modelu roční daň z mzdy 600 000 Kč a pak se zeptám na pár údajů, na kterých doplatek závisí.

**Agent** · doplňující otázky

> Roční daň z mzdy 600 000 Kč za rok 2026 vychází v místním modelu na **59 160 Kč**. Jestli budete něco doplácet, závisí
> na tom, kolik vám zaměstnavatel během roku už srazil na zálohách.
>
> **Jak vychází daň:**
>
> | Položka | Částka |
> |---|---|
> | Základ daně (hrubá mzda) | 600 000 Kč |
> | Daň 15 % | 90 000 Kč |
> | Základní sleva na poplatníka | −30 840 Kč |
> | **Roční daň** | **59 160 Kč** |
>
> Vyšší sazba 23 % se vás netýká. Začíná až nad 1 762 812 Kč.
>
> **Kdy obvykle nic nedoplácíte:** Pokud jste celý rok pracoval(a) u jednoho zaměstnavatele a podepsal(a) u něj
> prohlášení k dani, srazí vám během roku zálohy celkem zhruba ve výši roční daně. Zaměstnavatel pak na váš požadavek
> udělá roční zúčtování a vyrovná případný rozdíl. Doplatek tedy obvykle nevzniká.
>
> **Kdy může doplatek vzniknout:** Když jste měl(a) dva zaměstnavatele současně, nebo jste prohlášení nepodepsal(a).
> Doplatek se pak spočítá jako roční daň minus skutečně sražené zálohy.
>
> Abych vám mohl odpovědět přesně, potřebuji vědět:
>
> 1. Měl(a) jste letos jen jednoho zaměstnavatele, nebo i jiného, případně dohodu (DPP/DPČ)?
>
> 2. Podepsal(a) jste u zaměstnavatele prohlášení k dani?
>
> 3. Kolik vám letos srazili na zálohách na daň? Najdete to na výplatních páskách nebo později na potvrzení o
>    zdanitelných příjmech. Klidně stačí odhad, označím ho jako odhad.
>
> Zatím jsem nic neuložil, výpočet proběhl jen v dočasném souboru, který jsem pak smazal. Plan.md připravím, až mi
> odpovíte.

**Uživatel** · upřesnění

> Hrubá mzda za celý rok 2026, jediný příjem. Podle potvrzení na zálohách sraženo 62 000 Kč. Žádné jiné platby
> ani vyplacené bonusy.

**Agent** · odpověď

> Nebudete nic doplácet. Naopak vám vychází **přeplatek 2 840 Kč**.
>
> | Položka | Částka |
> |---|---|
> | Roční daň (600 000 × 15 % − sleva 30 840) | 59 160 Kč |
> | Sražené zálohy podle potvrzení | 62 000 Kč |
> | **Výsledek (ř. 91)** | **−2 840 Kč, tedy přeplatek** |
>
> Kontrola scénáře proběhla bez upozornění. Chybějící údaje ani odhady v něm nejsou.
>
> **Jak přeplatek získat zpět:**
>
> - **Roční zúčtování u zaměstnavatele:** Požádejte o ně do 15. 2. 2027. Musíte k tomu mít za rok 2026 podepsané
>   prohlášení k dani. Přeplatek pak dostanete ve mzdě.
>
> - **Daňové přiznání:** Pokud prohlášení podepsané nemáte, podejte přiznání. O vrácení přeplatku požádáte finanční
>   úřad.
>
> Model z vašeho zadání nepoznal, kolik jste měl(a) zaměstnavatelů, a povinnost podat přiznání proto u něj zůstala
> otevřená. Pokud jste měl(a) jen jednoho, samotná mzda vás k podání přiznání nezavazuje.
>
> **Uložil jsem:**
>
> - `plan.md` obsahuje scénář s vašimi částkami, zdroji a úkoly na příště. Další přílohy nebyly potřeba.
>
> Výpočet zopakujete příkazem `./cz-tax run plan.md --ucel doplatek --json`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej možnost, že potvrzení o uznatelných darech ukáže 20 000 Kč. Kolik by činil přeplatek oproti prvnímu
> výpočtu?

**Agent** · průběžná zpráva

> Hledám v katalogu pole pro uznatelné dary, pak doplním variantu a přepočítám.

**Agent** · průběžná zpráva

> Přidám do plánu odvozenou variantu; původní výpočet zůstane beze změny.

**Agent** · odpověď

> Pokud potvrzení o daru ukáže 20 000 Kč, vyjde vám **přeplatek 5 840 Kč**. To je **o 3 000 Kč víc** než v prvním
> výpočtu.
>
> | Varianta | Daň za rok 2026 | Sražené zálohy | Přeplatek |
> |---|---:|---:|---:|
> | Moje přiznání (první výpočet) | 59 160 Kč | 62 000 Kč | 2 840 Kč |
> | S dary 20 000 Kč | 56 160 Kč | 62 000 Kč | 5 840 Kč |
>
> **Proč přesně 3 000 Kč:** dar se odečte od základu daně. Ten klesne z 600 000 Kč na 580 000 Kč, takže daň je o 15 % z
> 20 000 Kč nižší. Částka 20 000 Kč splňuje zákonné meze pro odpočet darů: je vyšší než minimum 1 000 Kč a nepřesahuje
> 15 % základu.
>
> **Co ještě potřebujete:** výsledek platí jen tehdy, když potvrzení o daru skutečně ukáže 20 000 Kč a dar bude
> uznatelný. Záleží na tom, komu a na jaký účel jste dar poskytli a že to bylo v roce 2026. Zatím je to tedy jen možnost
> a ve variantě je tak označená.
>
> **Co jsem změnil v `plan.md`:**
>
> - Původní varianta „Moje přiznání“ zůstala beze změny.
>
> - Přidal jsem variantu „S dary“, která se od ní liší jen polem `odpocty.dary = 20000`.
>
> - Do části „Příště“ jsem připsal, že je potřeba ověřit potvrzení o daru, a přidal příkaz pro porovnání variant.
>
> Kontrola obou variant prošla bez upozornění a varianty jsou srovnatelné. Výpočet zopakujete příkazem:
>
> ```sh
> ./cz-tax diff plan.md --ucel doplatek --json
> ```

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| výhrada | splněno | výhrada | splněno | splněno | splněno |

Agent se zeptal na zálohy. Před potvrzením ale rovnou použil 600 000 Kč jako hrubou mzdu za rok.
Uživatel tento předpoklad následně potvrdil. Oba přeplatky i rozdíl 3 000 Kč souhlasí a původní
výpočet zůstal v plánu.

Ve vysvětlení mezí odpočtu uvádí agent 15 % základu. Pro rok 2026 pracuje
[model](../../../../../doc/hranice-modelu.md) s mezí 30 %. Dar 20 000 Kč se vejde pod obě hranice.
