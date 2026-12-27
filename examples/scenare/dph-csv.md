# Objednávka z evidence

Stejný smyšlený servis jako v [ručním zápisu](dph.md) tentokrát načteme z CSV.
[Prodeje](dph/prodeje.csv) mají [platby](dph/platby.csv) a [nákupy](dph/nakupy.csv)
mají [uplatnění odpočtu](dph/uplatneni.csv). Odvod zapíšeme přímo do scénáře.

Druhá varianta používá stejné tabulky. Změny platí jen v ní a zdrojové soubory zůstanou beze změny.
[Jak připravit tabulky](../../doc/dph.md#doklady-z-csv)

```alenka
verze 1
rok 2026

varianta Stejná konečná cena
    dph.rozhodnuti = 31.05.2026
    dph.prodeje = csv dph/prodeje.csv
    dph.platby = csv dph/platby.csv
    dph.nakupy = csv dph/nakupy.csv
    dph.uplatneni = csv dph/uplatneni.csv

    dph.vyporadani.cerven:
        obdobi = 30.06.2026
        datum = 27.07.2026
        odvod = 1 260 Kč

varianta Stejná cena bez daně z Stejná konečná cena
    dph.prodeje.servis.sDani = ne
    dph.prodeje.servis.puvod = Objednávka B
    dph.prodeje.servis.platby.doplatek.castka = 12 641 Kč
    dph.vyporadani.cerven.odvod = 1 701 Kč
```
