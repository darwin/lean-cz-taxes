# Rozhodnutí 0067 – Změny proti základu

Datum: 2026-12-26 · Stav: přijato

## Kontext

Odvozená varianta uměla zděděnou hodnotu jen nahradit. Pro zakázku za 200 000 Kč navíc musel uživatel součet spočítat
a zapsat celý. Ze scénáře pak nebylo vidět, co se mění. Po opravě tržeb v základu navíc ve variantě zůstala částka
spočítaná ze staré hodnoty a srovnání mlčky odpovídalo na jinou otázku.

## Rozhodnutí

1. V odvozené variantě znamená `=` na kolik a `+=` nebo `-=` o kolik se hodnota změní. Změnou je částka či počet,
   podíl v procentech a u data počet dnů, měsíců nebo let. [Pravidla zápisu](../scenare.md#změny-proti-základu)
2. Vychází se z hodnoty, kterou varianta zdědila. U řady let je to předchozí rok, u průzkumu jeho základ. Chybějící
   pole je chyba a nula se nedoplní. Každé pole se v jedné variantě mění jednou, na pořadí řádků proto nezáleží.
3. Podíl se zaokrouhlí na přesnost pole. Další varianta vychází ze zaokrouhlené hodnoty, tedy z té, kterou uživatel
   vidí. Přesný výsledek uvede `ukaz`. Pole v procentech se mění o procentní body, protože `5 %` by tam mohlo znamenat
   obojí.
4. Dovolené změny určuje u každého typu `zmena` v [katalogu](../gramatika/v1.md#jak-číst-katalog-v-json). Změnu počítá
   a meze kontroluje [Lean při dědění](../../model/CzTax/Changes.lean). Překladač mu předá značku a zpět dostane
   výslednou hodnotu. Formát JSON pro model, snímek ani další nástroje se nemění.
5. Změněná hodnota má dva původy, vlastní řádek a místo v základu. Odhad a otazník platí z obou. Potvrzená je jen
   tehdy, když jsou potvrzené obě části.
6. Pole vyjmenovaná před operátorem jsou zkratka za samostatné řádky.
7. Zápis zůstává ve [verzi 1](0017-2026-12-15-verze-scenaru.md). Nové tvary byly dosud chyba, starší soubory se čtou
   stejně.

## Zamítnuté alternativy

- **Výrazy a odkazy na jiná pole.** Překladač by potřeboval vlastní jazyk. U výsledku by se hůř poznalo, co je doložený
  údaj a co úvaha, a [zápis hodnot](0020-2026-12-19-rucni-zapis.md) by přestal být jednoznačný.
- **Násobení `*=`.** Totéž vyjádří podíl v procentech, který se čte jediným způsobem.
- **Znaménko u hodnoty, například `= +200 000`.** Záporné číslo je u některých polí běžná hodnota. Jediný znak by pak
  rozhodoval, zda jde o stav účtu, nebo o jeho změnu.
- **Změny v přeloženém JSON.** Každý čtenář vstupu a snímku by musel znát další pravidlo slučování.
- **Výpočet v Pythonu.** Dědění by mělo dvě implementace.

## Dopady

Oprava základu posune i varianty, které z něj počítají. Kdo chce částku držet pevně, píše dál `=`. U nového typu
v katalogu je potřeba rozhodnout, jaké změny dovolí. Výsledky, původ i chyby hlídají [testy](../../tests/test_changes.py).
