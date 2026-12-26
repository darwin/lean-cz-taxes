# Dvě mzdy, dvě firmy a jedna živnost

Jan má prohlášení v Ateliéru. Zahraniční příjem zapíná až v průzkumu.
Obě firmy rozdělují starší zisk. Živnost je celoroční vedlejší činnost bez zdravotního minima.

```berne
verze 1
rok 2026

osoba jan "Jan"
    prohlaseniU = "atelier"
    zahranicniDividenda.stat = "Modelový stát"
    zahranicniDividenda.prijem = 100 000 Kč
    zahranicniDividenda.dan = 10 000 Kč
    zahranicniDividenda.sazbaSmlouvy = 15
    zahranicniDividenda.zahrnout = ne

firma atelier "Ateliér"
    ucast.jan.podilNaZisku = 30 %
    vysledekPredMzdou = 2 400 000 Kč
    starsiZisk = 1 000 000 Kč

firma dilna "Dílna"
    ucast.jan.podilNaZisku = 50 %
    vysledekPredMzdou = 1 400 000 Kč
    starsiZisk = 600 000 Kč

varianta "Současný stav"
    atelier.mzda.jan = 60 000 Kč
    dilna.mzda.jan = 30 000 Kč
    atelier.vyplataZisku = 0 Kč
    dilna.vyplataZisku = 0 Kč

varianta "Vyplácí Ateliér" z "Současný stav"
    atelier.vyplataZisku = 500 000 Kč

varianta "Vyplácí Dílna" z "Současný stav"
    dilna.vyplataZisku = 300 000 Kč

varianta "Vyšší mzda od července" z "Současný stav"
    atelier.mzda.jan[mesic = 7..12] += 30 000 Kč

varianta "Vyšší mzda i podíl" z "Vyšší mzda od července"
    dilna.vyplataZisku = 300 000 Kč

varianta "Navíc živnost, výdajový paušál" z "Současný stav"
    jan.osvc.zivnost = 1 500 000 Kč
    jan.osvc.vydaje = "pausal"
    jan.osvc.skutecneVydaje = 1 000 000 Kč
    jan.pojistne.zdravotniMinimumMesicu = 0
    jan.pojistne.duchodoveVedlejsiMesicu = 12
    jan.dalsiTok.prijato = 1 500 000 Kč
    jan.dalsiTok.zaplaceno = 1 000 000 Kč

varianta "Navíc živnost, skutečné výdaje" z "Navíc živnost, výdajový paušál"
    jan.osvc.vydaje = "skutecne"

prozkoumej "Výplaty" z "Současný stav"
    atelier.mzda.jan = [60000, [60000, 90000], 90000, 120000]
    dilna.mzda.jan = [30000, 0, [30000, 50000], 50000]
    atelier.vyplataZisku = [0, 500000, 1000000]
    dilna.vyplataZisku = [0, 300000, 600000]
    jan.zahranicniDividenda.zahrnout = [ne, ano]
    seskupitPodle = ["jan.zahranicniDividenda.zahrnout"]
    subjekt = "jan"
    cil = "nejvyssiCistyPrijem"
```
