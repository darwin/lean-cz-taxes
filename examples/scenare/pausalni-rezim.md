# Kolik stojí vstup do paušálního režimu?

Programátorka podniká na hlavní činnost. Za rok 2026 přijala 1 750 000 Kč a uplatňuje výdaje 60 %. Zálohy na daň
neplatila, protože rok předtím vydělala málo. Příběh i částky jsou smyšlené.

```alenka
verze 1
rok 2026

varianta "Zůstane u výdajového paušálu"
    osvc.zivnost = 1 750 000 Kč
    osvc.vydaje = pausal
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
    platbyDane.srazeneZalohy = 0 Kč
```

Na konci roku jí zákazníci dlužili 200 000 Kč. Když od ledna 2027 vstoupí do paušálního režimu a za rok 2027 jí vyjde
paušální daň, musí tyto pohledávky [zdanit už za rok 2026](../../doc/vstup/prijmy.md#změna-způsobu-uplatnění-výdajů).

```alenka
varianta "Vstoupí do paušálního režimu" z "Zůstane u výdajového paušálu"
    osvc.prechod.pohledavky = 200 000 Kč
```

Srovnání pro rok 2027 vychází ze [samostatného zadání](../pausalni-rezim.json).
[Celý příběh a co z něj plyne](../../doc/pro-danare.md#leden-má-klientka-vstoupit-do-paušálního-režimu)
