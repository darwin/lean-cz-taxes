# Živnost v roce 2026

Hlavní činnost po celý rok, běžná živnost s výdajovým paušálem 60 %.
Česká rezidence, pouze základní sleva na poplatníka, bez dalších příjmů, slev a odpočtů.
Obě minima pojistného (zdravotní i důchodové) po všech 12 měsíců.
Přišlo všech 1 200 000 Kč, na provoz odešlo 350 000 Kč (údaj uživatele).
Otázka: kolik zbude po ročních odvodech (čistý tok).

```dane
verze 1
rok 2026
varianta "Výdajový paušál"
    osvc.zivnost = 1200000 Kč          # roční příjmy ze živnosti, paušál 60 %
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
    tok.prijato = 1200000 Kč           # co skutečně přišlo
    tok.zaplaceno = 350000 Kč          # co odešlo před daní a pojistným
```
