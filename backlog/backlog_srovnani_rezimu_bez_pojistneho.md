# [backlog_srovnani_rezimu_bez_pojistneho] Doporučení režimu při chybějícím pojistném OSVČ

- [Výběr režimu](../tools/flat_regime.py#L39-L73) porovnává i varianty s různým rozsahem odvodů. [Roční model](../doc/vstup.md#L47) při chybějících měsících pojistné nevyčíslí. V běžné variantě pak soutěží samotná DPFO s daní a oběma pojistnými paušálního režimu.
- `python3 tools/flat_regime.py vstup.json` doporučí výdaje paušálem za 59 160 Kč před prvním pásmem za 109 928 Kč. S `"pojistne":{"duchodoveHlavniMesicu":12,"zdravotniMinimumMesicu":12}` v odhadu stojí běžná varianta 196 020 Kč a pořadí se obrátí.
- Před doporučením, výpočtem odstupů a vyčíslením úspory ověřit srovnatelnost. Vyžádat chybějící údaj nebo vrátit výslovně neúplné srovnání bez vítěze. Rozlišit vypočtenou nulu od `null`.
- V textu i JSON vyzkoušet obě chybějící složky, každou zvlášť, všechny zadané měsíce a vedlejší činnost s vypočteným nulovým důchodovým pojistným. Upravit [návod](../doc/vstup.md#L252).
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý.

**`vstup.json`**

```json
{
  "rok": 2026,
  "predchoziRok": {"osvc": {"zivnost": 1500000}},
  "odhad": {"osvc": {"zivnost": 1500000}}
}
```
