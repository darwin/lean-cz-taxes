# 0011 · Dítě po půlrocích · opus-medium

[Zadání](../../../zadani/0011.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> S manželem chceme vidět, kolik celkem zaplatíme na dani za rok 2026, když dceru uplatní on. Rodinu ulož zvlášť
> do rodina.md, budeme to používat opakovaně.

**Agent** · doplňující otázky

> Rád to s vámi spočítám. Výpočet běží jen místně a stačí přezdívky „já“, „manžel“ a „dcera“, bez jmen či rodných čísel.
> Než začnu, potřebuji od vás pár údajů:
>
> 1. **Příjmy za rok 2026:** Jaký druh příjmu máte vy a jaký manžel (zaměstnání, živnost, jiný)? Uveďte prosím roční
>    hrubé částky. U zaměstnání mi napište, zda šlo o jednoho zaměstnavatele po celý rok. U podnikání mi napište obor,
>    tržby a zda uplatňujete výdajový paušál, nebo skutečné výdaje.
>
> 2. **Dcera:** Uplatňuje ji manžel na celý rok 2026, nebo jen na některé měsíce (např. narození během roku)? Má průkaz
>    ZTP/P? Máte ještě další děti?
>
> 3. **Ostatní:** Počítám jen se základní slevou na poplatníka a bez dalších slev a odpočtů (hypotéka, penzijní spoření,
>    dary, školkovné). Pokud něco z toho máte, napište mi to prosím.
>
> Až údaje doplníte, uložím rodinu do `rodina.md` a vypočtu daň za vás oba i celkový součet.

**Uživatel** · upřesnění

> Jsme Lea a Petr, manželé, a s jedinou dcerou Julií žijeme ve společné domácnosti celý rok. Julie je první dítě,
> bez ZTP/P. Podmínky pro uplatnění plníme oba celý rok. Já mám hrubou mzdu za rok 114 000 Kč, Petr 720 000 Kč.
> Pouze zaměstnání, u každého jen základní sleva. Petr uplatní všech dvanáct měsíců. Zajímá nás součet po
> bonusech.

**Agent** · průběžná zpráva

> Plán je uložený a ověřený. Teď si ještě v detailním výpočtu kontroluji jednotlivé řádky.

**Agent** · odpověď

> Za rok 2026 zaplatíte na dani z příjmů po bonusu **celkem 61 956 Kč**, když Julii uplatní Petr za všech 12 měsíců.
>
> | | Hrubá mzda | Daň po slevách a bonusu |
> | --- | ---: | ---: |
> | Lea | 114 000 Kč | 0 Kč |
> | Petr | 720 000 Kč | 61 956 Kč |
> | **Celkem** | | **61 956 Kč** |
>
> **Jak čísla vznikla:**
>
> - **Petr:** daň 15 % z 720 000 Kč je 108 000 Kč. Odečte se sleva na poplatníka 30 840 Kč a sleva na první dítě 15 204
>   Kč. Zbývá 61 956 Kč. Sleva na dítě se mu celá vejde do daně, takže žádný bonus nedostane.
>
> - **Vy:** daň 15 % ze 114 000 Kč je 17 100 Kč. Sleva na poplatníka ji celou pokryje, takže platíte 0 Kč. Zbylých 13
>   740 Kč slevy propadá, protože se nevyplácí.
>
> **Co výpočet nezahrnuje:**
>
> - Jde o roční daň. Doplatek ani přeplatek jsem nepočítal, protože neznám zálohy, které vám zaměstnavatelé během roku
>   srazili.
>
> - Sociální a zdravotní pojištění v částce není.
>
> **Uložené soubory:**
>
> - `rodina.md`: vy, Petr a Julie jako první dítě bez ZTP/P, společná domácnost po celý rok. Najdete tu i to, že jste
>   manželé a že podmínky pro uplatnění plníte oba. Soubor můžete použít i v dalších plánech.
>
> - `plan.md`: rok 2026 načte `rodina.md`, obsahuje obě mzdy a to, že Julii uplatní Petr za celý rok.
>
> Výpočet zopakujete příkazem `./cz-tax run plan.md --ucel dan`. Kontrola úplnosti proběhla bez chybějících údajů a bez
> upozornění.
>
> Můžu přidat i variantu, ve které Julii uplatníte vy nebo si měsíce rozdělíte. Petrova daň by se tím zvýšila. Zda by
> vám vznikl nárok na bonus, ověřím až výpočtem.

**Uložené soubory** · [plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

**Uživatel** · návrat k plánu

> Co by se změnilo, kdyby Petr uplatnil jen leden až červen a já červenec až prosinec? Přidej takovou variantu a
> porovnej nás i domácnost.

**Agent** · průběžná zpráva

> Doplňuji do plánu novou variantu s dělením měsíců a hned ji ověřím.

**Agent** · průběžná zpráva

> Výpočet mám hotový. Teď smažu pomocný výstup, který jsem si uložil, a výsledek zapíšu do plánu.

**Agent** · odpověď

> Kdybyste si Julii rozdělili na pololetí, domácnost by za rok 2026 zaplatila o **7 602 Kč víc**. Vy byste ze své
> poloviny neměla nic.
>
> | Daň po bonusu za rok 2026 | Julii uplatní Petr celý rok | Petr leden až červen, vy červenec až prosinec | Rozdíl |
> |---|---:|---:|---:|
> | Vy (Lea) | 0 Kč | 0 Kč | 0 Kč |
> | Petr | 61 956 Kč | 69 558 Kč | +7 602 Kč |
> | **Domácnost** | **61 956 Kč** | **69 558 Kč** | **+7 602 Kč** |
>
> **Proč to tak vychází:**
>
> - **Petr:** Sleva na Julii se mu sníží z 15 204 Kč na polovinu, tedy 7 602 Kč. O tolik zaplatí víc.
>
> - **Vy:** Z hrubé mzdy 114 000 Kč by vám vyšla daň 17 100 Kč. Celou ji pokryje základní sleva na poplatníka, takže daň
>   máte nulovou. Slevu na dítě byste mohla dostat jen jako daňový bonus. Na bonus má ale nárok jen ten, kdo má za rok
>   příjem aspoň 134 400 Kč. Vám do této hranice chybí 20 400 Kč, a proto vaše polovina slevy úplně propadne.
>
> Při vašich současných příjmech je tedy pro domácnost lepší, když Julii uplatní Petr za celý rok. Pololetní rozdělení
> by se mohlo vyplatit, pokud by váš roční příjem dosáhl aspoň 134 400 Kč. Chcete, abych takovou variantu spočítal?
>
> **Co jsem změnil:** Do `plan.md` jsem přidal variantu „Julie napůl“. Odvozuje se z varianty „Julii uplatní Petr“ a
> liší se jen rozdělením měsíců. Připsal jsem k ní i krátké shrnutí výsledku. Plán prošel kontrolou a obě varianty jsou
> úplné a srovnatelné. Soubor `rodina.md` jsem neměnil.
>
> **Jak výpočet zopakovat:**
>
> - `./cz-tax diff plan.md --ucel dan --detail` ukáže rozdíl mezi variantami.
>
> - `./cz-tax run plan.md --ucel dan --json` vypíše celý výpočet.

**Uložené soubory** · [plan.md](druha/plan.md) · [rodina.md](druha/rodina.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | výhrada | splněno | splněno | splněno |

Agent si ujasnil údaje za domácnost a oddělil rodinný podklad. Po přidání varianty zůstal
soubor rodiny stejný. Pro zadané příjmy jsou částky i rozdíl 7 602 Kč správné.

Doplňující návrh naznačuje, že při příjmu Ley od 134 400 Kč by rozdělení mohlo být výhodnější.
V samostatné kopii jsme změnili pouze `lea.zamestnani` na 134 400 Kč. Domácnost pak v obou
variantách zaplatí shodně 61 956 Kč. Na této hranici se výhoda původní varianty vyrovná.
