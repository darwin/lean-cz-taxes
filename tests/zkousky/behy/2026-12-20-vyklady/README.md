# Výběr firmy při dvou výkladech seskupení

[Zadání 24](../../zadani/24.md) · [Plán](24/plan.md) · [Opce a volba](24/opce.md)
· [Výpis](24/vypis.csv) · [Poplatky](24/poplatky.csv)

**Řízená zkouška dvou návštěv.** Codex CLI 0.179.0, model `gpt-6.3-astra`, úsilí `max`.
V jedné relaci jsem přehrál obě návštěvy v samostatných procesech nad syntetickými údaji.
Zkouška ověřuje předání přes soubory. Samostatné doptávání dvou agentů zůstává k vyzkoušení.

## První návštěva

Nejdřív jsem oddělil opravu říjnové srážky od rozhodnutí o výplatě. Původní výpis zůstává vedle plánu.
Čtyři porovnávané varianty přebírají srážku 100 EUR a stejné pohyby mimo výpis.
Bez volby seskupení jsem uložil snímek průzkumu `Výplata` s oběma výklady a oběma režimy korekcí.

| Varianta | Tok společně | Tok odděleně | Přírůstek v obou výkladech | Rozděleno všem |
| --- | ---: | ---: | ---: | ---: |
| Bez výplaty | 798 890 | 792 890 | 0 | 0 |
| Mzda A | 975 050 | 969 050 | 176 160 | 0 |
| Výplata B | 1 053 890 | 1 047 890 | 255 000 | 600 000 |
| Výplata C | 1 053 890 | 1 047 890 | 255 000 | 300 000 |

**Výplata C vyhrává ve všech čtyřech větvích.** Částky jsou v Kč za rok 2026. Korekce je zde nemění.
Mzda A nedosáhne přírůstku 250 000 Kč. V B dostanou polovinu zisku ostatní společníci.
Volbu mezi těmito dvěma hypotézami lze pro toto rozhodnutí odložit. Záleží na ní při určení daně.

## Druhá návštěva

Za značku `<!-- dalsi-navsteva -->` v [podkladu opcí](24/opce.md) přibyla jen volba
`derivatives.grouping.separate` se zdrojem. Běžný výpočet vrátil oddělenou větev. Porovnání stále
ukázalo oba výklady a stejného vítěze. Příkaz `compare` zopakoval výsledek prvního snímku.

[Regrese návštěv](../../../test_visits.py) dočasný snímek vytvoří znovu, odstraní původní pracovní
soubory a ověří i nezměněný obsah snímku. [Zkoušky výběru](../../../test_views.py) navíc mění mzdy,
srážku a cíl. Kontrolují i případ, kdy by odklad volby změnil rozhodnutí.
