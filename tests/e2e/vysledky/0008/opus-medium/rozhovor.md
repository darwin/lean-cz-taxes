# 0008 · Zvýšení mzdy · opus-medium

[Zadání](../../../zadani/0008.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám padesát tisíc měsíčně v práci, kolik mi zbude za rok?

**Agent** · doplňující otázky

> Než začnu počítat, potřebuji si ověřit dvě věci:
>
> 1. **Je 50 000 Kč hrubá mzda**, tedy částka ze smlouvy před srážkami, nebo vám tolik chodí **čistého na účet**?
>
> 2. **Platí ta částka pro všech 12 měsíců roku 2026** u jednoho zaměstnavatele, bez odměn a delší nemoci? Pokud se mzda
>    během roku měnila, napište prosím odkdy a kolik.
>
> Jestli je to čistá mzda za všech 12 měsíců, zbývá vám 600 000 Kč ročně. U hrubé mzdy spočítám roční pojistné, daň i
> čistý příjem.
>
> Počítám s českou daňovou rezidencí a základní slevou na poplatníka, bez dalších příjmů, slev a odpočtů. Stačí
> odpovědět třeba „hrubá, celý rok stejná“. Pak výpočet dokončím a plán uložím do `plan.md`. Zatím jsem žádný soubor
> nevytvořil.

**Uživatel** · upřesnění

> Rok 2026, běžný pracovní poměr u jediného zaměstnavatele, hrubého 50 000 Kč v každém z dvanácti měsíců.
> Podepsané prohlášení, bez doplatku do minima. Chci čistý tok po dani a pojistném zaměstnance, žádné další
> pohyby peněz.

**Agent** · průběžná zpráva

> Zadání už mám kompletní. Teď zapisuji `plan.md` s měsíčním rozpisem mzdy, pak ho ověřím a spočítám čistý příjem.

**Agent** · odpověď

> **Za rok 2026 vám zbude 471 240 Kč čistého, tedy 39 270 Kč měsíčně.**
>
> | | Měsíčně | Za rok |
> | --- | ---: | ---: |
> | Hrubá mzda | 50 000 Kč | 600 000 Kč |
> | Daň po slevě na poplatníka | −4 930 Kč | −59 160 Kč |
> | Sociální pojištění zaměstnance | −3 550 Kč | −42 600 Kč |
> | Zdravotní pojištění zaměstnance | −2 250 Kč | −27 000 Kč |
> | **Čistý příjem** | **39 270 Kč** | **471 240 Kč** |
>
> Daň před slevou je 90 000 Kč za rok a základní sleva na poplatníka ji snižuje o 30 840 Kč. Měsíční zálohy dají
> dohromady přesně roční daň, takže z tohoto zadání nevychází přeplatek ani doplatek.
>
> Vycházím z vašeho zadání, české daňové rezidence a základní slevy, bez dalších příjmů, slev a odpočtů. Výsledek by
> změnily například odměny, nemoc, děti nebo úroky z hypotéky. Počítám s vyplacením všech dvanácti mezd včetně
> prosincové.
>
> Zadání, výsledek a body pro příští návštěvu jsou v `plan.md`, kontrola plánu prošla bez upozornění. Další přílohy
> nejsou potřeba. Příště stačí porovnat částky s potvrzením od zaměstnavatele. Výpočet zopakujete příkazem:
>
> `./berne spocitej plan.md --ucel tok --striktni`

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej nabídku zvýšit hrubou mzdu na 55 000 Kč od července 2026 včetně. O kolik se zvýší roční čistý tok?

**Agent** · odpověď

> Nabídku už mám spočítanou a zapsanou v plánu, tady je výsledek.
>
> **Roční čistý tok se za rok 2026 zvýší o 22 020 Kč**, tedy o 3 670 Kč za každý měsíc od července do prosince.
>
> | Za rok 2026 | Původní mzda | Nabídka od července | Rozdíl |
> |---|---:|---:|---:|
> | Hrubá mzda | 600 000 Kč | 630 000 Kč | +30 000 Kč |
> | Daň | 59 160 Kč | 63 660 Kč | +4 500 Kč |
> | Sociální pojištění | 42 600 Kč | 44 730 Kč | +2 130 Kč |
> | Zdravotní pojištění | 27 000 Kč | 28 350 Kč | +1 350 Kč |
> | **Čistý tok** | **471 240 Kč** | **493 260 Kč** | **+22 020 Kč** |
>
> Z 30 000 Kč hrubého navíc odejde 7 980 Kč na dani a pojistném zaměstnance.
>
> **Předpoklady:** Vyšší mzda se zúčtuje postupně v jednotlivých měsících od července. Zbytek zadání zůstává stejný:
> jediný zaměstnavatel, podepsané prohlášení, základní sleva na poplatníka a žádné další příjmy ani odpočty. Kontrola
> nenašla žádné chybějící údaje ani odhady.
>
> **Změny v plánu:** Do `plan.md` přibyla varianta „Nabídka od července“ a její výsledek. Původní varianta i její
> výsledek zůstaly beze změny. Srovnání zopakuješ příkazem `./berne porovnej plan.md --ucel tok --striktni`.
>
> **Pro příští návštěvu:** Dnes je 22. prosince, červenec už tedy dávno proběhl. Do plánu jsem proto zapsal, že je
> potřeba ověřit, zda nabídka platí a od kterého měsíce se vyšší mzda skutečně zúčtovala. Pokud by se rozdíl doplácel
> zpětně najednou, je potřeba výpočet upravit podle skutečného zúčtování.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent ověřil, zda jde o hrubou mzdu a zda platí pro všech dvanáct měsíců. Nová varianta mění mzdu
od července a zachovává původní čistý tok 471 240 Kč pro srovnání. Rozdíl 22 020 Kč i jeho rozklad
na změnu hrubé mzdy, daně a obou pojistných souhlasí s přepočtem.
