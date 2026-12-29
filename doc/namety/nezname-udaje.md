# Co lze rozhodnout bez potvrzení z banky

[Náměty a rešerše](README.md) · 26. 12. 2026

## Motivace

Zaměstnanec zvažuje dvě prodejní ceny akcií. V obou případech uplatní stejné úroky z hypotéky. Potvrzení z banky
ještě nemá, ale ze splátkového kalendáře ví, v jakém rozmezí se částka pohybuje. Může se už rozhodnout,
která cena mu po dani vynese víc? A může už také říct, o kolik se bude lišit daň?

Dnes [otazník zastaví výpočet varianty](../scenare.md#odhady-a-chybějící-údaje).
S odhadem dostane zaměstnanec jednu odpověď. [Průzkum variant](../scenare.md#průzkum-celých-variant)
mu dovolí porovnat vybrané možnosti. Sám musí poznat, zda mezi nimi nemohl něco přehlédnout.

**Chci vědět, zda chybějící údaj může změnit odpověď na mou otázku.** Jestli ano, pomohou mi dvě konkrétní
hodnoty, při kterých vyjde odpověď jinak.

## Návrh

Uživatel by k neznámému údaji mohl připojit doložené meze, jednotku a důvod, proč jim věří.
Například u úroků zná částku v celých korunách mezi dvěma hodnotami. V obou variantách je to jeden společný údaj.
Kdybychom v každé variantě připustili jinou výši stejných úroků, porovnávali bychom i situace, které nemohou nastat.

Nástroj by pro konkrétní otázku rozlišil tři výsledky.

| Odpověď | Co ji dokládá |
| --- | --- |
| Můžete se rozhodnout | Stejný závěr pro všechna přípustná doplnění. Uvede se důkaz nebo úplný výčet včetně kroku. |
| Záleží na údaji | Dvě přípustná doplnění, odlišné odpovědi a první krok výpočtu, ve kterém se rozdíl projevil. |
| Zatím nevíme | Například chybí mez, některé případy model nepokrývá nebo jsme vyzkoušeli jen vzorek a žádný rozdíl nenašli. |

V každém případě zůstane v podkladech `?`. Pro sestavení přiznání bude pořád potřeba doplnit skutečnou částku.

## Co jsme vyzkoušeli

V [příkladu domácnosti](../../examples/scenare/domacnost.md) prodává zaměstnanec cenné papíry za 100 000 Kč
nebo 100 001 Kč. Jde o jediný prodej za rok, doba držby na osvobození nestačí. Mzdu, pořizovací cenu
i dvě děti jsme ponechali. Měnili jsme pouze společný údaj `odpocty.uroky` od 48 000 do 48 100 Kč po koruně.
U každé dvojice jsme odečetli daň po bonusu při nižší ceně od daně při vyšší ceně.

| Uznatelné úroky | Daň při nižší ceně | Daň při vyšší ceně | Rozdíl daně |
| ---: | ---: | ---: | ---: |
| 48 000 Kč | 14 436 Kč | 21 936 Kč | 7 500 Kč |
| 48 001 Kč | 14 421 Kč | 21 936 Kč | 7 515 Kč |
| 48 100 Kč | 14 421 Kč | 21 921 Kč | 7 500 Kč |

Ze 101 dvojic mělo 100 stejný rozdíl. Výjimku by kontrola obou krajů minula.

- **Kterou cenu zvolit?** Při stejné pořizovací ceně a stejných ostatních platbách převýší nárůst daně
  korunu navíc ve všech 101 případech. Pro toto porovnání vychází lépe nižší cena.
- **Vzroste daň nejvýše o 7 500 Kč?** Pokud banka potvrdí úroky 48 001 Kč, odpověď zní ne. Při každé jiné
  částce v zadaném rozmezí zní ano.

### Odkud se bere výjimka

Před odpočtem úroků jsou základy 600 000 a 650 001 Kč. Při zvýšení úroků ze 48 000 na 48 001 Kč klesne první
základ po [zaokrouhlení na stovky](../vstup/platby.md#zaokrouhlení-a-předepsání-daně) o stovku.
Druhý zůstane na stejné stovce. O korunu dál klesne i on.

Pro tyto dva základy jsme v Leanu dokázali pravidlo pro úroky od 0 do 150 000 Kč v celých korunách.
Rozdíl daně podle [§ 16](../../sources/esbirka/sb-1992-586/2026-08-01.md#-16) je **7 515 Kč**,
když po dělení úroků stovkou zbývá jedna koruna. Jinak je **7 500 Kč**.

<details>
<summary>Důkaz pro obě částky před odpočtem</summary>

<!-- overit -->
```lean
import CzLaw.Zdp.Dpfo.Theorems

open CzLaw CzLaw.Zdp.Dpfo

example (interest : Int) (lo : 0 ≤ interest) (hi : interest ≤ 150000) :
    tax16 p2026 (roundDown100 (650001 - interest)) -
      tax16 p2026 (roundDown100 (600000 - interest)) =
        if interest % 100 = 1 then 7515 else 7500 := by
  simp only [roundDown100, Int.mul_comm _ 100]
  rw [tax16_exact_hundreds p2026 _ (by rw [rateThreshold2026]; omega),
      tax16_exact_hundreds p2026 _ (by rw [rateThreshold2026]; omega)]
  split <;> omega
```

</details>

Důkaz začíná dvěma danými základy a končí daní před slevami. Vychází z
[věty o celých stovkách](../../model/CzLaw/Zdp/Dpfo/Properties.lean).
[Pokus se 101 dvojicemi](../../tests/test_docs.py) prochází i osvobození prodeje, slevy a děti až po výslednou
daň. Nárok na odpočet úroků a meze zadané uživatelem v obou případech předpokládáme.

## Co by měl ověřit první prototyp

Začít jedním neznámým údajem společným dvěma variantám. U krátkého intervalu projít každou přípustnou částku
a ověřit, že nástroj správně zodpoví obě otázky výše. Pak zkusit neúplný průchod bez výjimečné hodnoty.
U druhé otázky musí přiznat nejistotu. Podobně jako u [zpětného výpočtu](../nastroje.md#zpětný-výpočet)
má uživatel vidět rozsah a krok hledání.

## Otevřené otázky

- Kdy jde z výpisu odvodit skutečné meze a kdy jde jen o odhad?
- Jak zadat dvě neznámé položky, u kterých známe přesný součet?
- Když k rozhodnutí stačí odpověď ano či ne, o kolik méně dokladů si agent vyžádá při první návštěvě?
