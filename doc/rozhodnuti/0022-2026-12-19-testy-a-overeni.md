# Rozhodnutí 0022 – Oddělení testů, ukázek a nezávislých podkladů

Datum: 2026-12-19 · Stav: přijato

## Kontext

Stejný scénář může být ukázkou pro uživatele i vstupem regresního testu. U zkoušky s agentem chceme
zopakovat původní výpočet. U záznamu formuláře potřebujeme doložit, jakou částku vypočítal úřad.
Při úpravě modelu je důležité vědět, odkud každá očekávaná hodnota pochází.

## Rozhodnutí

- [Příklady](../../examples/README.md) slouží uživatelům. Testy je čtou přímo, aby ověřily zveřejněný postup.
  [Výběr rozhovorů](../../examples/rozhovory.md) komentuje průběh a závěry. Odkazuje na zadání a na revizi
  s hodnocenými přepisy. Plány ani podklady zkoušek do příkladů nekopírujeme.
- [Testy](../../tests/README.md) mají společné pomocné funkce v `tests/fixtures/`.
  U [E2E zkoušek](../../tests/e2e/README.md) má každý rozhovor stálé číslo a zadání bez výsledků.
  Ukládáme poslední pokus pro každou dvojici čísla a profilu, včetně neúspěchu. Historii uchovává Git.
  [Postup](../../tests/e2e/postup.md) odděluje doslovný přepis, soubory po každé návštěvě a hodnocení.
  Stejná otázka se dá položit více agentům. Verzi, model a nastavení evidujeme pro každou návštěvu zvlášť.
- [Vnější případy](../../validation/README.md) uchovávají výsledky nezávislých zdrojů podle
  [rozhodnutí 0007](0007-2026-12-09-vnejsi-pripady.md).
  Na tyto soubory odkazují také [doklady korekcí](../../model/CzFixes/README.md).
- [Nástroje](../../tools/README.md) lze spouštět bez importu testů. Důkazy v Leanu zůstávají u příslušných modelů.

## Zamítnuté alternativy

Kopie uživatelských příkladů v testech by mohly zastarat nezávisle na dokumentaci.
Sloučení záznamů rozhovorů s úředními případy by ztížilo kontrolu původu očekávaných částek.

Archiv složek podle data vyžadoval při každém opakování nové odkazy a míchal rozsah běhu s verzí scénáře.
Jediný výsledek bez rozlišení profilu by při vyzkoušení jiného modelu zakryl předchozí srovnání.
Dodatečná oprava agentova plánu by mohla skrýt změnu, kterou měl test odhalit.
Redakčně upravená sada plánů pro každé zadání by zdvojila údržbu a ztížila dohledání skutečného průběhu.

## Dopady

Při výměně přepisu zůstávají komentované pokusy dostupné v historii Gitu. Neupravené soubory agentů
mohou obsahovat i chyby. Regresní testy modelu proto používají vlastní očekávané hodnoty a malé vstupy,
spustitelné ukázky nebo přímo přílohy zadání.
Kontrolujeme záznam a přehráváme doložené výpočty bez volání agentů. Při hodnocení rozhovoru
odlišujeme správnost výsledku, srozumitelnost odpovědi a zachování původního vstupu.
Do [přehledu nezávislého ověření](../overeni.md#přehled-a-pokrytí) vstupují jen případy z `validation/`.
