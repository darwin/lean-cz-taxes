# Stejná objednávka po registraci

V květnu přišla záloha 2 000 Kč na servis za 12 100 Kč. Dne 31. května mi bylo
oznámeno rozhodnutí o registraci. V červnu službu dokončím a přijde doplatek.
Chci vědět, co se stane, pokud zákazník trvá na původní konečné ceně.
Všechny doklady a skutečné platby v tomto příběhu jsou smyšlené.

[Stejný výpočet z CSV](dph-csv.md) načítá doklady ze čtyř tabulek. V obou zápisech stačí ve druhé
variantě změnit cenu s daní na cenu bez daně, uvést novou objednávku a upravit doplatek i odvod.

```alenka
verze 1
rok 2026

varianta Stejná konečná cena
    dph.rozhodnuti = 31.05.2026

    dph.prodeje.servis:
        druh = sluzba
        datum = 10.06.2026
        cena = 12 100 Kč
        sDani = ano
        sazba = 21 %
        zarazeni = Servis počítače
        puvod = Objednávka A

        platby.zaloha:
            datum = 20.05.2026
            castka = 2 000 Kč
            urcite = ano

        platby.doplatek:
            datum = 18.06.2026
            castka = 10 100 Kč

    dph.nakupy.dily:
        datum = 03.06.2026
        doruceno = 04.06.2026
        ucel = plny
        sazba = 21 %
        zaklad = 4 000 Kč
        dan = 840 Kč
        zaplaceno = 05.06.2026

        uplatneni.cerven:
            obdobi = 30.06.2026
            castka = 840 Kč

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
