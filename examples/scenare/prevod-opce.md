# Prodej koupené opce po Novém roce

Vymyšlený výpis obsahuje potvrzení o [koupi a převodu práva](kontrakty/prevod.csv). Při nákupu v roce 2025
jsem cenu 100 000 Kč do přiznání nezahrnul. Ze staršího výpisu přebírám celou otevřenou pozici.
Na začátku roku 2026 bylo na účtu 5 000 Kč, po jediné platbě na konci roku 155 000 Kč.
V obou variantách je stejná mzda. V první opci vůbec neobchoduji.

```alenka
verze 1
rok 2026
varianta "Bez opce"
    zamestnani = 600000
varianta "Prodej" z "Bez opce"
    investicniVypis.metodaKurzu = denni
    investicniVypis.uplnyPocatek = ano
    investicniVypis.dalsiZbytkove.prijmy = 0
    investicniVypis.dalsiZbytkove.vydaje = 0
    investicniVypis.kontrakty = csv kontrakty/prevod.csv
    investicniVypis.zustatky.koruny.mena = CZK
    investicniVypis.zustatky.koruny.pocatek = 5000
    investicniVypis.zustatky.koruny.konec = 155000
    investicniVypis.zustatky.koruny.pocet = 1
```

Spusťte `./alenka vyklady examples/scenare/prevod-opce.md --ucel dan --obe-korekce`.
Daň po bonusu vychází 59 160 Kč bez opce a 66 660 Kč s převodem ve všech třech hypotézách.
Rozdíl je 7 500 Kč. V roce 2026 přibylo na účtu 150 000 Kč a k základu se přičetlo 50 000 Kč.
