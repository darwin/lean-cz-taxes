# Zápočet zahraniční daně a daňový bonus (§ 35c odst. 3)

[Výkladové otázky](../otazky.md) · Otázka 36 · Otevřeno · `otazka_dpfo_zapocet_bonus`

Daňový bonus je rozdíl mezi zvýhodněním na děti a daní „vypočtenou podle § 16 sníženou o slevy na dani podle § 35
a 35ba“ ([§ 35c odst. 3](../../sources/esbirka/sb-1992-586/2026-08-01.md#-35c)). Sníží tu daň nejdřív i započtená zahraniční daň (§ 38f)?

1. Sníží. [Přiznání](../../validation/formulare/dpfdp7-prilohy.json) odečte zápočet na řádku 330 a výsledek přenese na řádek 58, teprve od něj odečítá slevy
   a zvýhodnění na děti. Daň po slevách je nižší a bonus vyšší.
2. Nesníží. Zákon v tomto odstavci zápočet nejmenuje. Bonus by se počítal z daně před zápočtem, byl by nižší nebo by
   nevznikl.

Model používá první čtení, protože tak postupuje úřední formulář. Rozdíl nastane, jen když daň po zápočtu a slevách
klesne pod zvýhodnění na děti. Otázku našlo [druhé čtení zákona](../overeni.md#druhé-čtení-zákona). Gemini 4 Neon, GPT-6.3 Astra i Claude Opus 5.6
odpověděli stejně jako model a odpověď označili za spornou. Úřední výklad jsme nenašli.
