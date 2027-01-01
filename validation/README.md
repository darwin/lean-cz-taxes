# Vnější případy

[Přehled pokrytí](../doc/overeni.md#přehled-a-pokrytí) · [Formát záznamu](../doc/overeni.md#formát-záznamu) ·
[Korekce podle formulářů](../model/CzFixes/README.md) · [Kde hledat další případy](../doc/overeni.md#další-zdroje-pro-vytvoření-případů)

Každý soubor JSON zachycuje hodnoty z jednoho nezávislého zdroje, vstupy a datum ověření.

- [Formuláře](formulare/) obsahují i verzi tiskopisu a rozlišují zadané a dopočítané řádky.
  Například [přílohy přiznání k DPFO](formulare/dpfdp7-prilohy.json) dokládají zaokrouhlení výdajů v EPO.
- [Publikované příklady](priklady/) vycházejí z úředních podkladů, zkoušek, výuky nebo jiných modelů.
  Například [tabulka ČSSZ](priklady/cssz-rozhodne-castky-2025.json) dokládá hranice účasti při vedlejší činnosti.
- [Soudní rozhodnutí](rozsudky/) jsou seskupená podle tématu, každý případ má vlastní číslo jednací a adresu.
  Například [daň z příjmů osob](rozsudky/dan-z-prijmu-osob.json) dokládá, že ztráta z minulých let snižuje solidární
  zvýšení daně.

Po `./alenka sestav` spusťte z kořene projektu `python3 -BEs tools/external_cases.py`.
[Kontrola](../tools/external_cases.py) porovná záznamy s výsledky modelu a ověří doklady korekcí.
Je součástí `just check`.

Pět evidencí vnější případy neobsahuje. [Evidence zdrojů](zdroje.json) drží naposledy posouzený stav
[stránek a repozitářů, které se dál mění](../doc/overeni.md#sledování-zdrojů). [Evidence odkazů](odkazy.json) uvádí důvody k nálezům
[kontroly odkazů mezi ustanoveními](../doc/overeni.md#odkazy-mezi-ustanoveními) a [evidence ustanovení](ustanoveni.json)
posouzení [necitovaných ustanovení](../doc/overeni.md#necitovaná-ustanovení). [Pokažené definice](pokazene-definice.json)
vyjmenovávají změny výpočtu, které [věty nemusejí odmítnout](../doc/overeni.md#které-chyby-odmítnou-věty).
[Druhá čtení](druhe-cteni/) uchovávají odpovědi [dalších modelů](../doc/overeni.md#druhé-čtení-zákona) a naše posouzení.
Nejsou to vnější případy, protože za nimi nestojí úřad ani jiný publikovaný zdroj.

Při doplnění případu zachovejte hodnoty zdroje. Rozdíly popište v `odchylky`, nepokryté části v `mimoModel`.
Příkaz `python3 -BEs tools/external_cases.py --write-doc` obnoví souhrn v dokumentaci.
