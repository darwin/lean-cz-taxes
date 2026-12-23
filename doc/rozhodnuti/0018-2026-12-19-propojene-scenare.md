# Rozhodnutí 0018 – Stálá ID subjektů a jeden rozpis plateb

Datum: 2026-12-19 · Stav: přijato

## Kontext

Zaměstnanec může pobírat dvě mzdy, podnikat a současně mít podíl v obou firmách. Druhý rodič může
uplatnit dítě a dostat jiný podíl z téže výplaty. Jména se opakují a role se mění. Při porovnání
dvou variant chceme dohledat jak příjem člověka, tak náklad konkrétního plátce.

## Rozhodnutí

Každý subjekt má v [ročním plánu](../propojene-scenare.md) jedno stálé ID. Vazby mezi ID,
rozhodnutí o platbě a skutečnou výplatu uchováváme zvlášť. Překladač sleduje zdroj každého pole
a předá varianty do [Leanu](../../model/CzTax/Linked.lean). V něm rozbalíme zadání, ověříme vazby a jednou
spočítáme každé osobní zadání se všemi zaměstnavateli. Z téhož výsledku čteme náklad každé firmy.

Každý převod má jediný rozpis pro oba konce. Domácnost sčítá osobní výsledky započtených členů.
Výběr firem ukáže vnitřní platby zvlášť. Průzkum používá stejný postup jako výslovná varianta.

V [řadě let](../scenare.md#propojená-řada-let) vybereme pro každý rok celou pojmenovanou variantu.
Na [roční výpočty](0010-2026-12-11-rada-let.md) navážeme stav jen přes shodná ID. Dřívější rozhodnutí
si ponechá tehdejší příjemce a podíly. Otevřenou kontrolu držby vedeme odděleně od uskutečněné platby.

## Zamítnuté alternativy

- **Kopie společníka v každé firmě.** Sloučení podle jména by mohlo spojit dva lidi nebo dvakrát
  uplatnit osobní slevu. Přejmenování by měnilo identitu.
- **Dědění celé sítě mezi roky.** Zopakovala by se už uskutečněná rozhodnutí a nové podíly by mohly
  změnit příjemce prosincového rozhodnutí. Účetní stav navíc vyžaduje samostatné potvrzení.
- **Samostatný jazyk domácnosti a firmy.** Při změně mzdy v rodinné firmě by bylo nutné přenášet
  údaje mezi dvěma dokumenty a hlídat jejich shodu.

## Dopady

Zůstává [verze 1](0017-2026-12-15-verze-scenaru.md) a dosavadní implicitní poplatník.
Propojený JSON má vlastní příkaz a schéma snímku. Filtr ID omezuje přehled a kontrolu účelu.
Doklady a snímky obsahují i podklady ostatních subjektů. Změna ID znamená nový subjekt.
Roční daň může být neurčená i při známé výplatě. Podrobnosti popisují
[hranice modelu](../hranice-modelu.md#propojené-roční-plány).

## Historie

Commit `1a6c7a2` zavedl samostatné porovnání pro společníka více firem, `a69994b` propojený plán. Porovnání pak
převzalo stejný výpočet a v ukázce dávalo ve všech 288 kombinacích stejné částky jako průzkum výplat. Dne 23. 12. 2026
jsme ho proto odebrali. Společník tak má jeden zápis a jednu zprávu.
