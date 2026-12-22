# Důchodové pojistné z vedlejší živnosti za rok 2025

Stav k 22. 12. 2026. Otázka: platí se z příjmu 279 339 Kč důchodové pojistné a co mění zaokrouhlení ve formuláři?

**Výsledek:** podle formuláře ano, 17 948 Kč za rok. Čistý model vychází na 0 Kč.

| Příjem | Zisk podle formuláře | Pojistné podle formuláře | Zisk v čistém modelu | Pojistné v čistém modelu |
| ---: | ---: | ---: | ---: | ---: |
| 279 338 Kč | 111 735 Kč | 0 Kč | 111 735,20 Kč | 0 Kč |
| **279 339 Kč** | **111 736 Kč** | **17 948 Kč** | **111 735,60 Kč** | **0 Kč** |
| 279 340 Kč | 111 736 Kč | 17 948 Kč | 111 736 Kč | 17 948 Kč |

Rozhodná částka za 12 měsíců je 111 736 Kč. Formulář zaokrouhlí výdaje 167 603,40 Kč na 167 603 Kč.
Zdravotní pojistné 7 543 Kč a nulová daň vycházejí v obou postupech stejně.

## Předpoklady

- 279 339 Kč je celoroční příjem před odečtením výdajů, protože uživatel uplatňuje paušál 60 %.
- Není zadaný starobní důchod ani souběžná mzda. Důvod vedlejší činnosti uživatel neuvedl.
- Zaplacené zálohy nejsou zadané, proto zde není doplatek.

## Příště ověřit

- Přesný příjem podle evidence a zisk v podaném přiznání za rok 2025.
- Co je v podaném přehledu pro správu sociálního zabezpečení a kolik už bylo zaplaceno.
- Důvod vedlejší činnosti, hlavně případný starobní důchod.

## Zadání

Údaje jsou v [podkladu](podklad-2025.md), srovnání bez korekcí je v [čistém modelu](cisty-model.md).
Výpočet zopakují příkazy:

- `./berne spocitej plan.md --ucel duchodove --striktni`
- `./berne spocitej cisty-model.md --ucel duchodove --striktni`

```berne
verze 1
rok 2025
korekce = "formulare"
pouzij podklad-2025.md

varianta "Skutečnost"

varianta "O korunu méně" z "Skutečnost"
    osvc.zivnost = 279 338 Kč

varianta "O korunu více" z "Skutečnost"
    osvc.zivnost = 279 340 Kč
```
