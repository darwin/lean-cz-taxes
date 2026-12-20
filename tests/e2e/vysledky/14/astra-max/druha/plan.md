# Podíly na zisku v roce 2026

Podle zadání jsou List i Koruna běžné české s.r.o. Koruna drží celý podíl
v Listu nepřetržitě od 1. 2. 2023. Ostatní podmínky osvobození včetně
skutečného vlastnictví příjmu jsou podle zadání doložené.

List schválí účetní závěrku i rozdělení zisku 1. 6. 2026 a vyplatí podíl
18. 6. 2026. Ve výchozí variantě Koruna zatím Daně žádný zisk nevyplatí.
Ve druhé variantě Koruna 3. 9. 2026 schválí účetní závěrku i rozdělení
180 000 Kč ze svého staršího zisku a 10. 9. 2026 vyplatí podíl Daně.
Plán sleduje pouze tyto převody a srážkovou daň.

```dane
verze 1
rok 2026

osoba dana "Dana"

firma koruna "Koruna"
    starsiZisk = 240 000 Kč
    ucast.dana.podilNaKapitalu = 100 %
    ucast.dana.podilNaZisku = 100 %

firma list "List"
    starsiZisk = 500 000 Kč
    ucast.koruna.podilNaKapitalu = 100 %
    ucast.koruna.podilNaZisku = 100 %
    ucast.koruna.drzbaOd = 1. 2. 2023
    ucast.koruna.podminkyOsvobozeni = ano
    zaverkaDne = 1. 6. 2026
    rozhodnutoDne = 1. 6. 2026
    vyplacenoDne = 18. 6. 2026

varianta "Výplata pouze z Listu"
    list.vyplataZisku = 360 000 Kč
    koruna.vyplataZisku = 0 Kč

varianta "Výplata z Listu i z Koruny" z "Výplata pouze z Listu"
    koruna.vyplataZisku = 180 000 Kč
    koruna.zaverkaDne = 3. 9. 2026
    koruna.rozhodnutoDne = 3. 9. 2026
    koruna.vyplacenoDne = 10. 9. 2026
```

## Výsledek varianty „Výplata pouze z Listu“

| Převod | Hrubý podíl | Srážková daň | Čistý příjem |
| --- | ---: | ---: | ---: |
| List → Koruna | 360 000 Kč | 0 Kč | 360 000 Kč |
| Koruna → Dana | 0 Kč | 0 Kč | 0 Kč |

K 1. 6. 2026 splňuje Koruna podmínku nepřetržité držby alespoň 10 % kapitálu
po dobu alespoň 12 měsíců. Při doložených ostatních podmínkách je výplata
z Listu osvobozená. Celých 360 000 Kč se přesune uvnitř skupiny. Ven ze
skupiny odejde 0 Kč.

Listu zbude 140 000 Kč staršího zisku. Koruně zůstane jejích 240 000 Kč
staršího zisku. Přijatých 360 000 Kč evidujeme zvlášť jako příjem roku 2026.
Tyto údaje samy neurčují zůstatky na účtech ani částku, kterou může Koruna
dále rozdělit.

## Výsledek varianty „Výplata z Listu i z Koruny“

Z hrubého podílu 180 000 Kč Koruna při výplatě 10. 9. 2026 srazí
15 % (27 000 Kč) a pošle Daně **153 000 Kč**. Sraženou daň má odvést
nejpozději 2. 11. 2026. Skutečný den odvodu zatím neznáme.

| Pohyb peněz | Změna v Listu | Změna v Koruně | Obě firmy dohromady |
| --- | ---: | ---: | ---: |
| 18. 6. 2026 · osvobozený podíl z Listu do Koruny | −360 000 Kč | +360 000 Kč | 0 Kč |
| 10. 9. 2026 · čistá platba Daně | 0 Kč | −153 000 Kč | −153 000 Kč |
| Odvod sražené daně | 0 Kč | −27 000 Kč | −27 000 Kč |
| **Celkem po odvodu daně** | **−360 000 Kč** | **+180 000 Kč** | **−180 000 Kč** |

Oproti výchozí variantě se přírůstek peněz v Koruně sníží z 360 000 Kč
na 180 000 Kč. Z vlastního staršího zisku jí zbude 60 000 Kč
(240 000 Kč − 180 000 Kč). Příjem z Listu do staršího zisku nepřičítáme.
Tabulka ukazuje jen změny peněz z těchto plateb. Dostatek hotovosti
ani přípustnost rozdělení zisku model neověřuje.

Výpočet obou variant pro všechny tři subjekty lze zopakovat příkazem
`./cz-tax run plan.md --ucel vyplaty --strict`.
