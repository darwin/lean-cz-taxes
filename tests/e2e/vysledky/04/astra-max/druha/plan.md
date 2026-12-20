# Důchodové pojištění vedlejší OSVČ za rok 2025

**Při původní tržbě 279 339 Kč vzniká podle formuláře povinná účast.
Při tržbě o 1 Kč nižší povinná účast nevzniká.**
Pro 12 měsíců vedlejší činnosti bez vyloučených měsíců je rozhodná částka
111 736 Kč. K účasti stačí, aby jí daňový základ dosáhl (§ 10 odst. 2
zákona č. 155/1995 Sb.).

## Co změní koruna při zaokrouhlení podle EPO

| Varianta | Tržba | Výdaje po zaokrouhlení | Dílčí základ podle § 7 | Povinná účast | Roční důchodové pojistné |
| --- | ---: | ---: | ---: | :---: | ---: |
| Vedlejší živnost | 279 339 Kč | 167 603 Kč | 111 736 Kč | ano | 17 948 Kč |
| Tržba o 1 Kč nižší | 279 338 Kč | 167 603 Kč | 111 735 Kč | ne | 0 Kč |

V hypotéze vychází 60 % z tržby na 167 602,80 Kč. EPO zaokrouhlí výdaje
na stejných 167 603 Kč jako u původní tržby. Základ tak zůstane přesně
1 Kč pod rozhodnou částkou. Bez dobrovolné přihlášky proto roční
důchodové pojistné klesne o **17 948 Kč** na nulu.

## Proč u původní tržby rozhoduje 40 haléřů

Z tržeb 279 339 Kč činí 60% výdajový paušál přesně 167 603,40 Kč.
EPO zaokrouhluje procentní výdaje za každou činnost na celé koruny před
součtem na řádku 102 přílohy č. 1. U této živnosti tím výdaje klesnou
o 0,40 Kč a základ dosáhne přesně hranice. Model má tuto korekci
(`formular.vydaje-7`) ověřenou pro rok 2025.

| Postup | Výdaje | Dílčí základ podle § 7 | Povinná účast | Roční důchodové pojistné |
| --- | ---: | ---: | :---: | ---: |
| Formulář EPO | 167 603 Kč | 111 736 Kč | ano | **17 948 Kč** |
| [Čistý model](cisty-model.md) | 167 603,40 Kč | 111 735,60 Kč | ne | 0 Kč |

V čistém modelu chybí do hranice 0,40 Kč a dobrovolná přihláška nebyla podána.
Podle formuláře je 55 % daňového základu 61 454,80 Kč. Použije se proto
vyšší roční minimum 61 464 Kč. Z něj vychází při sazbě 29,2 % po zaokrouhlení
nahoru **17 948 Kč** včetně příspěvku na státní politiku zaměstnanosti.
O tolik se roční povinnost proti čistému modelu zvýší.

Zdravotní pojistné při nule měsíců s minimem vychází v obou výpočtech na
7 543 Kč. Případný doplatek či přeplatek se určí až po započtení uhrazených záloh.

## Podklady a přepočet

Původní varianta a čistý model používají [stejné údaje](podklady.md).
Hypotéza mění pouze tržbu v tomto plánu. Při změně původní tržby upravte
i částku v hypotéze, aby zůstala o 1 Kč nižší, a přepočítejte obě srovnání.

```dane
verze 1
rok 2025
korekce = formulare
varianta "Vedlejší živnost"
    pouzij "podklady.md"

varianta "Tržba o 1 Kč nižší" z "Vedlejší živnost"
    osvc.zivnost = 279 338 Kč zdroj "Hypotéza uživatele (o 1 Kč méně)"
```

```sh
./cz-tax run plan.md --ucel duchodove --strict --detail
./cz-tax diff plan.md --ucel duchodove --strict --detail
./cz-tax run cisty-model.md --ucel duchodove --strict --detail
```
