# Dílna se ztrátou v roce 2022

Majitel dílny uplatňuje skutečné výdaje. V roce 2022 měl náklady vyšší než tržby o 80 000 Kč.
Následující rok vydělal 50 000 Kč a zbytek ztráty si odečetl v roce 2024. Při hlavní činnosti
platí zálohy na obě pojistná a přehledy podává v dubnu. Dílna je smyšlená.

```alenka
verze 1
roky
korekce = "zadne"
rok 2020
    osvc.remeslo = 520 000
    osvc.vydaje = "skutecne"
    osvc.skutecneVydaje = 500 000
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
    pojistne.zdravotniZalohy.dosavadniZaloha = 2 352
    pojistne.duchodoveZalohy.dosavadniZaloha = 2 544

rok 2021 z 2020
    mesicPrehledu = 4
    osvc.remeslo = 520 000

rok 2022 z 2021
    mesicPrehledu = 4
    osvc.remeslo = 420 000

rok 2023 z 2022
    mesicPrehledu = 4
    osvc.remeslo = 550 000

rok 2024 z 2023
    mesicPrehledu = 4
    osvc.remeslo = 1 050 000

rok 2025 z 2024
    mesicPrehledu = 4
    osvc.remeslo = 1 100 000

rok 2026 z 2025
    mesicPrehledu = 4
    osvc.remeslo = 1 150 000

rok 2027 z 2026
    mesicPrehledu = 4
    osvc.remeslo = 1 200 000
```
