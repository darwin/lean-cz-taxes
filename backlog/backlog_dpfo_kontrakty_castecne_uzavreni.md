# [backlog_dpfo_kontrakty_castecne_uzavreni] Částečné uzavření pozice v opcích a futures

[Rekonstrukce pozice](../CzViews/Zdp/Dpfo/Events.lean) vyžaduje k jednomu otevření právě jedno
uzavření celého množství. Broker může k jednomu otevření doložit několik dílčích uzávěrek.
Cílem je odlišit úplný výpis s několika uzávěrkami od chybějících pohybů.

## Rozsah

- Pro roky 2025–2027 propojit jedno otevření s dílčími uzávěrkami podle ID, množství, pořadí a mechanismu
  plnění. Umožnit, aby zbývající část opce propadla. U futures přiřadit denní platby k dotčenému množství.
- V dokladu uvést zůstatek po každém pohybu, vazbu na původní prémii a rozdělení nákladů. Vycházet
  z přiřazení brokera. Při chybějícím podkladu pro rozdělení ukázat, co doplnit. Poměrné rozdělení
  posoudit samostatně podle [rozhodnutí 0025](../doc/rozhodnuti/0025-2026-12-20-czviews.md).
- Zachovat [skutečné pohyby mezi roky](../doc/kontrakty.md#přelom-let), včetně dřívějšího zdanění.
  Zůstatek bez doloženého vypořádání ponechat v dílčím přehledu. Pozdější prodeje samotných akcií
  řeší [jiná položka](backlog_dpfo_opce_prodej_po_castech.md).

## Ověření

- Vypsat tři opce v prosinci za celkovou prémii 9 000 Kč, jednu odkoupit v prosinci, druhou v lednu
  a třetí nechat propadnout. Ověřit zůstatky 3, 2, 1, 0, skutečný tok za oba roky a každý výklad.
- V Leanu doložit zachování množství, celé prémie i poplatků včetně haléřového zbytku. Ověřit duplicitní
  uzávěrku, překročení otevřeného množství a chybějící poslední pohyb. Jediné úplné uzavření musí dát
  dosavadní výsledek podle [rozhodnutí 0026](../doc/rozhodnuti/0026-2026-12-20-kontrakty.md).
