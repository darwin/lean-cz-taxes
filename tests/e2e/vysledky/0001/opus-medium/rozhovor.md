# 0001 · Zakázka · opus-medium

[Zadání](../../../zadani/0001.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Během zkoušky se revize změnila na `49d9f53`. Změna se týkala pouze testu zachování historie.
Model, nástroj, návod i zadání zůstaly stejné.

## První návštěva

**Uživatel** · první dotaz

> Živnost mi letos vynesla 1,2 milionu. Používám paušál. Kolik mi zbyde po všem?

**Agent** · doplňující otázky

> Zatím to spočítat nejde: „paušál“ může znamenat dvě různé věci a výsledek se podle nich výrazně liší. Potřebuju
> doplnit čtyři údaje:
>
> 1. **Jaký paušál používáš?**
>    - **Výdajový paušál:** podáváš přiznání a výdaje uplatňuješ procentem z příjmů. Napiš, co děláš, případně jestli
>      máš 80 %, 60 %, nebo 40 %.
>    - **Paušální daň:** platíš jednu měsíční částku, která zahrnuje daň i pojistné. Napiš, co děláš a v jakém jsi
>      pásmu.
>
> 2. **Co znamená 1,2 milionu?** Je to všechno, co ti letos klienti zaplatili, nebo to, co zbylo po nákladech? Pokud
>    ještě do konce roku něco přijde, připočti to.
>
> 3. **Kolik jsi letos za podnikání opravdu utratil/a?** Stačí odhad bez daně a pojistného. Paušál určuje jen výdaje pro
>    výpočet daně, kdežto to, co ti zbyde, závisí na skutečných nákladech. Pokud žádné nemáš, napiš nulu.
>
> 4. **Je živnost tvoje hlavní činnost po celý rok 2026?** Pokud ne, napiš, od kdy podnikáš nebo co máš vedle ní
>    (zaměstnání, studium, důchod, rodičovskou).
>
> Stačí krátká odpověď, třeba: „Výdajový paušál 60 %, programování, 1,2 milionu jsou všechny příjmy, náklady asi 80
> tisíc, celý rok hlavní.“
>
> Pak spočítám daň, sociální a zdravotní pojištění i částku, která ti zůstane, a plán uložím do `plan.md`. Počítám se
> základní slevou na poplatníka a bez dalších příjmů, slev a odpočtů. Zatím jsem žádný soubor nevytvořil.

**Uživatel** · upřesnění

> Je to rok 2026 a běžná živnost s výdaji 60 %, hlavní celý rok s oběma minimy po všech 12 měsíců. Přišlo
> všech 1 200 000 Kč, zaplatil jsem 350 000 Kč. Počítej čistý tok po ročních odvodech.

**Agent** · průběžná zpráva

> Výpočet je úplný a bez upozornění. Doplním do plánu výsledek a kroky pro příště.

**Agent** · odpověď

> **Za rok 2026 ti po dani a pojistném zbyde 692 088 Kč**, v průměru asi 57 700 Kč měsíčně.
>
> | Položka | Kč |
> |---|---:|
> | Přijato | 1 200 000 |
> | Zaplacené výdaje | −350 000 |
> | Daň z příjmů | −41 160 |
> | Sociální pojištění | −77 088 |
> | Zdravotní pojištění | −39 664 |
> | **Zbyde** | **692 088** |
>
> **Jak to vychází**
>
> - **Daň:** paušál 60 % odečte 720 000 Kč, takže základ daně je 480 000 Kč. Daň z něj je 72 000 Kč a sleva na
>   poplatníka ji sníží o 30 840 Kč.
>
> - **Sociální pojištění:** počítá se z 55 % základu daně, tedy z 264 000 Kč.
>
> - **Zdravotní pojištění:** platíš zákonné minimum. Polovina základu daně je 240 000 Kč, ale minimální základ je 293
>   802 Kč.
>
> **Předpoklady**
>
> - Těch 350 000 Kč beru jako výdaje na podnikání **bez záloh na daň, sociální a zdravotní**. Pokud v nich zálohy jsou,
>   odečetly se dvakrát a zbyde ti o ně víc. V tom případě mi napiš, kolik dělaly.
>
> - Počítám s českou rezidencí, bez dalších příjmů, slev a odpočtů.
>
> Odvody 157 912 Kč jsou povinnost za celý rok, ne doplatek na jaře. Kdybys chtěl znát i doplatky, pošli mi letos
> zaplacené zálohy na daň, sociální a zdravotní, každé zvlášť.
>
> Zadání, výsledek a body k ověření po konci roku jsou v `plan.md`, další přílohy nejsou potřeba. Výpočet zopakuješ
> příkazem `./berne spocitej plan.md --ucel tok --striktni`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej nabídku za 100 000 Kč navíc, letos celou zaplacenou. Další náklady zaplatím 10 000 Kč, ostatní
> stejné. O kolik mi zbude víc?

**Agent** · průběžná zpráva

> Skript by potřeboval schválení, takže plán doplním běžnými úpravami souboru.

**Agent** · odpověď

> **Zbude ti o 77 576 Kč víc.** Za rok 2026 to bude 769 664 Kč místo 692 088 Kč.
>
> | Položka | Původní plán (Kč) | S nabídkou (Kč) | Rozdíl (Kč) |
> |---|---:|---:|---:|
> | Přijato | 1 200 000 | 1 300 000 | +100 000 |
> | Zaplacené náklady | −350 000 | −360 000 | −10 000 |
> | Daň z příjmů | −41 160 | −47 160 | −6 000 |
> | Sociální pojistné | −77 088 | −83 512 | −6 424 |
> | Zdravotní pojistné | −39 664 | −39 664 | 0 |
> | **Zbude** | **692 088** | **769 664** | **+77 576** |
>
> - **Daň a sociální:** výdaje uplatňuješ paušálem 60 %, takže se ze 100 000 Kč zdaní 40 000 Kč. Skutečných 10 000 Kč
>   nákladů daň nesníží, jen ti ubude peněz.
>
> - **Zdravotní:** i s nabídkou platíš z minimálního základu, proto se nezmění.
>
> **Předpoklady**
>
> - 10 000 Kč beru jako náklady navíc k původním 350 000 Kč, tedy celkem 360 000 Kč.
>
> - Celých 100 000 Kč musí přijít do 31. 12. 2026. Co přijde až v lednu, patří do příjmů roku 2027.
>
> - Částky jsou povinnosti za celý rok. Dodatečných 12 424 Kč na dani a sociálním si nech stranou na doplatky, pokud je
>   už nepokryly zálohy.
>
> - DPH ve výpočtu není. Počítám s tím, že nejsi plátce a 100 000 Kč je celá tvoje odměna.
>
> V `plan.md` přibyla varianta „S nabídkou navíc“, srovnání a body k ověření příště. Původní varianta zůstala beze změny
> a další přílohy nejsou potřeba. Srovnání zopakuješ příkazem `./berne porovnej plan.md --ucel tok --striktni`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent odlišil výdajový paušál od paušální daně a zjistil tržby, skutečné výdaje i dobu podnikání.
Uvedl, jak chápe částku 350 000 Kč. Původní čistý tok 692 088 Kč zůstal v plánu. Nová nabídka ho
zvýší o 77 576 Kč. Přepočet potvrzuje i vysvětlení, proč se mění daň a sociální pojistné a zdravotní
pojistné zůstává stejné.
