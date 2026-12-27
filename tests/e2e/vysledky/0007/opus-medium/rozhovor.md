# 0007 · Úroky z hypotéky · opus-medium

[Zadání](../../../zadani/0007.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

27. 12. 2026 · revize `405c3c2` · Claude Code 2.1.358 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám dvě děti a hypotéku. Jakou budu mít letos daň?

**Agent** · doplňující otázky

> Zatím to spočítat nejde, protože děti a hypotéka daň jen snižují. Potřebuju hlavně vědět, z čeho ji počítat:
>
> 1. **Příjmy:** Z čeho máte letos příjmy (zaměstnání, živnost, nájem…) a kolik to za celý rok 2026 dělá? U zaměstnání
>    potřebuju hrubou mzdu za rok. U živnosti napište příjmy, druh činnosti a jestli uplatňujete skutečné výdaje, výdaje
>    procentem, nebo platíte paušální daň. Odhad stačí, jen ho prosím označte.
>
> 2. **Děti:** Uplatňujete letos obě děti vy, a po celý rok? Pokud se o ně dělíte s druhým rodičem, napište, kdo
>    uplatňuje které dítě a ve kterých měsících. Žijí s vámi ve společné domácnosti a jsou nezletilé, případně do 26 let
>    studují? Má některé průkaz ZTP/P?
>
> 3. **Hypotéka:** Kolik letos zaplatíte na **úrocích** (ne na splátkách celkem)? Slouží úvěr celý rok na vaše vlastní
>    bydlení a kdy jste ho pořídili? U koupě jde zpravidla o datum nabytí, ne podpisu úvěru, a záleží hlavně na tom, zda
>    to bylo před rokem 2021, nebo později. Pokud úroky odečítá i někdo další z domácnosti, napište, jak si je dělíte.
>
> Jména, rodná čísla ani čísla smluv neposílejte, stačí částky a okolnosti.
>
> Podle toho spočítám vaši daň za celý rok. Jestli chcete znát i **doplatek nebo přeplatek**, připojte také zálohy na
> daň sražené během roku a už vyplacené měsíční daňové bonusy.
>
> Počítám s vývojovou verzí Alenky (`2027.1-dev`), ne se stabilním vydáním.

**Uživatel** · upřesnění

> 2026, hrubá mzda celkem 700 000 Kč. Obě děti v pořadí první a druhé uplatňuji výlučně já po celý rok, bez
> ZTP/P. Bytová potřeba z roku 2022, sám uplatňuji všechny uznatelné úroky za celý rok, odhad 36 000 Kč.
> Rodinné údaje dej prosím do sdíleného podkladu. Chci roční daň.

**Agent** · průběžná zpráva

> Plán i snímek jsou uložené, ještě naposledy ověřuji výpočet po úpravě textu plánu.

**Agent** · odpověď

> **Vaše daň za rok 2026 vychází na 31 236 Kč.** Úroky jsou zatím odhad, takže se částka může ještě trochu změnit.
>
> | | Kč |
> | --- | ---: |
> | Hrubá mzda | 700 000 |
> | Úroky z úvěru na bydlení (odhad) | −36 000 |
> | Základ daně | 664 000 |
> | Daň 15 % | 99 600 |
> | Základní sleva na poplatníka | −30 840 |
> | Zvýhodnění na dvě děti | −37 524 |
> | **Roční daň** | **31 236** |
>
> - **Úroky:** Odpočet vám při tomto odhadu snižuje daň o 5 400 Kč. Každých 1 000 Kč úroků navíc nebo méně ji změní asi
>   o 150 Kč.
>
> - **Doplatek nebo přeplatek:** Výsledek je daň za celý rok, ne částka, kterou ještě zaplatíte. Rozdíl proti zálohám
>   sraženým ze mzdy zatím určit nejde. Sociální a zdravotní pojištění v něm také není.
>
> - **Předpoklady:** Počítám s českou rezidencí a bez dalších příjmů, slev a odpočtů. Předpokládám také, že děti s vámi
>   žijí ve společné domácnosti a jsou nezletilé, případně do 26 let studují. Pokud to u některého neplatí, dejte mi
>   vědět, daň by vyšla jinak.
>
> Pro příští návštěvu jsem uložil:
>
> - `plan.md`: mzda, předpoklady a co příště doplnit
>
> - `rodina.md`: sdílený podklad s dětmi a úroky
>
> - `snimek-2026.json`: dnešní výsledek pro pozdější porovnání
>
> Soubory leží uvnitř repozitáře Alenky a obsahují vaše částky, proto je nezahrnujte do commitu.
>
> Výpočet zopakujete příkazem `./alenka spocitej plan.md --ucel dan --striktni`. Použil jsem vývojovou verzi
> `2027.1-dev`.
>
> Příště přineste potvrzení banky o zaplacených úrocích. Pokud budete chtít i doplatek nebo přeplatek, přidejte
> potvrzení zaměstnavatele o příjmech a sražených zálohách.

**Uložené soubory** · [plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md) · [snimek-2026.json](prvni/snimek-2026.json)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md) · [snimek-2026.json](prvni/snimek-2026.json)

**Uživatel** · návrat k plánu

> Banka potvrdila uznatelné úroky 45 000 Kč. Přidej skutečnost vedle odhadu, rodinný podklad neměň. Jaký je
> rozdíl daně?

**Agent** · průběžná zpráva

> Skript neprošel schválením, plán proto upravím nástrojem pro soubory.

**Agent** · odpověď

> **S potvrzenými úroky vychází vaše daň za rok 2026 o 1 350 Kč nižší než podle odhadu.**
>
> | Varianta | Úroky | Roční daň po slevách a zvýhodnění na děti |
> | --- | ---: | ---: |
> | Výhled 2026 (odhad) | 36 000 Kč | 31 236 Kč |
> | Úroky podle banky | 45 000 Kč | **29 886 Kč** |
> | Rozdíl | +9 000 Kč | **−1 350 Kč** |
>
> Odpočet je o 9 000 Kč vyšší a při sazbě 15 % to dělá právě 1 350 Kč. Ostatní údaje jsou v obou variantách stejné:
> hrubý příjem 700 000 Kč, dvě děti a úroky za 12 měsíců.
>
> Je to rozdíl roční daně, ne doplatek ani přeplatek. K těm chybí sražené zálohy a případně vyplacené měsíční bonusy. Až
> budete mít potvrzení od zaměstnavatele, doplníme je a ověříme podle něj i roční příjem.
>
> **Co je uložené**
>
> - `plan.md`: přibyla varianta „Úroky podle banky“, původní odhad zůstal vedle ní. Datum potvrzení banky v plánu není,
>   protože ho neznám.
>
> - `snimek-2026-banka.json`: nový snímek výsledků obou variant pro příští návštěvu.
>
> - `rodina.md` a původní `snimek-2026.json` jsem neměnil.
>
> Porovnání zopakujete příkazem `./alenka porovnej plan.md --ucel dan --striktni`. Počítal jsem s vývojovou verzí Alenky
> 2027.1-dev, původní výsledek v ní vyšel beze změny.
>
> Soubory leží uvnitř repozitáře Alenky. Se skutečnými údaji je mějte mimo něj.

**Uložené soubory** · [plan.md](druha/plan.md) · [rodina.md](druha/rodina.md) · [snimek-2026-banka.json](druha/snimek-2026-banka.json) · [snimek-2026.json](druha/snimek-2026.json)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na příjem, měsíce uplatnění dětí, úroky a dobu obstarání bydlení. Rozlišil odhad
a potvrzenou částku. U záloh vysvětlil, kdy by byly potřeba. Uživatel se ptal na roční daň a tu
agent spočítal i bez nich.

Nová relace načetla rodinný podklad a původní snímek. Potvrzené úroky uložila se zdrojem do odvozené
varianty. Datum potvrzení si nedomyslela. Obě částky i rozdíl 1 350 Kč se podařilo zopakovat.
Sdílený podklad, odhad i původní snímek zůstaly beze změny. Do souborů jsme nezasahovali.
