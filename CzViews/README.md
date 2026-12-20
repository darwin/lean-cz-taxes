# CzViews – spustitelné výklady

Knihovna převádí stejná fakta na různé vstupy [CzLaw](../CzLaw/README.md).
[ADR 0025](../adrs/0025-2026-12-20-czviews.md) odděluje výklad od korekcí podle formulářů.

[Registr](../CzViews.lean) při sestavení ověří jedinečnost ID, úplnost
[popisu](Basic.lean) a odkazy na pravidla. Při změně významu přidejte nové ID.
Při upřesnění popisu zvyšte revizi. Stav opory a zdroj vysvětlují rozsah předpokladů.

[Rekonstrukce pozic](Zdp/Dpfo/Events.lean) ověřuje otevření a vypořádání kontraktu podle událostí.
Při částečném uzavření nebo chybějících podkladech zachová důvod a ID pozice.
[Výklady plnění](Zdp/Dpfo/Contracts.lean) přiřazují události ke konkrétnímu roku a druhu.
[Vypořádání akciemi](Zdp/Dpfo/Stock.lean) přiřazuje prémii k jediné dávce.
Věty `premium_once`, `payments_preserved` a `allocation_conserved` ověřují výlučnost přiřazení,
shodu částek a rozdělení mezi libovolný počet různých let pokrývajících všechny položky.
[Ukázka](../doc/kontrakty.md) vysvětluje dopady včetně dalších příjmů téhož druhu.

## Seskupení derivátů

[První dvě hypotézy](Zdp/Dpfo/Derivatives.lean) přijímají dvě pojmenované nepřekrývající se skupiny
už posouzených zdanitelných příjmů a výdajů. Předpokládají stejný rok, neměnné posouzení osvobození
a oddělení od jiných druhů příjmů. [Otázka 17](../doc/otazky.md#17-deriváty-v--10) zůstává otevřená.

- `derivatives.grouping.joint` sečte příjmy i výdaje před omezením ztráty.
- `derivatives.grouping.separate` předá ročnímu výpočtu každý druh zvlášť.

[Lean dokazuje](Zdp/Dpfo/Theorems.lean) zachování položek a částek i přesnou velikost rozdílu v § 10.
Při opačných znaménkách se příspěvky liší o menší z obou absolutních hodnot. Při stejných znaménkách
nebo nule vyjdou shodně. Z toho neplyne závěr o přípustnosti postupu ani o konečné dani.

V [ukázce](../examples/scenare/vyklady.md) spustí [roční porovnání](../CzTax/Views.lean) obě větve.
Vstupy a příslušnou volbu zkontroluje [čtečka](../CzTax/ViewInput.lean) po dědění variant.

Samostatnou knihovnu sestaví `lake build CzViews`. [Zkoušky registru a příkladu](../tests/Views.lean)
spouští `just check`.
