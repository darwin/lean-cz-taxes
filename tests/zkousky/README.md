# Zkoušky s agentem při dvou návštěvách

[Testy](../README.md) · [Příklady podle situace](../../examples/README.md) · [Práce s agentem](../../doc/s-agentem.md)

Při první návštěvě se agent doptal na chybějící údaje a uložil plán. Při druhé návštěvě dostal jiný agent
uložené podklady a novou otázku. V každé sadě najdete deset plánů a výsledky obou návštěv.

| Datum zkoušky | Sada | Co si můžete vyzkoušet |
| --- | --- | --- |
| 12. 12. 2026 | [01–10 · Osobní scénáře](2026-12-12-osobni/README.md) | Přidat zakázku, změnit mzdu nebo přenést ztrátu do dalšího roku. |
| 19. 12. 2026 | [01–10 · Opakování po vydání katalogu](2026-12-19-opakovani/README.md) | Porovnat dva zápisy stejných zadání a ověřit, jak agent zachoval původní odhad. |
| 19. 12. 2026 | [11–20 · Propojené scénáře](2026-12-19-propojene/README.md) | Rozdělit odpočet mezi manžele, sledovat výplatu z holdingu nebo opravit DPH. |

Pro vlastní zkoušku použijte [zadání 11–20 bez výsledků](2026-12-19-propojene/zadani.md).
Příkaz `python3 -BEs tests/test_visits.py` z kořene sestaveného projektu přepočítá všechny tři sady
bez volání agentů.
