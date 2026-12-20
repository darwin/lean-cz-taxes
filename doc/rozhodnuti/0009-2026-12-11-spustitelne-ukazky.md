# Rozhodnutí 0009 – Spustitelné ukázky v dokumentaci

Datum: 2026-12-11 · Stav: přijato

## Kontext

Tabulka v úvodu projektu byla ručně zkrácenou kopií výsledku. Po změně příkladu
mohl čtenář zopakovat příkaz a dostat jinou částku, i když všechny testy modelu prošly.

## Rozhodnutí

[Kontrola dokumentace](../overeni.md#kontrola-dokumentace) čte příklady přímo
z Markdownu. Spustitelné bloky označujeme `<!-- overit -->`. U vybraných příkladů
porovnáváme s výsledkem i navazující tabulku nebo částky v próze.
`just check-docs` ověřuje také místní odkazy, kotvy a úplnost vybraných indexů.

## Zamítnuté alternativy

Samostatná kopie ukázky v testu by nezachytila chybu v návodu. Automatické spuštění
každého bloku by zahrnulo i pokyny pro instalaci nebo práci se soukromými soubory.

## Dopady

[Test dokumentace](../../tests/test_docs.py) používá syntetická data a povolené tvary
příkazů spouští bez shellu. Nový druh ukázky potřebuje obsluhu v testu.
Správnost neoznačené prózy a cíle webových odkazů zůstávají na autorovi.

## Historie

V `76c18b5` se začala kontrolovat tabulka v README. Commit `d82d642` rozšířil kontrolu
na označené ukázky, `f6c50de` na výstup v terminálu a `f23354e` na další částky v návodech.
