# Most vyplácí podíl do fondu

Všechny firmy jsou běžné české s.r.o. Předpokládáme doložené ostatní podmínky osvobození,
včetně skutečného vlastnictví příjmu. Závěrku schvalují ve stejný den jako rozdělení zisku.
Český fond je příjemcem podílu v Mostu. V poslední variantě vyplácí Filipovi dvě plnění.

```berne
verze 1
rok 2026

osoba hana "Hana"
osoba filip "Filip"
    rodice = ["hana"]
osoba petra "Petra"
    pouzeEvidence = true

sverenskyFond studium "Studium"
    zakladatel = "hana"
    spravci = ["petra"]
    obmysleni = ["hana", "filip"] zdroj "Statut a evidence fondu"
    ziskKPlneni = 120 000 Kč zdroj "Nerozdělený zisk po zdanění z minulých let"
    majetek.vklad.vyclenil = "hana"
    majetek.vklad.zustatek = 500 000 Kč zdroj "Evidence vyčleněných peněz"

firma most "Most"
    ucast.studium.podilNaKapitalu = 100 %
    ucast.studium.podilNaZisku = 100 %
    ucast.studium.drzbaOd = "2024-01-01"
    ucast.studium.podminkyOsvobozeni = true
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

varianta "Před inkasem a po něm" z "Vyplácí také Most"
    studium.ceskyFond = true
    studium.vynosy = 150 000 Kč
    studium.naklady = 50 000 Kč
    studium.vynosyZahrnuty = false
    studium.primeNaklady = 0 Kč
    studium.plneni.pred.den = "2026-08-08"
    studium.plneni.pred.prijemce = "filip"
    studium.plneni.pred.castka = 50 000 Kč
    studium.plneni.pred.ziskPred = 120 000 Kč
    studium.plneni.po.den = "2026-10-10"
    studium.plneni.po.prijemce = "filip"
    studium.plneni.po.castka = 80 000 Kč
    studium.plneni.po.ziskPred = 70 000 Kč
```
