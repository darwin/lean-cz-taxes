# Stejná objednávka po registraci

V květnu přišla záloha 2 000 Kč na servis za 12 100 Kč. Dne 31. května mi bylo
oznámeno rozhodnutí o registraci. V červnu službu dokončím a přijde doplatek.
Chci vědět, co se stane, pokud zákazník trvá na původní konečné ceně.
Všechny doklady a skutečné platby v tomto příběhu jsou smyšlené.

```dane
verze 1
rok 2026
varianta "Stejná konečná cena"
    dph.rozhodnuti = "2026-05-31"
    dph.prodeje = [{"id":"servis","druh":"sluzba","datum":"2026-06-10","cena":12100,"sDani":true,"sazba":21,"zarazeni":"Servis počítače","puvod":"Objednávka A","platby":[{"datum":"2026-05-20","castka":2000,"urcite":true},{"datum":"2026-06-18","castka":10100}]}]
    dph.nakupy = [{"id":"dily","datum":"2026-06-03","doruceno":"2026-06-04","ucel":"plny","sazba":21,"zaklad":4000,"dan":840,"zaplaceno":"2026-06-05","uplatneni":[{"obdobi":"2026-06-30","castka":840}]}]
    dph.vyporadani = [{"obdobi":"2026-06-30","datum":"2026-07-27","odvod":1260}]

varianta "Stejná cena bez daně" z "Stejná konečná cena"
    dph.prodeje = [{"id":"servis","druh":"sluzba","datum":"2026-06-10","cena":12100,"sDani":false,"sazba":21,"zarazeni":"Servis počítače","puvod":"Objednávka B","platby":[{"datum":"2026-05-20","castka":2000,"urcite":true},{"datum":"2026-06-18","castka":12641}]}]
    dph.vyporadani = [{"obdobi":"2026-06-30","datum":"2026-07-27","odvod":1701}]
```
