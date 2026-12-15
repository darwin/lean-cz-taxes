# ADR 0013 – Úplnost a srovnatelnost podle účelu výpočtu

Datum: 2026-12-12 · Status: accepted

## Kontext

Ve zkoušce srovnání OSVČ se po vynechání údajů o pojistném objevila zdánlivá úspora
136 860 Kč. Stejné zadání přitom mohlo stačit k zodpovězení užší otázky na samotnou daň.

## Rozhodnutí

Rozlišujeme [známou nulu, odhad a neznámou hodnotu](../doc/scenare.md#odhady-a-chybějící-údaje).
Vynechané pole se řídí [výchozími hodnotami](../doc/vstup.md#výchozí-hodnoty).
S odhadem `~` se počítá a uživatel na něj dostane upozornění. Otazník `?` výpočet
vybrané varianty zastaví. Původ a stav údaje se dědí s hodnotou a zůstávají u podkladů.

Nad platným vstupem posuzujeme [úplnost podle účelu](../doc/scenare.md#stačí-údaje-pro-moji-otázku).
Nesrovnatelné varianty ve zprávě vyčleníme z pořadí. Při `--strict` kontrola
neúplný nebo nesrovnatelný výsledek pro daný účel odmítne.

## Zamítnuté alternativy

Dosazení nuly za chybějící údaj by mohlo zvýhodnit neúplnou variantu.
Požadavek na všechna pole pro každý výpočet by blokoval i užitečné dílčí výsledky.

## Dopady

`--ready` vybírá varianty bez otazníků. K posouzení věcné úplnosti slouží
`check` s volbou `--ucel`. Ani tato kontrola nedokáže objevit zcela opomenutý příjem.

## Historie

Commit `da40224` opravil popsané pořadí variant. V `7e0f1bc` přibylo rozlišení
odhadů, zdrojů a připravených variant.
