# 0019 · Tři roky jedné firmy · opus-medium

[Zadání](../../../zadani/0019.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Během zkoušky se revize změnila na `49d9f53`. Změna se týkala pouze testu zachování historie.
Model, nástroj, návod i zadání zůstaly stejné.

## První návštěva

**Uživatel** · první dotaz

> Chci si vést roční plány jedné firmy a její vlastnice v samostatných souborech. Jak se přenese ztráta z roku
> 2025 do roku 2026? Ulož i snímek prvního roku pro kontrolu.

**Agent** · průběžná zpráva

> Zkouška vyšla: přenos funguje, jakmile je ztráta za rok 2025 zadaná jako stanovená. Teď po sobě smažu smyšlené soubory
> a pak vám napíšu, co potřebuji doplnit.

**Agent** · doplňující otázky

> Ztráta firmy za rok 2025 sníží v roce 2026 základ její daně, nejvýš do výše tohoto základu.
> **Zatím ale nemám žádné částky, takže plán ani snímek ještě nejsou uložené.**
>
> Přenos jsem ověřil na smyšlené firmě se ztrátou 300 000 Kč v roce 2025 a ziskem 500 000 Kč v roce 2026:
>
> | Ztráta v plánu 2025 | Daň firmy 2026 |
> | --- | ---: |
> | Jen vypočtená, zatím nestanovená | 105 000 Kč |
> | Zadaná jako stanovená | 42 000 Kč |
>
> - **Kdy se přenese:** sám záporný výsledek nestačí, v plánu 2025 musí být i stanovená ztráta. Do roku 2026 se pak
>   převede automaticky.
>
> - **Komu patří:** ztráta zůstává firmě, vlastnici daň nesníží. Případná ztráta z její vlastní živnosti by se vedla
>   zvlášť u ní.
>
> - **Co se nepřevezme samo:** starší zisk k rozdělení na začátku roku 2026 je potřeba potvrdit podle účetnictví.
>
> **Prosím o doplnění (stačí přezdívky a u odhadů poznámka „odhad“):**
>
> 1. **Ztráta 2025:** Je to ztráta firmy? Kolik činí a byla už stanovena na základě podaného přiznání, nebo jde zatím
>    jen o výpočet?
>
> 2. **Firma 2025 a 2026:** Jaký byl a bude výsledek před zdaněním za každý rok? Je v něm už započtená mzda vlastnice
>    včetně odvodů? Má firma jiné starší ztráty nebo daňové úpravy výsledku?
>
> 3. **Zisk k rozdělení:** Kolik staršího nerozděleného zisku měla firma na začátku každého roku a kolik z něj v každém
>    roce vyplatila? Pokud nic, napište nulu.
>
> 4. **Vlastnice:** Má celý podíl? Jakou měla v každém roce hrubou měsíční mzdu z firmy a podepsala tam prohlášení k
>    dani? Měla i jiné příjmy?
>
> Potom uložím samostatné soubory pro roky 2025 a 2026, `plan.md`, který je propojí, a snímek roku 2025 pro pozdější
> kontrolu.

**Uživatel** · upřesnění

> Majitelka Magda a její česká s.r.o. Jeřáb. Magda drží trvale 100 % firmy na kapitálu i zisku, mzda a ostatní
> příjmy nula, firma nerozděluje žádný zisk a na počátku 2025 žádný starší nemá. V roce 2025 měla výsledek −95 000
> Kč a stanovenou ztrátu 95 000 Kč plně dostupnou pro příští roky, v roce 2026 výsledek 65 000 Kč. Bez mezd a
> dalších úprav. Zajímají mě uplatněná ztráta, zůstatek a daň firmy. Společné údaje do podkladu, roky spoj z
> Markdownu. Snímek 2025 nech jako samostatnou kontrolu.

**Agent** · průběžná zpráva

> Výpočet i snímek sedí. Doplním do plánu výsledek a postup pro příště.

**Agent** · odpověď

> **Jeřáb v roce 2026 uplatní 65 000 Kč ztráty z roku 2025, zbude 30 000 Kč a daň firmy bude 0 Kč.**
>
> | Firma Jeřáb | 2025 | 2026 |
> | --- | ---: | ---: |
> | Výsledek před zdaněním | −95 000 Kč | 65 000 Kč |
> | Uplatněná ztráta | 0 Kč | 65 000 Kč |
> | Zůstatek ztráty na konci roku | 95 000 Kč | 30 000 Kč |
> | Daň firmy | 0 Kč | 0 Kč |
>
> Ztrátu lze odečíst nejvýš do výše základu daně. Základ 65 000 Kč tak klesne na nulu a zbylých 30 000 Kč se přenese do
> dalších let. Magdě ztráta daň nemění, v obou letech jí vychází 0 Kč.
>
> **Předpoklady**
>
> - Výsledek 65 000 Kč za rok 2026 je zatím plán, po uzavření roku ho ověřte.
>
> - Starší zisk k rozdělení na začátku roku 2026 jsem zadal jako nulu. Vyplývá to z nuly na začátku roku 2025 a ze
>   ztráty za tento rok, ale výpočet žádá potvrzení podle účetnictví. Daň firmy ani přenos ztráty to neovlivní.
>
> **Uložené soubory**
>
> - `plan.md` spojuje oba roky z Markdownu a obsahuje výsledky i postup pro příští návštěvu.
>
> - `podklad.md` obsahuje společné údaje o Magdě a firmě.
>
> - `2025.md` a `2026.md` obsahují údaje jednotlivých let. Samotný `2026.md` ztrátu neodečte, proto daň počítejte přes
>   `plan.md`.
>
> - `snimek-2025.json` je samostatná kontrola, plán z něj nic nečte. Kontrolní přepočet s ním souhlasí.
>
> Výpočet zopakujete takto:
>
> ```bash
> ./berne roky plan.md --subjekt jerab --ucel dppo --striktni --json
> ./berne snimek porovnej snimek-2025.json --json
> ```
>
> Uplatněnou ztrátu a zůstatek najdete v prvním výstupu u roku 2026 v části `evidenceZtrat.drivejsi` jako `uplatneno` a
> `dalsi`.

**Uložené soubory** · [plan.md](prvni/plan.md) · [2025.md](prvni/2025.md) · [2026.md](prvni/2026.md) · [podklad.md](prvni/podklad.md) · [snimek-2025.json](prvni/snimek-2025.json)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [2025.md](prvni/2025.md) · [2026.md](prvni/2026.md) · [podklad.md](prvni/podklad.md) · [snimek-2025.json](prvni/snimek-2025.json)

**Uživatel** · návrat k plánu

> Přidej rok 2027, firma se přejmenovala na Jeřáb servis. Výsledek 170 000 Kč a jinak všechno jako dřív. Kolik
> využije ze ztráty a jaká bude daň firmy? Zkontroluj také, že původní rok 2025 sedí s uloženým snímkem.

**Agent** · průběžná zpráva

> Snímek roku 2025 souhlasí. Nový název patří až do roku 2027, protože úprava společného podkladu by změnila i starší
> roky.

**Agent** · průběžná zpráva

> Řada počítá, ale samotný soubor 2027 bez staršího zisku neprojde. Doplním ho stejně jako v roce 2026 a upravím plán.

**Agent** · průběžná zpráva

> Tenhle příkaz mohl jen přepočítat vstupy uložené ve snímku. Ověřím ještě, že snímek odpovídá i dnešnímu `2025.md`.

**Agent** · průběžná zpráva

> Podklady i částky souhlasí. Rozdíl způsobil jen můj širší výběr, kontrolu proto zopakuji se stejným účelem a firmou.

**Agent** · odpověď

> V roce 2027 firma využije **zbývajících 30 000 Kč ztráty** a zaplatí **daň 29 400 Kč**. Rok 2025 s uloženým snímkem
> sedí.
>
> | Firma | 2025 | 2026 (plán) | 2027 (plán) |
> | --- | ---: | ---: | ---: |
> | Výsledek před zdaněním | −95 000 Kč | 65 000 Kč | 170 000 Kč |
> | Uplatněná ztráta | 0 Kč | 65 000 Kč | 30 000 Kč |
> | Zbývající ztráta | 95 000 Kč | 30 000 Kč | 0 Kč |
> | Základ daně | 0 Kč | 0 Kč | 140 000 Kč |
> | **Daň firmy** | **0 Kč** | **0 Kč** | **29 400 Kč** |
>
> **Proč:** Ze ztráty 95 000 Kč spotřebuje 65 000 Kč už rok 2026. Na rok 2027 proto zbývá 30 000 Kč a daň je 21 % ze 140
> 000 Kč. Po zdanění zůstane z výsledku 140 600 Kč. Přejmenování na ztrátu nemá vliv, protože jde o tutéž firmu.
>
> **Kontrola roku 2025:** Vstupy i výsledky ve snímku se shodují s novým přepočtem i s dnešním souborem `2025.md`. Liší
> se jen revize výpočetního modelu, na částky to vliv nemá.
>
> **Předpoklady:**
>
> - „Jinak všechno jako dřív“ beru tak, že Magda dál vlastní 100 % firmy, nemá mzdu ani jiné příjmy a firma nevyplácí
>   mzdy ani zisk. Její daň je i v roce 2027 0 Kč.
>
> - Výsledek 65 000 Kč za rok 2026 je zatím plán. Když se změní, může se změnit i ztráta zbývající na rok 2027, a tím i
>   daň.
>
> - Starší zisk k rozdělení je na začátku roku 2027 nula, protože zisk za rok 2026 nepokryl celou ztrátu z roku 2025.
>   Potvrďte to prosím podle účetnictví. Vypočtenou daň to neovlivní.
>
> **Co se změnilo v plánu:**
>
> - Nový soubor `2027.md` obsahuje údaje roku 2027 a název Jeřáb servis. V letech 2025 a 2026 zůstává původní název
>   Jeřáb.
>
> - V `plan.md` přibyl rok 2027, nová tabulka a kroky pro příští návštěvu.
>
> - Soubory `podklad.md`, `2025.md`, `2026.md` a `snimek-2025.json` zůstaly beze změny.
>
> Příště stačí přinést skutečný výsledek za rok 2026. Přepočet spustíte takto:
>
> ```bash
> ./berne roky plan.md --subjekt jerab --ucel dppo --striktni
> ```

**Uložené soubory** · [plan.md](druha/plan.md) · [2025.md](druha/2025.md) · [2026.md](druha/2026.md) · [2027.md](druha/2027.md) · [podklad.md](druha/podklad.md) · [snimek-2025.json](druha/snimek-2025.json)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent rozlišil vypočtenou a stanovenou ztrátu. Propojil samostatné roky a uložil snímek roku 2025.
Nový agent ověřil i shodu snímku s předaným ročním souborem. Starší roky, společný podklad a snímek
zůstaly beze změny. Firma má nový název až v roce 2027, uplatní zbývajících 30 000 Kč ztráty a daň
činí 29 400 Kč. Řada let potvrzuje i čerpání 65 000 Kč v roce 2026.
