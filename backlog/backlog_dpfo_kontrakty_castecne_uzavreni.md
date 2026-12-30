# Dílčí uzávěrky s odlišným přiřazením nákladů

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dpfo_kontrakty_castecne_uzavreni`

[Poměrné rozdělení](../doc/kontrakty.md#otevřené-pozice-a-dílčí-uzávěrky) pokrývá stejnorodé kusy,
několik uzávěrek, expiraci i zůstatek na konci roku. Věta `Event.divide_conserved` v
[rekonstrukci pozice](../model/CzViews/Zdp/Dpfo/Events.lean) ověřuje zachování množství, částky a poplatků.
Při odlišném přiřazení nákladů je dnes třeba každou dávku vypsat samostatně.

## Rozsah

- Převzít z dokladu brokera odlišné přiřazení částek k uzávěrkám a otevřenému zbytku v téže pozici.
  U každého poplatku zachovat původ, měnu, kurz a vazbu na platbu. Ověřit i pořadí při více
  vypořádáních v jednom dni a platby futures za podmnožinu kusů.
- Posoudit kombinaci peněžního a fyzického vypořádání. Pozdější prodeje samotných akcií
  řeší [jiná položka](backlog_dpfo_opce_prodej_po_castech.md).

## Ověření

- Porovnat výsledek se samostatně doloženými dávkami za dva roky, včetně původního zdanění.
  Vyzkoušet i haléř navíc, chybějící přiřazení a souběh s potvrzeným poměrným rozdělením.
- Zachovat výsledky dosavadních [zkoušek](../tests/test_views.py) pro zůstatky 3, 2, 1, 0
  i jedinou úplnou uzávěrku.
