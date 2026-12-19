# Stejná objednávka po registraci

V květnu přišla záloha 2 000 Kč na servis za 12 100 Kč. Dne 31. května mi bylo
oznámeno rozhodnutí o registraci. V červnu službu dokončím a přijde doplatek.
Chci vědět, co se stane, pokud zákazník trvá na původní konečné ceně.
Všechny doklady a skutečné platby v tomto příběhu jsou smyšlené.

[Stejný výpočet z CSV](dph-csv.md) načítá doklady ze čtyř tabulek. V obou zápisech stačí ve druhé
variantě změnit cenu s daní na cenu bez daně, uvést novou objednávku a upravit doplatek i odvod.

```dane
verze 1
rok 2026

varianta "Stejná konečná cena"
    dph.rozhodnuti = "2026-05-31"

    dph.prodeje.servis:
        druh = "sluzba"
        datum = "2026-06-10"
        cena = 12 100 Kč
        sDani = true
        sazba = 21 %
        zarazeni = "Servis počítače"
        puvod = "Objednávka A"

        platby.zaloha:
            datum = "2026-05-20"
            castka = 2 000 Kč
            urcite = true

        platby.doplatek:
            datum = "2026-06-18"
            castka = 10 100 Kč

    dph.nakupy.dily:
        datum = "2026-06-03"
        doruceno = "2026-06-04"
        ucel = "plny"
        sazba = 21 %
        zaklad = 4 000 Kč
        dan = 840 Kč
        zaplaceno = "2026-06-05"

        uplatneni.cerven:
            obdobi = "2026-06-30"
            castka = 840 Kč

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
