# Dvě práce a pauza mezi nimi

Do dubna jsem pracovala v pekárně, od září jsem v knihkupectví. U obou jsem podepsala prohlášení a uplatňuji
slevu i dvě děti. V říjnu jsem si přivydělala 6 000 Kč na dohodu bez prohlášení. Částky jsou smyšlené.

```alenka
verze 1
rok 2026
varianta "Zúčtování v práci"
    prace.osoba = 1
    prace.vztahy = [
      {"platce":1,"vztah":1,"mesic":1,"druh":"pomer","sjednano":38000,"castka":38000,"prohlaseni":true,"slevy":true,"osobni":{"deti":[{"poradi":1},{"poradi":2}]}},
      {"platce":1,"vztah":1,"mesic":2,"druh":"pomer","sjednano":38000,"castka":38000,"prohlaseni":true,"slevy":true,"osobni":{"deti":[{"poradi":1},{"poradi":2}]}},
      {"platce":1,"vztah":1,"mesic":3,"druh":"pomer","sjednano":38000,"castka":38000,"prohlaseni":true,"slevy":true,"osobni":{"deti":[{"poradi":1},{"poradi":2}]}},
      {"platce":1,"vztah":1,"mesic":4,"druh":"pomer","sjednano":38000,"castka":38000,"prohlaseni":true,"slevy":true,"osobni":{"deti":[{"poradi":1},{"poradi":2}]}},
      {"platce":2,"vztah":1,"mesic":9,"druh":"pomer","sjednano":24000,"castka":24000,"prohlaseni":true,"slevy":true,"osobni":{"deti":[{"poradi":1},{"poradi":2}]}},
      {"platce":2,"vztah":1,"mesic":10,"druh":"pomer","sjednano":24000,"castka":24000,"prohlaseni":true,"slevy":true,"osobni":{"deti":[{"poradi":1},{"poradi":2}]}},
      {"platce":2,"vztah":1,"mesic":11,"druh":"pomer","sjednano":24000,"castka":24000,"prohlaseni":true,"slevy":true,"osobni":{"deti":[{"poradi":1},{"poradi":2}]}},
      {"platce":2,"vztah":1,"mesic":12,"druh":"pomer","sjednano":24000,"castka":24000,"prohlaseni":true,"slevy":true,"osobni":{"deti":[{"poradi":1},{"poradi":2}]}},
      {"platce":3,"vztah":1,"mesic":10,"druh":"dpp","castka":6000,"prohlaseni":false}]
    osobni.deti = [{"poradi":1},{"poradi":2}]
    rocniZuctovani.zadost = ano
    tok.prijato = 254 000 Kč
    tok.zaplaceno = 0 Kč

varianta "Bez žádosti" z "Zúčtování v práci"
    rocniZuctovani.zadost = ne

varianta "Přiznání místo zúčtování" z "Zúčtování v práci"
    rocniZuctovani.priznani = misto
```
