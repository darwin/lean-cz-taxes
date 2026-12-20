# Rozhodnutí 0004 – Přesné částky až do kroku zaokrouhlení

Datum: 2026-12-09 · Stav: přijato

## Kontext

V [hraničním příkladu `fractional_flat_expenses`](../../model/CzLaw/Zdp/Dpfo/Cliffs.lean) dávají
paušální výdaje 0,80 Kč a 1,20 Kč dohromady 2 Kč. Zaokrouhlení každé položky
nahoru by zvýšilo součet na 3 Kč a snížilo výslednou daň o 15 Kč.

## Rozhodnutí

[Společné peněžní operace](../../model/CzLaw/Basic.lean) používají pro celé koruny `Int`
a pro přesné podíly v korunách `Rat`. Zlomky zachováváme při sčítání i porovnání
s hranicí. Krok, ve kterém se má částka zaokrouhlit, určuje konkrétní pravidlo
nebo výslovně popsaný výklad.

## Zamítnuté alternativy

Zaokrouhlování každého mezivýsledku na koruny ovlivní součet. Ani pevná přesnost
na haléře nevyjádří přesně například třetinu koruny.

## Dopady

Při přenosu do dalších výpočtů musí zůstat k dispozici přesná hodnota. Formátování
částky pro čtenáře ji nesmí změnit. Pokud se formulář chová jinak, rozdíl řeší
[oddělená korekce](0011-2026-12-12-korekce-formularu.md). [Příklad dopadu na pojistné](../halere.md)

## Historie

Commit `2a82d77` odstranil předčasné zaokrouhlení paušálu. Commit `a3c0199`
zachoval přesný podíl příjmů při spolupráci manželů.
