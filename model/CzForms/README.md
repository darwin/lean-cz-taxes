# CzForms – řádky úředních formulářů

Knihovna [`CzForms`](../CzForms.lean) počítá řádky formuláře tak, jak je popisuje sám formulář a jeho poučení. Věty pak
porovnávají výsledek s výpočtem podle zákona v [`CzLaw`](../CzLaw/README.md).
Proč řádky držíme zvlášť, vysvětluje [rozhodnutí 0065](../../doc/rozhodnuti/0065-2026-12-25-radky-formularu.md).

## Přehled OSVČ pro zdravotní pojišťovnu

[Řádky](ZdravotniPojistne/PrehledOsvc/Model.lean) jsou opsané z tiskopisů VZP za roky 2020 až 2025. Rok 2026 používá
poslední vydaný tiskopis s měsíčním minimem, které jeho poučení pro rok 2026 už uvádí.

| Věta | Co říká |
| --- | --- |
| [`row16_law`](ZdravotniPojistne/PrehledOsvc/Theorems.lean) | Pojistné v přehledu se rovná pojistnému podle zákona pro každý základ i ztrátu, když OSVČ nezměnila pojišťovnu. |
| `row43_law` | Přeplatek nebo doplatek v přehledu odpovídá § 8 odst. 5. |
| `two_insurers` | Po změně pojišťovny dají oba přehledy dohromady stejné pojistné, nebo o korunu víc. |
| `newAdvance_law` | Nová záloha s minimem se rovná záloze podle § 8 odst. 2. |
| `newAdvance_without_minimum` | Bez minima vyšla v přehledech za roky 2020 až 2024 záloha nejvýš stejná jako podle zákona. Rovnala se jí, když vyměřovací základ neurčilo minimum. |

Přehled ze scénáře sestaví [`alenka prehled`](../../doc/vstup/pojistne.md#přehled-pro-zdravotní-pojišťovnu). Rozdíly
proti zákonu popisují [hranice modelu](../../doc/hranice-modelu.md#zdravotní-pojistné-osvč).

## Jak přidat formulář

1. Opište řádky a částky z tiskopisu a poučení, ne z modelu. Do komentáře dejte adresu a číslo řádku.
   Definici, která sáhne do `CzLaw`, sestavení odmítne.
2. V `Theorems.lean` dokažte shodu se zákonem pro všechny vstupy. Když neplatí, dokažte, kdy se výsledky liší.
3. Pořiďte [záznam formuláře](../../doc/overeni.md#formát-záznamu) pro syntetické vstupy, včetně ztráty, haléřů a hranic.
   Odečty přehledu jsou v [cpzp-prehled.json](../../validation/formulare/cpzp-prehled.json).
4. Pravidla v knihovně nenesou `law_rule` ani citaci zákona.
