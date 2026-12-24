# Rozhodnutí 0053 – Podání a platby daně z nemovitých věcí

Datum: 2026-12-24 · Stav: přijato

## Kontext

Přiznání k dani z nemovitých věcí se nepodává každý rok. Rozhoduje změna proti poslednímu přiznání (§ 13a) a každý
finanční úřad se posuzuje zvlášť. [Evidence nemovitostí](0052-2026-12-24-dan-z-nemovitych-veci.md) přitom zachycuje jen
stav k 1. lednu jednoho roku.

## Rozhodnutí

1. Změnu označí uživatel u nemovitosti polem `zmena`. Nemovitosti, o které přišel, vyjmenuje v tabulce `prodane`.
   Druh podání určí model za každý kraj.
2. Nový nárok na časově omezené osvobození i jeho konec model pozná z roku události. Zvlášť se neoznačují.
3. Změna koeficientu, sazby a ceny půdy přiznání nevyžaduje, proto ji uživatel nikam nezapisuje.
4. Vklad zapsaný v katastru až v dalším roce má vlastní lhůtu i splatnost. Když se týká jen části nemovitostí u úřadu,
   rozpis plateb nesestavíme a uvedeme důvod.
5. Lichou daň dělíme na celé koruny a o korunu vyšší je první splátka.

## Zamítnuté alternativy

- Porovnávat evidenci s loňskou by vyžadovalo zapsat každou nemovitost dvakrát, i když se změnila jediná.
- Odvodit změnu z data nabytí by nezachytilo novou výměru, jiné užívání ani podíl.
- Považovat evidenci bez označené změny za první přiznání by vedlo k podání, které zákon nechce.

## Dopady

Výstup za každý kraj uvádí `podani` a `platby`. [Návod](../nemovitosti.md#přiznání-a-platby) popisuje zápis,
[hranice modelu](../hranice-modelu.md#daň-z-nemovitých-věcí) nepokryté případy.
