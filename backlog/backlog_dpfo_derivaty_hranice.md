# [backlog_dpfo_derivaty_hranice] Upozornění, že deriváty model nepočítá

Příjmy z opcí, futures a jiných derivátů nemají ve vstupu vlastní druh.
[Hranice modelu](../doc/hranice-modelu.md#ostatní-příjmy-a-osvobození) o nich mlčí, zmiňuje je jen vyřazená tabulka
[podzimní zkoušky KDP](../validation/priklady/kdp-zkousky-2025-podzim.json).
[Zadání pro agenta](../doc/s-agentem.md#když-máte-podíly-ve-více-firmách) přitom zve i k zahraničním investicím.

- Doplnit deriváty do hranic modelu a do
  [vedení rozhovoru](../skills/cz-taxes/references/rozhovor.md#zaměstnání-domácnost-a-investice), aby agent
  na začátku řekl, co spočítat nejde.
- Popsat v [katalogu polí](../doc/gramatika/katalog-v1.json) `cpBezTestu` a `cpNakladyBezTestu` včetně toho, že
  patří jen cenným papírům. Zisk 500 000 Kč zadaný v nich se sečte se ztrátou 200 000 Kč z akcií na základ
  300 000 Kč. U derivátů by šlo o tichou chybu.
- Vypsat všechny neznámé klíče vstupu najednou. [Kontrola klíčů](../CzTax/Input.lean) dnes skončí u prvního,
  takže `ostatni.derivaty` vedle druhého neznámého pole vyžaduje dvě opravy.
- Ověřit [zkouškou s agentem](../tests/zkousky/README.md), že investorovi s deriváty oznámí hranici
  před sběrem podkladů.
