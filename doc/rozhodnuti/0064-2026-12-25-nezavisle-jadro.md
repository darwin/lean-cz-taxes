# Rozhodnutí 0064 – Ověření vět druhým jádrem

Datum: 2026-12-25 · Stav: přijato

## Kontext

Větu potvrzuje jádro Leanu při sestavení a [kontrola axiomů](../overeni.md#věty) hlídá, na čem stojí. Metaprogram ale
umí do sestavení vložit větu, kterou jádro nevidělo. Zkusili jsme tak podstrčit `1 = 2`. Překlad prošel a výpis
axiomů u ní nic neohlásil. Stejně by nebyla vidět chyba samotného jádra.

Myšlenku nezávislé kontroly jsme převzali z [příbuzných projektů](../sledovani/techniky.md) (T18).

## Rozhodnutí

1. Všechny veřejné věty v `just check` ověří ještě [nanoda](https://github.com/ammkrn/nanoda_lib), jádro napsané v Rustu
   nezávisle na Leanu. Dostane je se vším, na čem stojí, včetně použité části standardní knihovny.
2. Vývoz i kontrolu dělají programy z distribuce Leanu, nová závislost nepřibyla.
3. Důkaz, který druhé jádro nezvládne v mezích paměti a času, upravíme. Výjimky neevidujeme. Výrok věty se nemění.
4. Zlomky porovnává vlastní instance v [`CzLaw/Basic.lean`](../../model/CzLaw/Basic.lean) podle čitatele a jmenovatele.
   S odvozenou instancí druhé jádro rozbalovalo dělení velkých čísel po jedničkách a zaplnilo paměť.

## Zamítnuté alternativy

- **`lake check`** přehraje věty znovu týmž jádrem a potřebuje linuxový sandbox. Na Macu by zkouška běžela bez něj.
- **`leanchecker`** také používá jádro Leanu. Podstrčenou větu najde, chybu jádra ne.
- **Samostatná úloha v CI** by chybu ukázala až po odeslání změn. Kontrola trvá vteřiny, může proto běžet i místně.

## Dopady

Druhé jádro neověřuje definice, na kterých žádná věta nestojí, tedy hlavně čtení vstupu a výpis. Nepotvrzuje ani to,
že věta říká totéž co zákon.
