# Rozhodnutí 0059 – Souběžná kontrola a sestavení v CI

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
- Pomocné programy v Leanu nástroj sestaví ještě před rozdělením práce. Souběžné linkování téhož programu končilo
  náhodnou chybou.
- [CI](../../.github/workflows/check.yml) vychází z dostupného sestavení. Lake porovná otisky zdrojů
  a přeloží jen změněné moduly a ty, které je importují. Mezipaměť ukládá push do
  [větví `main` a `dev`](0083-2027-01-01-vetve.md).
- Jednou týdně CI sestaví model od začátku bez mezipaměti.

## Zamítnuté alternativy

Výběr testů podle změněných souborů by kontrolu zkrátil nejvíc. Změna zákona se ale projevuje v dokladech, návodech
i vnějších případech a špatně odhadnutá závislost by chybu pustila do commitu.

Souběžné recepty nástroje `just` nebo `pytest-xdist` by přidaly závislost na novější verzi nebo na dalším balíčku.
Neověřily by, že proběhly všechny testy.

Vestavěná mezipaměť akce `lean-action` se ukládá dřív, než náš krok model sestaví. Uložení programů z `bin`
by ji zvětšilo víc než dvojnásobně, přitom jejich sestavení z hotových modulů trvá několik sekund.

## Dopady

Úprava společného modulu, například [Basic.lean](../../model/CzLaw/Basic.lean), přeloží v CI skoro celý model.
Testy nesmějí sdílet dočasné soubory ani záviset na pořadí. Výpis kroků je seřazený podle dokončení.
