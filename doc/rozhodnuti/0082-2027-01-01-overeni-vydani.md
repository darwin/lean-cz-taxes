# Rozhodnutí 0082 – Ověření vydání před vytvořením značky

Datum: 2027-01-01 · Stav: přijato

## Kontext

Na `main` vyžadujeme [vývojovou verzi](0074-2026-12-27-cislo-vydani.md). Zveřejněnou značku `v*`
chrání GitHub před přesunutím i smazáním. Při chybě zjištěné až na značce by opravené zdroje potřebovaly
nové číslo vydání.

## Rozhodnutí

Před vytvořením značky spustíme [stejné kontroly](../../.github/workflows/check.yml) na dočasné větvi
`release/vYYYY.R`. Jméno větve po odebrání `release/` určí očekávanou značku. Značka smí ukázat jen
na commit, pro který kontroly uspěly. Po jejím odeslání ověříme i skutečnou značku.

## Zamítnuté alternativy

Pouhé místní ověření nepokrývá prostředí GitHubu. Při odeslání stabilní verze nejdřív na `main`
bychom museli uvolnit kontrolu vývojové verze.

## Dopady

Ověřovací větev je veřejná. [Postup vydání](../vyvoj.md#příprava-vydání) proto počítá se schválením
už před jejím odesláním. Uživatelé stahují zdroje ze značky, větev po vydání nepotřebují.
