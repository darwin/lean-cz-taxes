# Rozhodnutí 0076 – Kontrola přijme i podané přiznání

Datum: 2026-12-28 · Stav: přijato

## Kontext

Kontrola EPO četla jen nepodepsané XML v nejnovější verzi struktury. Po podání ale uživateli zůstává spíš soubor `.p7s`
a jeho XML může uvádět nižší verzi. Minulá přiznání tak většinou nešla se scénářem porovnat.

## Rozhodnutí

1. `epo over` přijme [XML, podepsané přiznání i potvrzení podatelny](../epo.md#podané-přiznání). Potvrzení nese odeslaný
   soubor celý v prvku `Data` a ten může být znovu podepsaný. Obálky proto rozbalujeme postupně podle
   [popisu rozhraní EPO](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/PodatelnaEPO.pdf).
2. Platnost podpisu neověřujeme a návod to říká. Porovnáváme částky, pravost dokladu neposuzujeme.
3. Přijmeme ověřenou verzi struktury, nižší i neuvedenou. Podle téhož popisu je číslo v souboru nepovinné a podaná
   přiznání ho s úpravou struktury měnit nemusí. Výsledek ho proto neuvádí. Pole, které v souboru chybí, zůstane
   neověřené a za shodu se nepočítá.
4. Vyšší verzi odmítneme. Podle [rozhodnutí 0015](0015-2026-12-13-pracovni-xml.md) musíme nejdřív ověřit mapu řádků.
5. `epo export --zaklad` přijme stejné soubory jako kontrola. Zapisuje jen pole z mapy a číslo verze v kopii nemění.
6. Výstup ani chybové hlášení neopisují obsah souboru. V potvrzení bývá i heslo k podání a e-mail.
7. Desetinnou čárku čteme stejně jako tečku. Popis rozhraní předepisuje tečku, v podaných přiznáních je ale i čárka.

## Zamítnuté alternativy

- **Program `openssl`.** Uživatel ho mít nemusí. Běžné příkazy vystačí s Pythonem a jeho standardní knihovnou, obálku
  proto čte [vlastní krátký modul](../../tools/epo_envelope.py).
- **Ověření podpisu.** Potřebovalo by důvěryhodné certifikáty a jejich platnost v den podání. Na porovnání částek
  by se nic nezměnilo.
- **Seznam povolených starších verzí.** Úplný přehled verzí jsme nenašli. Chybějící číslo by odmítlo přiznání, které
  přečíst umíme.
- **Export jen do nejnovější verze.** Měl zabránit tomu, aby výsledek míchal pole dvou verzí. Číslo ale stáří souboru
  spolehlivě neukáže a export by odmítal i přiznání, která doplnit umí.

## Dopady

Mapa řádků platí pro starší verze jen do té doby, než nová verze změní význam pole. Schémata DPFDP7 a DPFZC2 z jara 2025
a DPFDP5 z října 2021 mají stejná pole jako dnešní. Do DPFDP6 a DPFZC1 podle
[přehledu změn](https://mojedane.gov.cz/pmd/dokumentace/prehled-zmen) od období 2022 přibyla jen pole, která mapa nepoužívá.
Při další změně struktury porovnejte nové schéma s předchozím. Číslo v souboru na ni upozornit nemusí. Pokud se změní
význam mapovaného pole, starší soubory potřebují vlastní čtení.
