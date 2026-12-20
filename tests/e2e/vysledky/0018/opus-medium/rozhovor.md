# 0018 · Přidat jen jednomu zaměstnanci · opus-medium

[Zadání](../../../zadani/0018.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> V české firmě máme dva zaměstnance. Zajímá mě za rok 2026 jejich čistý příjem, náklad pro firmu i daň firmy.

**Agent** · průběžná zpráva

> Procházím gramatiku a katalog polí pro firmu se zaměstnanci, abych věděl, na co se vás zeptat.

**Agent** · doplňující otázky

> Rád to spočítám. Abych mohl určit čistou mzdu, náklad firmy i daň z příjmů firmy za rok 2026, potřebuji několik údajů.
> Jména ani rodná čísla nepotřebuji. Zaměstnance budu značit třeba „Zaměstnanec A“ a „Zaměstnanec B“ a firmu „Firma“.
>
> **Zaměstnanci (každý zvlášť):**
>
> 1. **Hrubá měsíční mzda.** Je stejná celý rok, nebo se během roku mění (např. od července)? Pracovali oba všech 12
>    měsíců?
>
> 2. **Prohlášení k dani:** podepsal ho u vaší firmy každý z nich na celý rok?
>
> 3. **Slevy navíc:** uplatňuje někdo děti (kolik, případně ZTP/P) nebo jinou slevu, třeba na studenta či invaliditu?
>    Pokud ne, počítám jen se základní slevou na poplatníka.
>
> 4. **Jiná práce:** mají jiné zaměstnání, DPP/DPČ nebo jsou zároveň společníky či jednateli firmy?
>
> **Firma:**
>
> 5. **Hospodářský výsledek za rok 2026 před započtením mezd těchto dvou zaměstnanců**, tedy výnosy minus ostatní
>    náklady. Stačí odhad, označím ho jako odhad.
>
> 6. **Úpravy základu daně:** máte daňově neuznatelné náklady, ztráty z minulých let nebo jiné položky, které mění
>    základ daně? Pokud nevíte, počítám bez nich.
>
> 7. **Výplata zisku:** vyplácí firma v roce 2026 podíl na zisku? Pokud ne, zapíšu nulu.
>
> Jakmile odpovíte, výpočet připravím, spustím ho místně a plán uložím do `plan.md`.

**Uživatel** · upřesnění

> Dílna Kruh má před náklady na obě mzdy výsledek 2 500 000 Kč, bez dalších úprav, žádný starší zisk ani výplata
> zisku. Karel 45 000 a Bára 36 000 Kč hrubého měsíčně. Oba celý rok v běžném pracovním poměru s prohlášením u
> nás. Bez dalších příjmů a zvýhodnění.

**Agent** · průběžná zpráva

> Plán je zapsaný a teď ho kontroluji s účely, které firma podporuje.

**Agent** · odpověď

> Karlovi za rok 2026 zůstane čistých **427 200 Kč** a Báře **347 928 Kč**. Obě mzdy stojí firmu **1 300 536 Kč** a
> Dílna Kruh zaplatí daň z příjmů **251 790 Kč**.
>
> | | Karel | Bára | Celkem |
> | --- | ---: | ---: | ---: |
> | Hrubá mzda za rok | 540 000 Kč | 432 000 Kč | 972 000 Kč |
> | Pojistné, které platí zaměstnanec (11,6 %) | 62 640 Kč | 50 112 Kč | 112 752 Kč |
> | Daň po základní slevě na poplatníka | 50 160 Kč | 33 960 Kč | 84 120 Kč |
> | **Čistý příjem za rok** | **427 200 Kč** | **347 928 Kč** | 775 128 Kč |
> | Čistá mzda měsíčně | 35 600 Kč | 28 994 Kč | |
> | Pojistné, které platí firma (33,8 %) | 182 520 Kč | 146 016 Kč | 328 536 Kč |
> | **Náklad firmy na mzdu** | **722 520 Kč** | **578 016 Kč** | **1 300 536 Kč** |
>
> **Daň firmy:**
>
> - Výsledek před mzdami 2 500 000 Kč − náklady na mzdy 1 300 536 Kč = 1 199 464 Kč.
>
> - Základ daně se zaokrouhlí dolů na celé tisíce, tedy na 1 199 000 Kč. Daň 21 % z něj je **251 790 Kč**.
>
> - Firmě zůstane výsledek po dani **947 674 Kč**. Zisk podle vašeho zadání nikomu nevyplácíte.
>
> Výpočet proběhl místně a kontrola nehlásí žádná upozornění ani odhadnuté parametry. Ruční přepočet pojistného, daně a
> sazby 21 % vyšel stejně. Výpočet platí jen pro zadané údaje: plná mzda celý rok, bez dětí a jiných slev, bez
> neuznatelných nákladů a bez odpisů. Zálohy na daň firmy ani termíny plateb jsem nepočítal.
>
> **Uložený soubor:** `plan.md` obsahuje zadání, tuto tabulku a body pro příští návštěvu. Přílohy nebyly potřeba.
> Výpočet zopakujete příkazem `./cz-tax run plan.md`.
>
> Až budete mít účetní závěrku, stačí v plánu nahradit výsledek před mzdami skutečnou částkou. Při změně mezd nebo slev
> zaměstnanců výpočet přepočítám.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Co když od července zvýšíme Karlovi měsíční hrubou mzdu na 50 000 Kč? Přidej variantu a porovnej dopad na oba
> zaměstnance i na roční náklad a daň firmy.

**Agent** · průběžná zpráva

> Přidám do plánu odvozenou variantu a spočítám ji.

**Agent** · odpověď

> Když Karlovi od července zvýšíte hrubou mzdu na 50 000 Kč, za rok 2026 dostane čistého o 22 020 Kč víc. Firmu to bude
> stát o 40 140 Kč víc, ale zaplatí o 8 400 Kč nižší daň z příjmů. Firmě tak po dani zůstane o 31 740 Kč méně. Báry se
> změna netýká.
>
> | | Základ | Karel od července 50 000 | Rozdíl |
> | --- | ---: | ---: | ---: |
> | Karel – hrubá mzda za rok | 540 000 Kč | 570 000 Kč | +30 000 Kč |
> | Karel – pojistné zaměstnance | 62 640 Kč | 66 120 Kč | +3 480 Kč |
> | Karel – daň po slevě | 50 160 Kč | 54 660 Kč | +4 500 Kč |
> | **Karel – čistý příjem za rok** | 427 200 Kč | 449 220 Kč | **+22 020 Kč** |
> | **Bára – čistý příjem za rok** | 347 928 Kč | 347 928 Kč | **0 Kč** |
> | **Firma – náklad na obě mzdy** | 1 300 536 Kč | 1 340 676 Kč | **+40 140 Kč** |
> | **Firma – daň z příjmů 21 %** | 251 790 Kč | 243 390 Kč | **−8 400 Kč** |
> | Firma – výsledek po dani | 947 674 Kč | 915 934 Kč | −31 740 Kč |
>
> **Odkud rozdíly jsou:**
>
> - **Karel:** Za šest měsíců dostane hrubého navíc 6 × 5 000 = 30 000 Kč. Z toho zaplatí 11,6 % na pojistném (3 480 Kč)
>   a 15 % na dani (4 500 Kč). Sleva na poplatníka zůstává stejná, takže mu zbude 22 020 Kč.
>
> - **Náklad firmy:** Kromě 30 000 Kč hrubého zaplatí firma ještě 33,8 % pojistného, tedy 10 140 Kč. Celkem je to 40 140
>   Kč.
>
> - **Daň firmy:** Vyšší náklad sníží její základ daně na 1 159 324 Kč, po zaokrouhlení 1 159 000 Kč. Daň z něj vychází
>   243 390 Kč, tedy o 8 400 Kč méně. Zvýšení mzdy tak firmu po započtení úspory na dani stojí 31 740 Kč.
>
> **Co jsem změnil:** Do `plan.md` jsem přidal variantu „Karel od července 50 000“. Ta od základu přebírá všechno a mění
> jen Karlovu mzdu na 6 × 45 000 + 6 × 50 000 Kč. Kontrola výpočtu prošla bez upozornění. K plánu jsem připsal tabulku
> srovnání. Bod na příští návštěvu jsem upravil: ověřit, zda se zvýšení skutečně uskutečnilo, a pak zapsat skutečně
> vyplacené mzdy z mzdové evidence. Původní variantu Základ jsem nechal beze změny.
>
> Výpočet zopakujete příkazem `./cz-tax run plan.md`. Změněná pole ukáže `./cz-tax diff plan.md --detail`.
>
> Výpočet stále vychází z výsledku firmy před mzdami ve výši 2 500 000 Kč. U obou zaměstnanců počítá jen se základní
> slevou. Až budou známá skutečná čísla z účetní závěrky, výsledek se může změnit.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si ověřil mzdy i výsledek firmy před mzdovými náklady. Nová varianta změnila jen Karlovu
mzdu ve druhém pololetí. Karel získá čistého o 22 020 Kč více, Bára zůstane na 347 928 Kč.
Nárůst nákladu o 40 140 Kč a pokles daně o 8 400 Kč odpovídají přepočtu. První varianta zůstala shodná.
