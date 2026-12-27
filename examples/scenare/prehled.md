# Přehled pro zdravotní pojišťovnu za rok 2025

Programátorka na volné noze podala přiznání za rok 2025 a zbývá jí přehled pro zdravotní pojišťovnu. Zálohy platila
celý rok ve stejné výši.

```alenka
verze 1
rok 2025

varianta "Celý rok s minimem"
    osvc:
        zivnost = 1 500 000 Kč
        vydaje = pausal
    pojistne.zdravotniZalohy:
        dosavadniZaloha = 3143 Kč
        zaplaceno = 37 716 Kč
```

Od července pobírá starobní důchod a pojistné za ni platí také stát. Minimální základ se pak počítá jen za první
pololetí a vydělala méně.

```alenka
varianta "Od července v důchodu" z "Celý rok s minimem"
    osvc.zivnost = 500 000 Kč
    pojistne.zdravotniZalohy.stat = [7, 8, 9, 10, 11, 12]
```
