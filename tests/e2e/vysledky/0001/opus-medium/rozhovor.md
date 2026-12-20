# 0001 · Zakázka · opus-medium

[Zadání](../../../zadani/0001.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Živnost mi letos vynesla 1,2 milionu. Používám paušál. Kolik mi zbyde po všem?

**Agent** · doplňující otázky

> Rád to spočítám. Než začnu, potřebuju upřesnit pár věcí, které výsledek výrazně mění:
>
> 1. **Který „paušál“ myslíte?**
>    - **a)** **Výdajový paušál** v běžném daňovém přiznání: od příjmů se odečte procento a z výsledku se platí daň a
>      pojistné.
>    - **b)** **Paušální režim** (paušální daň): měsíčně platíte jednu pevnou částku v některém pásmu a přiznání
>      nepodáváte.
>    - Pokud si nejste jistý, můžu spočítat obojí vedle sebe.
>
> 2. **O jakou činnost jde?** Například řemeslná živnost, jiná volná živnost (třeba IT nebo poradenství) nebo svobodné
>    povolání. Podle toho se určí procento paušálu, případně pásmo paušální daně.
>
> 3. **Je 1,2 milionu příjem (tržby), nebo už zisk po nákladech?** A přišly vám všechny peníze letos na účet?
>
> 4. **Podnikal jste celý rok jako hlavní činnost?** Nebo jste měl i zaměstnání, mateřskou či studium, případně jste
>    začal až v průběhu roku?
>
> 5. **Kolik vás letos stály skutečné náklady na podnikání** (materiál, nájem, software apod.)? Na daň to při paušálu
>    vliv nemá, ale bez toho nespočítám, kolik vám opravdu zbude v kapse. Stačí odhad. Pokud ho nechcete uvádět,
>    spočítám jen částku po dani a pojistném.
>
> Pokud nemáte jiné příjmy ani slevy kromě základní slevy na poplatníka, stačí odpovědět krátce, třeba: „a, IT
> konzultace, tržby, celý rok hlavní, náklady asi 50 tisíc“.

**Uživatel** · upřesnění

> Je to rok 2026 a běžná živnost s výdaji 60 %, hlavní celý rok s oběma minimy po všech 12 měsíců. Přišlo
> všech 1 200 000 Kč, zaplatil jsem 350 000 Kč. Počítej čistý tok po ročních odvodech.

**Agent** · průběžná zpráva

> Výpočet už běží a vychází. Teď jen kontroluji poznámky a omezení ve výstupu.

**Agent** · odpověď

> ### Po dani a pojistném vám za rok 2026 zbude **692 088 Kč**
>
> Počítám s tím, že 350 000 Kč jsou skutečné náklady na podnikání. Pokud to byly zálohy na daň nebo pojistné, dejte
> vědět a přepočítám to.
>
> | | Kč |
> |---|---:|
> | Přišlo na účet | 1 200 000 |
> | − náklady na provoz | 350 000 |
> | − daň z příjmů | 41 160 |
> | − zdravotní pojistné | 39 664 |
> | − sociální (důchodové) pojistné | 77 088 |
> | **Zbude vám** | **692 088** |
>
> Odvody za rok jsou dohromady 157 912 Kč.
>
> **Jak se to spočítalo:**
>
> - **Daň:** paušál 60 % sníží 1 200 000 Kč na základ daně 480 000 Kč. Daň 15 % z něj dělá 72 000 Kč, po základní slevě
>   na poplatníka 30 840 Kč zůstane 41 160 Kč.
>
> - **Zdravotní pojistné:** polovina základu by byla 240 000 Kč, což je pod ročním minimem 293 802 Kč. Pojistné se proto
>   platí z minima.
>
> - **Sociální pojistné:** počítá se z 55 % základu, tedy z 264 000 Kč. To je nad minimem 205 668 Kč.
>
> **Na co pamatovat:**
>
> - **Rozpis plateb:** výsledek je celková povinnost za rok. Nezadal jste, kolik jste už letos zaplatil na zálohách,
>   takže nevím, kolik ještě doplatíte. Na tom, kolik vám celkem zbude, to ale nic nemění.
>
> - **Přiznání:** musíte ho podat. Na příští rok vám vychází dvě zálohy na daň po 16 500 Kč (v červnu a prosinci).
>
> - **DPH:** obrat 1 200 000 Kč je pod hranicí 2 000 000 Kč pro povinnou registraci.
>
> - **Paušální daň:** nepočítal jsem ji. Pokud chcete, porovnám ji vedle tohoto výsledku.
>
> Výpočet je uložený v `plan.md` a znovu ho spustíte příkazem `./cz-tax run plan.md --ucel tok`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej nabídku za 100 000 Kč navíc, letos celou zaplacenou. Další náklady zaplatím 10 000 Kč, ostatní
> stejné. O kolik mi zbude víc?

**Agent** · průběžná zpráva

> Doplňuji do plánu variantu s nabídkou navíc a hned ji přepočítám.

**Agent** · odpověď

> Po zaplacení nabídky vám za rok 2026 zbude o **77 576 Kč víc**, celkem 769 664 Kč místo 692 088 Kč.
>
> | | Původně | S nabídkou | Rozdíl |
> |---|---:|---:|---:|
> | Přijato | 1 200 000 | 1 300 000 | +100 000 |
> | Náklady | 350 000 | 360 000 | +10 000 |
> | Daň z příjmů | 41 160 | 47 160 | +6 000 |
> | Důchodové pojištění | 77 088 | 83 512 | +6 424 |
> | Zdravotní pojištění | 39 664 | 39 664 | 0 |
> | **Zbude po odvodech** | **692 088** | **769 664** | **+77 576** |
>
> Proč z navýšení o 100 000 Kč zbude 77 576 Kč:
>
> - **Náklady 10 000 Kč základ daně nesníží.** Daň počítáte paušálem 60 %, takže se odečítá paušál, ne skutečné výdaje.
>   Peníze ale odejdou, proto ve výsledku chybí celých 10 000 Kč.
>
> - **Daň:** vyjde z 40 % příjmu navíc, tedy 15 % ze 40 000 Kč.
>
> - **Důchodové pojištění:** jeho základ vzroste o 22 000 Kč, výsledek je zaokrouhlený.
>
> - **Zdravotní pojištění:** stále vychází minimum, takže se nezmění.
>
> Hranici pro povinnou registraci k DPH (2 000 000 Kč) nepřekročíte, zbývá do ní ještě 700 000 Kč.
>
> **Co jsem změnil:** do `plan.md` jsem přidal variantu „Nabídka navíc“, která vychází z „Výdajový paušál“. Původní
> varianta zůstala beze změny. Výpočet zopakujete takto:
>
> ```sh
> ./cz-tax diff plan.md --ucel tok --json
> ```

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si ověřil druh paušálu, dobu podnikání a zaplacené náklady. Uvedl, jak vyložil platbu
350 000 Kč. Nový agent zachoval výpočet 692 088 Kč a ukázal, proč vedle paušálu potřebuje i skutečné
výdaje na nabídku. Rozdíl 77 576 Kč i oba výsledky sedí.
