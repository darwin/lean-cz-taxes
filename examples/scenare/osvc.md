# Kolik mi zbude z podnikání v roce 2026?

Podnikám celý rok na hlavní činnost. Za živnost jsem dostal 1,5 milionu.
Milion jsem skutečně zaplatil a celý ho mohu uplatnit jako výdaj.
Všechny tři možnosti proto porovnávám se stejným pohybem peněz.

```alenka
verze 1
rok 2026

varianta "Výdajový paušál"
    osvc.zivnost = 1 500 000 Kč
    osvc.vydaje = "pausal"
    osvc.skutecneVydaje = 1 000 000 Kč
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12

    tok.prijato = 1 500 000 Kč
    tok.zaplaceno = 1 000 000 Kč  # peníze odešly i při paušálu
```

## Mám doklady ke všem výdajům

```alenka
varianta "Skutečné výdaje" z "Výdajový paušál"
    osvc.vydaje = "skutecne"
```

## Co kdybych byl od ledna v paušálním režimu?

Pro toto srovnání předpokládám splnění podmínek vstupu a setrvání v prvním pásmu.

```alenka
varianta "První pásmo" z "Výdajový paušál"
    odeber osvc.vydaje
    odeber osvc.skutecneVydaje
    odeber pojistne
    pausalniRezim.pasmo = 1
```
