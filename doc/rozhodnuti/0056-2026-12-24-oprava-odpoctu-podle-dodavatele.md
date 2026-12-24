# Rozhodnutí 0056 – Oprava odpočtu podle opravy u dodavatele

Datum: 2026-12-24 · Stav: přijato

## Kontext

Odběratel, který nezaplatí, přijde o odpočet ze dvou důvodů. Buď uplyne lhůta pro zaplacení (§ 74b odst. 3), nebo si
dodavatel smí opravit svou daň (§ 74b odst. 1, do konce roku 2024 § 74a). Důvody se překrývají a každý má jiné pravidlo
pro obnovení odpočtu.

## Rozhodnutí

1. Opravy dodavatele se zapisují k nákupu v poli `nedobytnost`, stejně pojmenovaném jako u prodeje. Pole odběratele
   obsahují jen to, co se dozví: den, neobdrženou částku a opravný doklad. Důvod opravy neuvádí.
2. Model vede zvlášť cenu, za kterou odpočet chybí kvůli lhůtě a kvůli dodavateli. Věty dokládají, že součet pokryje
   dluh po lhůtě a nikdy nepřesáhne větší z obou důvodů.
3. Snížení na opravný doklad nečeká. Zvýšení bez dne doručení model odmítne.
4. Platba bez opravného dokladu obnoví jen část sníženou kvůli lhůtě. Zbytek výsledek ukáže v `cekaNaDoklad`.
5. O znění rozhoduje den vzniku nároku na odpočet. Starší nároky se řídí § 74a i v dalších letech.
6. Propojené doklady dvou plátců v jednom plánu opravu mít nesmějí. Zákon ji u spojených a blízkých osob zpravidla
   nedovolí (§ 46 odst. 4).

## Zamítnuté alternativy

- Odvodit opravu odběratele z evidence dodavatele by fungovalo jen v propojeném plánu, kde ji zákon zpravidla vylučuje.
- Zadávat změnu odpočtu ručně by přeneslo na uživatele souběh obou důvodů a hrozilo by dvojí snížení.
- Obnovit odpočet při platbě celý by porušilo § 74b odst. 2, který vyžaduje opravný doklad.

## Dopady

Nákup má nové pole `nedobytnost`. Změny jsou v `neuhrazeno.zmeny` a kontrolní hlášení je uvede v části B.2 s číslem
opravného dokladu. [Návod](../dph.md#když-dodavatel-opraví-svou-daň) popisuje zápis,
[hranice modelu](../hranice-modelu.md#nezaplacené-nákupy) nepokryté případy.
