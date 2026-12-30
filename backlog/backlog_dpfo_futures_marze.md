# Blokace a vrácení marže u futures

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dpfo_futures_marze`

[Kontrola událostí](../model/CzViews/Zdp/Dpfo/Events.lean) zastaví pozici s plněním `zajisteni`.
U futures tím rozumíme peněžní jistinu nebo marži. Zajišťovací obchody proti měnovému nebo
cenovému riziku vyžadují vlastní posouzení.

## Rozsah

- Rozlišit blokaci na vlastním účtu, převod jistiny, doplnění, uvolnění, vrácení a použití na úhradu
  ztráty. Vyžadovat ID účtu či pozice, vazbu na původní částku, měnu, datum a doklad o povaze pohybu.
  Zajištění společné více pozicím nepřidělovat bez podkladu.
- Vést zůstatek zajištění přes konec roku v letech 2025–2027. V přehledu oddělit změnu disponibilních
  prostředků od [skutečného toku](../doc/rozhodnuti/0024-2026-12-20-tok-brokera.md) a od definitivního vypořádání.
  Při použití jistiny dohledat vypořádání podle ID, aby stejná ztráta nevstoupila dvakrát.
- Doložit pravidla konkrétního brokera a posoudit jednotlivé druhy pohybů podle
  [rešerše o futures](../doc/derivaty.md#rok-vypsané-opce). Nejasné použití marže zachovat v dílčím
  přehledu s důvodem. Změnu ocenění řeší [samostatný úkol](backlog_dpfo_futures_preceneni.md).

## Ověření

- V prosinci zablokovat na vlastním účtu 20 000 Kč, doplnit 5 000 Kč a v lednu vše uvolnit.
  Doložit zůstatek 25 000 Kč k 31. prosinci a konečnou nulu. Pouhé blokace nesmějí vytvořit zisk ani ztrátu.
- Ve druhém příkladu zúčtovat 4 000 Kč na definitivní ztrátu a zbytek vrátit. Ověřit shodu pohybů
  se zůstatkem, duplicitní vrácení, chybějící počáteční stav a pokus uvolnit víc, než bylo složeno.
