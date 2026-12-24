# Rozhodnutí 0052 – Samostatná evidence nemovitostí

Datum: 2026-12-24 · Stav: přijato

## Kontext

Daň z nemovitých věcí nezávisí na příjmech a podává se zvlášť za každý finanční úřad. Její výše závisí i na tom, které
nemovitosti se sečtou na jednom výpočtovém listu, protože každý krok listu se zaokrouhluje na celé koruny nahoru.

## Rozhodnutí

1. Zákon č. 338/1992 Sb. má zkratku `Dnv` a témata `Vypocet` a `Osvobozeni`. `CzLaw` počítá jeden list, písmena
   předmětu daně a čísla řádků zná jen `CzTax`.
2. Evidence `nemovitosti` je samostatná varianta s vlastním příkazem, stejně jako evidence `dph`. Do ročního výpočtu
   ani do propojeného plánu nevstupuje.
3. Uživatel zadává jednotlivé nemovitosti a katastrální území s koeficienty. Na listy je rozdělí model podle druhu,
   území, koeficientů, podlaží a podílu.
4. Koeficienty obce a cenu půdy zadává uživatel podle vyhledávače Finanční správy. Model hlídá jejich zákonné meze.
5. Důvod osvobození je písmeno zákona jako v přiznání. Podmínky posuzuje uživatel, dobu trvání a uplatnění v přiznání
   určuje model.
6. Společné čtení pojmenovaných řádků a kontrola samostatných evidencí jsou v `tools/scenario_ledgers.py`. Výpočet
   a výpis má každá evidence ve vlastním modulu.

## Zamítnuté alternativy

- Zadávat rovnou výpočtové listy by přeneslo na uživatele rozdělení, na kterém výsledek závisí.
- Převzít koeficienty všech obcí do repozitáře by vyžadovalo udržovat tisíce vyhlášek a opatření obecné povahy bez
  strojově čitelného zdroje s historií.
- Přidat nemovitosti do varianty DPFO by spojilo dvě přiznání s různým termínem i správcem daně.

## Dopady

Podporujeme roky 2025 až 2027, ve kterých se sazby ani postup nemění. [Návod](../nemovitosti.md) popisuje zápis,
[hranice modelu](../hranice-modelu.md#daň-z-nemovitých-věcí) přejaté údaje. Výsledek jsme porovnali s
[formulářem EPO](../../validation/formulare/dnedp6.json).
