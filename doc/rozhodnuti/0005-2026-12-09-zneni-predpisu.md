# Rozhodnutí 0005 – Reprodukovatelný výběr znění z e-Sbírky

Datum: 2026-12-09 · Stav: přijato

## Kontext

Na stejné adrese vycházejí různé denní exporty e-Sbírky. V průběhu jednoho roku
může mít odstavec několik znění. Při opravě staršího výpočtu potřebujeme přesně
určit, se kterými texty jsme tehdy pracovali.

## Rozhodnutí

[Manifest](../../sources/manifest.json) určuje vydání, otisky archivů, účinnost znění
a očekávaný počet uzlů. Do repozitáře ukládáme [vybrané texty](../../sources/README.md)
jako JSONL pro nástroje a Markdown pro čtenáře. Pro každý předpis a období zahrnujeme
znění účinné na začátku období a všechny změny v jeho průběhu.

## Zamítnuté alternativy

Stahování při každém testu by výsledek svázalo s dostupností a aktuálním obsahem
exportu. Pouhé znění ke konci roku by vynechalo dříve účinné části.

## Dopady

Běžná kontrola ověří přiložené soubory bez sítě. [Obnova zdrojů](../vyvoj.md#zdroj-dat)
je samostatný krok. Po změně denního exportu potřebujeme pro zopakování původní
extrakce archiv odpovídajícího vydání.

## Historie

Commit `6df8747` svázal obnovu s ověřenou dávkou. Kontrola v `f2b99f5` doplnila otisky
přiložených textů a `7e4e98a` ověření úplnosti a účinnosti znění.
