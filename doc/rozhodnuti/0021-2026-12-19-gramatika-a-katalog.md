# Rozhodnutí 0021 – Gramatika a katalog polí scénářů

Datum: 2026-12-19 · Stav: přijato

## Kontext

Ze samotné ukázky živnosti agent nezjistí, co lze zadat místo paušálu, ani kdy je částka
skutečných výdajů povinná. U propojených scénářů navíc stejný název pole může mít různý význam.
Například `uplatnuje` u dítěte dovoluje rozpis po měsících, kdežto u hypotéky vybírá způsob rozdělení úroků.
Tuto informaci chceme dohledat i bez přístupu k soukromému dokumentu.

## Rozhodnutí

1. Pro podporovanou [verzi zápisu](0017-2026-12-15-verze-scenaru.md) udržujeme [gramatiku v EBNF](../gramatika/v1.ebnf),
   [pravidla jejího čtení](../gramatika/v1.md) a [ověřené příklady](../gramatika/priklady.md).
2. Pole popisujeme podle místa v dokumentu v [katalogu JSON](../gramatika/katalog-v1.json).
   [Místní příkaz](../../tools/scenario_catalog.py) čte tentýž soubor. Při dotazu na jednotlivé pole
   stačí znát druh subjektu a relativní cestu. Struktura katalogu má vlastní označení schématu.
3. O přijetí vstupu dál rozhoduje [překladač](../../tools/scenarios.py)
   a příslušný výpočet v [Leanu](../../model/CzTax/README.md).
   Katalog popisuje i podmínky, které lze ověřit až po rozvinutí variant a spojení podkladů.

## Zamítnuté alternativy

- Jediné schéma výsledného JSON by ztratilo rozdíl mezi pojmenovaným řádkem, seznamem a importem z CSV.
  Stejný dokument může navíc obsahovat dílčí změny, které jsou platné až společně se základem.
- Generování úplného validátoru z katalogu by vyžadovalo zopakovat pravidla pro dědění, období a vazby
  mezi subjekty. Například kontrolu, že si rodiče přiřadili každý měsíc právě jednou, už provádí model.
- Samotný výpis jmen polí ze zdrojového kódu nezachytí podmíněné výchozí hodnoty a pokyny pro autora scénáře.

## Dopady

Při změně rozhraní se aktualizuje příslušná část specifikace. [Automatická kontrola](../../tests/test_grammar.py)
porovnává publikovaná jména s rozhraním v Leanu a Pythonu a ověřuje cesty na syntetických scénářích.
Změnu významu při zachování názvu musí autor posoudit a doložit příkladem. Samotné doplnění dokumentace
zachovává verzi 1 i chování dříve zapsaných scénářů.
