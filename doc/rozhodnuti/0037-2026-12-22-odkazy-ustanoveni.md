# Rozhodnutí 0037 – Evidence nálezů v odkazech mezi ustanoveními

Datum: 2026-12-22 · Stav: přijato

## Kontext

[Kontrola citací](0006-2026-12-09-citace-pravidel.md) ověří, že úryvek v textu předpisu je. Neřekne, zda model zohlednil
i ustanovení, na která úryvek odkazuje, ani zda citace po přečíslování nezůstala u starého čísla. Ruční průchod
22. 12. 2026 v takto vynechaných ustanoveních našel tři chyby výpočtu.

## Rozhodnutí

1. [Kontrola odkazů](../overeni.md#odkazy-mezi-ustanoveními) prochází znění všech předpisů vyjmenovaných u období v manifestu a je součástí `just check`. Tvar
   odkazu, který nepřečte, je chyba.
2. Python čte text a připravuje osnovu. O existenci cíle rozhoduje [program v Leanu](../../model/CheckReferences.lean).
   Jeho věta zaručuje, že z předaných odkazů žádný chybějící cíl nevynechá.
3. Každý nález potřebuje v [evidenci](../../validation/odkazy.json) důvod. Záznam bez nálezu je také chyba, evidence
   proto nezastará.
4. Odkaz na zrušený strop v § 35c odst. 7 hlídá dál [samostatná kontrola](../../tools/findings.py). Cíl odkazu existuje,
   změnil se jen jeho obsah, a kontrola dokládá i historii znění, která model nepoužívá.

## Zamítnuté alternativy

Seznam nálezů bez evidence by se brzy přestal číst, většina z nich je v pořádku. Automatické vyřazení přechodných
ustanovení a záměrných novel by schovalo i skutečné chyby. Čtení odkazů přímo v Leanu by nepřidalo záruku, protože
správnost čtení českého textu musí v obou případech ověřit testy.

## Dopady

Nová citace nebo nové znění může přinést nález. Autor ho vyřeší citací, omezením v
[hranicích modelu](../hranice-modelu.md) nebo důvodem v evidenci. Důvod posoudí člověk, kontrola ověří jen to, že existuje.
Porovnání slov najde přesunutý a výrazně změněný text, drobnou změnu podmínky ne.
