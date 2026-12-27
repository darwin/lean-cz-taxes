# Dvě výplaty po změně účasti

Podíl Mostu na kapitálu zůstává nad hranicí. V červenci se mění nárok na zisk.
Druhé rozhodnutí výslovně určuje celé koruny dolů. Nerozdělená koruna zůstane dceři.

```alenka
verze 1
rok 2026
osoba hana Hana

firma most Most
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    vysledekPredMzdou = 300 000 Kč
    vynosyZahrnuty = ne
    primeNaklady = 0 Kč
    dppo.polozky:
        - id = akce
          duvod = reprezentace
          castka = 10 000
    dppo.ztraty:
        - od = 1.1.2025
          do = 31.12.2025
          poradi = 1
          stanovena = 40 000
          pozadovano = 40 000

firma dcera Dílna
    starsiZisk = 600 000 Kč

    ucast.most:
        - platnostDo = 30.6.2026
          podilNaZisku = 80 %
          podilNaKapitalu = 80 %
          drzbaOd = 1.1.2024
          podminkyOsvobozeni = ano
        - platnostOd = 1.7.2026
          podilNaZisku:
              citatel = 1
              jmenovatel = 3
          podilNaKapitalu = 40 %
          drzbaOd = 1.1.2024
          podminkyOsvobozeni = ano

    ucast.hana:
        - platnostDo = 30.6.2026
          podilNaZisku = 20 %
        - platnostOd = 1.7.2026
          podilNaZisku:
              citatel = 2
              jmenovatel = 3

    rozhodnuti.jaro:
        zaverkaDne = 1.4.2026
        rozhodnutoDne = 1.4.2026
        platby.kveten:
            den = 4.5.2026
            castka = 100 000 Kč
    rozhodnuti.leto:
        zaverkaDne = 1.4.2026
        rozhodnutoDne = 3.7.2026
        zaokrouhleni = dolu
        platby.srpen.den = 3.8.2026

varianta Po změně účasti
    dcera.rozhodnuti.leto.platby.srpen.castka = 300 001 Kč
```
