# Ztráta z vedlejší živnosti při zaměstnání v letech 2025 až 2027

Sleduji roční daň z příjmů po základní slevě na poplatníka a zůstatek ztráty.
Ve všech třech letech počítám s českou daňovou rezidencí, jen se mzdou a vedlejší
živností a se skutečnými daňovými výdaji. Zálohy a doplatek daně neřeším.

Podle zadání je pro rok 2026 k dispozici celá ztráta z roku 2025.
Roky 2025 a 2026 mají vlastní údaje. Plán na rok 2027 přebírá údaje roku 2026
kromě tržeb živnosti. Ztrátu přenáší výpočet automaticky.

## Roční daň a přenos ztráty

| Rok | Výsledek živnosti | Uplatněná ztráta z minulých let | Zůstatek do dalšího roku | Daň po slevě |
| --- | ---: | ---: | ---: | ---: |
| 2025 | −80 000 Kč | 0 Kč | 80 000 Kč | 59 160 Kč |
| 2026 | +50 000 Kč | 50 000 Kč | 30 000 Kč | 59 160 Kč |
| 2027 (plán) | +100 000 Kč | 30 000 Kč | 0 Kč | 69 660 Kč |

Ztráta nemůže snížit základ daně ze mzdy. V roce 2026 proto odpočet
pokryje jen zisk ze živnosti 50 000 Kč. Základ po odpočtu je 600 000 Kč.
Bez odpočtu by daň za rok 2026 činila 66 660 Kč. Úspora je **7 500 Kč**.

V roce 2027 při tržbách 300 000 Kč a skutečných výdajích 200 000 Kč
vyjde zisk 100 000 Kč. Lze tak uplatnit celých zbývajících **30 000 Kč**
ze ztráty roku 2025. Ke mzdě 600 000 Kč se po odpočtu přičte 70 000 Kč.
Ze základu 670 000 Kč vychází při sazbě 15 % daň 100 500 Kč a po základní
slevě na poplatníka 30 840 Kč roční daň **69 660 Kč**.
Do roku 2028 už žádná ztráta nezbývá.

## Podklady pro přepočet

```dane
verze 1
roky
rok 2025
    zamestnani = 600 000 Kč
    osvc.zivnost = 120 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 200 000 Kč
    pojistne.duchodoveVedlejsiMesicu = 12
    pojistne.zdravotniMinimumMesicu = 0

rok 2026
    zamestnani = 600 000 Kč
    osvc.zivnost = 250 000 Kč
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 200 000 Kč
    pojistne.duchodoveVedlejsiMesicu = 12
    pojistne.zdravotniMinimumMesicu = 0

rok 2027 z 2026
    osvc.zivnost = 300 000 Kč
```

Přepočet všech tří let spustí `./cz-tax years plan.md --ucel dan --strict --json`.
