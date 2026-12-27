# Děti a úroky v mém přiznání

Počítám daň jednoho zaměstnance. Uplatňuji děti celý rok.
Děti zapíšu v pořadí, například `[ne ne]` pro dvě děti bez průkazu ZTP/P.

Ověřím svůj podíl na odpočtu úroků. Za rok 2020 uvedu do `odpocty.uroky` všechny způsobilé úroky.
V dalších letech patří do tohoto pole jen úroky za bytovou potřebu obstaranou od roku 2021.
Pro dříve obstaranou bytovou potřebu pak použiji `odpocty.urokyStare` a `odpocty.urokyStareMesicu`.

```alenka
verze 1
rok 2026
varianta "Moje přiznání"
    zamestnani = ?
    osobni.deti = ?
    odpocty.uroky = ?                  # způsobilé úroky podle potvrzení
    odpocty.urokyMesicu = ?
    platbyDane.srazeneZalohy = ?       # pro výpočet doplatku či přeplatku
```
