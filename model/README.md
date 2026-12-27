# Daňový model v Leanu 4

Tady je kořen projektu Lake. Jména modulů začínají názvem knihovny. Soubor
[`CzLaw/Zdp/Dpfo/Model.lean`](CzLaw/Zdp/Dpfo/Model.lean) tedy načtete pomocí `import CzLaw.Zdp.Dpfo.Model`.

| Knihovna | Co v ní najdete | Které knihovny projektu může importovat |
| --- | --- | --- |
| [CzLaw](CzLaw/README.md) | Pravidla podle předpisu a tématu, citace a důkazy | Žádné |
| [CzViews](CzViews/README.md) | Výpočty podle různých výkladů téhož ustanovení | `CzLaw` |
| [CzFixes](CzFixes/README.md) | Korekce doložené chováním úředních formulářů | `CzLaw` |
| [CzForms](CzForms/README.md) | Řádky úředních formulářů opsané z tiskopisů a důkazy o jejich shodě se zákonem | `CzLaw`, jen ve větách |
| [CzTax](CzTax/README.md) | Vstupní JSON, volba výkladu, výpočet, korekce a výstup | `CzLaw`, `CzViews`, `CzFixes`, `CzForms` |

## Sestavení a spuštění

V [kořeni repozitáře](../README.md#jak-to-spustit) spusťte `./alenka sestav` nebo `just build`.
Pro práci přímo s Leanem přejděte do adresáře `model/`. Odtud můžete sestavit i jednotlivé knihovny.

```bash
lake build CzLaw
lake build
lake exe alenka-model ../examples/varianty.json
```

[Main.lean](Main.lean) spouští výpočty příkazu `alenka-model`. [ExportQuotes.lean](ExportQuotes.lean) poskytuje
příkaz `lawQuotes` pro [kontrolu citací](../tools/check_quotes.py). [CheckReferences.lean](CheckReferences.lean)
v příkazu `lawReferences` rozhoduje, zda mají
[odkazy mezi ustanoveními](../doc/overeni.md#odkazy-mezi-ustanoveními) svůj cíl. Knihovna [RuleChanges](RuleChanges.lean)
slouží jen [nástrojům](../tools/README.md), které zkoušejí model se změněným pravidlem, a běžné sestavení ji vynechává.
Cíle sestavení najdete v [lakefile.toml](lakefile.toml), verzi Leanu v [lean-toolchain](lean-toolchain).

Celý projekt ověříte z kořene repozitáře příkazem `just check`.
[Jak přidat pravidlo](../doc/vyvoj.md#jak-přidat-pravidlo) · [Testy](../tests/README.md) ·
[Jak číst doklad](../doc/vystup.md#doklad-v-json)
