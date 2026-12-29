# Komu zavolat kvůli chybějící faktuře?

Pět klientů uplatňuje za rok 2026 skutečné výdaje a ze slev jen základní slevu na poplatníka. Každý zaplatil
100 000 Kč, ke kterým mu chybí faktura. Plátcem DPH není nikdo z nich. Zubní ordinace poskytuje jen zdravotní služby,
které se do obratu nepočítají, a ostatní mají obrat pod 2 000 000 Kč. Příběhy i částky jsou smyšlené.

První klient je zaměstnaný a e-shop vede vedle práce. Živnost je pro něj celý rok vedlejší činností. Z potvrzení
zaměstnavatele známe jen roční mzdu, [k porovnání obou variant to stačí](../../doc/scenare.md#když-znám-jen-roční-mzdu).

```alenka
verze 1
rok 2026

varianta "E-shop vedle práce"
    zamestnani = 600 000 Kč
    osvc.zivnost = 680 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 500 000 Kč
    pojistne.zdravotniMinimumMesicu = 0
    pojistne.duchodoveVedlejsiMesicu = 12

varianta "E-shop s fakturou" z "E-shop vedle práce"
    osvc.skutecneVydaje += 100 000 Kč
```

Ostatní podnikají celý rok na hlavní činnost. Na každého stačí dvě varianty, bez faktury a s ní.

```alenka
varianta "Zubní ordinace"
    osvc.jine = 6 000 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 4 000 000 Kč
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12

varianta "Zubní ordinace s fakturou" z "Zubní ordinace"
    osvc.skutecneVydaje += 100 000 Kč

varianta "Knihkupectví"
    osvc.zivnost = 1 900 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 1 200 000 Kč
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12

varianta "Knihkupectví s fakturou" z "Knihkupectví"
    osvc.skutecneVydaje += 100 000 Kč

varianta "Květinářství"
    osvc.zivnost = 1 000 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 700 000 Kč
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12

varianta "Květinářství s fakturou" z "Květinářství"
    osvc.skutecneVydaje += 100 000 Kč

varianta "Keramická dílna"
    osvc.zivnost = 700 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 500 000 Kč
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12

varianta "Keramická dílna s fakturou" z "Keramická dílna"
    osvc.skutecneVydaje += 100 000 Kč
```
