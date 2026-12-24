# Rozhodnutí 0051 – Vrácení odpočtu z nezaplacených nákupů

Datum: 2026-12-24 · Stav: přijato

## Kontext

Od roku 2025 dlužník vrací odpočet z nákupu, který do konce lhůty nezaplatil, a po úhradě ho zase zvýší (§ 74b).
Evidence u tuzemského nákupu znala jen den úplného zaplacení a splatnost ne.

## Rozhodnutí

1. Splatnost je vstup nákupu. Buď jediný den, nebo splátky, jejichž součet odpovídá ceně včetně daně.
2. Vrácený odpočet je v každém dni součin uplatněného odpočtu a nezaplacené části ceny po lhůtě. Záznam v přiznání je
   rozdíl dvou stavů. Platba, sleva i roční oprava podílu se tak promítnou stejným pravidlem.
3. Stav na začátku roku se odvozuje z plateb v minulých letech. Zvlášť se nezadává.
4. Nákup bez splatnosti a úhrady se počítá jako včas zaplacený. Výpis i kontrola ho připomenou, jakmile mohla lhůta
   skončit.
5. Kombinace se změnou použití, opravou sazby a zvýšením ceny výpočet odmítne.

## Zamítnuté alternativy

- Odvodit splatnost od data dokladu by u delší dohodnuté splatnosti vrátilo odpočet příliš brzy.
- Vyžadovat splatnost u každého nákupu by rozbilo dosavadní scénáře a zdrželo i toho, kdo platí hned.
- Zadávat vrácenou částku ručně by přeneslo výpočet lhůty a podílu na uživatele.

## Dopady

Nákup má pole `splatnost` a `splatky`, `platby` platí i pro tuzemské doklady. Dluh při zrušení registrace se odvodí z
nich, `dluhKeZruseni` zůstává pro nákupy bez splatnosti. [Návod](../dph.md#nezaplacený-nákup) popisuje zápis, [hranice modelu](../hranice-modelu.md#nezaplacené-nákupy) nepokryté případy.
