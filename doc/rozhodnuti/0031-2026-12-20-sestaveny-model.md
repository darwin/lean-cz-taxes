# Rozhodnutí 0031 – Přenos sestaveného modelu

Datum: 2026-12-20 · Stav: přijato

## Kontext

Na stroji bez Leanu může Python spustit hotový program `alenka-model` a sestavit doklad z místních předpisů.
Po změně kódu či katalogu může starší program stále vracet věrohodné výsledky nad jinou verzí pravidel.

## Rozhodnutí

Po úspěšném `./alenka sestav` uloží [nástroj sestavení](../../tools/build_model.py) otisky zdrojů
a programu, operační systém a architekturu. [Kontrola instalace](../../tools/doctor.py) i příkazy
volající model přes [společné rozhraní](../../tools/model_cli.py) vyžadují shodu se záznamem.
Otisky ověřujeme při prvním použití programu v příkazu a znovu při výměně programu během dávky.
Snímek navíc porovná otisky před výpočtem a po něm.
Vývojář může při shodě použít [místní sestavení](../vyvoj.md#místní-přenos-sestavení-při-vývoji)
ze stejné platformy. Archiv obsahuje pouze program a záznam. Přípravu spouští vývojář, nic se nepublikuje.
[První vydání](0072-2026-12-26-instalace.md) počítá s překladem u uživatele.

Pro [identifikaci modelu ve zprávách](../nastroje.md#jak-poznat-verzi-modelu) používáme otisk vstupů
z téže kontroly. Díky tomu může [galerie](../galerie.md) obsahovat stejné stránky na všech platformách.

## Zamítnuté alternativy

- Datum souboru se může změnit i při kopírování. Otisk obsahu zůstane stejný.
- Samotná revize Gitu nezachytí místní změny a vyžadovala by Git i u uživatele.
- Celý pracovní adresář by přibalil zbytečné mezivýsledky a mohl by zahrnout soukromé soubory.
- Veřejné balíčky pro různé platformy vyžadují vlastní ověřování původu a zkoušky na cílových systémech.
  Tyto kroky zůstávají mimo místní sestavení.

## Dopady

Přenos předpokládá důvěryhodný zdroj balíčku a kompatibilní systémové knihovny. Otisky slouží
ke zjištění změny obsahu. Původ programu musí příjemce ověřit zvlášť. Záznam nevstupuje do daňového
výpočtu. [Snímek](../podklady.md#snímek-výpočtu) nadále sleduje i Python, šablony zpráv a manifest předpisů.
Pro ověření důkazů ze zdrojů a kontrolu celého projektu je potřeba Lean s Lake.
