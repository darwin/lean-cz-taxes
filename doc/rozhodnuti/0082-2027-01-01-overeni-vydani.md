# Rozhodnutí 0082 – Ověření vydání před vytvořením značky

Datum: 2027-01-01 · Stav: přijato

## Kontext

[Vývojová větev](0083-2027-01-01-vetve.md) vyžaduje příponu `-dev` a `main` už vydanou verzi. Zveřejněnou
značku `v*` chrání GitHub před přesunutím i smazáním. Při chybě zjištěné až na značce by opravené zdroje potřebovaly
nové číslo vydání.

## Rozhodnutí

Před vytvořením značky spustíme [stejné kontroly](../../.github/workflows/check.yml) na dočasné větvi
`release/vYYYY.R`. Jméno větve po odebrání `release/` určí očekávanou značku. Značka smí ukázat jen
na commit, pro který kontroly uspěly. Po jejím odeslání ověříme i skutečnou značku.

## Zamítnuté alternativy

Pouhé místní ověření nepokrývá prostředí GitHubu. Odesláním kandidáta na `dev` bychom porušili kontrolu
vývojové verze. Na `main` by se neověřený kandidát dostal k uživatelům.

## Dopady

Ověřovací větev je veřejná. [Postup vydání](../vyvoj.md#příprava-vydání) proto počítá se schválením
už před jejím odesláním. Uživatelé stahují zdroje ze značky, větev po vydání nepotřebují.
