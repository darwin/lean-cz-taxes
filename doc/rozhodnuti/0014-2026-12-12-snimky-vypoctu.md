# Rozhodnutí 0014 – Snímek uchovává zadání i tehdejší výsledek

Datum: 2026-12-12 · Stav: přijato

## Kontext

Mezi lednovým plánem a přípravou přiznání se může změnit sdílený podklad,
výklad pravidla i samotný program. Z dnešní částky nelze určit, která změna
způsobila rozdíl proti lednu.

## Rozhodnutí

[Soukromý snímek](../podklady.md#snímek-výpočtu) uchovává přeložené zadání,
rozbalené vstupy a tehdejší roční doklady. Eviduje [verzi Alenky](0074-2026-12-27-cislo-vydani.md)
i otisky podkladů, modelu a použitých znění. [Porovnání](../../tools/snapshots.py) umí odlišit změny zadání
od změn výsledků. Původní vstup lze znovu spočítat aktuálním modelem bez otevření
původních souborů.

## Zamítnuté alternativy

Samotný odkaz na revizi programu by nezachytil změnu soukromých podkladů.
Uložená tabulka by zase nestačila k přepočtu téhož vstupu.

## Dopady

Při [převzetí roku](../scenare.md#převzetí-roční-varianty) ze snímku se ověří
jeho otisk a do řady vstoupí uložené zadání. Původní výsledek zůstane ve snímku.
[Stručné porovnání](../podklady.md#stručné-porovnání-pro-agenta) zachová u obou výsledků účel a upozornění.
Agent tak může rozlišit změnu částky od změny v dokladu i bez načtení všech citací a důkazů.
Otisk pomáhá odhalit poškození souboru. Kdo může soubor změnit, může přepočítat i otisk.
Původní prózu a doklady uchovává uživatel samostatně.

## Historie

Commit `21ff2be` zavedl snímky a přepočet, `b19545e` odlišil změny přehledu let
od změn ročních dokladů a `6573b83` umožnil převzít uloženou variantu.
