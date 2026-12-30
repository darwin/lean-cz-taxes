# Průběžné přecenění futures

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dpfo_futures_preceneni`

Model umí [definitivní denní a konečné vyrovnání](../doc/kontrakty.md#přelom-let). Řádek s
`definitivni = ne` dnes zabrání rekonstrukci celé pozice. Chceme zpracovat i výpis, který vedle plateb
uvádí průběžnou změnu hodnoty pozice bez platby.

## Rozsah

- Podle pravidel konkrétního produktu rozlišit stav ocenění, změnu od posledního ocenění, skutečně
  vypořádaný pohyb a souhrn od otevření. Doložit datum, měnu, ID pozice a návaznost na vypořádání.
  Pouhý příznak `definitivni = ne` nestačí k určení druhu řádku.
- Pro roky 2025–2027 ukázat ocenění v dokladu odděleně od plateb. Porovnat skutečná vypořádání
  s hypotézou `vRoceUzavreni` včetně přelomu roku. Částka uvedená jen pro informaci nesmí sama změnit
  [peněžní tok](../doc/rozhodnuti/0024-2026-12-20-tok-brokera.md). U nejasného řádku uvést důvod neúplnosti.
- Mechanismus ověřit na [pravidlech trhu](../doc/derivaty.md#jak-ověřit-vypořádání) a dokladu brokera.
  Oddělit [marži](backlog_dpfo_futures_marze.md) a daňové posouzení podle
  [otázky 17](../doc/otazky/otazka_dpfo_zdaneni_derivatu.md).

## Ověření

- K 31. prosinci doložit průběžný zisk 6 000 Kč bez připsání peněz. V lednu doložit jediné konečné
  vypořádání 4 000 Kč. Ověřit tok 0 Kč a 4 000 Kč v příslušných letech a shodu s výpisem bez ocenění.
- U druhého výpisu doložit skutečné prosincové vyrovnání +6 000 Kč a lednové −2 000 Kč.
  Součet je stejný, tok po letech se liší. Prověřit záporné ocenění, chybějící konec, duplicitu
  denního vypořádání a souběh s kontrolním souhrnem.
