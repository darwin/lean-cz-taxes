# Rozhodnutí 0050 – Zrušení registrace v evidenci DPH

Datum: 2026-12-24 · Stav: přijato

## Kontext

Evidence znala jen začátek plátcovství. Při zrušení registrace se mění počet přiznání, daň z dalších prodejů i
vypořádání kráceného odpočtu a plátce vrací část odpočtu z majetku, který mu zůstal (§ 79a a § 79e).

## Rozhodnutí

1. Konec plátcovství je vstup `platceDo`, poslední den, kdy osoba ještě je plátcem. Výpočet ho neodvozuje.
2. Evidence končí rokem zrušení. Pozdější prodeje v témže roce zůstanou v obratu a nenesou daň.
3. U zásob a drobného majetku zadá uživatel zbylou část. Bez ní je nákup spotřebovaný a výpis ho vyjmenuje.
4. Dlouhodobý majetek se počítá sám, protože evidence zná jeho odpočet i vyřazení.
5. Nové překročení obratu a zálohy zdaněné před zrušením evidence odmítne. Výsledek by jinak byl tiše špatně.

## Zamítnuté alternativy

- Zadat den, kdy osoba už plátcem není, by odpovídalo textu zákona. Poslední den plátcovství ale určuje i poslední
  přiznání a stejně zní pole u identifikované osoby.
- Považovat všechny nákupy posledních dvanácti měsíců za zbylý majetek by vracelo i daň ze služeb a spotřebovaného
  zboží.
- Vyžadovat údaj u každého nákupu by zdrželo i evidenci, ve které po plátci nic nezůstalo.

## Dopady

Evidence má pole `platceDo` a `zruseniBezSnizeni`, nákup pole `zbyvaKeZruseni`, `vUzivani` a `dluhKeZruseni`. [Návod](../dph.md#zrušení-registrace)
popisuje zápis, [hranice modelu](../hranice-modelu.md#zrušení-registrace) nepokryté případy.
