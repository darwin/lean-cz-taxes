# 0018 · Přidat jen jednomu zaměstnanci · opus-medium

[Zadání](../../../zadani/0018.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> V české firmě máme dva zaměstnance. Zajímá mě za rok 2026 jejich čistý příjem, náklad pro firmu i daň firmy.

**Agent** · doplňující otázky

> Spočítám čistý příjem obou zaměstnanců, náklad firmy na každého i daň firmy za rok 2026. Potřebuju k tomu pár údajů,
> stačí přezdívky místo jmen.
>
> **Zaměstnanci (za každého zvlášť)**
>
> 1. Jaká byla hrubá měsíční mzda? Pokud se během roku měnila nebo byly odměny, napište částky podle měsíců.
>
> 2. Pracoval celý rok na běžnou pracovní smlouvu? Pokud ne, uveďte datum nástupu či odchodu, případně zda šlo o DPP
>    nebo DPČ.
>
> 3. Podepsal u vás prohlášení poplatníka na celý rok? Pokud jen na část, na které měsíce?
>
> **Firma**
>
> 4. Jaký je výsledek hospodaření za rok 2026 před zdaněním? Stačí odhad, jen ho tak označte.
>
> 5. Je v této částce už odečtený náklad na mzdy obou zaměstnanců, tedy hrubé mzdy i pojistné placené firmou? Pokud jen
>    zčásti, jaká částka v ní je?
>
> 6. Upravuje se výsledek pro daň? Jde hlavně o daňově neuznatelné náklady, rozdíl účetních a daňových odpisů, ztráty z
>    minulých let, dary nebo slevy na dani. Pokud nic z toho nemáte, napište „bez úprav“.
>
> Pokud neřeknete jinak, budu počítat s tím, že:
>
> - zdaňovacím obdobím firmy je kalendářní rok 2026,
>
> - zaměstnanci nemají jiné příjmy a uplatňují jen základní slevu na poplatníka, tedy bez dětí a dalších odpočtů,
>
> - nemají zaměstnanecké benefity, například služební auto i pro soukromé účely,
>
> - firma letos nevyplácí podíly na zisku.
>
> Jestli některý předpoklad neplatí, napište mi to prosím k odpovědím. Pak vše spočítám a uložím do `plan.md`.

**Uživatel** · upřesnění

> Dílna Kruh má před náklady na obě mzdy výsledek 2 500 000 Kč, bez dalších úprav, žádný starší zisk ani výplata
> zisku. Karel 45 000 a Bára 36 000 Kč hrubého měsíčně. Oba celý rok v běžném pracovním poměru s prohlášením u
> nás. Bez dalších příjmů a zvýhodnění.

**Agent** · průběžná zpráva

> Plán je spočítaný a snímek uložený. Teď ještě ověřuju, že přepočet sedí, a kontroluju poznámky a korekce u výsledku.

**Agent** · odpověď

> Za rok 2026 zůstane Karlovi čistého **427 200 Kč** a Báře **347 928 Kč**. Dílnu Kruh stojí obě mzdy **1 300 536 Kč** a
> daň firmy vychází na **251 790 Kč**.
>
> | Za rok 2026 | Karel | Bára | Celkem |
> | --- | ---: | ---: | ---: |
> | Hrubá mzda | 540 000 Kč | 432 000 Kč | 972 000 Kč |
> | Sociální pojistné zaměstnance | 38 340 Kč | 30 672 Kč | 69 012 Kč |
> | Zdravotní pojistné zaměstnance | 24 300 Kč | 19 440 Kč | 43 740 Kč |
> | Daň z příjmů po slevě | 50 160 Kč | 33 960 Kč | 84 120 Kč |
> | **Čistý příjem** | **427 200 Kč** | **347 928 Kč** | **775 128 Kč** |
> | Čistý příjem měsíčně | 35 600 Kč | 28 994 Kč | 64 594 Kč |
> | Pojistné placené firmou | 182 520 Kč | 146 016 Kč | 328 536 Kč |
> | **Náklad firmy** | **722 520 Kč** | **578 016 Kč** | **1 300 536 Kč** |
>
> **Daň firmy**
>
> | Položka | Částka |
> | --- | ---: |
> | Výsledek před mzdami | 2 500 000 Kč |
> | Náklad na obě mzdy | −1 300 536 Kč |
> | Zisk před zdaněním | 1 199 464 Kč |
> | Daň 21 % ze základu 1 199 000 Kč (zaokrouhleno na tisíce dolů) | −251 790 Kč |
> | **Zisk po zdanění** | **947 674 Kč** |
>
> Výsledek 2 500 000 Kč beru jako částku před hrubými mzdami i pojistným placeným firmou. Pokud už v ní pojistné
> odečtené bylo, daň firmy by vyšla vyšší.
>
> Počítám také s tím, že zaměstnanci nemají benefity a firma zdaňuje kalendářní rok. Uvedených 251 790 Kč je daň za celý
> rok. Pokud firma během roku platila zálohy, pošlete mi jejich částky a data a dopočítám doplatek.
>
> **Uložené soubory**
>
> - `plan.md` obsahuje zadání, předpoklady, výsledky a body pro příští návštěvu. Znovu ho spočítáte příkazem
>   `./berne spocitej plan.md`.
>
> - `snimek-2026.json` je uložený výpočet pro pozdější porovnání. Kontrolní přepočet s ním souhlasí.
>
> Po uzavření roku stačí doplnit skutečný výsledek firmy a případné odměny nebo úpravy základu daně.

**Uložené soubory** · [plan.md](prvni/plan.md) · [snimek-2026.json](prvni/snimek-2026.json)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [snimek-2026.json](prvni/snimek-2026.json)

**Uživatel** · návrat k plánu

> Co když od července zvýšíme Karlovi měsíční hrubou mzdu na 50 000 Kč? Přidej variantu a porovnej dopad na oba
> zaměstnance i na roční náklad a daň firmy.

**Agent** · průběžná zpráva

> Varianta je v plánu a kontrola úplnosti prošla. Teď ukládám snímek výpočtu obou variant a ověřím ho přepočtem.

**Agent** · odpověď

> Karel by za rok 2026 dostal čistého o **22 020 Kč více**, pro Báru se nic nemění. Firmu by zvýšení stálo o
> **40 140 Kč více** na mzdách. Na dani by ušetřila 8 400 Kč, takže by jí po zdanění zbylo o **31 740 Kč méně**.
>
> | Za rok 2026 | Dosavadní plán | Karel od července 50 000 Kč | Rozdíl |
> | --- | ---: | ---: | ---: |
> | Karel, hrubá mzda | 540 000 Kč | 570 000 Kč | +30 000 Kč |
> | Karel, čistý příjem | 427 200 Kč | 449 220 Kč | **+22 020 Kč** |
> | Bára, čistý příjem | 347 928 Kč | 347 928 Kč | 0 Kč |
> | Náklad firmy na obě mzdy | 1 300 536 Kč | 1 340 676 Kč | **+40 140 Kč** |
> | Daň firmy | 251 790 Kč | 243 390 Kč | **−8 400 Kč** |
> | Zisk firmy po dani | 947 674 Kč | 915 934 Kč | **−31 740 Kč** |
>
> **Proč to tak vychází**
>
> - **Karel:** z 30 000 Kč hrubého navíc odejde 3 480 Kč na sociálním a zdravotním pojištění a 4 500 Kč na dani. Od
>   července má čistého o 3 670 Kč měsíčně více.
>
> - **Firma:** ke mzdě navíc platí pojistné 10 140 Kč, celkem tedy o 6 690 Kč měsíčně více. Vyšší náklad jí snižuje
>   základ daně, a proto klesne i daň.
>
> **Předpoklady:** Leden až červen zůstává na 45 000 Kč. Výsledek firmy před mzdami je dál 2 500 000 Kč. Varianta
> počítá, jako by se vyšší mzda vyplácela už od července 2026. Zpětný doplatek vyplacený až teď v prosinci by se musel
> spočítat zvlášť.
>
> **Co je uložené:** Do `plan.md` jsem přidal variantu „Karel od července 50 000 Kč“ a srovnání, původní varianta
> zůstala beze změny. Výpočet obou variant je v novém souboru `snimek-2026-varianty.json`, původní `snimek-2026.json`
> zůstal také. Srovnání zopakujete příkazem `./berne porovnej plan.md --detail`.
>
> **Potřebuji upřesnit:** Myslíte opravdu červenec 2026, nebo plánujete zvýšení až od července 2027? Pro rok 2027 bych
> připravil samostatný výpočet a potřeboval bych očekávaný výsledek firmy a mzdy obou zaměstnanců v tom roce.

**Uložené soubory** · [plan.md](druha/plan.md) · [snimek-2026-varianty.json](druha/snimek-2026-varianty.json) · [snimek-2026.json](druha/snimek-2026.json)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent zjistil mzdy obou zaměstnanců a ověřil, co zahrnuje výsledek firmy před mzdami. Při druhé
návštěvě změnil jen Karlovu mzdu od července. Karlův čistý příjem stoupne o 22 020 Kč, Báře zůstane
347 928 Kč. Roční náklad firmy vzroste o 40 140 Kč a její daň klesne o 8 400 Kč. První výpočet
zůstal stejný. Oba snímky lze přehrát.
