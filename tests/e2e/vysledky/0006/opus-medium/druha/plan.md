# Ztráta z vedlejší živnosti 2025 a její uplatnění v letech 2026 a 2027

Otázka: jak loňská ztráta z podnikání při zaměstnání ovlivní letošní daň.
Navazující otázka: kolik zbývající ztráty se použije v roce 2027 a jaká vyjde daň.

Podklady zadal uživatel 22. 12. 2026, jde o syntetické údaje:

- V obou letech roční hrubá mzda 600 000 Kč a celoroční vedlejší živnost.
- Skutečné daňové výdaje 200 000 Kč ročně, tržby 120 000 Kč (2025) a 250 000 Kč (2026).
- Zdravotní minimum platí nula měsíců.
- Vzniklou ztrátu lze podle uživatele celou uplatnit.
- Plán na rok 2027: tržby 300 000 Kč, ostatní stejné jako v roce 2026, tedy i mzda 600 000 Kč
  a skutečné daňové výdaje 200 000 Kč.

Předpoklady: česká rezidence, základní sleva na poplatníka, žádné jiné příjmy, slevy
ani odpočty. Rok 2026 ještě neskončil, částky je proto potřeba po uzávěrce ověřit.

## Výsledek k 22. 12. 2026

| Rok | Výsledek živnosti | Uplatněná ztráta | Zbývá do dalšího roku | Roční daň |
|---|---:|---:|---:|---:|
| 2025 | −80 000 Kč | – | 80 000 Kč | 59 160 Kč |
| 2026 | 50 000 Kč | 50 000 Kč | 30 000 Kč | 59 160 Kč |
| 2027 (plán) | 100 000 Kč | 30 000 Kč | 0 Kč | 69 660 Kč |

Bez uplatnění ztráty by daň za rok 2026 byla 66 660 Kč, úspora je tedy 7 500 Kč.
Porovnání je v [příloze](srovnani-2026.md).
Za rok 2027 by bez zbylé ztráty byla daň 74 160 Kč, úspora je 4 500 Kč.
Porovnání je v [příloze za rok 2027](srovnani-2027.md). Doplatek ani přeplatek se nepočítá, chybějí zálohy.

## Příští návštěva

- Po konci roku potvrdit mzdu, tržby a daňové výdaje za rok 2026.
- Ověřit výši ztráty podle podaného přiznání za rok 2025.
- V přiznání za rok 2026 uplatnit 50 000 Kč. Zbylých 30 000 Kč lze uplatnit nejpozději za rok 2030.
- Podle plánu uplatnit zbylých 30 000 Kč v přiznání za rok 2027. Pokud se změní výsledek roku 2026,
  změní se i tento zůstatek.
- Po konci roku 2027 potvrdit mzdu, tržby a daňové výdaje za rok 2027.
- Pro doplatek nebo přeplatek doplnit zálohy sražené zaměstnavatelem.

Výpočet zopakuje `./berne roky plan.md --ucel dan --striktni`,
srovnání `./berne porovnej srovnani-2026.md --ucel dan --striktni`
a `./berne porovnej srovnani-2027.md --ucel dan --striktni`.

## Vstupy

```berne
verze 1
roky
rok 2025
    zamestnani = 600 000 Kč
    osvc.zivnost = 120 000 Kč
    osvc.vydaje = "skutecne"
    osvc.skutecneVydaje = 200 000 Kč
    pojistne.zdravotniMinimumMesicu = 0
    pojistne.duchodoveVedlejsiMesicu = 12

rok 2026 z 2025
    osvc.zivnost = 250 000 Kč

rok 2027 z 2026
    osvc.zivnost = 300 000 Kč
```
