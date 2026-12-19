# Objednávka z evidence

Stejný smyšlený servis jako v [ručním zápisu](dph.md) tentokrát načteme z CSV.
[Prodeje](dph/prodeje.csv) mají [platby](dph/platby.csv) a [nákupy](dph/nakupy.csv)
mají [uplatnění odpočtu](dph/uplatneni.csv). Odvod zapíšeme přímo do scénáře.

Druhá varianta používá stejné tabulky. Změny platí jen v ní a zdrojové soubory zůstanou beze změny.
[Jak připravit tabulky](../../doc/dph.md#doklady-z-csv)

```dane
verze 1
rok 2026

varianta "Stejná konečná cena"
    dph.rozhodnuti = "2026-05-31"
    dph.prodeje = csv "dph/prodeje.csv"
    dph.platby = csv "dph/platby.csv"
    dph.nakupy = csv "dph/nakupy.csv"
    dph.uplatneni = csv "dph/uplatneni.csv"

    dph.vyporadani.cerven:
        obdobi = "2026-06-30"
        datum = "2026-07-27"
        odvod = 1 260 Kč

varianta "Stejná cena bez daně" z "Stejná konečná cena"
    dph.prodeje.servis.sDani = false
    dph.prodeje.servis.puvod = "Objednávka B"
    dph.prodeje.servis.platby.doplatek.castka = 12 641 Kč
    dph.vyporadani.cerven.odvod = 1 701 Kč
```
