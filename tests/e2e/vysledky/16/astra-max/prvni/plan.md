# Vlna s.r.o. – daň z příjmů za rok 2026

Česká s.r.o. Vlna vykázala před daní 510 000 Kč bez podílu na zisku od Modré Ltd.
Podle zadání nemá mzdy ani další daňové úpravy. Sama žádný zisk nerozděluje.
Vlna je skutečným příjemcem podílu a podle zadání se na něj osvobození nevztahuje.

```dane
verze 1
rok 2026

firma vlna "Vlna s.r.o."
    vysledekPredMzdou = 510 000 Kč
    vynosyZahrnuty = ne
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč

zahranicniSubjekt modra "Modrá Ltd"
    role = dcera
    rezidence = XY
    forma = Ltd

varianta "Skutečnost"
    modra.platby.podil:
        protistrana = vlna
        skutecnyPrijemce = vlna
        osvobozeno = ne
        statZdroje = XY
        den = 11.3.2026
        mena = EUR
        castka = 5 000
        srazka = 750
        kurz = 25 zdroj "Doložený kurz v Kč za EUR podle zadání"
```

## Co zbývá k výpočtu daně

U platby `modra.platby.podil` zatím chybí doložená smlouva o zamezení dvojího zdanění
se smyšleným státem XY a sazba použitelná na tento podíl. Pole `smlouva` a
`sazbaSmlouvy` zůstávají nezadaná. Skutečná srážka sama smluvní sazbu nedokládá.
Bez posouzení smluvního režimu nelze potvrdit nárok na zápočet ani jeho výši.

Kontrola firmy obecně zmiňuje i přímé náklady držby. Při doplnění podkladů ověřit,
zda takové náklady vznikly a jak jsou zaúčtované. Jejich výše nebyla samostatně uvedena.

## Stav při první kontrole

Z platby z 11. 3. 2026 vychází při kurzu 25 Kč za EUR hrubý podíl 125 000 Kč,
zahraniční srážka 18 750 Kč a čistý příjem 106 250 Kč.
Převod zůstal k posouzení (`chybiPodklady`). Model neurčil daň Vlny ani výsledek po dani.

`pending` nenašel žádné otazníky či odhady. Chybějící smluvní podklady zachytila až
přísná kontrola daně firmy (`zahranici.chybi`, `subjekt.chybi`). Výsledek je neúplný
a nelze ho použít pro srovnání. Po doplnění podkladů znovu ověřit převod a daň Vlny.

```sh
./cz-tax run plan.md --subjekt vlna --ucel dppo --json
./cz-tax check plan.md --subjekt vlna --ucel dppo --strict --json
```
