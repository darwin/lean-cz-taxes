# Rozhodnutí 0019 – Pojmenované doklady v Markdownu a CSV

Datum: 2026-12-19 · Stav: přijato

## Kontext

U [obchodu dvou firem](../../examples/scenare/obchod.md) mění druhá varianta den úhrady.
Při zápisu seznamem JSON bylo nutné zopakovat celý prodej i celý nákup. Přitom stačí určit jednu platbu
a den zaplacení u protistrany. Při větším počtu dokladů navíc uživatel často vede evidenci v tabulce.

## Rozhodnutí

1. [Skupina polí](../scenare.md#skupiny-polí) je zkratka pro společnou část cesty v bloku `alenka`.
   [Verze 1](0017-2026-12-15-verze-scenaru.md) nadále přijímá i celé seznamy JSON.
2. Doklad určujeme stálým ID. Platbu nebo uplatnění odpočtu určuje jméno uvnitř dokladu.
   [Ruční zápis](../../examples/scenare/dph.md) a [tabulky CSV](../../examples/scenare/dph-csv.md) vytvářejí
   stejné cesty k hodnotám. Při změně v potomkovi se zdědí ostatní pole i jejich původ.
3. [Sloučení variant](../../model/CzTax/Inheritance.lean) provádí Lean nad pojmenovanými objekty. Překladač předá
   do stávajícího rozhraní každý změněný seznam v původním pořadí a bez pomocných jmen.
   Výpočet i věcné kontroly zůstávají v [modelu DPH](../../model/CzTax/Vat.lean).
4. CSV podléhá stejnému omezení místních cest jako `pouzij`. [Snímek](../podklady.md#snímek-výpočtu)
   obsahuje otisky čtených souborů i hodnoty potřebné k samostatnému přepočtu.

## Zamítnuté alternativy

- **Odkaz číslem řádku.** Vložení dalšího řádku před doplatek by mohlo přesměrovat změnu na jinou platbu.
- **Vlastní sloučení v Pythonu.** Dědění objektů a odstraňování polí by mělo dvě implementace.
- **Vnořený JSON v buňkách.** Více plateb lze zapsat po jednotlivých řádcích a spojit přes ID.
  Uživatel tak může upravovat částky v tabulce a z chyby se vrátit přímo k příslušné buňce.

## Dopady

Změna jedné platby vyžaduje v přeloženém JSON celý seznam prodejů. Velikost vstupu pro model proto
roste i u krátkých změn v Markdownu. U seznamu zadaného přímo jako JSON se zachovává výměna celého seznamu.
Přechod na změny jednotlivých polí vyžaduje pojmenování řádků už v základu.
