# Převod opčního práva a vypořádání futures

Syntetický výpis z roku 2026. A1 a A2 potvrzují nákup a skutečný převod celého práva.
Odměnu z [poplatků](kontrakty/poplatky.csv) přiřazuji k nákupu. Doklady B1 až B3 potvrzují otevření
a dvě definitivní platby z futures. Konečná platba už nezahrnuje předchozí vyrovnání.
Všechny pohyby [výpisu](kontrakty/udalosti.csv) po přepočtu souhlasí s účtem. Na začátku roku
jsem žádnou pozici nedržel. Jednotné kurzy jsou příkladem.

```berne
verze 1
rok 2026
varianta "Výpis"
    zamestnani = 589000
    broker.metodaKurzu = jednotny
    broker.uplnyPocatek = ano
    broker.dalsiZbytkove.prijmy = 0
    broker.dalsiZbytkove.vydaje = 0
    broker.kontrakty = csv kontrakty/udalosti.csv
    broker.nakladyKontraktu = csv kontrakty/poplatky.csv
```

Příkaz `./berne kontrakty examples/scenare/kontrakty.md --striktni` přiřadí platby k pozicím.
Opce přidá 100 000 Kč, futures ubere 40 000 Kč. Celkem před daní přibylo 60 000 Kč.
