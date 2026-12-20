verze 1

# Zaměstnání a vedlejší živnost se ztrátou

Navazující roky 2025 a 2026. Česká rezidence, základní sleva na poplatníka, žádné další příjmy,
slevy ani odpočty. Živnost je celoroční vedlejší činnost a zdravotní minimum se neuplatní (0 měsíců).
Ztrátu z roku 2025 lze podle uživatele uplatnit celou. Sledujeme roční daň a přenos ztráty.

```dane
verze 1
roky
rok 2025
    zamestnani = 600 000
    osvc.zivnost = 120 000
    osvc.vydaje = skutecne
    osvc.skutecneVydaje = 200 000
    pojistne.duchodoveVedlejsiMesicu = 12
    pojistne.zdravotniMinimumMesicu = 0
rok 2026 z 2025
    osvc.zivnost = 250 000
rok 2027 z 2026
    osvc.zivnost = 300 000
```

## Výsledek ze dne 20.12.2026

Spočítáno příkazem `./cz-tax years plan.md --ucel dan --strict --json` (kontrola úplná a srovnatelná).

| Rok | Výsledek živnosti | Uplatněná ztráta | Ztráta do dalších let | Roční daň po slevě |
| --- | ---: | ---: | ---: | ---: |
| 2025 | −80 000 Kč | – | 80 000 Kč | 59 160 Kč |
| 2026 | +50 000 Kč | 50 000 Kč | 30 000 Kč | 59 160 Kč |
| 2027 | +100 000 Kč | 30 000 Kč | 0 Kč | 69 660 Kč |

Ztrátu ze živnosti nelze odečíst od mzdy, takže v roce 2025 nesnížila daň. V roce 2026 pokryla celý
zisk ze živnosti. Zbylých 30 000 Kč lze uplatnit v letech 2027 až 2030.

## Doplnění roku 2027 ze dne 20.12.2026

Uživatel doplnil plánovaný rok 2027: tržby 300 000 Kč, vše ostatní stejné jako v roce 2026
(mzda 600 000 Kč, skutečné výdaje 200 000 Kč, vedlejší činnost po celý rok, bez zdravotního minima).
Přepočteno stejným příkazem, kontrola je úplná a srovnatelná, bez otevřených údajů a odhadů.

Zisk ze živnosti 100 000 Kč snižuje celý zbytek ztráty 30 000 Kč. Základ daně je 670 000 Kč,
daň 15 % činí 100 500 Kč a po slevě na poplatníka 30 840 Kč vychází 69 660 Kč. Ztráta z roku 2025
je tím vyčerpaná.

## Na příští návštěvu

- Rok 2027 je zatím plán. Až budou známé skutečné tržby a výdaje, opravit je v `rok 2027 z 2026`.
  Pro další rok přidat `rok 2028 z 2027`. Žádná ztráta se už nepřenáší.
- Výpočet obsahuje i pojistné OSVČ za roky 2026 a 2027, ale zálohy ani termíny přehledů zatím nejsou zadané.
  Pokud uživatel bude chtít vyčíslit vypořádání pojistného, doplnit `mesicPrehledu` a zaplacené zálohy.
- Doplatek daně se neřešil, chybí sražené zálohy ze mzdy.
