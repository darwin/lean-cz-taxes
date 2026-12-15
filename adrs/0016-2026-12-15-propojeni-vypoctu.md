# ADR 0016 – Oddělené výpočty mezd, daně firmy a DPH

Datum: 2026-12-15 · Status: accepted

## Kontext

Prosincová služba uhrazená v lednu může patřit do prosincového přiznání k DPH,
do výnosů firmy za starý rok a do peněžního toku až v roce novém. Podobně se částka
dostupná firmě po zdanění liší od peněz vyplacených společníkovi.

## Rozhodnutí

[Při propojení výpočtů](../doc/rozvoj.md#jak-propojit-výpočty) zachováváme, komu
částka patří, kdy vznikla a kdy byla zaplacena. Mzdy rozlišují vztah, plátce a měsíc.
[DPPO](../doc/dppo.md) vychází z doloženého účetního výsledku a úprav. [DPH](../doc/dph.md)
má vlastní evidenci plnění a plateb. Pro srovnání forem podnikání předáváme příslušné
částky mezi samostatnými výpočty.

## Zamítnuté alternativy

Jeden roční součet tržeb a výdajů by ztratil načasování plateb. Samostatný vzorec
pro daň firmy uvnitř hledání mzdy by mohl dát jiný výsledek než výpočet firmy.

## Dopady

[Porovnání forem podnikání](../tools/legal_form.py) musí zachovat rozdíly mezi
účtováním a inkasem. Při hledání mzdy se pro každou volbu přepočítá její náklad,
daň firmy i čistý příjem společníka. Účetní podklady dodává uživatel.

## Historie

Commit `06cc5ad` vymezil návaznost výpočtů. Na něj navázaly mzdy v `d3e2122`,
daň firmy v `f992381` a evidence DPH v `b95cce9`.
