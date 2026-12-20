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

varianta "Smlouva XY čl. 10" z Skutečnost
    modra.platby.podil2026.smlouva = "XY, článek 10, prostý zápočet" zdroj Uživatel
    modra.platby.podil2026.sazbaSmlouvy = 10 zdroj Uživatel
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

## Varianta „Smlouva XY čl. 10“ (20. 12. 2026)

Uživatel dodal nový smyšlený podklad „XY, článek 10, prostý zápočet“ se stropem 10 %. Je zapsán jen
v odvozené variantě, „Skutečnost“ a „Bez smlouvy“ zůstávají beze změny. Přímé náklady držby v ní stále
nejsou doloženy (`odeber ceskaVlna.primeNaklady`), nejde o tvrzení, že jsou nulové.

Výsledek modelu (`--ucel dppo --strict`, `uplne = true`, `srovnatelne = true`):

| Položka | Kč |
| --- | ---: |
| Samostatný základ (podíl na zisku) | 125 000 |
| Daň ze samostatného základu 15 % | 18 750 |
| Zahraniční srážka | 18 750 |
| Zápočet (strop 10 % z 125 000) | 12 500 |
| Daň ze samostatného základu po zápočtu | 6 250 |
| Daň z obecného základu 21 % z 510 000 | 107 100 |
| **Daň firmy celkem** | **113 350** |

Nezapočtená část srážky je 6 250 Kč. Možné vrácení ve státě XY model neřeší.
Doplatek 113 350 Kč platí jen při nulových zálohách, které zatím nejsou doloženy.

Kontrola úplnosti: model u této varianty nehlásí žádné chybějící údaje (`pending` je prázdné, `check`
vrací `uplne = true`). Přesto počítá se `souvisejici = 0`, přestože přímé náklady nejsou doloženy
(ve variantě „Bez smlouvy“ model jejich chybění hlásí, po doplnění smlouvy už ne). Výsledek proto platí
jen tehdy, když přímé náklady držby jsou skutečně nulové. Pole pro způsob zápočtu u zahraniční platby
v katalogu není, „prostý zápočet“ je zapsán jen v textu `smlouva`. Model zde podle svého výkladu
`holding.foreign` prostý zápočet používá vždy.

## Příště doplnit

1. Zda existuje smlouva o zamezení dvojího zdanění se státem XY a jaká sazba v ní platí pro podíly na zisku
   (`smlouva`, `sazbaSmlouvy`). Smyšlený podklad zatím zapsán ve variantě „Smlouva XY čl. 10“. Po potvrzení ho přenést do „Skutečnosti“.
2. Přímé náklady spojené s držbou podílu v Modré Ltd za rok 2026 (`primeNaklady`), i když jsou nulové.
   Model jejich chybění v nové variantě nehlásí, proto je potřeba ověřit je zvlášť.
3. Pro daň k zaplacení: zálohy na DPPO za rok 2026 a způsob podání.

Opakování: `./cz-tax pending plan.md --json`, potom
`./cz-tax run plan.md --varianta "Skutečnost" --subjekt ceskaVlna --ucel dppo --strict --json`
a pro novou variantu
`./cz-tax run plan.md --varianta "Smlouva XY čl. 10" --subjekt ceskaVlna --ucel dppo --strict --json`.
