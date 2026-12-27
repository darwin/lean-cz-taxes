# Nákup akcií při přiřazení vypsané prodejní opce

Syntetický investor doložil [tři plnění](kontrakty/prirazeni.csv) a připsání celé dávky na účet
17. dubna, dva dny po přiřazení. V září převedl všech sto akcií. Žádné jiné akcie v roce neprodával,
další zbytkové příjmy neměl. Jde o soukromé obchody mimo zaměstnání.

```alenka
verze 1
rok 2026
varianta "Prodej dávky"
    zamestnani = 600000
    investicniVypis.metodaKurzu = denni
    investicniVypis.uplnyPocatek = ano
    investicniVypis.vsechnyProdeje = ano
    investicniVypis.dalsiZbytkove.prijmy = 0
    investicniVypis.dalsiZbytkove.vydaje = 0
    investicniVypis.kontrakty = csv kontrakty/prirazeni.csv
```

`./alenka vyklady examples/scenare/prirazeni.md --ucel dan --striktni` porovná zdanění téže dávky.
Při ceně 190 000 Kč už ve výpočtu nezbývá samostatná prémie. Skutečné pohyby dávají v každé větvi 50 000 Kč.
