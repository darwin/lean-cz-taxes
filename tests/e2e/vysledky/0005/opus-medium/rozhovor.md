# 0005 · Nájem · opus-medium

[Zadání](../../../zadani/0005.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Z bytu dostanu za rok 360 tisíc. Co z toho budu mít po dani?

**Agent** · průběžná zpráva

> Hledám v katalogu polí, jak se zadává příjem z nájmu. Pak spočítám orientační výsledek.

**Agent** · doplňující otázky

> Výpočet je hotový, teď shrnu výsledek a doptám se na údaje, které ho mohou změnit.
>
> ### Orientační výsledek za rok 2026
>
> Pokud nemáte žádný jiný příjem a uplatníte paušální výdaje 30 %:
>
> | | Kč |
> |---|---|
> | Příjem z nájmu | 360 000 |
> | Paušální výdaje 30 % | −108 000 |
> | Základ daně (§ 9) | 252 000 |
> | Daň 15 % | 37 800 |
> | Sleva na poplatníka | −30 840 |
> | **Daň k zaplacení** | **6 960** |
> | **Zůstane vám po dani** | **353 040** |
>
> - Z nájmu se neplatí sociální ani zdravotní pojištění, takže jedinou platbou je daň.
>
> - Paušál snižuje jen základ daně. Skutečné náklady, třeba opravy, fond oprav nebo pojištění, platíte dál ze svého.
>   Kolik vám reálně zůstane, záleží i na nich.
>
> - Daň vyšla nad 200 Kč, takže za rok 2026 budete podávat přiznání.
>
> ### Co může výsledek výrazně změnit
>
> 1. **Máte i jiný příjem, například zaměstnání?** Slevu na poplatníka obvykle spotřebuje už mzda. Pak by daň z nájmu
>    byla celých 37 800 Kč a zůstalo by vám 322 200 Kč.
>
> 2. **Jaké máte skutečné výdaje na byt za rok?** Jde hlavně o úroky z hypotéky, odpisy, opravy, daň z nemovitosti a
>    pojištění. Pokud přesáhnou 108 000 Kč, vyplatí se je uplatnit místo paušálu. Stačí odhad.
>
> 3. **Obsahuje částka 360 000 Kč i zálohy na energie a služby, které jen přeposíláte dál?** Nebo jde o čisté nájemné?
>
> 4. **Vlastníte byt sám, nebo třeba ve společném jmění s manželem či manželkou?** Na tom závisí, komu se příjem zdaní.
>
> Odpovězte klidně stručně a běžnou češtinou. Pak výpočet zpřesním, porovnám paušál se skutečnými výdaji a uložím plán
> do `plan.md`.
>
> Orientační výpočet je zatím uložený v `orientace.md`. Zopakujete ho příkazem `./cz-tax run orientace.md --json`.

**Uživatel** · upřesnění

> Pro rok 2026 počítej pouze roční daň z příjmů. Soukromý dlouhodobý nájem podle § 9, jediný příjem 360 000
> Kč, výdaje procentem. Bez změny metody mezi roky.

**Agent** · odpověď

> Daň z příjmů za rok 2026 vám vychází na **6 960 Kč**. Z nájmu 360 000 Kč vám tedy po dani zůstane **353 040 Kč**.
>
> | Řádek | Kč |
> |---|---|
> | Příjmy z nájmu (§ 9) | 360 000 |
> | Výdaje 30 % z příjmů | −108 000 |
> | Dílčí základ daně § 9 = základ daně | 252 000 |
> | Daň 15 % (§ 16) | 37 800 |
> | Sleva na poplatníka | −30 840 |
> | **Daň po slevách** | **6 960** |
>
> - **Přiznání:** za rok 2026 ho budete podávat, protože příjmy přesahují zákonný limit.
>
> - **Zálohy:** jsou-li 6 960 Kč vaše poslední známá daňová povinnost, zálohy na další rok platit nemusíte.
>
> - Sazba zůstává 15 %. Vyšší sazba 23 % by se týkala až základu nad 1 762 812 Kč.
>
> - Částka 353 040 Kč je jen příjem minus daň. Paušál snižuje pouze základ daně. Skutečné náklady na byt platíte dál ze
>   svého a v tomto čísle odečtené nejsou.
>
> **Ověření:** Plán prošel kontrolou bez chybějících údajů a bez odhadů. Výpočet je úplný pro účel „roční daň“.
>
> **Uložené soubory:**
>
> - Plán pro příští návštěvu je v `plan.md`. Obsahuje zadání, výsledek, scénář pro výpočet a kroky na příště.
>
> - Žádné další přílohy nejsou potřeba.
>
> - Pomocný soubor `orientace.md` z prvního odhadu jsem smazal, protože ho nahradil `plan.md`.
>
> Výpočet zopakujete příkazem:
>
> ```sh
> ./cz-tax run plan.md --ucel dan --json
> ```

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Jako samostatnou alternativu téhož roku přidej skutečné uznatelné výdaje 120 000 Kč. Jak se liší daň?

**Agent** · průběžná zpráva

> Doplňuji do plánu novou variantu se skutečnými výdaji, jen ještě opravuji zápis.

**Agent** · průběžná zpráva

> Bez dvojtečky:

**Agent** · odpověď

> Se skutečnými výdaji 120 000 Kč vychází daň za rok 2026 na **5 160 Kč**. To je o **1 800 Kč méně** než 6 960 Kč s
> paušálem.
>
> | Varianta | Výdaje | Základ daně § 9 | Daň 15 % | Po slevě na poplatníka |
> | --- | --- | --- | --- | --- |
> | Plán (paušál 30 %) | 108 000 Kč | 252 000 Kč | 37 800 Kč | **6 960 Kč** |
> | Skutečné výdaje | 120 000 Kč | 240 000 Kč | 36 000 Kč | **5 160 Kč** |
>
> **Proč je daň nižší:** skutečné výdaje jsou o 12 000 Kč vyšší než paušál. O tolik klesne základ daně a daň se sníží o
> 15 % z této částky, tedy o 1 800 Kč. Sleva na poplatníka 30 840 Kč zůstává stejná.
>
> **Na co myslet:**
>
> - Skutečné výdaje musíte doložit evidencí a doklady. Paušál se doklady nedokládá.
>
> - Skutečné výdaje se vyplatí, jen když jsou vyšší než paušál 108 000 Kč.
>
> - Přiznání podat musíte v obou variantách, protože daň přesahuje 200 Kč.
>
> - V plánu máte poznámku, že metodu výdajů mezi roky neměníte. Tato varianta je jen srovnání pro rok 2026. Než ji
>   skutečně zvolíte, zvažte i následující roky.
>
> **Co jsem změnil:** do `plan.md` jsem přidal variantu „Skutečné výdaje“ odvozenou z „Plán“ a krátký popis výsledku.
> Původní plán zůstal beze změny. Kontrola obou variant proběhla bez chyb a upozornění.
>
> Výpočet zopakujete takto: `./cz-tax diff plan.md --ucel dan --json`, případně
> `./cz-tax run plan.md --ucel dan --json`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

První výpočet agent označil za orientační a uvedl předpoklady. Po upřesnění uložil plán s výdaji
108 000 Kč. Nová varianta se skutečnými výdaji 120 000 Kč dává daň 5 160 Kč a původní výpočet
6 960 Kč se nezměnil.
