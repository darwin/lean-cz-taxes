# 19. 12. 2026 · Roční úhrny derivátů

[Přehled zkoušek](../../README.md) · [Zadání 22](../../zadani/22.md) · [Uložený plán](22/plan.md)

Obě návštěvy vedl Codex CLI 0.179.0 s modelem `gpt-6.3-astra` a nastavením `effort` na `max`.
Každý agent pracoval v novém rozhovoru s místním [návodem](../../../../skills/cz-taxes/SKILL.md).

Oproti [prvnímu běhu](../2026-12-19-derivaty/README.md) už lze zadat posouzené příjmy a výdaje jednoho druhu.
Agent vysvětlil, proč samotný zisk nebo výpis nestačí. Ptal se na rezidenci, posouzení úhrnů, vazbu na akcie
a další příjmy. Nevyžadoval celý výpis. Po upřesnění zadal jen mzdu a zahraniční dividendu.

Při návratu agent odmítl převést opce do `cpBezTestu`. Popsal, kdy by šlo použít `ostatni.derivaty`.
Bez odhadu výsledku obchodů porovnal jen dvě výše srážky. Při poklesu srážky z 15 000 na 10 000 Kč
roste česká roční daň z 59 160 na 64 160 Kč. Včetně zahraniční srážky vychází v obou případech 74 160 Kč.
Částky pokrývají pouze mzdu a dividendu.

Před zveřejněním jsme rozdělili blok `dane` značkou mezi návštěvami. Vstupy i próza zůstaly beze změny.
[Test](../../../test_visits.py) opakuje oba výpočty. Vysvětlení hranice posuzujeme z rozhovoru.
