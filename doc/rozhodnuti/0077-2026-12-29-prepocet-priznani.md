# Rozhodnutí 0077 – Přepočet podaného přiznání bez scénáře

Datum: 2026-12-29 · Stav: přijato

## Kontext

Kdo chtěl Alenku vyzkoušet na přiznání z minulých let, musel k němu nejdřív sestavit [scénář z podkladů](../epo.md#podané-přiznání).
Podané přiznání přitom obsahuje jak zadané údaje, tak řádky, které z nich dopočítalo EPO. Na otázku, jestli Alenka
počítá stejně jako formulář, tedy stačí samo.

## Rozhodnutí

1. Příkaz [`epo prepocitej`](../epo.md#přepočet-bez-scénáře) přijme jedno nebo více přiznání. Zadané údaje převezme, dopočtené
   řádky spočítá model a porovná je stejná mapa jako u `epo over`.
2. Shoda převzatého údaje nic neověřuje, proto ji nepočítáme. Ukážeme ho jen tehdy, když ho model změní.
3. Převod v Pythonu jen přiřadí pole vstupům. Pravidla, sazby a stropy zůstávají v Leanu.
4. Co převést neumíme, vypíšeme jako omezení a výsledek označíme za neúplný. Totéž platí pro každé vyplněné pole, které
   Alenka nezná.
5. Výchozí výpis lze poslat dál. Neobsahuje částky, jména ani názvy souborů. Hlášení modelu může hodnotu opakovat,
   proto ho i částky ukáže až `--detail`. U více přiznání k nim přidá názvy souborů, výchozí výpis uvádí
   jen jejich pořadí.

## Zamítnuté alternativy

- **Vynechaný scénář u `epo over`.** Shoda by jednou znamenala, že přiznání odpovídá podkladům, a jindy jen to,
  že sedí výpočet.
- **Převod přiznání na scénář.** Scénář má dokládat, odkud údaje pocházejí. Z přiznání by se to nedozvěděl
  a jeho porovnání s týmž přiznáním by nic neověřilo.
- **Přesný rozdíl ve výchozím výpisu.** U řádku, který v přiznání vyšel nulový, by rozdíl prozradil celou částku.
  K rozlišení zaokrouhlení od chyby stačí hrubá velikost.

## Dopady

Po změně formuláře nebo pravidel doplňte i [převod údajů](../../tools/epo_inputs.py) a seznam polí, která výpočet neovlivní.
[Testy](../../tests/test_epo_recalculation.py) přehrají všechny uložené příklady z EPO.
