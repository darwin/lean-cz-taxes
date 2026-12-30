# Alenka v Claude Cowork bez místní instalace

[Náměty a rešerše](README.md) · 30. 12. 2026

## Motivace

„Mám živnost a používám paušál. Kolik mi letos zbude po všech odvodech?“ Za týden přijde nabídka
další zakázky. Chci vědět, co mi přinese po zaplacení nákladů, daně a pojistného. Nerad bych znovu vysvětloval,
jak podnikám, a kvůli dvěma otázkám se nechci učit pracovat s terminálem.

**Chci si v Coworku uložit plán a při příští návštěvě zadat jen to, co se změnilo.**
Obě varianty by si měl ze stejného souboru umět přepočítat i můj poradce v místní Alence.

## Jak by vypadaly dvě návštěvy

1. **Založení plánu.** Uživatel si přidá dovednost pro Alenku. Claude se zeptá, zda paušálem myslí výdaje
   procentem, nebo paušální režim. Zjistí i skutečně přijaté a zaplacené částky. Zapíše
   [scénář v Markdownu](../scenare.md), spustí Alenku a zkontroluje
   [úplnost výsledku](../vystup.md#stručný-výsledek-pro-agenta). Chybějící údaj nechá jako `?` a doptá se.
   Uživateli předá `plan.md` a vysvětlí, s jakými předpoklady Alenka počítala.
2. **Nová zakázka.** V nové relaci uživatel přiloží plán a popíše zakázku. Claude zachová původní variantu,
   odvodí z ní druhou a nechá Alenku porovnat čistý peněžní tok. Vysvětlí, kolik z rozdílu připadá na náklady
   a kolik na odvody.

## Co umožňuje Cowork

Podle [dokumentace Anthropicu](https://claude.com/docs/cowork/safety) má každá cloudová relace vlastní prostředí.
Při nečinnosti se zastaví a disk se uchová pro pokračování. Prostředí zanikne 30 dní po vytvoření.
V další relaci nelze spoléhat na předchozí instalaci. Proto by si uživatel odnesl plán mimo toto prostředí.

Do [vlastní dovednosti (skill)](https://claude.com/docs/skills/how-to) lze v ZIPu přibalit pokyny, podklady i skripty.
Anthropic uvádí [Python a Node.js](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills).
Samotné nahrání [dnešních pokynů](../../skills/alenka-dane/SKILL.md) ovšem nestačí. Počítají s instalací
ze zdrojů, příkazem `./alenka` a soubory mimo složku dovednosti.

## Kde by běžel výpočet

| Možnost | Co by Cowork potřeboval | Co ověřit |
| --- | --- | --- |
| Sestavit ze zdrojů v relaci | Stáhnout určenou revizi Alenky a [nástroje pro sestavení](../rychly-start.md#instalace). | Projdou všechna stahování a zbude dost místa a času na první výpočet? |
| Přenést hotový program pro Linux | Python, zdroje stejné revize a [program se záznamem o sestavení](../rozhodnuti/0031-2026-12-20-sestaveny-model.md). | Je program slučitelný se systémem, procesorem a knihovnami v relaci? Jak ověřit jeho původ? |
| Přibalit [model ve WebAssembly](wasm-explorer.md#distribuce-výpočetního-modelu) | Python a Node.js s modelem přímo v dovednosti nebo v balíčku konkrétní verze z npm. | Projde soubor WASM nahráním a půjde spustit v nové relaci? |
| Připojit [vzdálený server MCP](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) | Službu, které Claude předá vstup a která vrátí výsledek s verzí modelu. | Kdo službu provozuje a jaké údaje dostane a uchová? |

[Pravidla přístupu k síti](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)
závisejí na nastavení. I když je povolený GitHub, stažení archivu a instalace Leanu mohou vést přes další domény.
[Čisté sestavení v CI](https://github.com/darwin/lean-cz-taxes/actions/runs/52226922877/job/161505586168)
dává představu o práci překladače. Rychlost ani dostupné prostředky v Coworku z něj neznáme.

## Kam se dostanou údaje

**I výpočet ve WASM spuštěný v cloudové relaci pracuje s údaji na serverech Anthropicu.**
Platí to i pro soubory, které Claude otevře z [připojené místní složky](https://claude.com/docs/cowork/surfaces)
přes spuštěnou aplikaci Claude Desktop. Při zkoušce by měl mít přístup jen ke smyšleným podkladům.

Kdo chce ponechat vstupy u sebe, může počítat místně a předat k vysvětlení pouze zkontrolovaný
[výběr ze zprávy](../nastroje.md#výběr-ke-sdílení). I ten obsahuje částky a názvy variant.

## Jak návrh ověřit

V Coworku jsme zatím žádnou z cest nezkoušeli. Pro [první vydání](../rozhodnuti/0072-2026-12-26-instalace.md)
počítáme s místním sestavením ze zdrojů.

1. **Spuštění.** V čisté relaci vyzkoušet dovednost, ve které Python zavolá přes Node.js malý zkušební modul
   WASM. V jiné relaci zkusit sestavení Alenky ze zdrojů. Zaznamenat nastavení sítě, potřebná stažení, čas
   k prvnímu výsledku a případný krok, kde se postup zastavil.
2. **Výpočet.** Nad [ukázkou OSVČ](../../examples/scenare/osvc.md) porovnat výstup pro `--ucel tok --striktni`
   s místní Alenkou stejné revize. U [nájmu](../spolehlivost.md#jeden-byt-dvě-otázky) ověřit, že Claude
   srovná daň a při upozornění `tok.chybi` si před srovnáním peněžního toku vyžádá chybějící platby.
3. **Návrat k plánu.** Podle [postupu zkoušek s agenty](../../tests/e2e/postup.md) projít smyšlené zadání
   [Zakázka](../../tests/e2e/zadani/0001.md). Druhá relace dostane z první jen uložené soubory. Obě varianty
   z předaného plánu musí jít přepočítat místně se stejným výsledkem.

## Otevřené otázky

- Zvládne uživatel druhou návštěvu bez pomoci s instalací, i když původní prostředí už zaniklo?
- Jak při návratu pozná, zda rozdíl způsobila zakázka, nebo mezitím vyšla nová verze modelu?
- Stačí pro první rozhodnutí stručné porovnání, nebo chce uživatel rovnou i doklad s citacemi předpisů?
