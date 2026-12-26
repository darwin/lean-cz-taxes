# Rozhodnutí 0067 – Změny proti základu

Datum: 2026-12-26 · Stav: přijato

## Kontext

Odvozená varianta uměla zděděnou hodnotu jen nahradit. Pro zakázku za 200 000 Kč navíc musel uživatel součet spočítat
a zapsat celý. Kvůli jedinému měsíci opisoval všechny řádky seznamu. Ze scénáře pak nebylo vidět, co se mění. Po opravě
základu navíc ve variantě zůstaly staré údaje a srovnání mlčky odpovídalo na jinou otázku.

## Rozhodnutí

1. V odvozené variantě znamená `=` na kolik a `+=` nebo `-=` o kolik se hodnota změní. Změnou je částka či počet,
   podíl v procentech a u data počet dnů, měsíců nebo let. [Pravidla zápisu](../scenare.md#změny-proti-základu)
2. Vychází se z hodnoty, kterou varianta zdědila. U řady let je to předchozí rok, u průzkumu jeho základ. Chybějící
   pole je chyba a nula se nedoplní. Každé pole se v jedné variantě mění jednou, na pořadí řádků proto nezáleží.
3. Řádek zděděného seznamu určují hodnoty jeho polí, například `prace.vztahy[platce = 1, mesic = 5]`. Položky přidá
   `+:` a ubere `-:`. Každá uvedená kombinace musí odpovídat právě jednomu řádku. Po úpravě základu by jinak změna mohla
   bez upozornění zasáhnout jiný řádek nebo žádný. [Pravidla pro seznamy](../scenare.md#změny-v-seznamu)
4. Podíl se zaokrouhlí na přesnost pole. Další varianta vychází ze zaokrouhlené hodnoty, tedy z té, kterou uživatel
   vidí. Přesný výsledek uvede `ukaz`. Pole v procentech se mění o procentní body, protože `5 %` by tam mohlo znamenat
   obojí.
5. Dovolené změny určuje u každého typu `zmena` v [katalogu](../gramatika/v1.md#jak-číst-katalog-v-json). Změnu počítá
   a meze kontroluje [Lean při dědění](../../model/CzTax/Changes.lean), stejně tak sestaví
   [nový seznam](../../model/CzTax/ListChanges.lean). Překladač mu předá značky a zpět dostane výsledné hodnoty.
   Formát JSON pro model, snímek ani další nástroje se nemění.
6. Změněná hodnota má dva původy, vlastní řádek a místo v základu. Odhad a otazník platí z obou. Potvrzená je jen
   tehdy, když jsou potvrzené obě části. V seznamu to platí pro každé pole řádku zvlášť, nezměněné vede přímo na základ.
7. Pole vyjmenovaná před operátorem jsou zkratka za samostatné řádky.
8. Varianta může k základu připojit vlastní řádky dalších variant, `varianta Obojí z Základ + Změna + Zakázka`. Co tyto
   varianty samy dědí, musí výsledek už obsahovat. Z hlavičky je tak vidět všechno, co se skládá.
   [Pravidla skládání](../scenare.md#skládání-variant)
9. Výsledek [skládání](../../model/CzTax/Composition.lean) nezávisí na pořadí. Na stejném místě se proto sečtou jen pevné
   posuny a zůstane jen shodná hodnota. Cokoli jiného je střet a výsledek musí určit vlastní řádek složené varianty.
   Meze pole kontrolujeme až u součtu.
10. Zápis zůstává ve [verzi 1](0017-2026-12-15-verze-scenaru.md). Nové tvary byly dosud chyba, starší soubory se čtou
   stejně.

## Zamítnuté alternativy

- **Výrazy a odkazy na jiná pole.** Překladač by potřeboval vlastní jazyk. U výsledku by se hůř poznalo, co je doložený
  údaj a co úvaha, a [zápis hodnot](0020-2026-12-19-rucni-zapis.md) by přestal být jednoznačný.
- **Násobení `*=`.** Totéž vyjádří podíl v procentech, který se čte jediným způsobem.
- **Znaménko u hodnoty, například `= +200 000`.** Záporné číslo je u některých polí běžná hodnota. Jediný znak by pak
  rozhodoval, zda jde o stav účtu, nebo o jeho změnu.
- **Pořadí řádku, například `vztahy[3]`.** Vložení řádku do základu by změnu přesměrovalo, stejně jako
  [u dokladů](0019-2026-12-19-pojmenovane-doklady.md).
- **Výběr bez shody jako prázdná změna.** Překlep v měsíci by vypadal jako varianta, která nic nemění.
- **Povinné jméno každého řádku.** Měsíc mzdy nebo dohodu určí údaje, které v řádku stejně jsou. Jméno zůstává
  u dokladů a událostí, na které odkazují jiné řádky.
- **Změny v přeloženém JSON.** Každý čtenář vstupu a snímku by musel znát další pravidlo slučování.
- **Výpočet v Pythonu.** Dědění by mělo dvě implementace.
- **Pozdější varianta přepíše dřívější.** Výsledek by závisel na pořadí v hlavičce a přepsaná změna by zmizela
  bez upozornění.
- **Skládání podílů.** Dvě zvýšení o 5 % mohou znamenat 10 i 10,25 %. Ze zápisu se to nepozná.
- **Automatické přidání předků.** Varianta za `+` by přinesla i změny, které v hlavičce nejsou.

## Dopady

Oprava základu posune i varianty, které z něj počítají. Kdo chce částku držet pevně, píše dál `=`. Úprava skládané
varianty může vyvolat střet, který dřív nebyl. Program ho ohlásí ještě před výpočtem. U nového typu
v katalogu je potřeba rozhodnout, jaké změny dovolí. Seznam, ve kterém měsíc určuje pořadí položky, v něm potřebuje
`podle`. Výsledky, původ i chyby hlídají [testy](../../tests/test_changes.py).
