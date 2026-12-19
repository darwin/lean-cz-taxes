# Dvě výplaty po změně účasti

Podíl Mostu na kapitálu zůstává nad hranicí. V červenci se mění nárok na zisk.
Druhé rozhodnutí výslovně určuje celé koruny dolů. Nerozdělená koruna zůstane dceři.

```dane
verze 1
rok 2026
osoba hana "Hana"

firma most "Most"
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    vysledekPredMzdou = 300 000 Kč
    vynosyZahrnuty = false
    primeNaklady = 0 Kč
    dppo.polozky = [{"id":"akce","duvod":"reprezentace","castka":10000}]
    dppo.ztraty = [{"od":"2025-01-01","do":"2025-12-31","poradi":1,"stanovena":40000,"pozadovano":40000}]

firma dcera "Dílna"
    starsiZisk = 600 000 Kč
    ucast.most = [{"platnostDo":"2026-06-30","podilNaZisku":80,"podilNaKapitalu":80,"drzbaOd":"2024-01-01","podminkyOsvobozeni":true},{"platnostOd":"2026-07-01","podilNaZisku":{"citatel":1,"jmenovatel":3},"podilNaKapitalu":40,"drzbaOd":"2024-01-01","podminkyOsvobozeni":true}]
    ucast.hana = [{"platnostDo":"2026-06-30","podilNaZisku":20},{"platnostOd":"2026-07-01","podilNaZisku":{"citatel":2,"jmenovatel":3}}]
    rozhodnuti.jaro.zaverkaDne = "2026-04-01"
    rozhodnuti.jaro.rozhodnutoDne = "2026-04-01"
    rozhodnuti.jaro.platby.kveten.den = "2026-05-04"
    rozhodnuti.jaro.platby.kveten.castka = 100 000 Kč
    rozhodnuti.leto.zaverkaDne = "2026-04-01"
    rozhodnuti.leto.rozhodnutoDne = "2026-07-03"
    rozhodnuti.leto.zaokrouhleni = "dolu"
    rozhodnuti.leto.platby.srpen.den = "2026-08-03"

varianta "Po změně účasti"
    dcera.rozhodnuti.leto.platby.srpen.castka = 300 001 Kč
```
