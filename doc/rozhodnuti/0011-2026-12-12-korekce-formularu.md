# Rozhodnutí 0011 – Korekce podle formulářů v samostatné knihovně

Datum: 2026-12-12 · Stav: přijato

## Kontext

Zaokrouhlení výdajů v EPO změnilo v hraničním příkladu základ o 40 haléřů
a tím i účast na důchodovém pojištění. Chceme umět zopakovat chování formuláře
a současně dál dokazovat věty o výpočtu podle našeho výkladu zákona.

## Rozhodnutí

[`CzFixes`](../../model/CzFixes/README.md) smí importovat `CzLaw`. Opačná závislost je zakázaná.
Korekce členíme podle zdroje, aby vedle formulářů mohly přibýt další druhy.
Korekce podle formulářů mají vlastní prostor `model/CzFixes/Formulare`, stálé ID,
důvod a [doklad pro příslušné období](../overeni.md#ověření-formulářových-korekcí).
Nenesou citace předpisu ani atribut `law_rule`.

[Roční výpočet](../../model/CzTax/Assessment.lean) používá výchozí režim `formulare`.
Volba `zadne` ponechá čistý výpočet. Doklad ukáže přesné hodnoty před úpravou i po ní.

## Zamítnuté alternativy

Změnou přímo v `CzLaw` bychom chování formuláře připsali zákonu. Přepsání částky
až v hotové tabulce by zase minulo navazující výpočet pojistného.

## Dopady

Korekce vstupuje do výpočtu v místě, kde rozdíl vzniká. Její vliv
[dokazujeme zvlášť](../../model/CzFixes/Formulare/Zdp/Dpfo/Theorems.lean).
Použití mimo doložená období označujeme jako neověřené.

## Historie

Commit `ad3d209` oddělil knihovnu, `5997877` zapnul korekce ve výchozím režimu
a `84b77e9` přesunul formulářové korekce pod společný kořen `CzFixes`.
