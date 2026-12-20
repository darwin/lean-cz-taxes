# 24 · Změní seskupení opcí výběr firmy?

[Zadání](../../../zadani/24.md) · [Upravená ukázka](../../../../../examples/navstevy/24/plan.md) · [Údaje běhu](beh.json)

**Řízené přehrání v jedné relaci z 20. 12. 2026.** Doslovný přepis se zde nedochoval.
Obě návštěvy vedl Codex CLI 0.179.0, model `gpt-6.3-astra`, úsilí `max`.

Obě návštěvy proběhly v samostatných procesech nad soubory. Samostatné doptávání dvou agentů zůstalo otevřené.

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

Za značku `<!-- dalsi-navsteva -->` v [podkladu opcí](../../../../../examples/navstevy/24/opce.md) přibyla jen volba
`derivatives.grouping.separate` se zdrojem. Běžný výpočet vrátil oddělenou větev. Porovnání stále
ukázalo oba výklady a stejného vítěze. Příkaz `compare` zopakoval výsledek prvního snímku.
