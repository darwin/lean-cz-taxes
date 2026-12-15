# ADR 0002 – Soukromé podklady mimo veřejný projekt

Datum: 2026-12-09 · Status: accepted

## Kontext

Pro kontrolu výpočtu potřebujeme opakovatelné vstupy. I bez jména mohou částky,
poznámky, jména souborů nebo přílohy pracovního přiznání prozradit, komu patří.

## Rozhodnutí

Do repozitáře patří pouze syntetické scénáře včetně prózy a vložených podkladů.
[Soukromé soubory](../doc/podklady.md) spravuje uživatel mimo projekt a místním nástrojům
je předává cestou. Stejnou hranici dodržujeme u výsledků, snímků, pracovního XML,
popisů chyb a zpráv commitů.

## Zamítnuté alternativy

Ignorovaný adresář uvnitř projektu by zůstal součástí pracovního prostoru. Odstranění
jména ze skutečného případu by ponechalo kombinaci údajů, podle které ho lze poznat.

## Dopady

Pro regresní test sestavíme umělý případ se stejnou vlastností. Při předání práce
[agentovi](../doc/s-agentem.md#první-návštěva) záleží i na tom, ke kterým údajům
má přístup jeho poskytovatel. Místní běh výpočtu tuto otázku sám neřeší.

## Historie

Pravidlo pro osobní data platilo už v `2e4785a`. Příkaz pro založení vlastního scénáře
v `79828ee` převzal ze snímků zápis do nového souboru bez přepsání existujícího cíle.
