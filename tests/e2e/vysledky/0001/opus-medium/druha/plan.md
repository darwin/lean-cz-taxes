# Živnost v roce 2026

Otázka: kolik mi zbyde z živnosti po dani, sociálním a zdravotním pojištění?

Podle zadání z 27. 12. 2026 jde o běžnou živnost s výdajovým paušálem 60 %, hlavní činnost po celý rok
a obě minima pojistného po všech 12 měsíců. Všech 1 200 000 Kč už přišlo.

Předpoklady:

- Zaplacených 350 000 Kč jsou provozní náklady bez záloh na daň a bez pojistného.
- Česká rezidence, základní sleva na poplatníka, žádné další příjmy, slevy ani odpočty.

```alenka
verze 1
rok 2026
varianta "Výdajový paušál"
    osvc.zivnost = 1 200 000 Kč zdroj "Sdělení uživatele"
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = 12 zdroj "Sdělení uživatele"
    pojistne.duchodoveHlavniMesicu = 12 zdroj "Sdělení uživatele"
    tok.prijato = 1 200 000 Kč zdroj "Sdělení uživatele"
    tok.zaplaceno = 350 000 Kč zdroj "Sdělení uživatele"
```

## Nabídka za 100 000 Kč navíc

Otázka z 27. 12. 2026: o kolik mi zbude víc, když přidám nabídku za 100 000 Kč?

Zadání: celá částka přijde ještě v roce 2026 a zaplatím kvůli ní dalších 10 000 Kč nákladů.
Vše ostatní zůstává stejné. Jde o plán, přijetí peněz zatím není potvrzené.

Předpoklad: nabídka patří do stejné živnosti s výdajovým paušálem 60 %. Dalších 10 000 Kč proto snižuje
jen peníze, které zbudou, daňový základ nemění.

```alenka
varianta "S nabídkou" z "Výdajový paušál"
    osvc.zivnost, tok.prijato += 100 000 Kč zdroj "Sdělení uživatele"
    tok.zaplaceno += 10 000 Kč zdroj "Sdělení uživatele"
```
