# Koupená garáž a prodaná chata

Na podzim 2026 jsem koupil garáž ve stejném městě, kde mám byt, a prodal chatu v jiném kraji.
Na začátku roku 2027 potřebuji vědět, co kterému úřadu podat a kdy zaplatit.
Jak se to změní, když katastr zapíše garáž až v březnu? Všechny údaje v tomto příběhu jsou smyšlené.

```alenka
verze 1
rok 2027

varianta Zapsáno v prosinci
    nemovitosti.uzemi.mesto:
        kraj = Jihomoravský
        koeficientObce = 4,5
        mistniKoeficient = 1,5

    nemovitosti.uzemi.udoli:
        kraj = Vysočina

    nemovitosti.jednotky.byt:
        uzemi = mesto
        druh = byt
        podlahovaPlocha = 74
        podilNaPozemku = ano

    nemovitosti.jednotky.garaz:
        uzemi = mesto
        druh = garaz
        podlahovaPlocha = 19
        podilNaPozemku = ano
        zmena = nabyti

    nemovitosti.prodane.chata.uzemi = udoli

varianta Zapsáno v březnu z Zapsáno v prosinci
    nemovitosti.jednotky.garaz.zapsano = 15.03.2027
```
