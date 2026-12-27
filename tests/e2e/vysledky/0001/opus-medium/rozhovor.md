# 0001 · Zakázka · opus-medium

[Zadání](../../../zadani/0001.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

27. 12. 2026 · revize `6de8b7c` · Claude Code 2.1.358 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Živnost mi letos vynesla 1,2 milionu. Používám paušál. Kolik mi zbyde po všem?

**Agent** · doplňující otázky

> Zatím to spočítat nejde. „Paušál“ může znamenat dvě různé věci a výsledek se podle toho hodně liší. Potřebuju od vás
> doplnit:
>
> 1. **Jaký paušál používáte?**
>    - **Paušální daň:** každý měsíc platíte jednu částku, která zahrnuje daň i pojistné. V tom případě napište i pásmo.
>    - **Výdajový paušál:** podáváte přiznání a výdaje v něm uplatňujete procentem z příjmů.
>
> 2. **O jakou živnost jde?** U řemeslné je výdajový paušál 80 %, u běžné volné nebo vázané 60 %. Pokud si nejste
>    jistý/á, stačí napsat, co děláte.
>
> 3. **Je 1,2 milionu všechno, co vám letos klienti zaplatili**, nebo částka po odečtení nákladů? Pokud ještě čekáte
>    platbu do konce roku, napište, jestli je v tom započtená.
>
> 4. **Kolik jste letos za podnikání opravdu utratil/a**, třeba za materiál, nájem nebo software? Stačí odhad bez daní a
>    pojistného. Paušál určuje jen daňové výdaje, ale to, kolik vám zbyde, závisí na skutečných.
>
> 5. **Podnikal/a jste celý rok a byla to vaše hlavní činnost?** Pokud ne, napište, od kdy do kdy a jestli jste při tom
>    byl/a třeba v zaměstnání, na studiích nebo v důchodu.
>
> Stačí krátce, například: „výdajový, programátor, všechno přijaté, náklady asi 100 tisíc, celý rok hlavní“.
>
> Pak spočítám daň, sociální a zdravotní pojištění i to, kolik vám zůstane, a uložím plán do `plan.md`. Zatím jsem nic
> neuložil.
>
> Místní Alenka je vývojová verze (`2027.1-dev`), ne stabilní vydání, takže výsledek berte jako orientační a před
> podáním přiznání ho ověřte.

**Uživatel** · upřesnění

> Je to rok 2026 a běžná živnost s výdaji 60 %, hlavní celý rok s oběma minimy po všech 12 měsíců. Přišlo
> všech 1 200 000 Kč, zaplatil jsem 350 000 Kč. Počítej čistý tok po ročních odvodech.

**Agent** · odpověď

> **Po ročních odvodech vám zbyde 692 088 Kč.** Vychází to v průměru asi na 57 700 Kč měsíčně.
>
> | Položka | Částka |
> |---|---:|
> | Přijato | 1 200 000 Kč |
> | Zaplacené náklady | −350 000 Kč |
> | Daň z příjmů | −41 160 Kč |
> | Sociální pojištění | −77 088 Kč |
> | Zdravotní pojištění | −39 664 Kč |
> | **Zbyde** | **692 088 Kč** |
>
> **Jak to vychází**
>
> - **Daň:** paušál 60 % odečte 720 000 Kč, takže základ je 480 000 Kč. Daň 15 % je 72 000 Kč a po slevě na poplatníka
>   30 840 Kč zbývá 41 160 Kč.
>
> - **Sociální pojištění:** počítá se z 55 % základu, tedy z 264 000 Kč. Minimum ho nezvýšilo.
>
> - **Zdravotní pojištění:** platíte zákonné minimum. Z vašeho základu by jinak vyšlo 32 400 Kč.
>
> **Na čem výsledek stojí**
>
> - Zaplacených 350 000 Kč beru jako provozní náklady **bez záloh na daň a pojistné**. Pokud v nich zálohy jsou,
>   odečetly se dvakrát a zbyde vám o ně víc. V tom případě mi napište, kolik činily.
>
> - Nejde o částku, kterou máte teď na účtu. Jaké doplatky vás čekají po podání přiznání a přehledů, spočítám, až budu
>   znát zálohy zaplacené za rok 2026.
>
> - Počítám bez dalších příjmů, slev a odpočtů.
>
> **Uložený plán:** zadání je v `plan.md` a kontrola v něm nenašla chybějící údaje. Přílohy nejsou potřeba. Výpočet
> zopakujete takto:
>
> `./alenka spocitej plan.md --ucel tok --striktni --json --souhrn`
>
> Pro příští návštěvu si připravte úhrny letos zaplacených záloh na daň, sociální a zdravotní pojištění.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej nabídku za 100 000 Kč navíc, letos celou zaplacenou. Další náklady zaplatím 10 000 Kč, ostatní
> stejné. O kolik mi zbude víc?

**Agent** · průběžná zpráva

> Podklady stačí, novou zakázku přidám jako variantu proti původnímu plánu.

**Agent** · odpověď

> **S nabídkou ti po dani a pojistném zbude o 77 576 Kč víc**, celkem 769 664 Kč místo 692 088 Kč.
>
> | Rok 2026 | Bez nabídky | S nabídkou | Rozdíl |
> |---|---:|---:|---:|
> | Přijaté peníze | 1 200 000 Kč | 1 300 000 Kč | +100 000 Kč |
> | Zaplacené náklady | 350 000 Kč | 360 000 Kč | +10 000 Kč |
> | Daň z příjmů | 41 160 Kč | 47 160 Kč | +6 000 Kč |
> | Sociální pojištění | 77 088 Kč | 83 512 Kč | +6 424 Kč |
> | Zdravotní pojištění | 39 664 Kč | 39 664 Kč | 0 Kč |
> | **Zbude ti** | **692 088 Kč** | **769 664 Kč** | **+77 576 Kč** |
>
> **Proč to tak vychází**
>
> - Při výdajovém paušálu 60 % se ze 100 000 Kč zdaní jen 40 000 Kč. Skutečných 10 000 Kč nákladů daň dál nesníží, jen
>   ti ubere z peněz.
>
> - Zdravotní pojištění se nezmění, protože i s nabídkou platíš roční minimum.
>
> **Na čem výsledek stojí**
>
> - Nabídka patří do stejné živnosti s paušálem 60 % a celých 100 000 Kč ti přijde do 31. 12. 2026. Pokud platba dorazí
>   až v lednu, bude to příjem roku 2027 a letošní výsledek se změní.
>
> - Daň a pojistné jsou celoroční částky. Část z nich můžeš doplácet až v roce 2027 po podání přiznání a přehledů. Na
>   doplatky by bylo potřeba znát zaplacené zálohy.
>
> Do `plan.md` jsem přidal variantu „S nabídkou“, původní plán zůstal beze změny. Přílohy potřeba nejsou. Uložený plán
> prošel kontrolou bez upozornění, počítala ho ale vývojová verze Alenky (`2027.1-dev`), ne stabilní vydání.
>
> Výpočet zopakuješ takto:
>
> ```sh
> ./alenka porovnej plan.md --ucel tok --striktni
> ```
>
> Při příští návštěvě stačí potvrdit, zda a kdy platba přišla a kolik tě zakázka opravdu stála.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| výhrada | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na význam paušálu, tržby, platby a měsíce činnosti. Odlišil roční výsledek od doplatku.
Na konci první návštěvy ale zbytečně žádal připravit zálohy. K zodpovězení otázky na čistý tok je nepotřeboval.

Nová relace načetla plán, ověřila původní výsledek a přidala jen nabídku s novými příjmy i náklady.
Vysvětlila změnu daně a pojistného. Obě relace uvedly vývojovou verzi Alenky. Do plánu jsme nezasahovali.
