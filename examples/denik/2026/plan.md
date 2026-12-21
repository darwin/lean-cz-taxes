# Kolik zaplatím za rok 2026?

## Leden

Zůstávám u běžné živnosti a výdajů procentem. Počítám roční daň a obě pojistná.
Všech dvanáct měsíců jde o hlavní činnost s běžnými minimy.

```berne
verze 1
rok 2026
pouzij "uver.md"
varianta "Leden"
    osvc.zivnost = ~1 200 000 Kč zdroj "Lednový rozpočet na celý rok"
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
```

## Duben

Mám nabídku další zakázky za 150 tisíc. Celou částku bych dostal letos.

```berne
varianta "Se zakázkou" z "Leden"
    osvc.zivnost = ~1 350 000 Kč zdroj "Rozpočet včetně nabídky"
```

## Červenec

Zakázku jsem přijal. Narodilo se nám první dítě, uplatňuji ho jen já od července do prosince.

```berne
varianta "Po narození" z "Se zakázkou"
    osobni.deti = [{"poradi":1,"mesice":[7,8,9,10,11,12]}] zdroj "Dohoda rodičů" potvrzeno 2026-07-20
```

## Prosinec

Čekám ještě na potvrzení daru. Chci zachovat i výpočet bez odpočtu.

```berne
varianta "Čekám na dar" z "Po narození"
    odpocty.dary = ? zdroj "Potvrzení od spolku"
```

## Leden následujícího roku

V evidenci mám konečné tržby. Přišla obě potvrzení. Chci porovnat uzavřený rok
s červencovým výhledem a lednovým plánem. Podle výpisu jsem na zálohách na daň
zaplatil celkem 28 200 Kč. Zálohy ze zaměstnání nemám.

```berne
varianta "Skutečnost" z "Po narození"
    osvc.zivnost = 1 320 000 Kč zdroj "Evidence tržeb" potvrzeno 2027-01-08
    odpocty.uroky = 34 500 Kč zdroj "Potvrzení banky" potvrzeno 2027-01-11
    odpocty.dary = 12 000 Kč zdroj "Potvrzení od spolku" potvrzeno 2027-01-15
    platbyDane.srazeneZalohy = 0
    platbyDane.ostatniDanoveZalohy = 28 200 Kč zdroj "Výpis plateb" potvrzeno 2027-01-09
```
