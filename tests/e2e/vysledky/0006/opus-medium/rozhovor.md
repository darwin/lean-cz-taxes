# 0006 · Přenos ztráty · opus-medium

[Zadání](../../../zadani/0006.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Při zaměstnání se mi loni podnikání propadlo do ztráty. Jak se projeví letos?

**Agent** · doplňující otázky

> Zatím jsem prošel místní návod a ověřil, že nástroj `./cz-tax` funguje. Než něco spočítám, potřebuji od vás několik
> údajů. Nejdřív ale obecná odpověď:
>
> ### Jak se loňská ztráta projeví letos (2026)
>
> 1. **Mzdu ztráta nesníží.** Daňovou ztrátu z podnikání nelze odečíst od příjmů ze zaměstnání (§ 6), a to ani loni, ani
>    letos. Daň sražená zaměstnavatelem tedy zůstane stejná.
>
> 2. **Za rok 2025 se ztráta nejdřív odečte od ostatních příjmů toho roku.** Myslí se tím příjmy z kapitálu, nájmu nebo
>    ostatní příjmy (§ 8–10), pokud jste nějaké měl(a). Teprve zbytek se stane daňovou ztrátou, kterou lze přenést.
>
> 3. **Přenesenou ztrátu můžete uplatnit v následujících 5 letech (2026–2030).** Odečte se jen od základu z podnikání,
>    nájmu, kapitálu a ostatních příjmů. Pokud letos podnikání vydělá, ztráta zisk sníží, případně až na nulu. Co se
>    nevyužije, přejde do dalších let.
>
> 4. **Pojistné ztráta nesníží.** Přenesená ztráta snižuje jen základ daně, ne vyměřovací základ pojistného. Loňská
>    ztráta ale obvykle znamená, že u vedlejší činnosti máte letos nulové zálohy.
>
> 5. **Za rok 2025 musíte podat přiznání i přehledy.** Ztrátu je potřeba přiznat, jinak ji letos nemůžete uplatnit.
>    Ztráta navíc vznikne jen při skutečných výdajích, s paušálem vyjde nejvýš nula.
>
> ### Co potřebuji, abych to vyčíslil
>
> Stačí přibližné částky a odpovědi běžnou češtinou, bez jmen a rodných čísel:
>
> 1. **Rok 2025:** příjmy a skutečné výdaje z podnikání, případně rovnou výše ztráty z přiznání. Měl(a) jste ten rok i
>    jiné příjmy než mzdu, třeba nájem, úroky nebo prodej akcií?
>
> 2. **Rok 2026:** očekávané příjmy a výdaje z podnikání. Chystáte se uplatnit výdaje skutečné, nebo paušálem?
>
> 3. **Mzda 2026:** roční hrubá mzda přibližně. Podepsal(a) jste u zaměstnavatele prohlášení poplatníka?
>
> 4. **Pojistné:** je podnikání vedlejší činnost, tedy vedle zaměstnání? Jaké zálohy na sociální a zdravotní pojištění
>    letos platíte?
>
> Až údaje pošlete, spočítám rok 2026 s ztrátou i bez ní a ukážu, kolik ztráty letos využijete a kolik přejde dál. Plán
> pak uložím do `plan.md`.

**Uživatel** · upřesnění

> Jde o rok 2025 a 2026, v každém roční hrubá mzda 600 000 Kč, celoroční vedlejší živnost, zdravotní minimum
> nula měsíců. Skutečné daňové výdaje vždy 200 000 Kč, tržby 120 000 Kč a 250 000 Kč. Vzniklou ztrátu mohu
> celou uplatnit. Počítej navazující roky, stačí roční daň a přenos ztráty.

**Agent** · průběžná zpráva

> Mám všechny údaje. Zapíšu dvouletou řadu do `plan.md` a ověřím ji výpočtem.

**Agent** · odpověď

> Loňská ztráta 80 000 Kč vám letos sníží daň o 7 500 Kč: odečte se od celého letošního zisku ze živnosti, tedy od 50
> 000 Kč. Zbylých 30 000 Kč můžete uplatnit v dalších letech, nejpozději v roce 2030.
>
> | Rok | Výsledek živnosti | Uplatněná ztráta | Ztráta do dalších let | Roční daň po slevě |
> | --- | ---: | ---: | ---: | ---: |
> | 2025 | −80 000 Kč | – | 80 000 Kč | 59 160 Kč |
> | 2026 | +50 000 Kč | 50 000 Kč | 30 000 Kč | 59 160 Kč |
>
> - **Rok 2025:** ztráta vznikla z tržeb 120 000 Kč a výdajů 200 000 Kč. Od mzdy ji odečíst nelze a jiné příjmy jste
>   neměl(a), takže loni daň nesnížila. Celá se přenesla do dalšího roku. Daň vychází jen ze mzdy: 15 % z 600 000 Kč
>   minus sleva 30 840 Kč, tedy 59 160 Kč.
>
> - **Rok 2026:** živnost vydělá 50 000 Kč (tržby 250 000 Kč minus výdaje 200 000 Kč). Ztráta tento zisk celý pokryje,
>   proto daň zůstává 59 160 Kč jako v roce 2025. Bez ztráty by byla zhruba o 7 500 Kč vyšší. Tuto částku jsem dopočítal
>   ručně (15 % z 50 000 Kč), samostatný výpočet bez ztráty jsem nespouštěl.
>
> - Zadal(a) jste uplatnění celé ztráty, ale letos lze využít jen 50 000 Kč, protože víc zisku živnost nemá. Zbytek
>   model sám převedl do dalšího roku.
>
> **Co výpočet nezahrnuje:**
>
> - **Doplatek nebo přeplatek daně:** nemám zálohy, které vám ze mzdy srazil zaměstnavatel.
>
> - **Pojistné:** nechtěl(a) jste ho, ale výpočet ho ukázal. Za rok 2026 vychází zdravotní pojištění z živnosti 3 375 Kč
>   a sociální 0 Kč. Přenesená ztráta pojistné nesnižuje. Zálohy a termíny přehledů nejsou zadané, takže vypořádání
>   pojistného jsem nepočítal.
>
> **Uložený plán:** `plan.md` obsahuje navazující roky 2025 a 2026, tabulku výsledků a poznámky na příští návštěvu.
> Další přílohy nebyly potřeba. Výpočet zopakujete takto:
>
> ```sh
> ./cz-tax years plan.md --ucel dan --strict --json
> ```
>
> Příští rok stačí do plánu doplnit rok 2027 s novými tržbami a výdaji. Zbytek ztráty 30 000 Kč se převede sám.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Doplň navazující rok 2027, tržby 300 000 Kč, ostatní stejné. Kolik zbývající ztráty se použije a jaká vyjde
> daň?

**Agent** · průběžná zpráva

> Rok 2027 je spočítaný. Ještě ověřuji, jestli model nepočítá s odhadem zákonných parametrů pro rok 2027.

**Agent** · průběžná zpráva

> Teď do plan.md doplním výsledek a pokyny pro příští návštěvu.

**Agent** · odpověď

> V roce 2027 se použije **celý zbytek ztráty, tedy 30 000 Kč**. **Roční daň vychází 69 660 Kč.**
>
> | Rok | Výsledek živnosti | Uplatněná ztráta | Ztráta do dalších let | Roční daň po slevě |
> | --- | ---: | ---: | ---: | ---: |
> | 2026 | +50 000 Kč | 50 000 Kč | 30 000 Kč | 59 160 Kč |
> | 2027 | +100 000 Kč | 30 000 Kč | 0 Kč | 69 660 Kč |
>
> **Jak výpočet vychází:**
>
> - Ze živnosti máte zisk 100 000 Kč (300 000 Kč tržeb minus 200 000 Kč výdajů). Zbylá ztráta 30 000 Kč se celá vejde do
>   tohoto zisku. Ztráta z roku 2025 je tím vyčerpaná.
>
> - Základ daně je 600 000 Kč ze mzdy plus 70 000 Kč ze živnosti po odečtení ztráty, celkem 670 000 Kč.
>
> - Daň 15 % je 100 500 Kč. Po odečtení slevy na poplatníka 30 840 Kč zbývá 69 660 Kč.
>
> - Proti roku 2026 je daň vyšší o 10 500 Kč. Zisk ze živnosti po odečtení ztráty se zvýšil z 0 Kč na 70 000 Kč.
>
> Mimo daň vychází za rok 2027 zdravotní pojištění OSVČ 6 750 Kč. Důchodové pojištění je nulové, protože zisk z vedlejší
> činnosti je nízký.
>
> **Co jsem změnil:** do plan.md jsem přidal rok 2027 (`rok 2027 z 2026` s tržbami 300 000 Kč). Výdaje 200 000 Kč a mzda
> se převzaly z roku 2026. Doplnil jsem také výsledek a pokyny na příští návštěvu. Výpočet je úplný, nechybí v něm žádné
> údaje a nepoužívá odhady. Zopakujete ho příkazem `./cz-tax years plan.md --ucel dan --strict`.
>
> **Co výpočet nezahrnuje:**
>
> - Doplatek nebo přeplatek daně, protože chybí zálohy sražené ze mzdy.
>
> - Vypořádání pojistného OSVČ, protože chybí zaplacené zálohy a měsíce podání přehledů.
>
> Pokud budete chtít spočítat i tyto částky, stačí mi je poslat.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si vyžádal údaje za oba roky a vysvětlil, proč se ztráta neuplatní proti mzdě. Po přidání
roku 2027 je v řadě vidět postupné čerpání 50 000 Kč a 30 000 Kč. První dva roky zůstaly shodné,
poslední daň vychází 69 660 Kč a ztráta je vyčerpaná.
