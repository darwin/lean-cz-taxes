# [backlog_soucet_trzeb_nakupu] Přesné sčítání haléřů při výběru nákupů akcií

- `python3 tools/share_lots.py vstup.json --json` na Pythonu 3.9.6 vrátí `vseNajednou.trzba` 100000.99999999999 a `vyber` rovný `null`. Prodej tří nákupů za 43 093,02 Kč, 35 560,28 Kč a 21 347,70 Kč přitom přesně pokryje požadovaných 100 001 Kč.
- [Načtení plánu](../tools/share_lots.py#L157-L166) použije binární desetinná čísla. [Výběr podmnožin](../tools/share_lots.py#L95-L118) pak porovnává jejich součet přímo s cílem. Použít celé haléře nebo `Decimal` od načtení po výběr i rozdělení mezi roky. Pro zápis už existuje [money_json](../tools/model_cli.py#L12-L23).
- Ověřit v textu i JSON přesnou tržbu, výběr všech tří položek a nezávislost na jejich pořadí. Při snížení jedné ceny o haléř už cíl dosažitelný není. Zkontrolovat též rozdělení prodeje mezi dva roky.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý.

**`vstup.json`**

```json
{
  "rok": 2026,
  "denProdeje": "2026-12-15",
  "trzba": 100001,
  "varianta": {},
  "nakupy": [
    {"nabyti": "2025-01-01", "porizovaciCena": 15000, "trzniCena": 43093.02},
    {"nabyti": "2025-01-01", "porizovaciCena": 15000, "trzniCena": 35560.28},
    {"nabyti": "2025-01-01", "porizovaciCena": 15000, "trzniCena": 21347.7}
  ]
}
```
