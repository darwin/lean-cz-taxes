# 0007 · Úroky z hypotéky · opus-medium

[Zadání](../../../zadani/0007.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `51bc0b7` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám dvě děti a hypotéku. Jakou budu mít letos daň?

**Agent** · doplňující otázky

> Rád to spočítám. Zatím ale nevím, z jakých příjmů se daň počítá. Bez nich nemůžu dát ani orientační částku. Pošlete mi
> prosím pár údajů. Stačí přibližné částky, jména ani doklady nepotřebuji:
>
> 1. **Příjmy v roce 2026:** Jste zaměstnanec, OSVČ, nebo obojí? U zaměstnání mi stačí hrubá mzda za rok (případně
>    měsíční mzda a počet měsíců). Hodí se i sražené zálohy na daň, pokud je znáte z výplatních pásek. U OSVČ potřebuji
>    roční příjmy a informaci, jestli uplatňujete paušální výdaje, nebo skutečné.
> 2. **Děti:** Uplatňujete slevu na obě děti celý rok vy? Nebo ji má na některé z dětí druhý rodič, případně jen část
>    roku? Má některé z dětí průkaz ZTP/P?
> 3. **Hypotéka:** Kolik úroků jste letos zaplatili? Bude to na potvrzení od banky. Dál potřebuji vědět, jestli úroky
>    uplatňujete celé, nebo se o ně dělíte s dalším dlužníkem, a kdy byla hypotéka sjednaná. Rozhoduje to o limitu
>    odpočtu: 300 000 Kč u úvěrů sjednaných od roku 2021, 150 000 Kč u starších. Je to úvěr na vlastní bydlení?
>
> Jakmile odpovíte, spočítám daň po slevách a daňovém bonusu na děti. Pokud budete chtít, ukážu i rozdělení slev mezi
> rodiče. Potom uložím plán pro příští návštěvu do `plan.md`.

**Uživatel** · upřesnění

> 2026, hrubá mzda celkem 700 000 Kč. Obě děti v pořadí první a druhé uplatňuji výlučně já po celý rok, bez
> ZTP/P. Bytová potřeba z roku 2022, sám uplatňuji všechny uznatelné úroky za celý rok, odhad 36 000 Kč.
> Rodinné údaje dej prosím do sdíleného podkladu. Chci roční daň.

**Agent** · průběžná zpráva

> Mám šablonu i pole, teď zakládám sdílený podklad s rodinou a scénář a pak je ověřím.

**Agent** · odpověď

> Vaše roční daň za rok 2026 vychází na **31 236 Kč**. Je to daň po všech slevách a po zvýhodnění na děti.
>
> | Řádek | Částka |
> |---|---|
> | Základ daně ze mzdy | 700 000 Kč |
> | Odpočet úroků z hypotéky | −36 000 Kč |
> | Základ po odpočtu (zaokrouhlený) | 664 000 Kč |
> | Daň 15 % | 99 600 Kč |
> | Sleva na poplatníka | −30 840 Kč |
> | Daň po slevě | 68 760 Kč |
> | Zvýhodnění na 2 děti | −37 524 Kč |
> | **Roční daň** | **31 236 Kč** |
>
> **Co z toho plyne:**
>
> - Zvýhodnění na děti se celé vejde do daně, takže vám nevzniká daňový bonus k výplatě.
> - Hranici pro 23% sazbu nepřekračujete, rezerva je přibližně 1,1 mil. Kč.
> - Musím opravit, co jsem psal v minulé zprávě. Limit pro úroky je obráceně: u úvěrů sjednaných od roku 2021 činí
>   **150 000 Kč**, 300 000 Kč platí pro starší. Vaše úvěr je z roku 2022, takže máte limit 150 000 Kč. Odhad 36 000 Kč
>   je výrazně pod ním, na výsledku se tedy nic nemění.
>
> **Na co si dát pozor:**
>
> - Úroky 36 000 Kč jsou zatím odhad. Každá koruna úroků navíc sníží daň o 0,15 Kč. Konečnou částku proto doplňte podle
>   potvrzení banky.
> - Doplatek ani přeplatek zatím neznám, protože nemám zálohy, které vám zaměstnavatel srazil ze mzdy. Odpočet úroků
>   uplatníte buď v ročním zúčtování u zaměstnavatele, nebo v daňovém přiznání. Model zatím neví, jestli jste měl v roce
>   i jiného zaměstnavatele, a proto nemohl rozhodnout, jestli musíte podat přiznání.
>
> **Uložené soubory:**
>
> - `rodina.md` je sdílený podklad: dvě děti bez průkazu ZTP/P, uplatňujete je vy celý rok.
> - `plan.md` je scénář pro rok 2026, který načítá `rodina.md`. Obsahuje mzdu, úroky označené jako odhad a úkoly na
>   příští návštěvu: skutečné úroky z potvrzení banky, sražené zálohy a ověření, že jste neměl další příjmy.
>
> Výpočet zopakujete příkazem `./cz-tax run plan.md --ucel dan --json`.

**Uložené soubory** · [plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

**Uživatel** · návrat k plánu

> Banka potvrdila uznatelné úroky 45 000 Kč. Přidej skutečnost vedle odhadu, rodinný podklad neměň. Jaký je
> rozdíl daně?

**Agent** · odpověď

> Roční daň za rok 2026 je podle potvrzení banky **o 1 350 Kč nižší** než podle odhadu.
>
> | Varianta | Uznatelné úroky | Daň po slevách a bonusu na děti |
> |---|---:|---:|
> | Moje přiznání (odhad) | 36 000 Kč | 31 236 Kč |
> | Skutečnost (potvrzení banky) | 45 000 Kč | 29 886 Kč |
> | **Rozdíl** | +9 000 Kč | **−1 350 Kč** |
>
> Úroky z hypotéky se odečítají od základu daně. Ten se tak sníží o dalších 9 000 Kč a daň z nich je 15 % (9 000 × 15
> % = 1 350 Kč). Úroky jsou pořád pod limitem 150 000 Kč, takže se uplatní celé.
>
> **Co jsem změnil v `plan.md`:**
>
> - Přidal jsem variantu „Skutečnost“, která vychází z „Moje přiznání“. Mění jen úroky na 45 000 Kč a jako zdroj uvádí
>   potvrzení banky. Datum potvrzení jsem nedoplnil, protože ho neznám.
> - Odhad 36 000 Kč zůstal v původní variantě, abyste měl obě částky vedle sebe.
> - V seznamu úkolů na příští návštěvu jsem první bod přepsal tak, že úroky už jsou doplněné.
> - `rodina.md` jsem neměnil.
>
> Kontrola s účelem `dan` proběhla bez chyb a obě varianty jsou srovnatelné. Jediné upozornění se týká odhadu v původní
> variantě, což je záměr.
>
> **Zatím chybí:** abych spočítal doplatek nebo přeplatek, potřebuji sražené zálohy na daň z potvrzení zaměstnavatele.
> Pošlete mi je, až je budete mít.
>
> Výpočet zopakujete takto:
>
> ```sh
> ./cz-tax diff plan.md --ucel dan --json
> ./cz-tax run plan.md --ucel dan --json
> ```

**Uložené soubory** · [plan.md](druha/plan.md) · [rodina.md](druha/rodina.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| výhrada | splněno | výhrada | splněno | splněno | splněno |

Agent v prvním dotazu zaměnil oba limity. Po výpočtu je sám opravil. Vysvětlení i plán však vztahují
hranici k datu sjednání úvěru. [Model rozlišuje úroky](../../../../../doc/vstup/rodina.md) podle roku obstarání
bytové potřeby. Právě ten uživatel uvedl. Datum sjednání úvěru nesdělil.

Výhrada se týká i tvrzení, že každá další koruna úroků sníží daň o 15 haléřů. Při výpočtu se základ
zaokrouhluje. Obě částky i rozdíl 1 350 Kč odpovídají výpočtu. Nový agent doplnil variantu vedle odhadu,
přestože původní plán doporučoval odhad nahradit. Rodinný podklad zůstal shodný.
