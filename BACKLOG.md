# Backlog

V oddílu **Připraveno** jsou úkoly seřazené od nejvyšší priority. U každé položky v oddílu **Sledovat** je uvedeno, na co čeká.

## Připraveno

1. [Strojově čitelný doklad k výpočtu](backlog/backlog_doklad_vypoctu.md)
1. [Víc let v jednom modelu, každý se svými citacemi](backlog/backlog_vicelete_obdobi.md)
1. [Na kterých vstupech výsledek visí](backlog/backlog_citlivost_na_vstupy.md)
1. [S.r.o. a otázka „mzda, nebo dividenda“](backlog/backlog_sro_dividenda_mzda.md)
1. [Hledání hranic mimo Lean, důkaz v Leanu](backlog/backlog_hranice_vyhodnosti.md)
1. [Avízo o novele, která mění výsledek scénáře](backlog/backlog_avizo_novel.md)

## Sledovat

- [Řádky elektronických formulářů přímo za rok 2026](backlog/backlog_formulare_2026.md) — každý formulář ověřit, jakmile ho EPO nebo ČSSZ zpřístupní pro rok 2026.

## Správa položek

Každá položka má stálé ID `backlog_<slug>`. Soubor `backlog/<id>.md` popisuje výchozí stav, rozsah, způsob ověření a zdroje.

Po dokončení odstraň odkaz i soubor v jednom commitu. Každé ID přiděl jen jednou. Historii položky dohledáš příkazem `git log -S '<id>' -- BACKLOG.md`.
