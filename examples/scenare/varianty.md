# Jedenáct variant z ukázky projektu

Názvy i pořadí odpovídají [vstupu JSON](../varianty.json). Každá dvojice kolem
hranice mění jen příjem a odpovídající peněžní tok.

## Hlavní živnost a změna režimu

```berne
verze 1
rok 2026

varianta "OSVC pausal"
    tok.prijato = 1 500 000
    tok.zaplaceno = 1 000 000
    osvc.zivnost = 1 500 000
    osvc.vydaje = "pausal"
    osvc.skutecneVydaje = 1 000 000
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12

varianta "OSVC skutecne" z "OSVC pausal"
    osvc.vydaje = "skutecne"

varianta "OSVC pausalni dan" z "OSVC pausal"
    odeber pojistne
    odeber osvc.vydaje
    odeber osvc.skutecneVydaje
    pausalniRezim.pasmo = 1
```

## Vedlejší činnost a hranice účasti

```berne
varianta "OSVC vedlejsi" z "OSVC skutecne"
    pojistne.zdravotniMinimumMesicu = 0
    odeber pojistne.duchodoveHlavniMesicu
    pojistne.duchodoveVedlejsiMesicu = 12

varianta "vedlejsi 117 520" z "OSVC vedlejsi"
    zamestnani = 600 000
    osvc.zivnost = 217 520
    osvc.skutecneVydaje = 100 000
    tok.prijato = 817 520
    tok.zaplaceno = 100 000

varianta "vedlejsi 117 521" z "vedlejsi 117 520"
    osvc.zivnost = 217 521
    tok.prijato = 817 521
```

## Prodej cenných papírů

```berne
varianta "CP 100 000"
    zamestnani = 600 000
    ostatni.cpPrijmy = 100 000
    ostatni.cpNaklady = 50 000
    tok.prijato = 700 000
    tok.zaplaceno = 0

varianta "CP 100 001" z "CP 100 000"
    ostatni.cpPrijmy = 100 001
    tok.prijato = 700 001
```

## Příjem pro bonus na dvě děti

```berne
varianta "2 deti 134399"
    zamestnani = 134 399
    osobni.deti = [false, false]
    tok.prijato = 134 399
    tok.zaplaceno = 0

varianta "2 deti 134400" z "2 deti 134399"
    zamestnani = 134 400
    tok.prijato = 134 400
```

## Úroky v paušálním režimu

```berne
varianta "uroky 50 001"
    osvc.zivnost = 800 000
    kapital.zapujcky = [
        {"uroky": 50001, "zaplaceneUroky": 50001}
    ]
    pausalniRezim.pasmo = 1
    pausalniRezim.zaplaceneZalohy.dan = 1 200
    pausalniRezim.zaplaceneZalohy.duchodove = 69 072
    pausalniRezim.zaplaceneZalohy.zdravotni = 39 672
    tok.prijato = 850 001
    tok.zaplaceno = 50 001
```
