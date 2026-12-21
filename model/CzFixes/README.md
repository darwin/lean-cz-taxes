# CzFixes – korekce výpočtu

Knihovna [`CzFixes`](../CzFixes.lean) sdružuje korekce výpočtu z [`CzLaw`](../CzLaw/README.md).
Korekce členíme podle zdroje, který je dokládá. Zatím vycházíme z [úředních formulářů](../../validation/formulare/).

Knihovnu sestavíte v adresáři `model/` příkazem `lake build CzFixes`. V Leanu použijte `import CzFixes` pro celou
knihovnu nebo [`import CzFixes.Formulare`](Formulare.lean) pro korekce podle formulářů.

## Proč oddělujeme korekce od právního modelu

Chceme umět vysvětlit, **co plyne z našeho výkladu zákona** a **jakou částku ukázal úřední formulář**.
Tyto dvě odpovědi se mohou lišit už při zaokrouhlení jediného řádku. Z toho, jak elektronické přiznání
EPO zaokrouhlilo výdaje, ještě neplyne, že zákon vyžaduje právě tento postup.

**Závislost vede jen jedním směrem.** `CzFixes` přebírá z `CzLaw` například sazby a stropy výdajů.
Knihovna `CzLaw` žádnou korekci neimportuje a lze ji sestavit samostatně příkazem `lake build CzLaw`.
Když se změní chování EPO, můžeme upravit korekci a dál ověřovat stejné věty
o čistém výpočtu. Vlastnosti výpočtu s korekcemi dokazujeme zvlášť.

## Proč záleží na 40 haléřích

Pro rok 2023 potvrdily [EPO](../../validation/formulare/dpfdp6-prilohy.json) a
[ČSSZ](../../validation/formulare/cssz-osvc-2023.json) při tržbách 241 942 Kč přechod na základ 96 777 Kč
a pojistné 14 132 Kč. Rozdíl dokazuje [`secondary_threshold_2023`](Formulare/Zdp/Dpfo/Theorems.lean).

Pro rok 2024 potvrdilo [EPO](../../validation/formulare/dpfdp7-prilohy.json) ze živnosti 263 799 Kč
základ 105 520 Kč. [Přehled ČSSZ](../../validation/formulare/cssz-osvc-2024.json) z něj při celoroční vedlejší
činnosti dopočítal pojistné 16 949 Kč. Dopad korekce dokazuje
[`secondary_threshold_2024`](Formulare/Zdp/Dpfo/Theorems.lean).

U živnosti s příjmem 279 339 Kč a výdaji 60 % za rok 2025 ukázalo EPO v příloze č. 1 na řádku 102
výdaje 167 603 Kč. Při celoroční vedlejší činnosti stačí tento rozdíl k dosažení hranice účasti
na důchodovém pojištění.

| Výpočet | Výdaje | Dílčí základ § 7 | Důchodové pojistné |
| --- | ---: | ---: | ---: |
| Čistý model | 167 603,40 Kč | 111 735,60 Kč | 0 Kč |
| Po korekci výdajů podle EPO | 167 603 Kč | 111 736 Kč | 17 948 Kč |

[Záznam EPO](../../validation/formulare/dpfdp7-prilohy.json) dokládá výdaje a základ daně. Pojistné v obou
řádcích počítá stejná funkce z `CzLaw`. Aby se změna projevila i v pojistném, korekce se uplatní už
při výpočtu výdajů. Její dopad dokazuje věta [`secondary_threshold_2025`](Formulare/Zdp/Dpfo/Theorems.lean).

Pro rok 2026 doložilo EPO při tržbách 293 801 Kč a 293 802 Kč výdaje shodně 176 281 Kč. Základy
117 520 Kč a 117 521 Kč leží po obou stranách hranice účasti. [Věta `secondary_threshold_2026`](Formulare/Zdp/Dpfo/Theorems.lean)
ověřuje dopad na pojistné podle modelu. Přehled ČSSZ za rok 2026 zatím nebyl dostupný.

## Jak obě varianty porovnat

[Roční výpočet](../CzTax/README.md) v [`CzTax.Assessment`](../CzTax/Assessment.lean) používá obě knihovny.
[Spusťte přímo článek o 40 haléřích](../../doc/halere.md) a v kopii vypněte korekce.
Ve [vstupním JSON](../../doc/vstup.md#korekce-podle-formulářů) k tomu místo výchozí volby
`"korekce": "formulare"` zadejte `"korekce": "zadne"`.
V [dokladu JSON](../../doc/vystup.md#doklad-v-json) má každá provedená změna původní a upravenou hodnotu,
důvod a odkaz na zdroj. Příkaz `lake exe berne-model korekce` vypíše [všechny korekce](Formulare/Zdp/Dpfo.lean)
a období, pro která jsou doložené. Zatím jde o roky 2020 až 2026. Pro další roky a odhady výstup označí
použité korekce jako neověřené. Kdy se jednotlivé korekce uplatní, popisují
[Hranice modelu](../../doc/hranice-modelu.md#korekce-podle-formulářů).

## Jak přidat korekci podle formuláře

1. Uložte [záznam formuláře](../../doc/overeni.md#formát-záznamu) pro syntetický vstup včetně období,
   verze formuláře a data ověření. Do formuláře nezadávejte osobní údaje a nic neodesílejte.
2. V [`CzFixes.Formulare.Zdp.Dpfo`](Formulare/Zdp/Dpfo.lean) přidejte pravidlo `Rule` se stálým ID,
   důvodem, cestou k záznamu a ověřenými obdobími. Zařaďte ho do `rules` a při změně hodnoty
   vraťte `Change`. Deklarace v celé knihovně `CzFixes` nesmějí nést
   `law_rule` ani citaci zákona. Hlídá to [`ExportQuotes.lean`](../ExportQuotes.lean).
3. V záznamu propojte ID s dopočítaným řádkem přes `overujeKorekce`. Po přidání případu obnovte
   přehled z kořene repozitáře příkazem `python3 -BEs tools/external_cases.py --write-doc` a spusťte `just check`.
   [Kontrola](../../doc/overeni.md#ověření-formulářových-korekcí) pro každé ověřené období vyžaduje případ,
   kdy se korekce skutečně použije, výsledek souhlasí s formulářem a čistý výpočet se na daném řádku liší.
