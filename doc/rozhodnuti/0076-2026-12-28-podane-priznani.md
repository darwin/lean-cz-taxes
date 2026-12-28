# Rozhodnutí 0076 – Kontrola přijme i podané přiznání

Datum: 2026-12-28 · Stav: přijato

## Kontext

Kontrola EPO četla jen nepodepsané XML v nejnovější verzi struktury. Po podání ale uživateli zůstává spíš soubor `.p7s`
a jeho XML má verzi, která platila v den podání. Minulá přiznání tak většinou nešla se scénářem porovnat.

## Rozhodnutí

1. `epo over` přijme [XML, podepsané přiznání i potvrzení podatelny](../epo.md#podané-přiznání). Potvrzení nese odeslaný
   soubor celý v prvku `Data` a ten může být znovu podepsaný. Obálky proto rozbalujeme postupně podle
   [popisu rozhraní EPO](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/PodatelnaEPO.pdf).
2. Platnost podpisu neověřujeme a návod to říká. Porovnáváme částky, pravost dokladu neposuzujeme.
3. Kontrola přijme ověřenou verzi struktury a starší. Číslo verze ze souboru uvede v poznámkách. Pole, které v souboru
   chybí, zůstane neověřené a za shodu se nepočítá.
4. Vyšší verzi odmítneme. Podle [rozhodnutí 0015](0015-2026-12-13-pracovni-xml.md) musíme nejdřív ověřit mapu řádků.
5. `epo export --zaklad` starší verzi nepřijme. Zapisuje do kopie a výsledek by míchal pole dvou verzí.
6. Výstup ani chybové hlášení neopisují obsah souboru. V potvrzení bývá i heslo k podání a e-mail.

## Zamítnuté alternativy

- **Program `openssl`.** Uživatel ho mít nemusí. Běžné příkazy vystačí s Pythonem a jeho standardní knihovnou, obálku
  proto čte [vlastní krátký modul](../../tools/epo_envelope.py).
- **Ověření podpisu.** Potřebovalo by důvěryhodné certifikáty a jejich platnost v den podání. Na porovnání částek
  by se nic nezměnilo.
- **Seznam povolených starších verzí.** Úplný přehled verzí jsme nenašli. Chybějící číslo by odmítlo přiznání, které
  přečíst umíme.

## Dopady

Mapa řádků platí pro starší verze jen do té doby, než nová verze změní význam pole. Schémata DPFDP7 a DPFZC2 z jara 2025
a DPFDP5 z října 2021 mají stejná pole jako dnešní. Do DPFDP6 a DPFZC1 podle
[přehledu změn](https://mojedane.gov.cz/pmd/dokumentace/prehled-zmen) od období 2022 přibyla jen pole, která mapa nepoužívá.
Při další změně struktury porovnejte nové schéma s předchozím. Pokud se změní význam mapovaného pole, starší soubory
potřebují vlastní čtení.
