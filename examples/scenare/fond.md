# Kdo dostane první plnění?

Obě plnění jsou v souladu se statutem. Vyčleněný majetek tvoří jediný doložený peněžní vklad za života.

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

varianta "Nejdřív Hana"
    studium.plneni.zari.den = "2026-09-10"
    studium.plneni.zari.prijemce = "hana"
    studium.plneni.zari.castka = 100 000 Kč
    studium.plneni.listopad.den = "2026-11-10"
    studium.plneni.listopad.prijemce = "filip"
    studium.plneni.listopad.castka = 100 000 Kč

varianta "Nejdřív Filip" z "Nejdřív Hana"
    studium.plneni.zari.prijemce = "filip"
    studium.plneni.listopad.prijemce = "hana"
```
