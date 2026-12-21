# Prosincová služba s lednovou platbou

Ateliér dodal Dílně službu za 10 000 Kč bez daně. V obou účetnictvích je prosincový doklad,
platba se v první variantě uskuteční až v lednu. Evidence obou firem je zadaná zvlášť.

Obě firmy používají ID `servis`. Ve druhé variantě posuneme úhradu na prosinec u obou firem.
[Jak propojit prodej s nákupem](../../doc/dph.md#evidence-v-propojeném-plánu)

```berne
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

    dph.vyporadani.prosinec:
        obdobi = "2026-12-31"
        datum = "2027-01-25"
        odvod = 2 100 Kč

    dph.prodeje.servis:
        druh = "sluzba"
        datum = "2026-12-20"
        cena = 10 000 Kč
        sDani = false
        sazba = 21 %
        zarazeni = "Servis"
        puvod = "Prosincový servis"
        platby.uhrada:
            datum = "2027-01-05"
            castka = 12 100 Kč

firma dilna "Dílna"
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    vysledekPredMzdou = 190 000 Kč
    dph.platceOd = "2025-01-01"
    dph.vazby.servis = "atelier"
    dph.zauctovani.servis = "2026-12-22"
    dph.zahrnuto = true

    dph.nakupy.servis:
        datum = "2026-12-20"
        doruceno = "2026-12-22"
        ucel = "plny"
        sazba = 21 %
        zaklad = 10 000 Kč
        dan = 2 100 Kč
        zaplaceno = "2027-01-05"
        uplatneni.prosinec:
            obdobi = "2026-12-31"
            castka = 2 100 Kč

varianta "Úhrada v lednu"

varianta "Úhrada v prosinci" z "Úhrada v lednu"
    atelier.dph.prodeje.servis.platby.uhrada.datum = "2026-12-28"
    dilna.dph.nakupy.servis.zaplaceno = "2026-12-28"
```
