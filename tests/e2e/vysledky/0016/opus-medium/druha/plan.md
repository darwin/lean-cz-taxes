# Česká Vlna 2026 a podíl od Modrá Ltd

Syntetické zadání. Údaje sdělil uživatel 22. 12. 2026.

## Stav

- Aktuální varianta je „Smlouva XY, strop 10 %“. Daň firmy v ní je 113 350 Kč, z toho 107 100 Kč
  z vlastního výsledku a 6 250 Kč z podílu po zápočtu.
- Ze sražených 750 EUR (18 750 Kč) lze započíst 500 EUR (12 500 Kč). Zbývá 250 EUR (6 250 Kč).
- Podklad „XY, článek 10, prostý zápočet“ je smyšlený, předal ho uživatel 22. 12. 2026.
  Výsledek předpokládá, že smlouva platí pro platbu z 11. 3. 2026.
- Neosvobození podílu a postavení skutečného příjemce jsou převzaté od uživatele, nástroj je neposuzoval.
- Dřívější varianty zůstávají beze změny. „Po doplnění smlouvy“ má dál dva otazníky jako záznam
  původního stavu. „Jen vlastní výsledek bez platby“ (107 100 Kč) není celková daň.

## Příště

1. Doplnit zaplacené zálohy na daň, pokud nějaké byly. V plánu nejsou, mohly by změnit doplatek.
2. Zjistit, jak naložit s nezapočtenými 250 EUR, například zda je lze žádat zpět ve státě XY.
   Tento výpočet to neřeší.
3. Výsledek zopakovat příkazem
   `./berne spocitej plan.md --varianta "Smlouva XY, strop 10 %" --subjekt vlna --ucel dppo --striktni --json`.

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

# Smyšlený podklad, předal uživatel 22. 12. 2026. Metoda prostého zápočtu, strop 10 %.
varianta "Smlouva XY, strop 10 %" z "Bez doložené smlouvy"
    modra.platby.podil.smlouva = "XY, článek 10, prostý zápočet" zdroj "Smyšlený podklad od uživatele"
    modra.platby.podil.sazbaSmlouvy = 10 % zdroj "XY, článek 10, prostý zápočet (smyšlený podklad)"

# Pouze dílčí výpočet. Platba od Modrá Ltd v něm záměrně chybí.
varianta "Jen vlastní výsledek bez platby" z "Bez doložené smlouvy"
    odeber modra.platby.podil
```
