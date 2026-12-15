# Jedna verze zápisu pro propojené scénáře

Datum: 2026-12-15 · Status: accepted

## Kontext

Uživatel se ke scénáři vrací po letech. Společný podklad může sloužit několika přiznáním
a řada let může přebírat celé roční varianty. Kdyby novější zápis změnil například význam
vynechaného prohlášení u mzdy, stejné údaje ve sdíleném souboru by mohly znamenat něco jiného
podle toho, ze kterého roku je čteme.

## Rozhodnutí

1. Každý Markdownový soubor určuje vlastní [verzi zápisu](../doc/scenare.md#verze-zápisu).
   Verze číslujeme po jedné od 1. Soubor bez hlavičky má vždy verzi 1.
2. Všechny soubory Markdownu načtené společně přes `pouzij` a `prevezmi` musí mít stejnou verzi.
   Platí to i pro nepřímé odkazy. Při neshodě překlad skončí s místem konfliktu a pokynem k migraci.
3. Číslo zvýšíme při nekompatibilní změně syntaxe nebo významu dříve platného vstupu,
   včetně výchozích hodnot. Přidání volitelného pole se zachováním dosavadního významu,
   nové zdaňovací období či oprava výpočtu samy o sobě změnu verze nevyžadují.
4. Přechod mezi verzemi je samostatný krok. Před zápisem musí uživatel vidět dotčené
   soubory, změny údajů a důsledky změn chování. Nejednoznačné případy vyžadují jeho rozhodnutí.
   Běžné načtení scénáře soubory nemění.

## Zamítnuté alternativy

- **Verzi určuje hlavní soubor.** Po vložení do jiného scénáře by se mohl změnit význam podkladu.
- **Každý vstup se při čtení automaticky převede.** Převod jednotlivého pole může být jednoznačný,
  ale při změně výchozího chování celé varianty by závisel na ostatních souborech a na dědění.
  Uživatel by přišel o příležitost změnu zkontrolovat.
- **Verzi určuje rok nebo vydání programu.** Stejný rok lze zadat mnoha vydáními programu
  a jeden dokument může obsahovat více roků.

## Dopady

Staré dokumenty lze číst bez úprav, dokud čtečka podporuje jejich verzi. S první nekompatibilní
změnou připravíme postup migrace. U podkladu sdíleného více roky musí být možné převést
celou sadu společně, nebo vytvořit kopii a přesměrovat jen vybrané odkazy. Ostatní uživatele
podkladu nemusí být možné dohledat ze samotného scénáře.

Verze zápisu neurčuje použitou revizi modelu. Pro uchování tehdejšího výsledku slouží
[snímek výpočtu](../doc/podklady.md#snímek-výpočtu). Při `prevezmi` z JSON se ověří vlastní
schéma a otisk snímku. Převzaté vstupy se v řadě spočítají aktuálním modelem.
