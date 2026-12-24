# Rozhodnutí 0059 – Souběžná kontrola

Datum: 2026-12-25 · Stav: přijato

## Kontext

`just check` pouštěl desítky kroků za sebou. S přibývajícími oblastmi zákona trval na jednom jádře desítky minut
a zdržoval každý commit i CI. Většinu času zabíraly čtyři dlouhé sady testů, ostatní jádra přitom stála.

## Rozhodnutí

- Seznam kroků drží [run_checks.py](../../tools/run_checks.py). Recepty `check` a `check-docs` i CI volají stejný nástroj.
- Kroky běží souběžně. Dlouhé sady nástroj rozdělí na části podle jednotlivých testů.
- Rychlost nesmí ubrat z rozsahu. Nástroj porovná počet spuštěných testů s počtem nalezených
  a [test](../../tests/test_run_checks.py) hlídá, že v seznamu nechybí žádná sada.
- Kontrola po prvním selhání pokračuje a na konci vypíše všechna.
- Každý záznam E2E zkoušky má vlastní test, aby se jejich přehrání dalo rozdělit.

## Zamítnuté alternativy

Výběr testů podle změněných souborů by kontrolu zkrátil nejvíc. Změna zákona se ale projevuje v dokladech, návodech
i vnějších případech a špatně odhadnutá závislost by chybu pustila do commitu.

Souběžné recepty nástroje `just` nebo `pytest-xdist` by přidaly závislost na novější verzi nebo na dalším balíčku.
Neověřily by, že proběhly všechny testy.

## Dopady

Testy nesmějí sdílet dočasné soubory ani záviset na pořadí. Výpis kroků je seřazený podle dokončení.
