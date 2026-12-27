# Výpis u společníka

Eva má pracovní poměr v Dílně, kde podepsala prohlášení. Zvažuje výplatu staršího zisku.
Její soukromé [dividendy](broker/dividendy.csv), [prodej](broker/prodeje.csv) i [poplatky](broker/poplatky.csv)
patří jen jí. Pro tento příklad potvrzuje, že dny plateb a přepočty souhlasí s účtem.
Ve třetí variantě se změnila říjnová srážka i skutečně přijatá částka.

```alenka
verze 1
rok 2026

osoba eva "Eva"
    prohlaseniU = "dilna"
    investicniVypis.metodaKurzu = jednotny
    investicniVypis.zaklad = obecny
    investicniVypis.vsechnyProdeje = ano
    investicniVypis.udalosti = csv broker/dividendy.csv
    investicniVypis.udalosti = csv broker/prodeje.csv
    investicniVypis.poplatky = csv broker/poplatky.csv
    tokZVypisu = podleVypisu

firma dilna "Dílna"
    ucast.eva.podilNaZisku = 50 %
    vysledekPredMzdou = 1 800 000 Kč
    starsiZisk = 700 000 Kč
    mzda.eva = 50 000 Kč

varianta "Jen mzda a investice"
    dilna.vyplataZisku = 0 Kč

varianta "Také podíl na zisku" z "Jen mzda a investice"
    dilna.vyplataZisku = 400 000 Kč

varianta "Po opravě srážky" z "Také podíl na zisku"
    eva.investicniVypis.udalosti.rijen.srazka = 200 zdroj "Oprava v EUR"
```
