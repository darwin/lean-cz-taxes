# 22 · Akcie, opce a futures u brokera

[Zadání](../../../zadani/22.md) · [Upravená ukázka](../../../../../examples/navstevy/22/plan.md) · [Údaje běhu](beh.json)

**Souhrn dvou návštěv z 19. 12. 2026.** Doslovný přepis se zde nedochoval.
Obě návštěvy vedl Codex CLI 0.179.0, model `gpt-6.3-astra`, úsilí `max`.

Agent vysvětlil, proč samotný zisk nebo výpis nestačí. Ptal se na rezidenci, posouzení úhrnů, vazbu na akcie
a další příjmy. Nevyžadoval celý výpis. Po upřesnění zadal jen mzdu a zahraniční dividendu.

Při návratu agent odmítl převést opce do `cpBezTestu`. Popsal, kdy by šlo použít `ostatni.derivaty`.
Bez odhadu výsledku obchodů porovnal jen dvě výše srážky. Při poklesu srážky z 15 000 na 10 000 Kč
roste česká roční daň z 59 160 na 64 160 Kč. Včetně zahraniční srážky vychází v obou případech 74 160 Kč.
Částky pokrývají pouze mzdu a dividendu.

Před zveřejněním jsme rozdělili blok `dane` značkou mezi návštěvami. Vstupy i próza zůstaly beze změny.
