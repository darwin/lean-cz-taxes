# Podíly na zisku v roce 2026

Podle zadání jsou List i Koruna běžné české s.r.o. Koruna drží celý podíl
v Listu nepřetržitě od 1. 2. 2023. Ostatní podmínky osvobození včetně
skutečného vlastnictví příjmu jsou podle zadání doložené.

List schválí účetní závěrku i rozdělení zisku 1. 6. 2026 a vyplatí podíl
18. 6. 2026. Koruna zatím Daně žádný zisk nevyplatí. Plán sleduje pouze
tyto převody a srážkovou daň.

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

Výpočet všech tří subjektů lze zopakovat příkazem
`./cz-tax run plan.md --ucel vyplaty --strict`.
