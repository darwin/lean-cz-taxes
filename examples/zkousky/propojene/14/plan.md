# Co dostane Dana a co zůstane uvnitř skupiny v roce 2026?

Dana vlastní Korunu a Koruna vlastní List. Obě společnosti jsou české s.r.o.
Koruna drží svůj podíl v Listu nepřetržitě a má doložené ostatní podmínky osvobození
včetně toho, že příjem přijímá ve svůj prospěch. Sledujeme jen převody a srážky.

```dane
verze 1
rok 2026

osoba dana "Dana"

firma koruna "Koruna"
    ucast.dana.podilNaKapitalu = 100 %
    ucast.dana.podilNaZisku = 100 %
    starsiZisk = 240 000 Kč

firma list "List"
    ucast.koruna.podilNaKapitalu = 100 %
    ucast.koruna.podilNaZisku = 100 %
    ucast.koruna.drzbaOd = 1.2.2023
    ucast.koruna.podminkyOsvobozeni = ano
    starsiZisk = 500 000 Kč

varianta "Vyplácí jen List"
    list.zaverkaDne = 1.6.2026
    list.rozhodnutoDne = 1.6.2026
    list.vyplacenoDne = 18.6.2026
    list.vyplataZisku = 360 000 Kč
    koruna.vyplataZisku = 0 Kč
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej možnost, že Koruna schválí závěrku i rozdělení 180 000 Kč z vlastního staršího zisku dne 3. 9. 2026 a
vyplatí je 10. 9. Daně. Ukaž čistou platbu Daně, srážku a změnu peněz v Koruně. Nezapočítej vnitřní převod
dvakrát.

```dane
varianta "V září vyplácí také Koruna" z "Vyplácí jen List"
    koruna.zaverkaDne = 3.9.2026
    koruna.rozhodnutoDne = 3.9.2026
    koruna.vyplacenoDne = 10.9.2026
    koruna.vyplataZisku = 180 000 Kč
```
