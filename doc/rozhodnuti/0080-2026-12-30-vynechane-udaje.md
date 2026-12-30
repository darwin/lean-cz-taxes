# Rozhodnutí 0080 – Výstup oznámí, co o uživateli předpokládá

Datum: 2026-12-30 · Stav: přijato

## Kontext

Vynechané pole většinou znamená nulu nebo ne. Některé výchozí hodnoty ale o uživateli něco tvrdí, třeba že nárok na dítě
trval celý rok nebo že zaměstnanec podepsal prohlášení. Kdo výchozí hodnotu neznal, z výsledku ji většinou nepoznal.

## Rozhodnutí

1. Každá výchozí hodnota v [katalogu polí](../gramatika/katalog-v1.json), která není nula, ne, prázdný text ani prázdný
   seznam, má v [omissions.py](../../tools/omissions.py) jedno z trojího: upozornění, odkaz na výpočet, který ji hlásí
   sám, nebo důvod, proč ji hlásit nemusíme. Bez zařazení nové pole neprojde [testem](../../tests/test_omissions.py).
   Stejně lze oznámit i vynechání, které katalog popisuje slovy.
2. [Výstup](../scenare.md#co-výpočet-předpokládá) předpoklad oznámí, jen když patří k otázce uživatele a údaj může
   výsledek změnit. Nároky, úroky a zálohy za celý rok uvede jediná věta. Měsíce paušálního režimu patří k jeho ostatním
   podmínkám.
3. Rozhoduje zadání, ne hodnota. Kdo do scénáře zapíše i výchozí hodnotu, upozornění už nedostane.
4. Předpoklad nemění výsledek, [úplnost ani srovnatelnost](0013-2026-12-12-uplnost-vstupu.md) variant.

## Zamítnuté alternativy

- **Povinná pole.** Jednoduchý scénář by vyžadoval údaje, které u většiny lidí odpovídají výchozí hodnotě, a starší
  scénáře by přestaly platit.
- **Výpis všech výchozích hodnot.** Důležitý předpoklad by se ztratil mezi údaji, na kterých nezáleží.
- **Příznak v katalogu.** Podmínka, kdy na údaji záleží, závisí na sousedních polích, účelu a někdy i na výsledku.
  Katalog popisuje jen zápis.

## Dopady

Uložené [snímky](0014-2026-12-12-snimky-vypoctu.md) zůstávají beze změny, jejich porovnání s dnešním výpočtem ukáže nová
upozornění v kontrole. DPH a daň z nemovitých věcí hlásí předpoklady přímo z výpočtu.
