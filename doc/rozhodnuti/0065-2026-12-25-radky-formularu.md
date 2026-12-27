# Rozhodnutí 0065 – Řádky formuláře jako samostatný výpočet

Datum: 2026-12-25 · Stav: přijato

## Kontext

Výsledek modelu porovnáváme s formuláři jen v bodech, které jsme do nich zadali. [Korekce](0011-2026-12-12-korekce-formularu.md)
popisují jednotlivé odchylky, celý postup formuláře ale v projektu zapsaný není. Nevíme proto, zda formulář počítá totéž
co zákon i mimo vyzkoušené vstupy.

Myšlenku zapsat řádky formuláře zvlášť a dokázat jejich shodu s výpočtem jsme převzali
z [příbuzných projektů](../sledovani/techniky.md) (T10).

## Rozhodnutí

1. Řádky úředních formulářů patří do knihovny [`CzForms`](../../model/CzForms/README.md). Postup i částky se opisují
   z tiskopisu a jeho poučení.
2. Definice v `CzForms` nesmí použít nic z `CzLaw`, jinak by věta o shodě porovnávala model se sebou. Věty `CzLaw`
   používat smějí. Obojí hlídá sestavení.
3. Shodu se zákonem dokazuje věta pro všechny vstupy. Kde se formulář od zákona liší, věta říká kdy a jakým směrem.
4. Opsané řádky ověřují odečty ze skutečného formuláře ve `validation/formulare/`, stejně jako u ostatních příkazů.
5. První je přehled OSVČ pro zdravotní pojišťovnu za roky 2020 až 2026. Uživatel ho získá příkazem `alenka prehled`.
   Roční výpočet se nemění a s řádky formuláře se při každém spuštění porovná.

## Zamítnuté alternativy

- **Pojmenovat výsledky ročního výpočtu čísly řádků.** Uživateli by to stačilo, chybu v pochopení formuláře by to
  ale neukázalo.
- **Zapsat řádky do `CzFixes`.** Korekce mění výpočet a potřebuje doklad, že se formulář chová jinak než zákon. Řádky
  výpočet nemění a většinou se zákonem souhlasí.
- **Stejné řádky s citacemi v `CzLaw`.** Tiskopis není předpis a některé jeho řádky v zákoně oporu nemají.

## Dopady

Nový tiskopis znamená každý rok přečíst poučení, doplnit částky a pořídit odečty. Dokud tiskopis nevyjde, výstup na to
upozorní.
