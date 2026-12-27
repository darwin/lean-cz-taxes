# Živnost v roce 2026

Porovnávám dva způsoby uplatnění výdajů při stejném pohybu peněz.
Počítám jen hlavní činnost. Ověřím počet měsíců pro obě pojistná a případné výjimky.

```alenka
verze 1
rok 2026
varianta "Výdajový paušál"
    osvc.zivnost = ?                   # roční příjmy ze živnosti
    osvc.vydaje = "pausal"
    osvc.skutecneVydaje = ?            # daňově uznatelné pro druhou variantu
    pojistne.zdravotniMinimumMesicu = ?
    pojistne.duchodoveHlavniMesicu = ?
    tok.prijato = ?                    # co skutečně přišlo
    tok.zaplaceno = ?                  # co odešlo před daní a pojistným

varianta "Skutečné výdaje" z "Výdajový paušál"
    osvc.vydaje = "skutecne"
```
