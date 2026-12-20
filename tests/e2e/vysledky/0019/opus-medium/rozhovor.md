# 0019 · Tři roky jedné firmy · opus-medium

[Zadání](../../../zadani/0019.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Chci si vést roční plány jedné firmy a její vlastnice v samostatných souborech. Jak se přenese ztráta z roku
> 2025 do roku 2026? Ulož i snímek prvního roku pro kontrolu.

**Agent** · průběžná zpráva

> Hledám v katalogu, které údaje firma a osoba potřebují pro přenos ztráty, abych se ptal jen na nezbytné.

**Agent** · doplňující otázky

> Než začnu počítat, potřebuji od vás několik údajů. Žádné jsem zatím nezapsal a nic nedosazuji odhadem.
>
> **Jak bych to uspořádal (potvrďte prosím):**
>
> - Pro každý rok jeden plán, tedy `2025/plan.md` a `2026/plan.md`. V obou bude firma i její vlastnice pod stálými
>   přezdívkami, třeba „Firma A“ (`firmaA`) a „vlastnice“ (`ona`).
>
> - Oba roky propojí řada let v `plan.md`. Přenos ztráty z roku 2025 do roku 2026 zkontroluji příkazem `years`.
>
> - Rok 2025 uložím jako snímek výpočtu v JSON vedle plánu, abyste ho mohla příště porovnat.
>
> **Otázky:**
>
> 1. **Čí ztráta to je?** Daňová ztráta firmy, ztráta vlastnice (třeba z její živnosti), nebo obou?
>
> 2. **Firma v roce 2025:**
>    - výsledek hospodaření, případně ještě před mzdou vlastnice,
>    - výše daňové ztráty, kterou firma vykázala nebo vykáže v přiznání,
>    - zda vlastnici platila mzdu a kolik měsíčně,
>    - zda vyplácela podíl na zisku (stačí „ne“),
>    - kolik má nerozděleného zisku z dřívějších let (může být 0).
>
> 3. **Firma v roce 2026:** očekávaný výsledek, mzda vlastnice a případná výplata podílu.
>
> 4. **Vlastnice:** má vlastnice kromě mzdy z firmy ještě jiné příjmy? Pokud je ztráta její, uveďte prosím také výši a
>    druh ztráty.
>
> 5. **Podíl vlastnice ve firmě:** patří jí 100 %?
>
> Stačí odpovědět běžnou češtinou, soubory připravím sám.

**Uživatel** · upřesnění

> Majitelka Magda a její česká s.r.o. Jeřáb. Magda drží trvale 100 % firmy na kapitálu i zisku, mzda a ostatní
> příjmy nula, firma nerozděluje žádný zisk a na počátku 2025 žádný starší nemá. V roce 2025 měla výsledek −95 000
> Kč a stanovenou ztrátu 95 000 Kč plně dostupnou pro příští roky, v roce 2026 výsledek 65 000 Kč. Bez mezd a
> dalších úprav. Zajímají mě uplatněná ztráta, zůstatek a daň firmy. Společné údaje do podkladu, roky spoj z
> Markdownu. Snímek 2025 nech jako samostatnou kontrolu.

**Agent** · průběžná zpráva

> Mám dost údajů. Zakládám společný podklad, dva roční plány a řadu let v `plan.md`, potom je ověřím.

**Agent** · průběžná zpráva

> I'll edit the files directly.

**Agent** · průběžná zpráva

> Údaje konkrétního roku přesunu do varianty, protože pod hlavičku subjektu je zapsat nelze.

**Agent** · průběžná zpráva

> Oba roky samostatně projdou. Rok 2026 bez řady let zatím vychází bez ztráty: 13 650 Kč. Teď je propojím v `plan.md`.

**Agent** · průběžná zpráva

> Řada vychází. Ukládám snímek roku 2025 a kontroluji ho přepočtem.

**Agent** · průběžná zpráva

> Snímek souhlasí s dnešním modelem. Zapisuji výsledek a postup pro příští návštěvu do `plan.md`.

**Agent** · odpověď

> Řada let přenese celou ztrátu Jeřábu z roku 2025, tedy 95 000 Kč, do roku 2026. V roce 2026 z ní firma uplatní 65 000
> Kč, celý svůj zisk. Základ daně je proto nulový a **daň z příjmů firmy (DPPO) za rok 2026 vychází 0 Kč**. Na další
> roky zůstává 30 000 Kč.
>
> | Rok | Výsledek | Ztráta vznikla | Ztráta uplatněna | Zůstatek ztráty | DPPO |
> | --- | ---: | ---: | ---: | ---: | ---: |
> | 2025 | −95 000 Kč | 95 000 Kč | – | 95 000 Kč | 0 Kč |
> | 2026 | 65 000 Kč | 0 Kč | 65 000 Kč | 30 000 Kč | 0 Kč |
>
> Magda nemá v žádném roce příjem ani daň.
>
> **Jak přenos funguje:**
>
> - Soubor `2026/plan.md` ztrátu sám neobsahuje, přebírá ji až řada let v `plan.md`.
>
> - Pokud byste rok 2026 počítala samostatně, nebyla by v něm žádná ztráta. Daň by pak vyšla 13 650 Kč, tedy 21 % z 65
>   000 Kč. Rok 2026 proto počítejte vždy přes řadu.
>
> - Výstup řady to ukazuje v přenosu `jerab.dppo.ztraty` ze zdroje „zbývající stanovené ztráty“. V roce 2026 je ve
>   výstupu uplatněno 65 000 Kč a do dalšího roku zbývá 30 000 Kč.
>
> **Je třeba potvrdit:** řada žádá potvrzení nerozděleného zisku na počátku roku 2026. Zapsal jsem 0 Kč a řada ze stavu
> roku 2025 počítá také 0 Kč. Potvrďte prosím, že to odpovídá účetnictví.
>
> **Snímek roku 2025** je v `2025/snimek.json`. Řada ho nepoužívá, rok 2025 přebírá z Markdownu, takže slouží jen ke
> kontrole. Přepočet snímku dnešním modelem dal stejné vstupy i stejný výsledek. Snímek obsahuje i údaje o Magdě.
>
> **Uložené soubory:**
>
> - `spolecne.md`: Magda, firma Jeřáb, 100% podíl a nulová výplata zisku, platí pro oba roky.
>
> - `2025/plan.md`: varianta „Skutečnost“ s výsledkem −95 000 Kč a stanovenou ztrátou 95 000 Kč.
>
> - `2026/plan.md`: varianta „Plán“ s výsledkem 65 000 Kč.
>
> - `plan.md`: řada let, výsledek, úkoly na příště a příkazy k zopakování výpočtu.
>
> Výpočet zopakujete příkazem `./cz-tax years plan.md --subjekt jerab --ucel dppo --strict`. Snímek zkontrolujete
> příkazem `./cz-tax compare 2025/snimek.json --json`.
>
> Rok 2026 je zatím plán. Po uzávěrce účetnictví zapíšu skutečné údaje do nové varianty „Skutečnost“ a v řadě nahradím
> jimi plán.

**Uložené soubory** · [plan.md](prvni/plan.md) · [2025/plan.md](prvni/2025/plan.md) · [2025/snimek.json](prvni/2025/snimek.json) · [2026/plan.md](prvni/2026/plan.md) · [spolecne.md](prvni/spolecne.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [2025/plan.md](prvni/2025/plan.md) · [2025/snimek.json](prvni/2025/snimek.json) · [2026/plan.md](prvni/2026/plan.md) · [spolecne.md](prvni/spolecne.md)

**Uživatel** · návrat k plánu

> Přidej rok 2027, firma se přejmenovala na Jeřáb servis. Výsledek 170 000 Kč a jinak všechno jako dřív. Kolik
> využije ze ztráty a jaká bude daň firmy? Zkontroluj také, že původní rok 2025 sedí s uloženým snímkem.

**Agent** · průběžná zpráva

> Zatím jsem si přečetl plán, roční soubory a gramatiku. Teď založím 2027/plan.md s novým názvem firmy a stejným ID
> `jerab` a výsledek ověřím.

**Agent** · průběžná zpráva

> Samostatně (bez ztráty) vychází 35 700 Kč. Teď přidám rok do řady.

**Agent** · průběžná zpráva

> Rok 2027 vychází: uplatněno 30 000 Kč, daň 29 400 Kč. Teď zkontroluji snímek roku 2025.

**Agent** · průběžná zpráva

> Snímek je sám se sebou v pořádku. Ověřím ještě, že jeho vstupy odpovídají 2025/plan.md, ze kterého řada skutečně
> počítá.

**Agent** · průběžná zpráva

> Snímek odpovídá markdownu. Nakonec aktualizuji text plánu.

**Agent** · odpověď

> **Rok 2027 (Jeřáb servis):** firma využije **30 000 Kč** ze ztráty z roku 2025. Je to celý zbytek, ztráta tím bude
> vyčerpaná. **Daň firmy vyjde 29 400 Kč.**
>
> | Rok | Název | Výsledek | Ztráta uplatněna | Zůstatek ztráty | DPPO |
> | --- | --- | ---: | ---: | ---: | ---: |
> | 2025 | Jeřáb | −95 000 Kč | – | 95 000 Kč | 0 Kč |
> | 2026 | Jeřáb | 65 000 Kč | 65 000 Kč | 30 000 Kč | 0 Kč |
> | 2027 | Jeřáb servis | 170 000 Kč | 30 000 Kč | 0 Kč | 29 400 Kč |
>
> - Po odečtení ztráty zbývá ze 170 000 Kč základ 140 000 Kč. Při sazbě 21 % to dává 29 400 Kč.
>
> - Firma nemá zálohy, takže celá částka je doplatek. Lhůta pro přiznání vychází na 3. 4. 2028, protože 1. 4. připadá na
>   sobotu.
>
> - Magda nemá ani v roce 2027 žádný příjem ani daň.
>
> **Rok 2025 sedí se snímkem.** Kontrola 2025/snimek.json hlásí shodu vstupů i výsledků s dnešním modelem. Jeho údaje
> jsou stejné jako v 2025/plan.md, ze kterého řada počítá: výsledek −95 000 Kč, stanovená ztráta 95 000 Kč a nulový
> starší zisk.
>
> **Co jsem změnil:**
>
> - **Nový soubor 2027/plan.md:** firma je tu zapsaná jako „Jeřáb servis“ pod stejným ID `jerab`, aby navázala na přenos
>   ztráty. Ostatní údaje jsou stejné jako ve spolecne.md. Ten jsem nechal beze změny, takže roky 2025 a 2026 si
>   ponechávají název Jeřáb. Když se ale změní společné údaje, je potřeba je upravit na obou místech.
>
> - **plan.md:** přidal jsem rok 2027 do řady let, rozšířil tabulku a doplnil úkoly na příští návštěvu.
>
> **Na co dát pozor:**
>
> - Roky 2026 i 2027 jsou zatím jen plán. Jiný výsledek roku 2026 změní zbytek ztráty i daň za rok 2027.
>
> - Pořád čeká na potvrzení, že firma neměla na začátku let 2026 a 2027 žádný starší nerozdělený zisk.
>
> - Když spočítáte rok 2027 samostatně, bez přenosu ztráty, vyjde 35 700 Kč. Platná je částka 29 400 Kč z celé řady let.
>
> Výpočet zopakujete takto: `./cz-tax years plan.md --subjekt jerab --ucel dppo --strict --json`

**Uložené soubory** · [plan.md](druha/plan.md) · [2025/plan.md](druha/2025/plan.md) · [2025/snimek.json](druha/2025/snimek.json) · [2026/plan.md](druha/2026/plan.md) · [2027/plan.md](druha/2027/plan.md) · [spolecne.md](druha/spolecne.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se doptal na vlastníka a dostupnou ztrátu. Každý rok má vlastní složku a čerpá ze společného
podkladu. Nový agent přidal rok 2027, zachoval totožnost přejmenované firmy a vysvětlil rozdíl mezi
samostatným výpočtem a řadou. Po uplatnění zbývajících 30 000 Kč vychází daň 29 400 Kč.
Původní roky i snímek 2025 se shodují.
