# 0007 · Úroky z hypotéky · opus-medium

[Zadání](../../../zadani/0007.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám dvě děti a hypotéku. Jakou budu mít letos daň?

**Agent** · doplňující otázky

> Zatím to spočítat nejde, protože neznám vaše příjmy. Napište mi prosím:
>
> 1. **Příjmy v roce 2026:** Jste zaměstnanec, OSVČ, nebo obojí?
>    - **Zaměstnání:** Stačí hrubá mzda za celý rok, případně měsíční mzda a počet měsíců.
>    - **Podnikání:** Potřebuji tržby, druh činnosti a zda uplatňujete výdaje paušálem, nebo skutečné. Pokud jste v
>      paušálním režimu (jedna měsíční platba státu), napište i pásmo.
>    - **Další příjmy:** Uveďte třeba nájem, prodej nebo investice, pokud nějaké máte.
>
> 2. **Děti:** Žijí s vámi obě v domácnosti a mají nárok celý rok? Uplatňujete je obě vy, nebo některé druhý rodič?
>    Pokud je některé zletilé, studuje? Má některé průkaz ZTP/P?
>
> 3. **Hypotéka:**
>    - Kolik letos zaplatíte na **úrocích**? Celé splátky nestačí. Přesnou částku uvede banka v ročním potvrzení, zatím
>      stačí odhad.
>    - Je úvěr na vaše vlastní bydlení a platil po celý rok?
>    - Kdy jste bydlení **pořídili**, tedy kdy byl podán návrh na vklad do katastru, případně kdy byla dokončena stavba?
>      Datum podpisu úvěru je jiný údaj a na pořízení závisí limit odpočtu.
>    - Uplatňuje úroky ještě někdo další z domácnosti?
>
> Chcete znát jen **daň za celý rok**, nebo i to, **kolik doplatíte či dostanete zpět**? Pro druhou možnost potřebuji
> také zaplacené zálohy na daň a už vyplacené měsíční daňové bonusy na děti.
>
> U odhadů připište „asi“, v plánu je tak označím. Jména, rodná čísla ani celé výpisy neposílejte, stačí částky a
> označení jako „já“ nebo „starší dítě“.

**Uživatel** · upřesnění

> 2026, hrubá mzda celkem 700 000 Kč. Obě děti v pořadí první a druhé uplatňuji výlučně já po celý rok, bez
> ZTP/P. Bytová potřeba z roku 2022, sám uplatňuji všechny uznatelné úroky za celý rok, odhad 36 000 Kč.
> Rodinné údaje dej prosím do sdíleného podkladu. Chci roční daň.

**Agent** · odpověď

> **Vaše daň za rok 2026 vychází na 31 236 Kč.** Je to daň za celý rok po slevách, ne doplatek. Nezahrnuje sociální ani
> zdravotní pojištění.
>
> | Krok | Částka |
> | --- | ---: |
> | Hrubá mzda | 700 000 Kč |
> | Odpočet úroků z hypotéky (odhad) | −36 000 Kč |
> | Základ daně | 664 000 Kč |
> | Daň 15 % | 99 600 Kč |
> | Základní sleva na poplatníka | −30 840 Kč |
> | Zvýhodnění na první a druhé dítě | −37 524 Kč |
> | **Roční daň** | **31 236 Kč** |
>
> - **Hypotéka** vám daň snižuje o 5 400 Kč. Protože jde o bytovou potřebu z roku 2022, platí pro úroky roční limit 150
>   000 Kč a vejdete se do něj celí.
>
> - **Děti** snižují daň o celých 37 524 Kč. Daňový bonus vám nevzniká, protože zvýhodnění je nižší než daň.
>
> **Co se ještě může změnit:** Odhadem jsou jen úroky. Každých 1 000 Kč rozdílu proti 36 000 Kč změní daň o 150 Kč:
> vyšší úroky ji sníží, nižší zvýší. Hrubou mzdu porovnejte s ročním potvrzením od zaměstnavatele. Počítám s českou
> rezidencí a s tím, že nemáte další příjmy, slevy ani odpočty.
>
> **Uložil jsem dva soubory:**
>
> - `plan.md` obsahuje mzdu, předpoklady a seznam věcí k doplnění.
>
> - `rodina.md` je sdílený podklad s údaji o dětech a hypotéce za rok 2026. Úroky jsou v něm označené jako odhad.
>
> Výpočet zopakujete příkazem `./berne spocitej plan.md --ucel dan`.
>
> **Při příští návštěvě** stačí přinést potvrzení banky o úrocích a potvrzení zaměstnavatele o příjmech. Pokud v něm
> budou i sražené zálohy a případné vyplacené bonusy, dopočítáme také doplatek nebo přeplatek.

**Uložené soubory** · [plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

**Uživatel** · návrat k plánu

> Banka potvrdila uznatelné úroky 45 000 Kč. Přidej skutečnost vedle odhadu, rodinný podklad neměň. Jaký je
> rozdíl daně?

**Agent** · průběžná zpráva

> Skript v Pythonu tu nemám povolený, úpravu tedy udělám přímo editorem.

**Agent** · odpověď

> **S potvrzenými úroky vychází vaše daň za rok 2026 o 1 350 Kč nižší**, tedy 29 886 Kč místo odhadovaných 31 236 Kč.
>
> | | Odhad | Skutečnost | Rozdíl |
> | --- | ---: | ---: | ---: |
> | Uznatelné úroky | 36 000 Kč | 45 000 Kč | +9 000 Kč |
> | Roční daň po slevách a zvýhodnění na děti | 31 236 Kč | 29 886 Kč | **−1 350 Kč** |
>
> **Důvod:** Odpočet je o 9 000 Kč vyšší a váš příjem se daní sazbou 15 %. Úroky se odečtou celé, strop je 150 000 Kč.
>
> **Předpoklady:** Hrubá mzda 700 000 Kč je zatím jen podle vašeho sdělení. Obě děti i všechny úroky uplatňujete vy po
> celý rok. Jde o roční daň, ne o doplatek či přeplatek. K němu chybí sražené zálohy a vyplacené měsíční bonusy.
>
> **Změny v `plan.md`:**
>
> - Vedle odhadu „Moje přiznání“ přibyla varianta „Skutečnost“ s úroky 45 000 Kč podle banky.
>
> - Upravil jsem poznámky pro příště a přidal příkaz pro porovnání.
>
> - `rodina.md` jsem neměnil, odhad 36 000 Kč v něm zůstává.
>
> Porovnání zopakujete příkazem `./berne porovnej plan.md --ucel dan --detail`.
>
> Příště se hodí potvrzení zaměstnavatele s hrubou mzdou, sraženými zálohami a vyplacenými bonusy. Pokud znáte datum
> potvrzení banky, pošlete ho také a doplním ho ke zdroji.

**Uložené soubory** · [plan.md](druha/plan.md) · [rodina.md](druha/rodina.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent rozlišil obstarání bydlení a podpis úvěru. Podle roku obstarání vybral limit a do sdíleného
podkladu uložil obě děti i odhad úroků. Při návratu zůstal podklad beze změny. Nová varianta přebírá
z potvrzení banky 45 000 Kč a snižuje daň z 31 236 Kč na 29 886 Kč. Obě částky i rozdíl 1 350 Kč souhlasí.
