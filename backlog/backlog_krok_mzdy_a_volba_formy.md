# [backlog_krok_mzdy_a_volba_formy] Vliv kroku hledání mzdy na volbu mezi OSVČ a s.r.o.

- `python3 tools/legal_form.py vstup.json` doporučí výdajový paušál OSVČ s 658 259 Kč. U s.r.o. uvádí jako nejvýhodnější mzdu 22 424 Kč a čistou částku 658 240 Kč.
- `lake exe dpfo sro firma.json` pro stejný zisk ve vstupu `firma.json` najde mzdu 22 422 Kč s čistou částkou 658 271 Kč. S.r.o. vyhraje o 12 Kč. [Porovnání forem](../tools/legal_form.py#L55-L67) zvolilo krok 4 Kč a přeskočilo optimum, které uvádí i [popis modelu](../doc/hranice-modelu.md#L190).
- Před doporučením ověřit optimum po korunách tam, kde to rozpočet výpočtu umožní. Při přibližném hledání uvést krok i v textu a omezit závěr na vyzkoušené mzdy. [Hledání hranic](../tools/legal_form.py#L107-L131) používá ještě hrubší krok a po zpřesnění částek už neověřuje, zda se vítěz opravdu změnil.
- Doplnit uvedené srovnání do [testu právních forem](../tools/test_cli.py#L394). Pro každou hlášenou změnu ověřit vítěze z hodnot před hranicí a za ní, včetně shody čistých částek.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.

**`vstup.json`**

```json
{"rok": 2026, "prijmy": 2185400, "vydaje": 1185400, "zdravotniPojisteniJinak": false}
```

**`firma.json`**

```json
{"rok": 2026, "zisk": 1000000, "hledatMzdu": true, "zdravotniPojisteniJinak": false}
```
