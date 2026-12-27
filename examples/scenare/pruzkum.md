# Nová zakázka, dražší materiál a volba režimu

Truhlářská dílna letos možná získá novou zakázku a možná jí zdraží materiál. Ani jedno zatím není jisté. Rozhodnout se
ale může mezi výdajovým paušálem, skutečnými výdaji a dvěma pásmy paušálního režimu. [Průzkum](../../doc/scenare.md#průzkum-celých-variant) spočítá všech šestnáct
kombinací a ukáže, na čem volba závisí.

```alenka
verze 1
rok 2026

varianta "Výdajový paušál"
    osvc.zivnost = 1 400 000 Kč
    osvc.vydaje = "pausal"
    osvc.skutecneVydaje = 800 000 Kč
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
    tok.prijato = 1 400 000 Kč
    tok.zaplaceno = 800 000 Kč

varianta "Skutečné výdaje" z "Výdajový paušál"
    osvc.vydaje = "skutecne"

varianta "První pásmo" z "Výdajový paušál"
    pausalniRezim.pasmo = 1

varianta "Druhé pásmo" z "Výdajový paušál"
    pausalniRezim.pasmo = 2

varianta "Nová zakázka" z "Výdajový paušál"
    osvc.zivnost, tok.prijato += 200 000 Kč

varianta "Dražší materiál" z "Výdajový paušál"
    osvc.skutecneVydaje, tok.zaplaceno += 150 000 Kč

prozkoumej "Co mě letos čeká" z "Výdajový paušál"
    kdyby "Nová zakázka", "Dražší materiál"
    volba "Skutečné výdaje" nebo "První pásmo" nebo "Druhé pásmo"
```
