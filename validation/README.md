# Vnější případy

[Přehled pokrytí](../doc/overeni.md#přehled-a-pokrytí) · [Formát záznamu](../doc/overeni.md#formát-záznamu) ·
[Korekce podle formulářů](../model/CzFixes/README.md)

Každý soubor JSON zachycuje hodnoty z jednoho nezávislého zdroje, syntetické vstupy a datum ověření.

- [Formuláře](formulare/) obsahují i verzi tiskopisu a rozlišují zadané a dopočítané řádky.
  Například [přílohy přiznání k DPFO](formulare/dpfdp7-prilohy.json) dokládají zaokrouhlení výdajů v EPO.
- [Publikované příklady](priklady/) vycházejí z úředních podkladů, zkoušek, výuky nebo jiných modelů.
  Například [tabulka ČSSZ](priklady/cssz-rozhodne-castky-2025.json) dokládá hranice účasti při vedlejší činnosti.

Po `./berne sestav` spusťte z kořene projektu `python3 -BEs tools/external_cases.py`.
[Kontrola](../tools/external_cases.py) porovná záznamy s výsledky modelu a ověří doklady korekcí.
Je součástí `just check`.

[Evidence odkazů](odkazy.json) vnější případy neobsahuje. Uvádí důvody k nálezům
[kontroly odkazů mezi ustanoveními](../doc/overeni.md#odkazy-mezi-ustanoveními).

Při doplnění případu zachovejte hodnoty zdroje. Rozdíly popište v `odchylky`, nepokryté části v `mimoModel`.
Příkaz `python3 -BEs tools/external_cases.py --write-doc` obnoví souhrn v dokumentaci.
