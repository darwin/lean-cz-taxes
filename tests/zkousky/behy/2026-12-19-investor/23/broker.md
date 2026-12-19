# Podklad k osobním investicím za rok 2026

Jde o oba potvrzené příjmy z fondu bez výdajů a všechny prodeje akcií za rok.
Jednotné kurzy podle roku platby odpovídají pohybům na osobním účtu.
V první variantě ještě nebyly opce posouzené a zůstaly stranou. Žádný uvedený obchod s nimi nesouvisí.

```dane
verze 1
rok 2026

varianta "Podklad"
    broker.metodaKurzu = jednotny
    broker.zaklad = obecny
    broker.vsechnyProdeje = ano
    broker.udalosti = csv vypis.csv
    broker.poplatky = csv poplatky.csv
```

## Opravený podklad

Broker opravil srážku z říjnové dividendy. Rozdíl přišel na účet už v říjnu.
Soukromé opce za rok 2026 jsou po posouzení osvobození jeden samostatný druh v § 10.
Potvrzené příjmy i přiřazené výdaje odpovídají skutečným pohybům na účtu v témže roce.

```dane
varianta "Oprava a opce" z "Podklad"
    broker.udalosti.rijen.srazka = 100 zdroj "Broker, opravená srážka v EUR"
    ostatni.derivaty.prijmy = 120 000 Kč zdroj "Potvrzené zdanitelné příjmy z opcí 2026"
    ostatni.derivaty.vydaje = 80 000 Kč zdroj "Potvrzené přiřazené výdaje opcí 2026"
```
