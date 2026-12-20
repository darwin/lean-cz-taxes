# 0008 · Zvýšení mzdy · opus-medium

[Zadání](../../../zadani/0008.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám padesát tisíc měsíčně v práci, kolik mi zbude za rok?

**Agent** · průběžná zpráva

> Hledám, jak zadat měsíční mzdu, aby šla spočítat čistá mzda, a pak to spočítám.

**Agent** · průběžná zpráva

> Zkusím zapsat scénář do dočasného místa a ověřit ho.

**Agent** · průběžná zpráva

> Mám výpočet hotový, jen ještě ověřuji v něm čistou mzdu a případné upozornění na odhad parametrů roku.

**Agent** · doplňující otázky

> Pokud je 50 000 Kč vaše **hrubá** mzda, zůstane vám za rok 2026 **471 240 Kč**, tedy **39 270 Kč měsíčně**.
>
> | | Měsíčně | Za rok 2026 |
> |---|---:|---:|
> | Hrubá mzda | 50 000 Kč | 600 000 Kč |
> | Sociální pojištění (7,1 %) | −3 550 Kč | −42 600 Kč |
> | Zdravotní pojištění (4,5 %) | −2 250 Kč | −27 000 Kč |
> | Záloha na daň po slevě na poplatníka | −4 930 Kč | −59 160 Kč |
> | **Čistá mzda** | **39 270 Kč** | **471 240 Kč** |
>
> - **Roční zúčtování:** Daň za celý rok vyjde také 59 160 Kč. Je to přesně součet měsíčních záloh, takže při stejné
>   mzdě po celý rok vám nic nedoplatíte a nic se vám nevrátí.
>
> - **Zaměstnavatel:** Navíc za vás platí pojistné 16 900 Kč měsíčně, tedy 202 800 Kč ročně. Celkem vás stojí 802 800
>   Kč.
>
> - **Předpoklady:** Mzda je stejná všech 12 měsíců u jednoho zaměstnavatele. Máte podepsané prohlášení poplatníka a
>   uplatňujete jen slevu na poplatníka, bez dětí a dalších slev a odpočtů. Nemáte jiné příjmy.
>
> Spočítal jsem to místním modelem. Kontrola vstupu proběhla bez chyb. Zkušební soubor jsem po výpočtu smazal, takže v
> adresáři zatím nic nového není.
>
> Abych mohl uložit plán pro příští návštěvu (plan.md), potvrďte mi prosím:
>
> 1. Je 50 000 Kč **hrubá** mzda, nebo už částka, která vám chodí na účet?
>
> 2. Pracujete u tohoto zaměstnavatele **celý rok 2026** a máte u něj **podepsané prohlášení**?
>
> 3. Máte za letošek ještě něco dalšího, třeba odměny, druhou práci, děti, hypotéku nebo penzijní spoření? Stačí napsat
>    „nic dalšího“.

**Uživatel** · upřesnění

> Rok 2026, běžný pracovní poměr u jediného zaměstnavatele, hrubého 50 000 Kč v každém z dvanácti měsíců.
> Podepsané prohlášení, bez doplatku do minima. Chci čistý tok po dani a pojistném zaměstnance, žádné další
> pohyby peněz.

**Agent** · průběžná zpráva

> Zapisuji plán do plan.md a ověřuji, jak model počítá čistý tok.

**Agent** · odpověď

> Čistý tok za rok 2026 po dani a pojistném zaměstnance je **471 240 Kč**, tedy **39 270 Kč měsíčně**. Je to stejná
> částka jako v předchozím odhadu, protože se potvrdily všechny předpoklady.
>
> | Rok 2026 | Částka |
> |---|---:|
> | Hrubá mzda (12 × 50 000 Kč) | 600 000 Kč |
> | Sociální pojištění zaměstnance | −42 600 Kč |
> | Zdravotní pojištění zaměstnance | −27 000 Kč |
> | Daň po slevě na poplatníka | −59 160 Kč |
> | **Čistý tok** | **471 240 Kč** |
>
> - **Doplatek ani přeplatek:** Roční daň 59 160 Kč odpovídá součtu měsíčních záloh (12 × 4 930 Kč), takže vám nic
>   nevzniká.
>
> - **Kontrola:** Neukázala žádné chybějící údaje ani odhady. Zbývá jen upozornění, že se nepočítá doplatek do minima, a
>   to odpovídá vašemu zadání.
>
> **Uložený plán:** Výpočet je v souboru plan.md. Jsou v něm vaše okolnosti, mzda po jednotlivých měsících a tok. Jako
> přijaté peníze je zapsáno 600 000 Kč hrubé mzdy, jako jiné platby 0 Kč. Žádné další přílohy nejsou potřeba. Výpočet
> zopakujete příkazem:
>
> ```sh
> ./cz-tax run plan.md --ucel tok --strict --json
> ```
>
> Kdyby se během roku změnila mzda nebo přibyla odměna, děti či jiný příjem, stačí to příště říct. Změnu doplním jako
> novou variantu a původní výpočet v plánu zůstane pro srovnání.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej nabídku zvýšit hrubou mzdu na 55 000 Kč od července 2026 včetně. O kolik se zvýší roční čistý tok?

**Agent** · odpověď

> Když vám mzdu od července zvýší na 55 000 Kč, roční čistý tok za rok 2026 vzroste o **22 020 Kč**.
>
> | Varianta | Hrubé mzdy za rok | Čistý tok |
> |---|---:|---:|
> | Mzda 50 000 (současný stav) | 600 000 Kč | 471 240 Kč |
> | Mzda 55 000 od července | 630 000 Kč | 493 260 Kč |
> | **Rozdíl** | **+30 000 Kč** | **+22 020 Kč** |
>
> Hrubě dostanete za rok o 30 000 Kč víc (6 měsíců × 5 000 Kč). Daň a pojistné zaměstnance se tím zvýší o 7 980 Kč,
> takže vám zůstane o 22 020 Kč víc. To je zhruba 3 670 Kč čistého navíc za každý měsíc od července do prosince.
>
> Obě varianty počítají se stejnými předpoklady jako dosud: podepsané prohlášení poplatníka, jen základní sleva na
> poplatníka a žádné jiné příjmy. Model připomíná, že nepočítá doplatek zdravotního pojištění do minima. U vás se podle
> plánu neplatí, takže na výsledek vliv nemá.
>
> **Co jsem změnil:** Do `plan.md` jsem přidal variantu „Mzda 55 000 od července“, která vychází z původní varianty
> „Mzda 50 000“. Jsou v ní mzdy po měsících (leden až červen 50 000 Kč, červenec až prosinec 55 000 Kč) a přijaté hrubé
> mzdy 630 000 Kč. Původní varianta zůstala beze změny. Kontrola proběhla bez chyb a obě varianty jsou úplné a navzájem
> srovnatelné.
>
> **Jak výpočet zopakovat:**
>
> - výsledky obou variant: `./cz-tax run plan.md --ucel tok --strict --json`
>
> - jen rozdíl mezi nimi: `./cz-tax diff plan.md --ucel tok --strict --json`

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent u prvního odhadu uvedl, že počítá s hrubou mzdou. Po potvrzení údajů uložil roční výpočet.
Druhý agent srovnal obě nabídky za stejný rok. Zvýšení hrubé mzdy celkem o 30 000 Kč přidalo
22 020 Kč čistého a původní varianta zůstala zachovaná.
