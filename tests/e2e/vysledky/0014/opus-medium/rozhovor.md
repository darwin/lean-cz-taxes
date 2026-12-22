# 0014 · Dcera vyplácí zisk matce · opus-medium

[Zadání](../../../zadani/0014.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Máme malý český holding. V roce 2026 dcera vyplatí zisk matce. Kolik se dostane k vlastníkovi a kolik zůstane
> uvnitř skupiny?

**Agent** · doplňující otázky

> Zatím to spočítat nejde, chybí částky a podíly. Rozhodující je, že výplata z dcery do matky sama o sobě vlastníkovi
> nic nepřinese. Peníze zůstanou ve skupině, dokud o výplatě nerozhodne i matka.
>
> Prosím o tyto údaje, firmám můžeme říkat Dcera a Matka:
>
> 1. **Zisk z dcery:** Kolik dcera rozdělí celkem, hrubého a pro všechny společníky? Jaký podíl na jejím zisku má matka
>    a kdo dostane případný zbytek?
>
> 2. **Výplata z matky:** Vyplatí matka v roce 2026 něco dál vlastníkovi? Pokud ano, kolik hrubého? Může to být i
>    „všechno, co dostala z dcery“, nebo „nic“.
>
> 3. **Vlastník matky:** Je to jeden člověk se 100 %, nebo je společníků víc? Pokud víc, jaké mají podíly na zisku?
>
> 4. **Podmínky osvobození mezi firmami:**
>    - Jsou obě firmy české s.r.o. nebo a.s.?
>    - Jak velký podíl na základním kapitálu dcery matka drží a od kdy, bez přerušení?
>    - Je některá firma v likvidaci, nebo je osvobozená od daně z příjmů či má nulovou sazbu?
>
> 5. **Termíny:** Kdy byla nebo bude výplata v každé firmě schválena a kdy peníze odejdou? Stačí i plánovaná data.
>
> Podíl na kapitálu a dobu držení potřebuji proto, že na nich závisí, zda dcera při výplatě matce srazí daň. U výplaty z
> matky člověku se srážková daň obvykle platí.
>
> Beru to tak, že jde o rozdělení zisku po zdanění a že vlastník je český daňový rezident. Pokud to neplatí, napište mi
> to. Totéž platí, pokud chcete do částky „uvnitř skupiny“ započítat i starší nerozdělený zisk nebo letošní výsledek
> firem. Pak přidejte i tyto částky. Jinak budu sledovat jen peníze z této výplaty.
>
> Pokud přesná čísla ještě nemáte, pošlete odhady a označte je. Po výpočtu uložím plán do `plan.md`.

**Uživatel** · upřesnění

> Dana vlastní 100 % Koruny a ta od 1. 2. 2023 nepřetržitě 100 % Listu, shodně kapitál i zisk. Obě společnosti
> jsou běžná česká s.r.o., ostatní podmínky osvobození mezi nimi včetně skutečného vlastnictví příjmu jsou
> doložené. List má starší zisk 500 000 Kč, dne 1. 6. 2026 schválí závěrku i rozdělení 360 000 Kč, zaplatí 18. 6.
> Koruna má vlastní starší zisk 240 000 Kč a zatím nic nevyplácí. Zajímají mě jen tyto převody a srážky.

**Agent** · odpověď

> **Daně se z této výplaty nedostane nic, celých 360 000 Kč zůstane uvnitř skupiny.** List je vyplatí Koruně bez srážky
> a Koruna zatím nic dál nevyplácí.
>
> | Převod v roce 2026 | Hrubého | Srážka | Čistého |
> | --- | ---: | ---: | ---: |
> | List → Koruna (18. 6.) | 360 000 Kč | 0 Kč | 360 000 Kč |
> | Koruna → Dana | 0 Kč | 0 Kč | 0 Kč |
>
> **Kde zisk zůstane**
>
> - **List:** ze staršího zisku zbude 140 000 Kč (500 000 − 360 000).
>
> - **Koruna:** má dál vlastní starší zisk 240 000 Kč a k tomu přijatých 360 000 Kč. Přijatou částku vedu zvlášť,
>   protože jde o výnos roku 2026, ne o starší zisk.
>
> **Proč bez srážky:** Koruna drží 100 % Listu nepřetržitě od 1. 2. 2023. Splňuje tedy nejméně 10% podíl na základním
> kapitálu po dobu alespoň 12 měsíců (§ 19 odst. 3 zákona o daních z příjmů). Ostatní podmínky včetně skutečného
> vlastnictví příjmu jsem převzal od vás jako doložené, podklady jsem neviděl.
>
> **Co výpočet nezahrnuje:** roční daň firem ani Dany, dostupnou hotovost a to, zda je výplata přípustná podle
> obchodního práva.
>
> Až bude Koruna vyplácet Daně, srazí jí 15 % z hrubé částky. Srážka se tedy zatím jen odkládá.
>
> Plán i s výsledkem je v `plan.md`, přílohy nebyly potřeba. Přepočítáte ho příkazem:
>
> `./berne spocitej plan.md --ucel vyplaty --striktni`
>
> Až se bude rozhodovat o výplatě Daně, stačí mi hrubá částka, den schválení a den výplaty. Napište také, zda půjde jen
> o starší zisk Koruny, nebo i o peníze z Listu.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej možnost, že Koruna schválí závěrku i rozdělení 180 000 Kč z vlastního staršího zisku dne 3. 9. 2026 a
> vyplatí je 10. 9. Daně. Ukaž čistou platbu Daně, srážku a změnu peněz v Koruně. Nezapočítej vnitřní převod
> dvakrát.

**Agent** · průběžná zpráva

> Výplata Daně je spočítaná a zapsaná v `plan.md`, teď ještě ověřuji konečnou podobu souboru.

**Agent** · odpověď

> Dana dostane **čistých 153 000 Kč**. Ze 180 000 Kč Koruna srazí 15 % daně, tedy **27 000 Kč**. V Koruně kvůli tomu
> ubude **180 000 Kč**: Daně pošle 153 000 Kč a srážku odvede státu do 2. 11. 2026.
>
> | | Koruna Daně nevyplatí | Koruna vyplatí Daně | Rozdíl |
> | --- | ---: | ---: | ---: |
> | Dana dostane čistého | 0 Kč | 153 000 Kč | +153 000 Kč |
> | Srážková daň | 0 Kč | 27 000 Kč | +27 000 Kč |
> | Změna peněz v Koruně po odvodu srážky | +360 000 Kč | +180 000 Kč | −180 000 Kč |
> | Zbývající starší zisk Koruny | 240 000 Kč | 60 000 Kč | −180 000 Kč |
>
> **Peníze v Koruně:** 18. 6. přijde od Listu 360 000 Kč. Po výplatě Daně 10. 9. z nich zbývá 207 000 Kč, po odvodu
> srážky 180 000 Kč. Jde jen o změnu z těchto plateb, ne o zůstatek na účtu.
>
> **Vnitřní převod:** 360 000 Kč se jen přesune z Listu do Koruny a do jejího staršího zisku je nepřičítám. Obě firmy
> dohromady tak vydají 180 000 Kč, ne 540 000 Kč.
>
> **Předpoklady:**
>
> - Podmínky osvobození u výplaty z Listu beru jako doložené, jak už je v plánu.
>
> - Výpočet neověřuje, zda má Koruna dost peněz a zda je výplata přípustná podle obchodního práva.
>
> - Nezahrnuje celoroční daně Dany ani firem.
>
> Do `plan.md` jsem přidal variantu „Koruna vyplatí i Daně“ s výsledky, původní varianta zůstala beze změny. Další
> přílohy nejsou potřeba. Porovnání zopakujete příkazem `./berne porovnej plan.md --ucel vyplaty --striktni --detail`.
>
> Obě data už minula, výplatu mám ale zapsanou jen jako možnost. Pokud opravdu proběhla, potvrďte příště podle dokladů
> rozhodnutí, výplatu i odvod srážky.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si ověřil podíly, trvání účasti i termíny výplat. Doložení podmínek osvobození převzal
od uživatele. V nové variantě dostane Dana 153 000 Kč a na srážku připadne 27 000 Kč. Změna peněz
v Koruně po odvodu srážky klesne z 360 000 Kč na 180 000 Kč. Agent správně vyloučil vnitřní převod
z výdajů skupiny a ponechal v plánu i původní výpočet.
