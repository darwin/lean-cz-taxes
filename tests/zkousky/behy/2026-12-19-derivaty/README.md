# 19. 12. 2026 · Akcie, opce a futures

[Přehled zkoušek](../../README.md) · [Zadání 22](../../zadani/22.md) · [Uložený plán](22/plan.md)

Obě návštěvy vedl Codex CLI 0.179.0 s modelem `gpt-6.3-astra` a nastavením `effort` na `max`.
Každý agent pracoval v novém rozhovoru s místním [návodem](../../../../skills/cz-taxes/SKILL.md).

Zajímalo nás, zda se investor dozví o omezení ještě před sběrem podkladů. Agent začal tím, že model
nepočítá zdanění opcí ani futures. Zeptal se na rezidenci, soukromé investování, další příjmy a vazbu akcií
na vypořádání opcí. Celý výpis ani částky z derivátů nechtěl. Po upřesnění uložil jen mzdu a dividendu.

Druhý agent dostal plán a dotaz z druhé návštěvy. Odmítl zapsat výsledek z opcí do `cpBezTestu`.
V odvozené variantě snížil zahraniční srážku z 15 000 na 10 000 Kč. Zápočet klesl o 5 000 Kč
a česká roční daň ze mzdy a dividendy vzrostla z 59 160 na 64 160 Kč. Celková daň investora zůstává neznámá.

Před zveřejněním jsme rozdělili blok `dane` značkou mezi návštěvami. Vstupy i próza zůstaly beze změny.
[Test](../../../test_visits.py) opakuje oba výpočty. Pořadí otázek a vysvětlení hranice posuzujeme z rozhovoru.
