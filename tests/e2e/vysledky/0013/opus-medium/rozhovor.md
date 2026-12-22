# 0013 · Mzda a podíl ve dvou firmách · opus-medium

[Zadání](../../../zadani/0013.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Jsem společník ve dvou s.r.o., z obou mám mzdu, jedna rozdělí zisk. Kolik mi z toho za rok 2026 zbude a kolik z
> výplaty zisku připadne jiným lidem?

**Agent** · doplňující otázky

> Rád to spočítám, potřebuju k tomu ale pár údajů. Stačí odpovědět stručně. Firmám budu říkat A a B, jména ani
> identifikační čísla neposílejte.
>
> **Mzdy (u každé firmy zvlášť)**
>
> 1. Jaká je vaše **hrubá měsíční mzda** v A a v B? Byla po celý rok 2026 stejná? Pokud ne, napište ji po měsících,
>    případně od kdy do kdy jste mzdu měl/a.
>
> 2. Jde v obou firmách o **běžnou mzdu z pracovní smlouvy**, nebo o odměnu jednatele či společníka? Odměnu nemůžu bez
>    ověření počítat jako běžnou mzdu.
>
> 3. Ve které firmě máte podepsané **prohlášení poplatníka** (růžový formulář) a platilo celý rok?
>
> **Rozdělení zisku**
>
> 4. Která firma zisk rozdělí, **kolik celkem hrubého pro všechny společníky** a vyplatí to ještě v roce 2026? Pokud
>    znáte jen svou část, napište ji a výslovně uveďte, že je jen vaše a zda je před srážkou daně, nebo po ní.
>
> 5. Jaký máte v této firmě **podíl na zisku**? Podle společenské smlouvy se může lišit od podílu na kapitálu.
>
> 6. Kolik **nerozděleného zisku z minulých let** má tato firma podle účetnictví k dispozici? Druhou firmu stačí
>    potvrdit tak, že letos nevyplácí nic.
>
> Pokud je některá částka zatím jen odhad, připište to a v plánu ji tak označím.
>
> Z těchto údajů zjistím:
>
> - kolik vám za rok 2026 zbude ze mezd a podílu na zisku po dani a pojistném, včetně ročního vyúčtování daně,
>
> - kolik z výplaty zisku připadne ostatním společníkům.
>
> Počítám s českou rezidencí, základní slevou na poplatníka a žádnými dalšími příjmy, slevami ani odpočty. Hospodářský
> výsledek firem za rok 2026 potřebuju, jen pokud chcete spočítat i jejich daň.

**Uživatel** · upřesnění

> Radek má v Papíru 25 % a v Tisku 40 % zisku i kapitálu, zbytek patří ostatním. Obě běžné české společnosti mají
> před náklady na mé mzdy výsledek po 2 200 000 Kč bez dalších úprav. Po celý rok mám měsíčně hrubého v Papíru 60
> 000 Kč s prohlášením, v Tisku 32 000 Kč bez prohlášení. Jiný příjem nemám. Ze starších 800 000 Kč rozdělí Papír
> celkem 400 000 Kč, Tisk ze starších 600 000 Kč nic. Stačí roční pohled. U ostatních mě zajímá hrubý podíl.

**Agent** · průběžná zpráva

> Podklady stačí. Zapíšu plán a spočítám ho.

**Agent** · odpověď

> **Za rok 2026 vám zbude 926 176 Kč čistého. Ostatním společníkům Papíru připadne z výplaty zisku 300 000 Kč hrubého.**
>
> | Vaše peníze za rok 2026 | Hrubého | Pojistné | Daň | Čistého |
> |---|---:|---:|---:|---:|
> | Mzdy z Papíru (720 000 Kč) a Tisku (384 000 Kč) | 1 104 000 Kč | 128 064 Kč | 134 760 Kč | 841 176 Kč |
> | Podíl na zisku Papíru | 100 000 Kč | 0 Kč | 15 000 Kč | 85 000 Kč |
> | **Celkem** | **1 204 000 Kč** | **128 064 Kč** | **149 760 Kč** | **926 176 Kč** |
>
> - **Mzdy:** Na sociálním pojištění zaplatíte 78 384 Kč a na zdravotním 49 680 Kč. V dani je už započtená základní
>   sleva 30 840 Kč.
>
> - **Výplata zisku:** Ze 400 000 Kč máte 25 %, tedy 100 000 Kč. Papír vám z nich srazí 15% daň. Ostatním zbývá 75 %.
>   Tisk nerozděluje nic.
>
> - **Daňové přiznání:** Protože máte souběžně dvě mzdy se zálohovou daní, budete ho za rok 2026 podávat. Vypočtené
>   zálohy (77 160 Kč v Papíru a 57 600 Kč v Tisku) se rovnají roční dani, takže doplatek vychází nulový. Skutečné
>   zálohy ověřte v potvrzeních od obou firem.
>
> **Firmy po dani za rok 2026**
>
> | | Výsledek po dani | Starší zisk po výplatě |
> |---|---:|---:|
> | Papír | 977 080 Kč | 400 000 Kč |
> | Tisk | 1 332 148 Kč | 600 000 Kč |
>
> Zisk ponechaný ve firmách do vašich 926 176 Kč nepočítám.
>
> **Předpoklady, které jste výslovně nepotvrdil/a**
>
> - Obě mzdy jsou z běžného pracovního poměru, nejde o odměnu jednatele. Jinak by bylo potřeba výpočet znovu posoudit.
>
> - Papír podíl vyplatí ještě v roce 2026. Pokud peníze přijdou až v lednu, letos vám zbude 841 176 Kč a 85 000 Kč se
>   přesune do roku 2027.
>
> Výpočet neověřuje, zda má Papír na výplatu dost hotovosti a zda byla řádně schválena.
>
> Vše je uložené v `plan.md`, včetně varianty bez výplaty zisku a seznamu údajů k ověření při příští návštěvě. Další
> přílohy nejsou potřeba. Výpočet zopakujete příkazem `./berne spocitej plan.md --subjekt radek --ucel tok --striktni`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej možnost, že Papír nevyplatí zisk, ale od července mi zvýší mzdu na 66 000 Kč. Tisk rozdělí ze staršího
> zisku celkem 250 000 Kč. Jak se změní moje čisté peníze, hrubé podíly ostatních a náklad Papíru na práci?

**Agent** · průběžná zpráva

> Skript nebyl povolen, zápis tedy udělám přímo editorem.

**Agent** · průběžná zpráva

> Seznam se zapisuje s dvojtečkou, opravuji.

**Agent** · průběžná zpráva

> Výpočet prošel přísnou kontrolou. Doplním do plánu ještě popis a výsledky.

**Agent** · odpověď

> **V nové možnosti vám za rok 2026 zbude 952 600 Kč, o 26 424 Kč víc než při výplatě zisku z Papíru.** Ostatní
> společníci dostanou hrubého celkem o 150 000 Kč méně a Papír zaplatí za vaši práci o 48 168 Kč více.
>
> | Rok 2026 | Výplata z Papíru | Nová možnost | Rozdíl |
> | --- | ---: | ---: | ---: |
> | **Vaše čisté peníze** | 926 176 Kč | **952 600 Kč** | +26 424 Kč |
> | z toho ze mezd | 841 176 Kč | 867 600 Kč | +26 424 Kč |
> | z toho z podílu po srážce | 85 000 Kč | 85 000 Kč | 0 Kč |
> | **Hrubé podíly ostatních v Papíru** | 300 000 Kč | **0 Kč** | −300 000 Kč |
> | **Hrubé podíly ostatních v Tisku** | 0 Kč | **150 000 Kč** | +150 000 Kč |
> | **Náklad Papíru na vaši mzdu s odvody** | 963 360 Kč | **1 011 528 Kč** | +48 168 Kč |
>
> Kdyby zisk nevyplatila žádná firma a mzdy se neměnily, zbylo by vám 841 176 Kč. Nová možnost je proti tomu o 111 424
> Kč lepší.
>
> **Proč to tak vychází**
>
> - **Podíl:** 25 % ze 400 000 Kč i 40 % z 250 000 Kč je 100 000 Kč hrubého, po 15% srážce 85 000 Kč. Změna firmy vám
>   tedy nic nepřidá ani neubere.
>
> - **Mzda:** Hrubá mzda vzroste za šest měsíců o 36 000 Kč. Na pojistném z toho odejde 4 176 Kč a na dani 5 400 Kč.
>
> - **Papír:** Daň firmy klesne o 10 080 Kč, takže její letošní výsledek po dani se sníží o 38 088 Kč na 938 992 Kč.
>   Starší zisk 800 000 Kč jí zůstane celý.
>
> - **Tisk:** Ze staršího zisku mu zbude 350 000 Kč.
>
> **Předpoklady:** Počítám s běžným pracovním poměrem v obou firmách, ne s odměnou jednatele, a s výplatou podílu ještě
> letos. Model neověřuje, zda firmy mohou zisk vyplatit a mají na to hotovost.
>
> **Potřebuji od vás potvrdit:** Myslel jste červenec 2026, tedy že vyšší mzda už od července opravdu platí? Tak jsem to
> spočítal. Pokud jde o zvýšení až od července 2027, letošní výsledek s ním počítat nemůže a připravil bych zvlášť rok
> 2027.
>
> Do `plan.md` jsem přidal variantu „Vyšší mzda a výplata z Tisku“, srovnávací tabulku a body k ověření. Původní dvě
> varianty i jejich výsledky zůstaly stejné. Další přílohy nejsou potřeba.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent rozlišil obě zaměstnání, podíl na zisku a výplatu za celou firmu. Nová relace zachovala
obě původní varianty. Čistý podíl zůstává při změně vyplácející firmy 85 000 Kč, celý přírůstek
26 424 Kč tedy plyne z vyšší mzdy. Hrubé podíly ostatních klesnou o 150 000 Kč a náklad Papíru
vzroste o 48 168 Kč. Uvedené částky odpovídají výpočtu.

Při první návštěvě agent četl také delší výstup svého výpočtu, který klient automaticky uložil
mimo pracovní složku. Při druhé návštěvě měl k dispozici jen předaný plán a nástroje.
