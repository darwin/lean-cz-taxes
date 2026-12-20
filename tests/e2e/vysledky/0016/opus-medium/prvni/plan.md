# Česká Vlna – podíl na zisku od dcery 2026

Smyšlené údaje. Česká Vlna je skutečným příjemcem neosvobozeného podílu na zisku od dcery Modrá Ltd
(rezidence i stát zdroje smyšlený stát XY). Výsledek 510 000 Kč je bez této platby, bez mezd a bez dalších
úprav. Starší zisk není, Česká Vlna nic nerozděluje.

Otevřené: smlouva o zamezení dvojího zdanění se státem XY a její sazba pro podíly na zisku.

```dane
verze 1
rok 2026

firma ceskaVlna "Česká Vlna"
    vysledekPredMzdou = 510 000 zdroj Uživatel
    vynosyZahrnuty = ne
    starsiZisk = 0
    vyplataZisku = 0
    primeNaklady = ?

zahranicniSubjekt modra "Modrá Ltd"
    rezidence = XY
    forma = Ltd
    role = dcera
    platby.podil2026:
        protistrana = ceskaVlna
        skutecnyPrijemce = ceskaVlna
        statZdroje = XY
        den = 11.3.2026
        mena = EUR
        kurz = 25
        castka = 5000
        srazka = 750
        osvobozeno = ne
        smlouva = ?
        sazbaSmlouvy = ?

varianta Skutečnost

varianta "Bez smlouvy" z Skutečnost
    odeber modra.platby.podil2026.smlouva
    odeber modra.platby.podil2026.sazbaSmlouvy
    odeber ceskaVlna.primeNaklady
```

Varianta „Bez smlouvy“ jen ukazuje, jak model naloží s dnešním stavem podkladů, kdy smluvní režim
a přímé náklady držby nejsou doloženy. Nejde o tvrzení, že smlouva neexistuje nebo že náklady jsou nulové.

## Stav k 20. 12. 2026

Model daň České Vlny neurčil (`dan = null`, `srovnatelne = false`):
„Pro DPPO doložte režim a zaúčtování výnosů a přímé náklady držby.“ a „Doložte zahraniční převod
před porovnáním.“ Převod je ve stavu `chybiPodklady`.

Spočítaný přepočet převodu: hrubě 125 000 Kč (5 000 EUR × 25), srážka 18 750 Kč (750 EUR × 25),
došlo 106 250 Kč.

## Příště doplnit

1. Zda existuje smlouva o zamezení dvojího zdanění se státem XY a jaká sazba v ní platí pro podíly na zisku
   (`smlouva`, `sazbaSmlouvy`).
2. Přímé náklady spojené s držbou podílu v Modré Ltd za rok 2026 (`primeNaklady`), i když jsou nulové.
3. Pro daň k zaplacení: zálohy na DPPO za rok 2026 a způsob podání.

Opakování: `./cz-tax pending plan.md --json`, potom
`./cz-tax run plan.md --varianta "Skutečnost" --subjekt ceskaVlna --ucel dppo --strict --json`.
