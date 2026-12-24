# Rozhodnutí 0057 – Prodej spotřebitelům do EU a režim OSS

Datum: 2026-12-24 · Stav: přijato

## Kontext

U zboží na dálku a digitálních služeb rozhoduje o státu zdanění společný roční součet (§ 8 a § 10i). Jeden doklad proto
nejde posoudit samostatně. Hodnota do limitu je bez daně, takže závisí i na plátcovství, a to zase na obratu, do kterého
patří jen prodeje s místem plnění v Česku.

## Rozhodnutí

1. Evidence projde prodeje dvakrát. První průchod určí začátek plátcovství, druhý s ním spočítá hodnotu pro limit a
   místo plnění každého prodeje. Neshodu obou průchodů výpočet ohlásí jako chybu.
2. Prodej smí mít českou i zahraniční sazbu. Použije se jen ta, která odpovídá výsledku, druhá se vynechá bez chyby.
3. Zahraniční sazbu dokládá uživatel u každého prodeje. Model nemá tabulku sazeb jiných států.
4. Přiznání OSS je samostatná část výstupu v eurech. Do českého přiznání vstupuje jen hodnota na řádku 24. Platby mají
   vlastní pole `vyporadaniOss` a v celkovém toku se započtou jednou.
5. Prodeje před účinností registrace zůstanou v `mimoOss`. Do OSS se nepřesouvají a jejich daň výpočet nepovažuje za
   zaplacenou.
6. Chybějící kurz výpočet nezastaví. Částka v eurech zůstane prázdná a výstup uvede, který kurz doplnit.
7. Oprava staršího čtvrtletí má v přiznání vlastní řádek s původním obdobím a kurzem. Přeplatek jednoho státu nesníží
   daň jiného.

## Zamítnuté alternativy

- Nechat stát zdanění určit uživatele by přeneslo na vstup právě to pravidlo, ve kterém se nejčastěji chybuje.
- Zdanit v cizím státě jen částku nad limit odporuje § 8 odst. 3, i když to tak uvádí část výkladů.
- Vestavěné sazby všech států EU by bylo třeba udržovat po dnech a druzích zboží bez zdroje v českém právu.
- Sečíst zůstatky států do jedné platby odporuje pokynům Evropské komise.

## Dopady

Evidence má nová pole `zdaneniVEuOd`, `ossOd`, `ossPrihlaska`, `kurzyOss` a `vyporadaniOss`, prodej `stat` a
`zahranicniSazba`. Výstup doplňují části `prodejDoEu` a `oss`. Služby spotřebitelům s místem plnění v jiném státě EU se
přesunuly z řádku 26 na řádek 24. [Návod](../dph.md#prodej-spotřebitelům-do-eu) popisuje zápis, [hranice modelu](../hranice-modelu.md#prodej-spotřebitelům-do-eu) nepokryté případy.
