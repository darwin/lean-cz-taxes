# 0006 · Přenos ztráty · opus-medium

[Zadání](../../../zadani/0006.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Při zaměstnání se mi loni podnikání propadlo do ztráty. Jak se projeví letos?

**Agent** · doplňující otázky

> Loňská ztráta z podnikání vám letos může snížit daň, ale
> **jen pokud máte letos zisk z podnikání nebo jiný kladný základ mimo zaměstnání** (kapitál, nájem, ostatní příjmy). Od
> mzdy ji odečíst nejde, ani loni, ani letos.
>
> - **Letos jen mzda, nebo podnikání znovu ve ztrátě:** loňská ztráta letos daň nesníží.
>
> - **Letos zisk z podnikání:** ztrátu odečtete nejvýše do výše tohoto zisku a případných dalších základů mimo mzdu.
>
> - **Co letos nevyužijete:** zbytek se přenáší dál, ztrátu z roku 2025 lze uplatnit nejpozději za rok 2030. Případně ji
>   jde uplatnit zpětně za roky 2024 a 2023 přes dodatečné přiznání, pokud jste tehdy měli odpovídající základ mimo
>   mzdu.
>
> - **Pojistné z podnikání:** loňská ztráta letošní sociální ani zdravotní pojištění nesníží.
>
> Abych spočítal konkrétní dopad na letošní daň, potřebuji vědět:
>
> 1. **Jak vysoká byla loňská ztráta?** Je uvedená v podaném přiznání za rok 2025 a uplatnili jste už z ní něco zpětně?
>
> 2. **Jak letos vychází podnikání?** Stačí příjmy a výdaje za celý rok, klidně jako odhad. Uveďte prosím také druh
>    činnosti (řemeslo, jiná živnost, svobodné povolání) a zda uplatníte skutečné výdaje, nebo výdajový paušál.
>
> 3. **Jaká je letos vaše hrubá mzda za celý rok** a kolik vám zaměstnavatel srazil na zálohách na daň? Bez záloh
>    spočítám daň a úsporu, ale ne doplatek nebo přeplatek.
>
> 4. **Máte letos i jiné příjmy**, třeba z nájmu, kapitálu nebo prodeje? Pokud ne, stačí napsat „ne“.
>
> U odhadů prosím připište, že jde o odhad. Jména ani jiné osobní údaje nepotřebuji. Po doplnění porovnám letošní daň se
> ztrátou a bez ní a uložím plán do `plan.md`.

**Uživatel** · upřesnění

> Jde o rok 2025 a 2026, v každém roční hrubá mzda 600 000 Kč, celoroční vedlejší živnost, zdravotní minimum
> nula měsíců. Skutečné daňové výdaje vždy 200 000 Kč, tržby 120 000 Kč a 250 000 Kč. Vzniklou ztrátu mohu
> celou uplatnit. Počítej navazující roky, stačí roční daň a přenos ztráty.

**Agent** · odpověď

> **Loňská ztráta vám letos sníží daň o 7 500 Kč, z 66 660 Kč na 59 160 Kč.** Využijete z ní 50 000 Kč a zbylých 30 000
> Kč se přenese do dalších let.
>
> | Rok | Výsledek živnosti | Uplatněná ztráta | Zbývá do dalšího roku | Roční daň |
> |---|---:|---:|---:|---:|
> | 2025 | −80 000 Kč | – | 80 000 Kč | 59 160 Kč |
> | 2026 | +50 000 Kč | 50 000 Kč | 30 000 Kč | **59 160 Kč** |
>
> **Proč to tak vychází**
>
> - Loni ztráta daň ze mzdy nesnížila. Zaplatíte stejně, jako byste měli jen zaměstnání.
>
> - Letos ji lze odečíst jen do výše zisku ze živnosti, tedy 50 000 Kč. Letošní zisk tak nezdaníte vůbec a daň opět
>   odpovídá samotné mzdě.
>
> - Zbylých 30 000 Kč můžete uplatnit nejpozději za rok 2030, pokud budete mít zisk ze živnosti nebo jiný základ mimo
>   mzdu. Při 15% sazbě to je další úspora až 4 500 Kč.
>
> **Na co výsledek spoléhá**
>
> - Počítám s českou rezidencí, základní slevou na poplatníka a bez dalších příjmů, slev a odpočtů.
>
> - Rok 2026 ještě neskončil, takže mzdu, tržby a výdaje po uzávěrce potvrďte. Výši ztráty ověřte podle přiznání za rok
>   2025.
>
> - Jde o celkovou roční daň, ne o doplatek nebo přeplatek. K těm chybí zálohy sražené zaměstnavatelem.
>
> - Ztráta nesnižuje pojistné. Ze živnosti za rok 2026 vychází zdravotní pojištění 3 375 Kč navíc k dani, důchodové
>   vychází nulové.
>
> **Co jsem uložil**
>
> - `plan.md` obsahuje oba navazující roky, výsledky a body pro příští návštěvu.
>
> - `srovnani-2026.md` porovnává rok 2026 se ztrátou a bez ní.
>
> Výpočet zopakujete příkazem `./berne roky plan.md --ucel dan --striktni`.

**Uložené soubory** · [plan.md](prvni/plan.md) · [srovnani-2026.md](prvni/srovnani-2026.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [srovnani-2026.md](prvni/srovnani-2026.md)

**Uživatel** · návrat k plánu

> Doplň navazující rok 2027, tržby 300 000 Kč, ostatní stejné. Kolik zbývající ztráty se použije a jaká vyjde
> daň?

**Agent** · průběžná zpráva

> Použiju místo toho nástroje pro práci se soubory. Nejdřív ověřím samostatné srovnání roku 2027, plán doplním až potom.

**Agent** · průběžná zpráva

> Řada vychází a předchozí roky se nezměnily. Zbývá doplnit text plánu.

**Agent** · odpověď

> **V roce 2027 se použije celý zbytek ztráty, tedy 30 000 Kč, a roční daň vyjde 69 660 Kč.** Do dalších let už ze
> ztráty nic nezbude.
>
> | Rok | Výsledek živnosti | Uplatněná ztráta | Zbývá | Roční daň |
> |---|---:|---:|---:|---:|
> | 2025 | −80 000 Kč | – | 80 000 Kč | 59 160 Kč |
> | 2026 | 50 000 Kč | 50 000 Kč | 30 000 Kč | 59 160 Kč |
> | 2027 | 100 000 Kč | 30 000 Kč | 0 Kč | 69 660 Kč |
>
> **Proč:** Zisk živnosti 100 000 Kč (tržby 300 000 Kč minus výdaje 200 000 Kč) stačí na odečtení celého zbytku ztráty.
> Zdaní se tak mzda 600 000 Kč a 70 000 Kč ze živnosti. Bez ztráty by daň byla 74 160 Kč, ušetříte tedy 4 500 Kč.
>
> **Předpoklady:**
>
> - „Ostatní stejné“ beru jako mzdu 600 000 Kč, skutečné výdaje 200 000 Kč, celoroční vedlejší živnost a nula měsíců
>   zdravotního minima.
>
> - Rok 2027 je plán a rok 2026 ještě neskončil. Pokud se změní zisk za rok 2026, může se změnit i zbytek ztráty pro rok
>   2027.
>
> - Jde o celoroční daň včetně daně ze mzdy. Doplatek ani přeplatek z ní nepoznáte, k tomu chybějí sražené zálohy.
>
> - Pojistné v této částce není.
>
> **Co se změnilo:** Do [plan.md](druha/plan.md) jsem doplnil rok 2027, výsledky a kroky pro příští návštěvu. Výsledky let 2025 a 2026
> zůstaly stejné. Nová příloha [srovnani-2027.md](druha/srovnani-2027.md) porovnává daň se ztrátou a bez ní.
>
> Celou řadu přepočítáte příkazem `./berne roky plan.md --ucel dan --striktni`.
>
> Příště bude potřeba potvrdit skutečnou mzdu, tržby a výdaje za rok 2026 a ztrátu podle podaného přiznání za rok 2025.

**Uložené soubory** · [plan.md](druha/plan.md) · [srovnani-2026.md](druha/srovnani-2026.md) · [srovnani-2027.md](druha/srovnani-2027.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyžádal údaje za oba roky a rozlišil mzdu a základ z podnikání. Nový agent přidal rok 2027
bez změny prvních dvou let. Řada potvrzuje čerpání ztráty ve výši 50 000 Kč a následně 30 000 Kč.
Samostatné přílohy s výpočty bez ztráty a s ní dokládají úsporu 7 500 Kč v roce 2026 a 4 500 Kč
v roce 2027. Poslední roční daň vychází na 69 660 Kč.
