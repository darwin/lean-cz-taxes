# Rozhodnutí 0012 – Čitelný scénář v Markdownu nad vstupním JSON

Datum: 2026-12-12 · Stav: přijato

## Kontext

Odvozené varianty JSON máme od commitu `005de24`. Uživatel se k zadání vrací
po měsících, třeba s jiným agentem. Potřebuje znát důvody voleb, sdílet rodinné údaje
mezi variantami a vidět, co se změnilo proti plánu.

## Rozhodnutí

[Scénář](../scenare.md) je běžný Markdown. Překladač čte bloky `alenka`,
ponechává prostor pro volnou prózu a propojuje místní podklady příkazem `pouzij`.
U ročních variant DPFO využívá [stávající JSON](../vstup.md). Dědění přes
`zaklad` a výpočet rozdílů obstarává [Lean](../../model/CzTax/Inheritance.lean).
Překladač uchovává vazbu na zdrojové řádky a neobsahuje daňová pravidla.

V nových souborech, ukázkách a šablonách používáme značku `alenka` podle [názvu nástroje](0073-2026-12-27-alenka.md).
Kvůli zpětné kompatibilitě čte překladač i starší značky `berne` a `dane`. Všechny bloky se čtou v pořadí zápisu
a sdílejí [verzi celého souboru](0017-2026-12-15-verze-scenaru.md). Při načtení se soubor nemění.

## Zamítnuté alternativy

Při ručním kopírování celých variant lze přehlédnout další změnu. Kdyby o významu
vstupu rozhodovala konverzace s agentem, jiný člověk by ho ze souboru nezopakoval.

## Dopady

[Instrukce pro agenta](../../skills/alenka-dane/SKILL.md) vedou k práci se stejnými
soubory a příkazy, jaké má k dispozici uživatel. Změnu sdíleného podkladu uvidí
každý scénář, který ho načte. Původ hodnot lze dohledat přes `ukaz`.

## Historie

V `db5813b` jsme na [třech příbězích](../pribehy.md) popsali práci se scénářem.
Následoval překlad Markdownu v `bf66780`, instrukce pro agenta v `d76b951`
a zkouška předání rozpracovaných scénářů v `70b3bd4`.
