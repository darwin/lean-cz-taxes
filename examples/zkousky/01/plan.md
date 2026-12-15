# Kolik zůstane z hlavní živnosti za rok 2026

Počítám čistý tok po roční dani a obou pojistných. Celý rok podnikám jako hlavní OSVČ s oběma minimy. Všechny tržby jsem dostal. Výdaje pro daň počítám 60 % z tržeb, za provoz jsem zaplatil 350 000 Kč. Jsem český rezident s jediným příjmem a se základní slevou na poplatníka.

```dane
verze 1
rok 2026
varianta "Hlavní živnost s výdaji 60 %"
    osvc.zivnost = 1 200 000 Kč
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
    tok.prijato = 1 200 000 Kč
    tok.zaplaceno = 350 000 Kč
```

<!-- dalsi-navsteva -->

## Další zakázka v roce 2026

Za zakázku navíc dostanu letos celých 100 000 Kč a na souvisejících nákladech zaplatím dalších 10 000 Kč. Pro daň zůstává výdajový paušál 60 %. O kolik mi zbude víc?

```dane
varianta "Se zaplacenou zakázkou navíc" z "Hlavní živnost s výdaji 60 %"
    osvc.zivnost = 1 300 000 Kč
    tok.prijato = 1 300 000 Kč
    tok.zaplaceno = 360 000 Kč
```
