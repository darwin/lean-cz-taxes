# Rozhodnutí 0007 – Vnější případy se zachováním odchylek

Datum: 2026-12-09 · Stav: přijato

## Kontext

Při zkoušce odpočtu daru formulář přijal obě zadané částky. Shoda opsaného řádku
tedy nemohla rozhodnout, jak strop zaokrouhlit. Potřebujeme vědět, co ve výsledku
skutečně dopočítal nezávislý zdroj.

## Rozhodnutí

[Vnější případ](../overeni.md#formát-záznamu) uchovává syntetický vstup, původ,
období, den ověření a hodnoty odečtené ze zdroje. U formuláře zachytíme i verzi
a zadané řádky. Výsledek modelu, který se liší, zapíšeme s důvodem do `odchylky`.
Nepokryté části příkladu popíšeme v `mimoModel`.

## Zamítnuté alternativy

Přepsáním očekávaných čísel podle posledního běhu bychom ztratili nezávislou kontrolu.
Vynecháním sporného řádku bychom skryli rozdíl i jeho případné odstranění.

## Dopady

[Porovnání](../../tools/external_cases.py) selže při nové odchylce i při zániku
zapsaného rozdílu. [Přehled pokrytí](../overeni.md#které-částky-případy-hlídají)
pomáhá rozlišit pravidla použitá ve výpočtu a skutečně porovnané výsledky.

## Historie

Commit `483bfee` zaznamenal [oba průchody formulářem](../../validation/formulare/dpfdp7.json).
Commit `b1aaa69` zpřesnil kontrolu dopočítaných řádků a `ce3aa75` sjednotil záznamy
formulářů a dalších příkladů.
