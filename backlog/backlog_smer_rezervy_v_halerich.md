# [backlog_smer_rezervy_v_halerich] Směr změny příjmu u haléřového překročení hranice

- `python3 tools/reserves.py vstup.json --json` vrátí u `cennePapiry` rezervu −0,01 Kč a současně `zmenaPole` +1 Kč. Zvýšení příjmu o korunu ponechá test na stejné straně. Při snížení o haléř se příjem vrátí přesně na mez.
- [Hledání](../tools/scan.py#L75-L86) i [výpočet změny](../tools/reserves.py#L24-L32) převádějí původní částku na celé koruny dolů. Vyjít ze skutečné hodnoty a stavu testu. Pro haléřové vstupy použít přesný krok nebo při [celokorunovém kroku](../doc/vstup.md#L216) zachovat haléřovou část a výslovně popsat jednotku.
- Pro 99 999,99 Kč, 100 000 Kč a 100 000,01 Kč přičíst hlášenou změnu k původnímu příjmu a ověřit přímo v ročním modelu, že test změnil stav. Totéž vyzkoušet se samostatně zadaným `cpUhrn` a ve zprávě.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý až střední.

**`vstup.json`**

```json
{
  "varianty": [
    {
      "nazev": "test",
      "ostatni": {"cpPrijmy": 100000.01, "cpNaklady": 50000},
      "zamestnani": 600000
    }
  ]
}
```
