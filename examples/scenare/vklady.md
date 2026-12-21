# Dva vkladatelé a dvě plnění v jeden den

Jako první dostane plnění Filip. Zbytek zisku pak připadne Haně. Správce doložil původ obou vkladů
a čerpání v pořadí podle statutu.

```berne
verze 1
rok 2026
osoba hana "Hana"
osoba filip "Filip"
    rodice = ["hana"]
osoba spravce "Správce"
    pouzeEvidence = true
osoba darce "Druhý vkladatel"
    pouzeEvidence = true

sverenskyFond studium "Studium"
    zakladatel = "hana"
    spravci = ["spravce"]
    obmysleni = ["hana","filip"]
    platnost.obmysleni.filip.od = "2026-02-01"
    ziskKPlneni = 120 000 Kč
    majetek.prvni.vyclenil = "hana"
    majetek.prvni.zpusob = "zaZivota"
    majetek.prvni.nabytoDne = "2023-10-03"
    majetek.prvni.zustatek = 50 000 Kč
    majetek.druhy.vyclenil = "darce"
    majetek.druhy.zpusob = "proPripadSmrti"
    majetek.druhy.nabytoDne = "2025-03-20"
    majetek.druhy.zustatek = 80 000 Kč

varianta "Zářijová plnění"
    studium.plneni.a.den = "2026-09-10"
    studium.plneni.a.poradi = 2
    studium.plneni.a.prijemce = "hana"
    studium.plneni.a.castka = 180 000 Kč
    studium.plneni.a.cerpani.prvni = 50 000 Kč
    studium.plneni.a.cerpani.druhy = 30 000 Kč
    studium.plneni.b.den = "2026-09-10"
    studium.plneni.b.poradi = 1
    studium.plneni.b.prijemce = "filip"
    studium.plneni.b.castka = 20 000 Kč
```
