# ADR 0022 – Oddělení testů, ukázek a nezávislých podkladů

Datum: 2026-12-19 · Status: accepted

## Kontext

Stejný scénář může být ukázkou pro uživatele i vstupem regresního testu. U zkoušky s agentem chceme
zopakovat původní výpočet. U záznamu formuláře potřebujeme doložit, jakou částku vypočítal úřad.
Při úpravě modelu je důležité vědět, odkud každá očekávaná hodnota pochází.

## Rozhodnutí

- [Příklady](../examples/README.md) slouží uživatelům. Testy je čtou přímo, aby ověřily zveřejněný postup.
- [Testy](../tests/README.md) mají společné pomocné funkce v `tests/fixtures/`.
  U [zkoušek s agenty](../tests/zkousky/README.md) má každý rozhovor stálé číslo a zadání v `zadani/NN.md`.
  Každý běh má vlastní záznam v `behy/YYYY-MM-DD-slug/` a pod původními čísly plány vybraných rozhovorů.
  Můžeme tak zopakovat libovolnou část sady a porovnat ji s předchozími běhy.
- [Vnější případy](../validation/README.md) uchovávají výsledky nezávislých zdrojů podle [ADR 0007](0007-2026-12-09-vnejsi-pripady.md).
  Na tyto soubory odkazují také [doklady korekcí](../CzFixes/README.md).
- [Nástroje](../tools/README.md) lze spouštět bez importu testů. Důkazy v Leanu zůstávají u příslušných modelů.

## Zamítnuté alternativy

Kopie uživatelských příkladů v testech by mohly zastarat nezávisle na dokumentaci.
Sloučení záznamů rozhovorů s úředními případy by ztížilo kontrolu původu očekávaných částek.

## Dopady

Kontrola dokumentace i gramatiky zahrnuje plány z obou adresářů `examples/` a `tests/zkousky/`.
Do [přehledu nezávislého ověření](../doc/overeni.md#přehled-a-pokrytí) vstupují jen případy z `validation/`.
