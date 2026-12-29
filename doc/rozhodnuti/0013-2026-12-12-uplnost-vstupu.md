# Rozhodnutí 0013 – Úplnost a srovnatelnost podle účelu výpočtu

Datum: 2026-12-12 · Stav: přijato

## Kontext

Ve zkoušce srovnání OSVČ se po vynechání údajů o pojistném objevila zdánlivá úspora
136 860 Kč. Stejné zadání přitom mohlo stačit k zodpovězení užší otázky na samotnou daň.

## Rozhodnutí

Rozlišujeme [známou nulu, odhad a neznámou hodnotu](../scenare.md#odhady-a-chybějící-údaje).
Vynechané pole se řídí [výchozími hodnotami](../vstup.md#výchozí-hodnoty).
S odhadem `~` se počítá a uživatel na něj dostane upozornění. Otazník `?` výpočet
vybrané varianty zastaví. Původ a stav údaje se dědí s hodnotou a zůstávají u podkladů.

Nad platným vstupem posuzujeme [úplnost podle účelu](../scenare.md#stačí-údaje-pro-moji-otázku).
Nesrovnatelné varianty ve zprávě vyčleníme z pořadí. Při `--striktni` kontrola
neúplný nebo nesrovnatelný výsledek pro daný účel odmítne.

## Zamítnuté alternativy

Dosazení nuly za chybějící údaj by mohlo zvýhodnit neúplnou variantu.
Požadavek na všechna pole pro každý výpočet by blokoval i užitečné dílčí výsledky.

## Dopady

`--pripravene` vybírá varianty bez otazníků. K posouzení věcné úplnosti slouží
`over` s volbou `--ucel`. Ani tato kontrola nedokáže objevit zcela opomenutý příjem.
Kdy lze ukázat rozdíl dvou neúplných variant, určuje [rozhodnutí 0078](0078-2026-12-29-stejna-rocni-mzda.md).

## Historie

Commit `da40224` opravil popsané pořadí variant. V `7e0f1bc` přibylo rozlišení
odhadů, zdrojů a připravených variant.
