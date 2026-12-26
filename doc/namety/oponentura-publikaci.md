# Oponentura publikací a jejich převod mezi roky

[Náměty a rešerše](README.md) · 26. 12. 2026

## Motivace

Autor učebnice o daních připravuje nové vydání. Částky podle nového roku opraví, ale všimne si, že zákon mezitím změnil
i slovo „nepřesáhne“ na „nedosáhne“? Čtenář má na stole knihu z roku 2024 a neví, které příklady ještě platí.
Úřad vydá metodiku s příkladem a po novele ji nechá na webu beze změny.

**Autor nebo čtenář má dostat seznam konkrétních míst, která neodpovídají zákonu pro daný rok.** U každého chce vidět
ustanovení, dopad v korunách a návrh opravy. Pomůže mu to, když většinu nálezů po kontrole sám uzná.

## Návrh

1. **Vypsat tvrzení.** Agent z textu vybere ověřitelná tvrzení, tedy částky, sazby, hranice, lhůty, podmínky a výsledky
   příkladů. Ke každému zapíše stranu a období.
2. **Porovnat se zákonem.** Ke každému tvrzení najde ustanovení ve [znění pro dané období](../../sources/esbirka/).
   Skript ověří, že citovaný úryvek v zákoně je.
3. **Přepočítat.** Kde to [rozsah modelu](../hranice-modelu.md) dovolí, spočítá model příklad i nejbližší hodnoty
   kolem hranice.
4. **Rozlišit výsledek.** Tvrzení souhlasí, odporuje zákonu, je neúplné, jde o spor o výklad, nebo leží mimo model.
   Spor o výklad patří mezi [otevřené otázky](../otazky.md), ne mezi chyby.
5. **Převést do jiného roku.** Stejný seznam se porovná se zněním pro druhý rok. Tvrzení pak dál platí, změnila se
   v něm hodnota, změnila se podmínka, nebo pravidlo zaniklo.

## Co jsme vyzkoušeli

Vzali jsme volně dostupnou vysokoškolskou učebnici daňového práva ve vydáních 2020 a 2026. První model posoudil
78 tvrzení z vydání 2026. Druhý je posoudil znovu a první verdikt neznal.

| Výsledek po obou posudcích | Počet |
| --- | ---: |
| Souhlasí se zákonem | 50 |
| Odporuje zákonu | 16 |
| Chybí podstatná podmínka | 12 |

Zkouška ukázala čtyři věci.

- **Nestačí hlídat částky.** Většina samotných sazeb a limitů souhlasila. Chyby byly hlavně v podmínkách kolem nich,
  například v obráceném porovnání nebo ve vynechané výjimce.
- **Druhý posudek je nutný.** Rozpory, které našel první model, druhý většinou potvrdil. U tvrzení, která první model
  označil za správná, ale vznesl 21 výhrad a osm z nich změnilo verdikt. V návrzích oprav navíc našel pravidlo zrušené
  během roku 2026.
- **Rozhodl text zákona v dobových zněních.** Náš výpočet vyčíslil dopady a zachytil změnu se zpětnou účinností, o které
  kniha nevěděla. Samotné nálezy ale vzešly z porovnání se zákonem, ne z důkazů v Leanu.
- **Starší vydání je dobrá zkouška převodu.** Autorova aktualizace ukazuje, co se mělo změnit. Zároveň je vidět,
  co při ní uniklo.

Nálezy zatím neposoudil autor ani jiný odborník. Nevíme tedy, kolik by jich odmítl a kolik chyb oběma modelům uniklo.

## Kde by se postup dal použít dál

- **Hlídání po novele.** Uložený seznam tvrzení se po změně zákona projde znovu a ukáže, které publikace a metodiky
  zastaraly.
- **Důvodové zprávy.** Příklady a dopady uvedené v návrhu zákona se porovnají s tím, co návrh skutečně říká.
- **Kalkulačky.** Veřejné kalkulačky se vyzkouší na hodnotách těsně kolem hranic, kde se chyby projeví nejspíš.
- **Rozpory mezi zdroji.** Kde dvě publikace odpovídají na stejnou otázku různě, vznikne přehled sporných výkladů.
- **Odpovědi jazykových modelů.** Stejným postupem lze posoudit odpověď, kterou na daňovou otázku dal jiný model.

Oponentura prověřuje i nás. [Soudní rozhodnutí](../rozhodnuti/0066-2026-12-25-soudni-rozhodnuti.md) takto odhalila dvě
chyby ve výpočtu. Každý nesoulad proto nejdřív ověříme na své straně.

## Otevřené otázky

- Kolik nálezů uzná autor nebo jiný odborník?
- Jak poznat zjednodušení, které je v úvodním textu v pořádku, od chyby?
- Kam ukládat posudky? Nálezy ke konkrétní publikaci by měl nejdřív dostat její autor.
- Mají se částky z posouzených příkladů stát [vnějšími případy](../../validation/README.md)?
