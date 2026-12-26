# Rozhodnutí 0003 – Společné období pravidel a výslovné předpoklady

Datum: 2026-12-09 · Stav: přijato

## Kontext

Původní parametry umožňovaly zadat jiný rok a ponechat mzdy a sazby roku 2026.
Při porovnání s formulářem za starší rok by pak nebylo jasné, odkud rozdíl pochází.

## Rozhodnutí

[Parametry v Leanu](../../model/CzLaw/Zdp/Dpfo/Params.lean) vážou vyhlášené hodnoty a pravidla
na společné období. Stejné období platí pro daň i pojistné. Pro každé podporované
období ověřujeme také příslušná znění a citace.

[Odhad dalšího roku](../vstup/roky.md#rok-bez-vyhlášených-parametrů) uvádí zvlášť
období použitých pravidel a předpoklad o mzdách. `Assumption` nenese atribut `law_rule`
ani citaci. Které věty se na odhad vztahují, určuje [rozhodnutí 0071](0071-2026-12-26-vety-pro-odhad.md).

## Zamítnuté alternativy

Volná kombinace roku a čísel by dovolila vydávat odhad za vyhlášený parametr.
Kopie celého modelu pro každý rok by vyžadovala opakovat i důkazy nezměněných pravidel.

## Dopady

[Přidání období](../vyvoj.md#jak-přidat-zdaňovací-období) zahrnuje kontrolu
starších roků. Doklad odhadu musí ukázat použité předpoklady a vynechat citace
hodnot, které jsme nahradili.

## Historie

Commit `d0c4dae` svázal pravidla a mzdy s rokem. V `c45d98f` přibylo porovnání
s rokem 2025 a v `1bb215f` výpočet podle předpokladů.
