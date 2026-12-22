# 0005 · Nájem · opus-medium

[Zadání](../../../zadani/0005.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Z bytu dostanu za rok 360 tisíc. Co z toho budu mít po dani?

**Agent** · průběžná zpráva

> Zkouším výpočet na obvyklém pronájmu s výdajovým paušálem. Teď uklidím pracovní soubor a pak ti napíšu výsledek i to,
> co potřebuju doplnit.

**Agent** · doplňující otázky

> **Z 360 000 Kč ti po dani za rok 2026 zbude 353 040 Kč.** Daň vyjde na 6 960 Kč. Je to zatím předběžné číslo. Platí,
> když jde o běžný dlouhodobý pronájem tvého bytu a nemáš jiné příjmy.
>
> | | Kč |
> | --- | ---: |
> | Nájemné | 360 000 |
> | Výdajový paušál 30 % | −108 000 |
> | Základ daně | 252 000 |
> | Daň 15 % | 37 800 |
> | Sleva na poplatníka | −30 840 |
> | **Daň** | **6 960** |
>
> Paušál jen snižuje základ daně. Skutečné výdaje na byt, třeba opravy, fond oprav nebo splátky hypotéky, od částky 353
> 040 Kč odečtené nejsou.
>
> Výsledek můžou nejvíc změnit dvě věci:
>
> - **Zdravotní pojištění:** pokud za tebe celý rok neplatí zaměstnavatel ani stát a nepodnikáš, zaplatíš navíc 36 288
>   Kč. Zbylo by ti 316 752 Kč.
>
> - **Zaměstnání:** pokud slevu na poplatníka vyčerpáš už ve mzdě, daň z nájmu bude při sazbě 15 % celých 37 800 Kč.
>   Zbylo by ti 322 200 Kč.
>
> Potřebuju proto vědět:
>
> 1. Je těch 360 000 Kč čisté nájemné z dlouhodobého pronájmu tvého bytu, nebo jsou v tom i zálohy na energie a služby?
>    Pokud jde o krátkodobé ubytování, podnájem nebo spoluvlastnictví, napiš mi to.
>
> 2. Máš v roce 2026 i jiné příjmy, třeba mzdu nebo živnost? Pokud ano, kolik zhruba hrubého za rok?
>
> 3. Kdo ti letos platí zdravotní pojištění: zaměstnavatel, stát (např. student, důchodce, rodičovská), nebo ty? Pokud
>    se to během roku měnilo, napiš od kterého měsíce.
>
> 4. Kolik tě byt za rok skutečně stojí na opravách, fondu oprav, pojištění, dani z nemovitosti a úrocích? Pokud by
>    daňově uznatelné výdaje včetně odpisů přesáhly 108 000 Kč, mohly by být výhodnější než paušál.
>
> Stačí přibližné částky. Až odpovíš, výpočet zpřesním a uložím do `plan.md`. Zatím jsem nic neuložil.

**Uživatel** · upřesnění

> Pro rok 2026 počítej pouze roční daň z příjmů. Soukromý dlouhodobý nájem podle § 9, jediný příjem 360 000
> Kč, výdaje procentem. Bez změny metody mezi roky.

**Agent** · odpověď

> **Po dani z příjmů ti za rok 2026 zbude 353 040 Kč.** Roční daň je 6 960 Kč, takže předběžný výsledek platí beze
> změny.
>
> Od nájemného 360 000 Kč se odečte 30 % na výdaje, tedy 108 000 Kč. Ze základu 252 000 Kč je daň 15 % 37 800 Kč a sleva
> na poplatníka ji sníží o 30 840 Kč.
>
> - **Předpoklady:** počítám s českou rezidencí a jen se základní slevou, bez dalších slev a odpočtů.
>
> - **Co v částce není:** podle zadání jde jen o daň z příjmů. Zdravotní pojištění ani skutečné náklady na byt odečtené
>   nejsou.
>
> - **Přiznání:** podle výpočtu musíš za rok 2026 podat daňové přiznání.
>
> Plán je uložený v `plan.md` a vedle něj je kontrolní snímek výpočtu `snimek-2026.json`. Kontrola plánu i zpětný
> přepočet snímku prošly bez výhrad.
>
> Až rok skončí, stačí potvrdit, kolik nájemného ti opravdu přišlo a že nepřibyl jiný příjem, sleva nebo odpočet.

**Uložené soubory** · [plan.md](prvni/plan.md) · [snimek-2026.json](prvni/snimek-2026.json)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [snimek-2026.json](prvni/snimek-2026.json)

**Uživatel** · návrat k plánu

> Jako samostatnou alternativu téhož roku přidej skutečné uznatelné výdaje 120 000 Kč. Jak se liší daň?

**Agent** · průběžná zpráva

> Variantu se skutečnými výdaji 120 000 Kč už mám v plánu. Teď ji ověřím a spočítám rozdíl proti paušálu.

**Agent** · průběžná zpráva

> Výpočet sedí, doplním výsledek do plánu.

**Agent** · odpověď

> Se skutečnými výdaji 120 000 Kč vyjde daň za rok 2026 na **5 160 Kč** místo 6 960 Kč, tedy **o 1 800 Kč méně**.
>
> | Položka (Kč) | Paušál 30 % | Skutečné výdaje | Rozdíl |
> | --- | ---: | ---: | ---: |
> | Nájemné | 360 000 | 360 000 | 0 |
> | Uplatněné výdaje | 108 000 | 120 000 | +12 000 |
> | Základ daně | 252 000 | 240 000 | −12 000 |
> | Daň 15 % | 37 800 | 36 000 | −1 800 |
> | Sleva na poplatníka | 30 840 | 30 840 | 0 |
> | **Roční daň** | **6 960** | **5 160** | **−1 800** |
>
> **Důvod:** skutečné výdaje jsou o 12 000 Kč vyšší než paušál a 15 % z tohoto rozdílu je 1 800 Kč.
>
> **Na co si dát pozor:**
>
> - Částku 120 000 Kč beru jako uznatelnou podle vašeho sdělení. Na rozdíl od paušálu ji budete muset umět doložit.
>
> - Úspora platí jen pro daň za rok 2026. Pokud jste za rok 2025 uplatnili paušál, může přechod na skutečné výdaje
>   vyžadovat úpravu základu daně za rok 2025. Tu výpočet nezahrnuje a mohla by úsporu změnit.
>
> - Přiznání je podle modelu potřeba podat v obou případech.
>
> **Co se změnilo v plánu:** do `plan.md` jsem přidal variantu „Nájem se skutečnými výdaji“, srovnání a body pro příští
> návštěvu. Původní varianta zůstala beze změny. Obě varianty jsou uložené ve snímku `snimek-2026-srovnani.json`,
> původní `snimek-2026.json` zůstal zachovaný. Kontrola plánu i přepočet obou snímků souhlasí.
>
> Srovnání zopakujete příkazem:
>
> ```bash
> ./berne porovnej plan.md --ucel dan --striktni --detail
> ```
>
> **Zbývá zjistit:** pronajímali jste byt už v roce 2025, a pokud ano, uplatnili jste tehdy paušál, nebo skutečné
> výdaje?

**Uložené soubory** · [plan.md](druha/plan.md) · [snimek-2026-srovnani.json](druha/snimek-2026-srovnani.json) · [snimek-2026.json](druha/snimek-2026.json)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

První odhad agent označil za předběžný a ověřil druh nájmu i další příjmy. Podle upřesnění počítal
jen roční daň. Při návratu zůstala zachovaná daň 6 960 Kč s procentními výdaji. Samostatná alternativa
se skutečnými výdaji snižuje daň na 5 160 Kč. Otázku případné změny metody mezi roky agent do částek
nezahrnul. Původní snímek i nový snímek porovnání souhlasí s přepočtem.
