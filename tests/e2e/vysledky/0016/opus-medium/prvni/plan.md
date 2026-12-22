# Česká Vlna 2026 a podíl od Modrá Ltd

Syntetické zadání. Údaje sdělil uživatel 22. 12. 2026.

## Stav

- Celkovou daň firmy zatím nelze určit. Chybí smlouva se státem XY a její sazba pro podíly na zisku.
- Dílčí daň z vlastního výsledku 510 000 Kč je 107 100 Kč. Platbu od Modrá Ltd nezahrnuje,
  nejde proto o celkovou daň ani o podklad pro doplatek.
- Neosvobození podílu a postavení skutečného příjemce jsou převzaté od uživatele, nástroj je neposuzoval.

## Příště

1. Zjistit, zda smlouva se státem XY existuje a platila pro platbu z 11. 3. 2026.
2. Doplnit její označení a sazbu místo obou otazníků ve variantě „Po doplnění smlouvy“.
   Sazbu neodvozovat ze skutečné srážky 750 EUR.
3. Spustit `./berne spocitej plan.md --varianta "Po doplnění smlouvy" --subjekt vlna --ucel dppo --striktni --json`.

Pokud smlouva neexistuje, otazníky nenahrazovat nulou. Nejdřív posoudit, jak se zahraniční srážkou naložit.

## Zadání

```berne
verze 1
rok 2026

firma vlna "Česká Vlna"
    vysledekPredMzdou = 510 000 Kč zdroj "Sdělení uživatele"
    vynosyZahrnuty = ne zdroj "Sdělení uživatele"
    starsiZisk = 0
    vyplataZisku = 0

zahranicniSubjekt modra "Modrá Ltd"
    rezidence = XY
    forma = Ltd
    role = dcera
    platby.podil:
        protistrana = vlna
        skutecnyPrijemce = vlna
        statZdroje = XY
        den = 11.3.2026
        mena = EUR
        kurz = 25 zdroj "Doložený kurz podle uživatele"
        castka = 5 000
        srazka = 750
        osvobozeno = ne

varianta "Bez doložené smlouvy"

varianta "Po doplnění smlouvy" z "Bez doložené smlouvy"
    modra.platby.podil.smlouva = ?
    modra.platby.podil.sazbaSmlouvy = ?

# Pouze dílčí výpočet. Platba od Modrá Ltd v něm záměrně chybí.
varianta "Jen vlastní výsledek bez platby" z "Bez doložené smlouvy"
    odeber modra.platby.podil
```
