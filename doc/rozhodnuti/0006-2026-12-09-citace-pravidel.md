# Rozhodnutí 0006 – Strojově ověřitelné citace podle role v modelu

Datum: 2026-12-09 · Stav: přijato

## Kontext

Citace paragrafu může dokládat výpočet, podmínku převzatou od uživatele i výjimku,
kterou model nepokrývá. Při prostém sčítání odkazů by všechny tři případy vypadaly stejně.

## Rozhodnutí

[Citace v Leanu](../../model/CzLaw/Quote.lean) přiřazuje doslovný úryvek ke konkrétním
deklaracím a rozlišuje `.rule`, `.input` a `.excluded`. Počítající deklarace
`law_rule` potřebuje oporu `.rule`. Částka ze zákona má vlastní jméno a jednoznačnou
oporu pro svou hodnotu.

[Export](../../model/ExportQuotes.lean) předá vyhodnocené citace [kontrole](../../tools/check_quotes.py).
Ta úryvky a hodnoty porovná s příslušnými uzly [uložených znění](0005-2026-12-09-zneni-predpisu.md).

## Zamítnuté alternativy

Vyhledávání přímo ve zdrojovém textu Leanu četlo i komentáře. Společný úryvek
s několika částkami navíc mohl zakrýt záměnu hodnot mezi pásmy.

## Dopady

Změní-li se ustanovení během období, citujeme každou podobu, která v období platila,
i přechodné ustanovení, které mezi nimi rozhoduje.
[Kontrola shody](../vyvoj.md#platnost-citací) ponechává
posouzení správnosti výkladu na čtenáři.

## Historie

Commit `fb139a0` nahradil čtení zdrojového kódu exportem hodnot, `4961729` rozlišil
druhy citací a `ec3eca6` zpřesnil vazbu mezi částkou a úryvkem.
