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

U celoroční vedlejší živnosti s příjmem 279 339 Kč a výdaji 60 % rozhodne v roce 2025 zaokrouhlení výdajů
o 40 haléřů, zda vznikne účast na důchodovém pojištění a s ní pojistné 17 948 Kč.
Celý postup ukazuje [spustitelný článek](../../doc/halere.md). Hraniční příjmy za roky 2020 až 2026
s doklady a větami shrnuje [přehled výsledků](../../doc/vysledky.md#čistý-výpočet-a-výpočet-podle-formuláře).

Pojistné počítá v obou případech stejná funkce z `CzLaw`. Aby se do něj změna promítla, uplatní se korekce
už při výpočtu výdajů.

## Jak obě varianty porovnat

[Roční výpočet](../CzTax/README.md) v [`CzTax.Assessment`](../CzTax/Assessment.lean) používá obě knihovny.
[Spusťte přímo článek o 40 haléřích](../../doc/halere.md) a v kopii vypněte korekce.
Ve [vstupním JSON](../../doc/vstup.md#korekce-podle-formulářů) k tomu místo výchozí volby
`"korekce": "formulare"` zadejte `"korekce": "zadne"`.
V [dokladu JSON](../../doc/vystup.md#doklad-v-json) má každá provedená změna původní a upravenou hodnotu,
důvod a odkaz na zdroj. Příkaz `lake exe alenka-model korekce` vypíše [všechny korekce](Formulare/Zdp/Dpfo.lean)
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
