# CzViews – spustitelné výklady

Knihovna převádí stejná fakta na různé vstupy [CzLaw](../CzLaw/README.md).
[Rozhodnutí 0025](../../doc/rozhodnuti/0025-2026-12-20-czviews.md) odděluje výklad od korekcí podle formulářů.

[Registr](../CzViews.lean) při sestavení ověří jedinečnost ID, úplnost
[popisu](Basic.lean) a odkazy na pravidla. Při změně významu přidejte nové ID.
Při upřesnění popisu zvyšte revizi. Stav opory a zdroj vysvětlují rozsah předpokladů.

[Rekonstrukce pozic](Zdp/Dpfo/Events.lean) ověřuje otevření a vypořádání kontraktu podle událostí.
Při dílčím uzavření ověřuje zůstatek. Věta `Event.divide_conserved` dokládá zachování množství,
platby i součtu poplatků. Při chybějících podkladech zachováme důvod a ID pozice.
[Výklady plnění](Zdp/Dpfo/Contracts.lean) přiřazují události ke konkrétnímu roku a druhu.
[Vypořádání akciemi](Zdp/Dpfo/Stock.lean) přiřazuje prémii k jediné dávce.
Věty `premium_once`, `payments_preserved` a `allocation_conserved` ověřují výlučnost přiřazení, shodu částek a rozdělení
mezi libovolný počet různých let pokrývajících všechny položky. Podle `settled_once` patří cena převedené opce, ve
výkladech s propadlou prémií i cena propadlé, právě do jednoho roku. [Ukázka](../../doc/kontrakty.md) vysvětluje dopady včetně dalších příjmů
téhož druhu.

## Celé koruny u zahraničního zápočtu

[Otázka 16](../../doc/otazky.md#16-celé-koruny-u-zahraničního-zápočtu) má tři směry bez výchozí volby.
[Roční porovnání](../../doc/vstup/prijmy.md#porovnání-celých-korun) použije každý směr pro všechny
nepotvrzené částky. Při shodě vstupů do celého výpočtu zachová další ID jako `shodneVyklady`.

| Směr | Zaokrouhlit rozdíl | Zaokrouhlit úhrny před odečtením výdajů |
| --- | --- | --- |
| Dolů | `foreignCredit.rounding.down` | `foreignCredit.rounding.totals.down` |
| Nahoru | `foreignCredit.rounding.up` | `foreignCredit.rounding.totals.up` |
| K nejbližší Kč, polovinu nahoru | `foreignCredit.rounding.half` | `foreignCredit.rounding.totals.half` |

Druhý postup se nabídne jen u ručních úhrnů s kladnými výdaji.
[Lean ověřuje](Zdp/Dpfo/ForeignCredit.lean) tyto vlastnosti.

- `neighbors` zaručuje sousední celé Kč i po odečtení dvou zaokrouhlených úhrnů. Pro oba musí platit
  stejný směr. `whole_income` a `whole_tax` zaručují zachování přesné celé částky.
- `eligible_gap` omezuje rozdíl daně uznatelné podle smlouvy na jednu korunu při stejné sazbě od 0 do 100 %.
- `simpleCredit_gap` omezuje rozdíl prostého zápočtu za stát před souhrnným omezením. Pro nezápornou
  daň a příjem po výdajích je horní mezí větší z jedné koruny a změny českého stropu. Pro absolutní rozdíl
  použijte větu v obou směrech. Daň před zápočtem, základ i zaokrouhlení stropu se mohou lišit.

### Proč jedna koruna nestačí pro celou daň

[Příklady v Leanu](../../tests/Views.lean) ukazují dva různé kroky. V samostatném základu při dividendě
99 999,50 Kč bez zahraniční daně dělí větve hranice celé stovky. Výsledná daň se liší o 15 Kč.
V obecném základu 2 000 000 Kč při zahraničním příjmu 999 899,50 Kč, dani 300 000 Kč a smluvním
limitu 30 % vychází bez korekcí rozdíl daně 1 Kč. S korekcí řádků 324 a 325 vyjdou podíly 49,99 % a 50,00 %.
Rozdíl zápočtů je 31,90 Kč, rozdíl daní 32 Kč.

Pro oba režimy dohromady proto nemáme pevnou korunovou mez nezávislou na vstupu. Uvažujme pro celé
`n ≥ 100` základ `20 000 × n` Kč z kapitálu bez odpočtů, zahraniční příjem `9 999 × n − 0,50` Kč,
zahraniční daň `3 000 × n` Kč a stejný limit 30 %. S korekcí vyjdou opět podíly 49,99 % a 50,00 %.
Oba české stropy jsou nižší než smluvní limit. Jejich rozdíl je až na haléře jedna desetitisícina daně podle § 16
a roste se základem. Ani zaokrouhlení daně na celé Kč a stejná sleva na poplatníka růst nezastaví.

## Seskupení derivátů

[První dvě hypotézy](Zdp/Dpfo/Derivatives.lean) přijímají dvě pojmenované nepřekrývající se skupiny
už posouzených zdanitelných příjmů a výdajů. Předpokládají stejný rok, neměnné posouzení osvobození
a oddělení od jiných druhů příjmů. [Otázka 17](../../doc/otazky.md#17-deriváty-v--10) zůstává otevřená.

- `derivatives.grouping.joint` sečte příjmy i výdaje před omezením ztráty.
- `derivatives.grouping.separate` předá ročnímu výpočtu každý druh zvlášť.

[Lean dokazuje](Zdp/Dpfo/Theorems.lean) zachování položek a částek i přesnou velikost rozdílu v § 10.
Při opačných znaménkách se příspěvky liší o menší z obou absolutních hodnot. Při stejných znaménkách
nebo nule vyjdou shodně. Z toho neplyne závěr o přípustnosti postupu ani o konečné dani.

V [ukázce](../../examples/scenare/vyklady.md) spustí [roční porovnání](../CzTax/Views.lean) obě větve.
Vstupy a příslušnou volbu zkontroluje [čtečka](../CzTax/ViewInput.lean) po dědění variant.

## Kdy se čtení liší

U dvou otevřených otázek nejde výklad ve scénáři zvolit. Lean u nich dokazuje, kdy na volbě záleží.

- **[Bonus a samostatná záloha](Zdp/Mzdy/BonusRemittance.lean)** ([otázka 21](../../doc/otazky.md#21-bonus-a-samostatná-záloha-od-roku-2027--35d-odst-5)).
  Věta `equal_iff` dává pro libovolnou řadu měsíců přesnou podmínku shody, `total_difference` rozdíl úhrnů.
- **[Příspěvek při dvou vztazích](SporeniNaStari/PovinnyPrispevek.lean)** ([otázka 23](../../doc/otazky.md#23-příspěvek-na-spoření-při-více-vztazích-u-zaměstnavatele)).
  Podle `each_le` nepřidá samostatné posouzení víc než korunu. Věty `both_enough`, `one_enough`
  a `only_together` popisují jednotlivé případy.

V adresáři `model/` sestavíte knihovnu příkazem `lake build CzViews`. [Zkoušky registru a příkladu](../../tests/Views.lean)
spouští `just check`.
