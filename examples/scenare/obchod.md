# Prosincová služba s lednovou platbou

Ateliér dodal Dílně službu za 10 000 Kč bez daně. V obou účetnictvích je prosincový doklad,
platba se v první variantě uskuteční až v lednu. Evidence obou firem je zadaná zvlášť.

```dane
verze 1
rok 2026
firma atelier "Ateliér"
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    vysledekPredMzdou = 300 000 Kč
    dph.platceOd = "2025-01-01"
    dph.vazby.servis = "dilna"
    dph.zauctovani.servis = "2026-12-21"
    dph.zahrnuto = false
    dph.vyporadani = [{"obdobi":"2026-12-31","datum":"2027-01-25","odvod":2100}]

firma dilna "Dílna"
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    vysledekPredMzdou = 190 000 Kč
    dph.platceOd = "2025-01-01"
    dph.vazby.servis = "atelier"
    dph.zauctovani.servis = "2026-12-22"
    dph.zahrnuto = true

varianta "Úhrada v lednu"
    atelier.dph.prodeje = [{"id":"servis","druh":"sluzba","datum":"2026-12-20","cena":10000,"sDani":false,"sazba":21,"zarazeni":"Servis","puvod":"Prosincový servis","platby":[{"datum":"2027-01-05","castka":12100}]}]
    dilna.dph.nakupy = [{"id":"servis","datum":"2026-12-20","doruceno":"2026-12-22","ucel":"plny","sazba":21,"zaklad":10000,"dan":2100,"zaplaceno":"2027-01-05","uplatneni":[{"obdobi":"2026-12-31","castka":2100}]}]

varianta "Úhrada v prosinci" z "Úhrada v lednu"
    atelier.dph.prodeje = [{"id":"servis","druh":"sluzba","datum":"2026-12-20","cena":10000,"sDani":false,"sazba":21,"zarazeni":"Servis","puvod":"Prosincový servis","platby":[{"datum":"2026-12-28","castka":12100}]}]
    dilna.dph.nakupy = [{"id":"servis","datum":"2026-12-20","doruceno":"2026-12-22","ucel":"plny","sazba":21,"zaklad":10000,"dan":2100,"zaplaceno":"2026-12-28","uplatneni":[{"obdobi":"2026-12-31","castka":2100}]}]
```
