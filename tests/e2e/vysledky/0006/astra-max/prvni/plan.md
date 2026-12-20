# Ztráta z vedlejší živnosti při zaměstnání v letech 2025 a 2026

Sleduji roční daň z příjmů po základní slevě na poplatníka a zůstatek ztráty.
V obou letech počítám s českou daňovou rezidencí, jen se mzdou a vedlejší
živností a se skutečnými daňovými výdaji. Zálohy a doplatek daně neřeším.

Podle zadání je pro rok 2026 k dispozici celá ztráta z roku 2025.
Oba roky mají vlastní údaje. Ztrátu přenáší výpočet automaticky.

## Roční daň a přenos ztráty

| Rok | Výsledek živnosti | Uplatněná ztráta z minulých let | Zůstatek do dalšího roku | Daň po slevě |
| --- | ---: | ---: | ---: | ---: |
| 2025 | −80 000 Kč | 0 Kč | 80 000 Kč | 59 160 Kč |
| 2026 | +50 000 Kč | 50 000 Kč | 30 000 Kč | 59 160 Kč |

Ztráta nemůže snížit základ daně ze mzdy. V roce 2026 proto odpočet
pokryje jen zisk ze živnosti 50 000 Kč. Základ po odpočtu je 600 000 Kč.
Bez odpočtu by daň za rok 2026 činila 66 660 Kč. Úspora je **7 500 Kč**.

V letech 2027 až 2030 lze podle § 34 odst. 1 zákona o daních z příjmů
uplatnit zbývajících **30 000 Kč** do výše úhrnu dílčích základů daně
podle § 7 až 10. Při doplnění roku 2027 do řady zůstatek nezadávat znovu.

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
```

Přepočet obou let spustí `./cz-tax years plan.md --ucel dan --strict --json`.
