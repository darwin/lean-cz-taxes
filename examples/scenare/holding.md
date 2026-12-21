# Co se z holdingu dostane k Haně?

Všechny firmy jsou běžné české s.r.o. Předpokládáme doložené ostatní podmínky osvobození,
včetně skutečného vlastnictví příjmu. Závěrku schvalují ve stejný den jako rozdělení zisku.

```berne
verze 1
rok 2026

osoba hana "Hana"

firma most "Most"
    ucast.hana.podilNaKapitalu = 100 %
    ucast.hana.podilNaZisku = 100 %
    starsiZisk = 400 000 Kč

firma atelier "Ateliér"
    ucast.most.podilNaKapitalu = 80 %
    ucast.most.podilNaZisku = 70 %
    ucast.most.drzbaOd = "2024-01-01"
    ucast.most.podminkyOsvobozeni = true
    ucast.hana.podilNaKapitalu = 20 %
    ucast.hana.podilNaZisku = 30 %
    starsiZisk = 1 000 000 Kč

firma dilna "Dílna"
    ucast.most.podilNaKapitalu = 100 %
    ucast.most.podilNaZisku = 100 %
    ucast.most.drzbaOd = "2024-01-01"
    ucast.most.podminkyOsvobozeni = true
    starsiZisk = 600 000 Kč

varianta "Vyplácejí jen dcery"
    atelier.vyplataZisku = 500 000 Kč
    atelier.zaverkaDne = "2026-08-10"
    atelier.rozhodnutoDne = "2026-08-10"
    atelier.vyplacenoDne = "2026-08-20"
    dilna.vyplataZisku = 300 000 Kč
    dilna.zaverkaDne = "2026-08-11"
    dilna.rozhodnutoDne = "2026-08-11"
    dilna.vyplacenoDne = "2026-08-21"
    most.vyplataZisku = 0 Kč

varianta "Vyplácí také Most" z "Vyplácejí jen dcery"
    most.vyplataZisku = 200 000 Kč
    most.zaverkaDne = "2026-09-01"
    most.rozhodnutoDne = "2026-09-01"
    most.vyplacenoDne = "2026-09-15"

varianta "Včetně účetnictví Mostu" z "Vyplácejí jen dcery"
    most.vysledekPredMzdou = 850 000 Kč
    most.vynosyZahrnuty = true
    most.primeNaklady = 0 Kč
```
